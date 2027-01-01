"""Network, read-only — look things up before you author them.

Curation is not possible without them: to
write a genotype you need the allele pair, to write a PMID you need to know it
exists, to write a `trait_efo_id` you need to know the CURIE is real and current,
and to judge a claim you need the paper's text in front of you.

Each call here is bounded by what you named — one variant, one identifier, one
paper, one spec directory. The unbounded cousin is ``paper_citations``, which
traverses a citation graph the corpus sizes; it is registered like everything
else and says so in its own docstring.

Every tool here **reports and refuses to write**. A value the lookup could fill
comes back as an alteration with ``applied=false`` and a ``refusal``, because
these columns are redundancy-bearing: a later check compares your independently
authored value against the same source, so filling it from that source would
make the check vacuous — and for an rsid-only row the coordinate check would not
run at all, moving the row from honestly unverified to apparently verified.

**No tool in this module writes to a spec directory, and the claim is literal.**
It was true and quietly costing something until `RM9`: ``check_identifiers`` lived
here and therefore left no trace, so a module authored entirely through this server
showed nothing where a CLI-driven author's showed a record. The fix was to move the
tool rather than to narrow the sentence — see ``tools/checks.py``, which writes an
attestation and says so in its first line. A boundary a reader can rely on beats one
qualified by an exception.

"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx
from anyio.to_thread import run_sync
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from just_dna_compiler import compiler
from just_dna_enricher import lookup as enricher_lookup
from just_dna_enricher.gene_spans import SPAN_REASONS, GeneSpanError, gene_span
from just_dna_enricher.grch37 import recover_rsid
from just_dna_enricher.gtex_eqtl import GtexEqtlReferenceError
from just_dna_enricher.gtex_eqtl import lookup_eqtl as lookup_eqtl_reader
from just_dna_enricher.lane_io import LaneInspectionError
from just_dna_enricher.literature import EuropePmcClient
from just_dna_enricher.litvar import LitvarError, LitvarNode, LitvarUnavailable
from just_dna_enricher.locations import resolve_ensembl_reference, resolve_gtex_eqtl_reference
from just_dna_enricher.net import could_not_ask_reason
from just_dna_enricher.resolver import EnsemblReferenceError
from just_dna_enricher.resolver import variants_in_region as variants_in_region_reader
from just_dna_format.vrs import contig_length, normalize_chrom
from just_dna_registry import RegistryError
from just_dna_registry.version import VersionInfo, compatibility_error
from mcp.types import ToolAnnotations

from just_module_creator import alleles, routing, supplementary, traitsearch
from just_module_creator.discovery import (
    DEFAULT_EUROPEPMC_BASE,
    doi_ids,
    fulltext,
    open_access,
    search_literature,
)
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import (
    AlleleIdentity,
    AlleleIdentityReport,
    CitationLookup,
    DuplicateCheck,
    EqtlAnswer,
    EqtlEffect,
    FullTextResult,
    IdentifierStatus,
    InstanceHealth,
    LintAlteration,
    LintFinding,
    ListingGroupRow,
    LiteratureSearchResult,
    LitvarGeneReport,
    LitvarNodeRow,
    LitvarTierRow,
    NamespaceAvailability,
    OldAssemblyRecovery,
    OpenAccessResult,
    OpResult,
    ProxyCost,
    PublishedClaims,
    RegionSearch,
    RegionVariantRow,
    RegistryModule,
    RegistrySearchResult,
    RouteInfo,
    RsidAlleleIdsModel,
    SupplementaryDescription,
    SupplementaryFetch,
    SupplementaryFileInfo,
    SupplementaryList,
    SupplementaryRows,
    TraitTerm,
    TraitTermSearch,
    VariantLookup,
)
from just_module_creator.net import HttpService, NetworkServices, ServiceGate, ServiceUnavailable
from just_module_creator.settings import RegistryTarget, Settings
from just_module_creator.targets import (
    DEFAULT_WRITE_TARGET,
    client_for,
    describe,
    instance_note,
)
from just_module_creator.tools._shared import (
    answered,
    jsonable,
    offline_for,
    resolve_dir,
    resolve_source,
    supplementary_cache_dir,
    to_alterations,
    to_findings,
    to_published_versions,
)

log = get_logger()


#: Every field of the registry's `ModuleCard` the projection below reads (`stats` for the gene
#: sample, its count and the variant count), and each it leaves out with its reason.
#: `tests/test_registry_targets.py` holds the two to a partition of the model, so a field the
#: catalog adds (0.44's `species`, RM185) goes red here instead of being dropped unseen.
CARD_FIELDS_READ: frozenset[str] = frozenset(
    {"namespace", "name", "title", "description", "short_description", "latest_version",
     "genome_build", "species", "license", "stats"}
)
_PRESENTATION = "how the catalog draws the card; an agent choosing a module does not read it"
_POPULARITY = "popularity and review counters; `registry_reviews` and `registry_stats` answer them"
CARD_FIELDS_LEFT_OUT: dict[str, str] = {
    "icon": _PRESENTATION,
    "icon_set": _PRESENTATION,
    "color": _PRESENTATION,
    "logo_url": _PRESENTATION,
    "featured": _PRESENTATION,
    "downloads": _POPULARITY,
    "stars": _POPULARITY,
    "views": _POPULARITY,
    "review_count": _POPULARITY,
    "avg_rating": _POPULARITY,
    "curated": _POPULARITY,
    "starred_by_me": "the caller's own star, which a listing read without a token cannot set",
    "owner": "`namespace` already names who publishes it; `registry_profile` answers the rest",
    "created_at": "`registry_get_module` gives the version history with its dates",
    "updated_at": "`registry_get_module` gives the version history with its dates",
    "author_funding_url": "a donation link, for a person reading the catalog page",
    "org_funding_url": "a donation link, for a person reading the catalog page",
    "resolution": "the detail's facets; `registry_get_module` reads the version's manifest",
    "licensing": "the detail's facets; `license` carries the declared licence here",
    "facts": "the detail's facets; `registry_get_module` reads the version's manifest",
}


def _module_card(card: dict) -> RegistryModule:
    """Project a registry card onto our trimmed model, tolerating an older server.

    Against a 0.13 registry the answer is `latest_version` with no `identity` key, and
    upstream says outright that this tolerance is safe to delete there (their `S2`). It
    stays for a narrower reason than the one it was written for: `get_module` is **not**
    one of the six methods `RegistryClient.assert_compatible` guards, so a self-hosted
    instance older than 0.13 answers it with no compatibility check in front of it. Our
    dependency floor pins the *client*; the server on the other end is someone else's
    deployment. `pick` costs one dict lookup and keeps that answer readable.
    """
    identity = card.get("identity") or {}
    display = card.get("display") or {}
    stats = card.get("stats") or {}
    raw_species = card.get("species")
    species: dict = raw_species if isinstance(raw_species, dict) else {}

    def pick(*keys: str, default=None):
        for source in (card, identity, display, stats):
            for key in keys:
                if isinstance(source, dict) and source.get(key) is not None:
                    return source[key]
        return default

    namespace = pick("namespace") or ""
    name = pick("name") or ""
    version = pick("version", "latest_version")
    canonical = pick("canonical_id") or (f"{namespace}/{name}" + (f"@{version}" if version else ""))
    return RegistryModule(
        canonical_id=str(canonical),
        namespace=str(namespace),
        name=str(name),
        version=str(version) if version else None,
        title=pick("title"),
        description=pick("description"),
        # The subtitle overrides what the catalog's card renders; without it a subtitle set by
        # `registry_set_subtitle` never showed on a search's read-back (F226).
        short_description=pick("short_description"),
        genes=list(pick("genes", default=[]) or []),
        # The catalog truncates `genes` to the first few alphabetically and reports the real
        # total separately. Dropping it made a three-gene sample read as a complete list — a
        # module whose own description names 22 genes showed three, and a caller filtering the
        # returned records in memory got wrong answers with nothing saying so.
        gene_count=pick("gene_count"),
        variant_count=pick("variant_count"),
        license=pick("license"),
        genome_build=pick("genome_build"),
        # Registry 0.44 (format 0.14, RM652): which organism, as `module_species` reads it. An
        # older server sends none, and `species_source` then stays null rather than "unknown".
        species=species.get("species"),
        species_name=species.get("name"),
        species_source=species.get("source"),
        # Passed through by key: a fact an older server does not send is missing, never false.
        facts=dict(card["facts"]) if isinstance(card.get("facts"), dict) else None,
    )


def _read_groups(client: Any) -> list[ListingGroupRow] | None:
    """The listing groups an instance defines (`GET /modules/groups`); None if unreadable."""
    try:
        groups = client.groups()
    except (RegistryError, httpx.HTTPError):
        return None
    if not isinstance(groups, list):  # an answer that is no list of groups is not "none"
        return None
    return [
        ListingGroupRow(key=str(g["key"]), label=g.get("label"), description=g.get("description"))
        for g in groups
        if isinstance(g, dict) and g.get("key")
    ]


def _listing_groups(client: Any) -> str:
    """The listing groups an instance defines, `key` (description) each; empty if unreadable."""
    return "; ".join(
        f"`{g.key}` ({(g.description or '').rstrip('.')})" for g in _read_groups(client) or []
    )


def _search_next_step(*, total: int, group: str | None, namespace: str | None) -> str:
    """What a search page establishes, and the zero it must not be read as.

    The registry keeps its test/sandbox namespaces out of an unfiltered listing on
    both instances, and counts them in `/health` — so `registry_health` reporting a
    populated polygon beside `total: 0` here is two correct answers to two different
    questions, not a broken catalog. It is documented server policy; the defect was
    ours, in offering no way to ask the other question and no note saying one existed.

    ``group="test"`` selects those namespaces and an explicit ``namespace`` pops the
    exclusion, so a zero under either really is a measured zero. An unfiltered zero
    measured only the part of the instance a listing shows, which is why it gets the
    long sentence and the retry named in it.
    """
    scoped = bool(group) or bool(namespace)
    if total == 0 and not scoped:
        return (
            "Nothing matched — and this listing left the instance's test/sandbox namespaces "
            'out, so the zero is not evidence of absence. Retry with group="test" to list '
            "those instead; on the polygon that is usually where everything is, a rehearsal "
            "you just published included. An explicit `namespace` reaches one directly, and "
            "`registry_get_module` answers for a module you can already name."
        )
    if total == 0:
        return "Nothing matched under this filter."
    if not scoped:
        return (
            "These are the matches outside the instance's test/sandbox namespaces, which a "
            'listing leaves out by default. Pass group="test" or a `namespace` to see those — '
            "no single group lists an instance whole."
        )
    return "These are the matches under this filter."


#: The registry release that serves the variant-level catalog (`/variants`,
#: `/genes/{symbol}/claims`) and `?pgs_id=` on the listing.
CLAIMS_RELEASE = (0, 31)

#: How many claim rows a reply carries at most. A gene answer is whole on the registry's side
#: and large (MTHFR on production, 2026-11-14: 385 claims, about 140 kB), so `claims` is cut
#: and says so.
CLAIMS_LIMIT_MAX = 1000

#: `variants_in_region`'s ceiling on rows, the order of the registry's `lane_max_rows`, so the
#: answer keeps its shape on both routes (registry S37's `lane_range`, RM156).
REGION_LIMIT_MAX = 1000


def serves_claims(info: VersionInfo | None) -> bool | None:
    """Whether an instance's `/version` says it serves the 0.31 reads; `None` when it did not say.

    Asked before `pgs_id` is sent, because a 0.30 server ignores a query parameter it does not
    know and answers the unfiltered listing (measured on the polygon, 2026-11-14: 47 of 47).
    """
    return serves_release(info, CLAIMS_RELEASE)


#: Registry 0.44's `species` filter on the listing; an older server ignores it the same way.
SPECIES_RELEASE = (0, 44)

#: Registry 0.46's three filters on what a module carries; an older server ignores them too.
CARRIES_RELEASE = (0, 46)


def serves_release(info: VersionInfo | None, release_floor: tuple[int, int]) -> bool | None:
    """Whether an instance's `/version` is at `release_floor` or later; `None` if it did not say."""
    release = getattr(info, "registry", None) if info is not None else None
    if not release:
        return None
    parts = str(release).split(".")[:2]
    if len(parts) < 2 or not all(p.isdigit() for p in parts):
        return None
    return (int(parts[0]), int(parts[1])) >= release_floor


def older_instance(
    target: str,
    info: VersionInfo | None,
    what: str,
    since: tuple[int, int] = CLAIMS_RELEASE,
) -> str:
    """The refusal for a read on an instance older than `since`, or that did not say."""
    release = f"registry {since[0]}.{since[1]}"
    if info is None or not getattr(info, "registry", None):
        return (
            f"The {target} instance did not say which registry release it runs, so whether it "
            f"serves {what} ({release}) is unknown; `registry_health` reads what it can."
        )
    return f"The {target} instance runs registry {info.registry}, and {what} needs {release}."


def _claim_order(claim: dict[str, Any]) -> tuple[str, ...]:
    return (
        str(claim.get("module") or ""),
        str(claim.get("variant_key") or ""),
        str(claim.get("kind") or ""),
        str(claim.get("genotype") or ""),
        json.dumps(claim, sort_keys=True, default=str),
    )


def claims_message(
    *,
    asked: str,
    key: str,
    total: int,
    shown: int,
    not_projected: int,
    conflicts: dict[str, Any] | None,
    matched: bool | None = None,
    spellings: list[str] | None = None,
) -> str:
    """What one claims answer establishes, and the three readings it must not be given.

    An empty answer is about the spellings asked (since registry 0.32 the key is folded onto the
    stored forms and `matched` says whether any is stored; an older instance matches exactly, and
    says nothing), a `compared` of 0 is not agreement, and an unprojected module's silence is not
    agreement either.
    """
    parts: list[str] = []
    if total == 0 and asked == "variant" and matched is False:
        tried = ", ".join(spellings or [key])
        parts.append(
            f"No visible module spells this variant as any of: {tried}. The registry folds case, a "
            "leading `chr` and the separators, never the strand or the build, so this is not "
            "evidence that no module covers the variant under another build or strand."
        )
    elif total == 0 and asked == "variant" and matched:
        parts.append(
            "Visible modules name this variant but make no claim about it here: a row that is not "
            "a genotype claim, which is not the same as no module covering it."
        )
    elif total == 0 and asked == "variant":
        parts.append(
            f"No visible module is known under the spelling {key!r}, and this instance runs a "
            "registry older than 0.32, which matches a spelling exactly (registry S32): "
            "`RS429358` or `chr19:44908684:T:C` answers empty where `rs429358` or "
            "`19:44908684:T:C` does not. Not evidence that no module covers the variant."
        )
    elif total == 0:
        parts.append(
            f"No visible module names {key!r} as the authored gene of a row. Genes are the ones "
            "rows author, never assigned by position, so a module whose rows carry no gene is "
            "not counted."
        )
    if asked == "gene" and total:
        # Upstream's `/genes/{symbol}/claims` computes no marker, so a null there is not a
        # quiet "nothing to report" (F151).
        parts.append(
            "The registry compares claims per variant only, so this gene answer says nothing "
            "about whether modules disagree: ask `registry_claims(variant=...)` for each variant "
            "in `claims`."
        )
    if conflicts is not None and total:
        pairs = conflicts.get("pairs") or []
        compared = int(conflicts.get("compared") or 0)
        skipped = conflicts.get("incomparable") or {}
        reasons = ", ".join(f"{reason} {n}" for reason, n in sorted(skipped.items()))
        if pairs:
            parts.append(
                f"{len(pairs)} pair(s) of claims from different modules give one allele opposite "
                "directions for the same genotype and trait. That is a fact about two statements, "
                "not a verdict on either, and on its own never a reason to change a row."
            )
        elif compared:
            parts.append(
                f"{compared} pair(s) of weight claims from different modules were compared, and "
                "none gives opposite directions."
            )
        elif skipped:
            parts.append("No pair of weight claims could be compared, which is not agreement.")
        else:
            # Upstream's marker passes over three cases without counting them: claims that are
            # not `weight` (pharm, haplotype, heteroplasmy), two claims of one module, and two
            # claims on different genotypes. The reply does not say which, so neither may we.
            parts.append(
                "No two weight claims from different modules were compared, and the registry "
                "gives no reason: only `weight` claims enter the marker, and it passes over one "
                "module's own claims and differing genotypes uncounted. That is not agreement."
            )
        if reasons:
            parts.append(f"Claim pairs not compared, by reason: {reasons}.")
    if not_projected:
        parts.append(
            f"{not_projected} visible module(s) have no projection yet, so their silence here is "
            "not agreement."
        )
    if shown < total:
        parts.append(
            f"`claims` shows {shown} of {total}; `modules` and `claims_by_module` count all of "
            f"them, and `limit` (at most {CLAIMS_LIMIT_MAX}) shows more."
        )
    return " ".join(parts) or "Every claim is listed."


def _eqtl_next_step(state: str, significant: int, tested_pairs: int, scope: str) -> str:
    """What an eQTL answer's state means, said the same way on both routes."""
    if state == "significant":
        return (
            f"{significant} significant pair(s){scope}; each slope is on `effect_allele`, so read "
            "it against the allele your row carries."
        )
    if state == "tested_null":
        return (
            f"GTEx tested this allele in {tested_pairs} pair(s){scope} and found no significant "
            "eQTL: a tested null, not an absence of data."
        )
    return (
        f"GTEx never tested this allele{scope}: that says nothing either way about its effect on "
        "expression."
    )


def _collapse_pubmind(withheld: list[LintAlteration]) -> list[LintAlteration]:
    """F136: one withheld `clin_sig` for PubMind, however many records it holds.

    Upstream writes one advisory per PubMind record, each repeating the same reason, and
    every record is already whole in `pubmind`; on rs1801131 that was 29 of them, about
    15 kB around a verdict of a few hundred characters. The first advisory is kept
    verbatim (its refusal and note are upstream's), and its note gains the count and
    the calls of the rest, the way `literature_search` states a repeated DOI refusal once.
    """
    pubmind = [a for a in withheld if a.source == "pubmind" and a.column == "clin_sig"]
    if len(pubmind) < 2:
        return withheld
    calls = Counter(a.after for a in pubmind)
    tally = ", ".join(f"{call} ({n})" for call, n in sorted(calls.items()))
    first = pubmind[0].model_copy(
        update={
            "note": (
                f"{pubmind[0].note} [{len(pubmind) - 1} more PubMind advisories withheld for "
                f"the same reason are collapsed into this one; calls across all "
                f"{len(pubmind)}: {tally}. Every record, with its PVID, confidence and "
                "derivation, is in `pubmind`.]"
            )
        }
    )
    out: list[LintAlteration] = []
    for a in withheld:
        if a is pubmind[0]:
            out.append(first)
        elif not (a.source == "pubmind" and a.column == "clin_sig"):
            out.append(a)
    return out


_COMPLEMENT = str.maketrans("ACGT", "TGCA")


def _allele_shape(ref: str | None, alts: str | None) -> str:
    """`snv`, `same_length` (an MNV), `indel`, or `unknown` when one side was not given.

    Only an indel can sit at an anchor Ensembl chose: a substitution has one position, so the
    record a base away is a different variant (F213)."""
    alt_list = [a.strip().upper() for a in (alts or "").split(",") if a.strip()]
    wanted = ref.strip().upper() if ref else ""
    if not wanted or not alt_list:
        return "unknown"
    if any(len(a) != len(wanted) for a in alt_list):
        return "indel"
    return "snv" if len(wanted) == 1 else "same_length"


def _old_assembly_next_step(
    outcome: str, *, chrom: str, start: int, ref: str | None, alts: str | None
) -> str | None:
    """Our reading beside upstream's message: the concrete ask to make next.

    Since enricher 0.12 (RM559) upstream asks the service whether it has the place at all, and
    answers `place_unknown` for a contig it lacks or a position past a contig's end, with its own
    words for both, hg19's `chrM` (NC_001807, not the rCRS) among them. So the F248 caveat we
    used to put beside every `none` is upstream's now, and a `none` means the place exists (or
    that whether it does could not be checked, which upstream also says). What stays ours is
    the next ask: for hg19's chrM the `m.` number at `MT`; for an unknown place nothing, since
    no strand flip or neighbour can answer a question that named no GRCh37 place; for a `none`
    the allele step.
    """
    if outcome == "place_unknown":
        contig = chrom.strip().removeprefix("chr").removeprefix("Chr").upper()
        if contig == "M":
            return (
                "Take the variant's rCRS position (the `m.` number, as MITOMAP gives it) and ask "
                "at `MT`; a position on hg19's chrM is not one on `MT`."
            )
        return None
    if outcome != "none":
        return None
    return _old_assembly_allele_step(start=start, ref=ref, alts=alts)


def _old_assembly_allele_step(*, start: int, ref: str | None, alts: str | None) -> str | None:
    """Our reading beside upstream's message (F152, F213): the base to ask next after a `none`.

    Since enricher 0.8.7 (RM444) upstream's text says a `none` beside overlapping records is not
    absence, and names this tool's `ref`/`alts` for an ambiguity, so neither is repeated here.
    What stays ours is the concrete next ask. For an indel that is the neighbour, for alleles in
    VCF's padded spelling. For a substitution it is never the neighbour, whose record is another
    variant (F213: HFE C282Y asked as C>T at 26093141 sent the agent to 26093142, rs1177377262);
    it is the same position on the other strand, which an old array or paper may have printed.
    Asking again without alleles is not offered for an indel: at a padded position that returns
    the anchor base's own record, a different variant. For a substitution it is safe.
    """
    if not (ref or alts):
        return None
    shape = _allele_shape(ref, alts)
    indel = (
        "Not evidence that dbSNP lacks the variant: for an indel, Ensembl anchors its padded "
        f"record where it chooses, which can be {start + 1} rather than a VCF's {start}. Ask "
        "again one base right with the alleles padded from there."
    )
    if shape == "indel":
        return indel
    if shape == "unknown":
        return (
            f"{indel} Only for an indel: if this is a substitution (one base each side), the "
            f"record at {start + 1} is a different variant. Give both `ref` and `alts` to tell."
        )
    wanted = (ref or "").strip().upper()
    alt_list = [a.strip().upper() for a in (alts or "").split(",") if a.strip()]
    other_alts = ",".join(a.translate(_COMPLEMENT) for a in alt_list)
    flipped = f"{wanted.translate(_COMPLEMENT)}>{other_alts}"
    return (
        f"This is a substitution, so Ensembl's indel anchoring does not apply and the retry at a "
        f"neighbouring anchor the message names is not for it: a record at {start - 1} or "
        f"{start + 1} is a different variant, never author it. No record at {start} carries "
        f"{wanted}>{','.join(alt_list)}. Ask again at {start} as {flipped}, the other strand's "
        "spelling, which an old array or paper may have printed; a record there is your variant "
        f"only if your source used that strand. Or ask at {start} without alleles to see which "
        "alleles the record starting there carries."
    )


#: What each `registry_upgrade_status` state asks of the author, in our words (F209).
#: The states are upstream's (`UpgradeStatusItem.state`); a state not named here is
#: shown in the tally and explained by the docstring's pointer to `items[].state`.
_UPGRADE_MEANS = {
    "held": "the newest sweep stopped on that version; read its `last_sweep` code, since "
    "what unblocks it may be the author's.",
    "would_upgrade": "the newest sweep was a dry run that would re-publish it itself; "
    "nothing is asked of the author yet.",
    "behind": "compiled under an older contract and no sweep has a verdict on it (or one "
    "held it before sweeps were recorded); a republish is the author's call.",
    "unknown": "the compiler that built it cannot be identified.",
    "current": "nothing found to bring up to date.",
}
_UPGRADE_ORDER = {s: n for n, s in enumerate(_UPGRADE_MEANS)}


def register_research(mcp: FastMCP, settings: Settings, services: NetworkServices) -> None:
    """Register the always-on read-only lookup tools.

    ``services`` carries the one shared ``LookupClients`` for the whole server.
    Passing it into every upstream call is not an optimization: a fresh client set
    per question throws away the pacing state that keeps NCBI and gnomAD from
    refusing us, and reopens a connection for a single request.
    """

    # **Routed since RM30, and the docstring gets one sentence about it because this is
    # a `toolbox.CORE` tool — every session pays for its description whether or not the
    # server is layered.** The reasoning, which nobody should pay context for:
    #
    # This answer comes off snapshot caches, and a machine without the Ensembl lane
    # (~14 GB) cannot place an rsID at all — which was the whole authoring half of the
    # ecosystem being available only to whoever had already downloaded it. So a missing
    # lane routes to a registry that holds one. `registry_caches` reports the lanes,
    # `JMC_SNAPSHOT_ROUTE` sets the policy, and `offline` outranks both because routing
    # out is egress and a per-call argument may not loosen the ceiling.
    #
    # `local_online_after_registry_miss` earns its length: the proxy had no snapshot
    # either, the egress was ours, and the values may look identical to a snapshot
    # answer. Collapsing it into `local` would be the silent fall-back §2 forbids.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Look up a variant",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def lookup_variant(
        rsid: str | None = None,
        chrom: str | None = None,
        start: int | None = None,
        ref: str | None = None,
        alts: str | None = None,
        ambiguity: bool = False,
        frequencies: bool = False,
        offline: bool = False,
        allele_ids: bool = False,
    ) -> VariantLookup:
        """Look up one variant: its loci, alleles, ClinVar calls and rsID currency.

        How you get the allele pair you need to decide a genotype. It writes nothing and
        deliberately refuses to hand you cells to paste — `withheld` carries each value
        with the reason it is yours to author. `start` in the result is the **1-based
        VCF position**, the number Ensembl, dbSNP, ClinVar and gnomAD all show: copy it
        as printed, never subtract one. More than one locus means the rsID is paralogous
        (several genuinely distinct places) or pseudoautosomal (one place spelled
        twice). Keyed by a position, it answers with `rsid_candidates` and no locus.
        Pass `ambiguity=true` to be warned when the answer is not unique,
        `frequencies=true` for gnomAD populations, and note that under `offline=true` an
        empty result means unchecked, not absent. **`route` says who answered** — a
        missing snapshot lane sends the question to a registry that holds one, which
        reports no rsID currency, and `local_online_after_registry_miss` means it could
        not serve the call (an rsID its snapshots do not place counts) and the live
        service was asked. `allele_ids=true` also asks LitVar, live, which ClinGen
        allele ids its node for the rsID lists (`clingen_alleles`), without saying which
        ALT each is; none is a value to write. The first
        call on a fresh server opens the local snapshots and has taken minutes; later
        calls take seconds.
        """
        if not rsid and not (chrom and start):
            raise ToolError("Provide either rsid, or chrom and start.")

        eff_offline = offline_for(settings, offline)
        route = routing.route_for(
            "lookup_variant",
            snapshot_route=settings.snapshot_route,
            offline=eff_offline,
            target=settings.proxy_target,
        )

        hint: Any = None
        if route.answered_by == "registry":
            client = client_for(settings.proxy_target, settings)
            try:
                # The BATCH form with one key, never `hint_variant`, and the reason is
                # not politeness: an online single lookup egresses unconditionally,
                # because dbSNP merge status has no snapshot in that tree and the
                # currency leg runs whatever the cache said. The batch is sent with the
                # client's default `offline=True`, the deployment's snapshots only, at no
                # cost to anyone; an online batch needs a registry token (the polygon
                # answers an anonymous one `401 online_hint_needs_a_token`, measured
                # 2026-12-10), and this call carries none. So the batch never asks dbSNP
                # for currency and never places a key its snapshots lack: a report with
                # no locus is a miss (F192), raised below so the fallback asks live and
                # `missed_at_registry` says so. `frequencies` is refused in a batch
                # outright (six seconds per key), so it takes the single form.
                if frequencies:
                    hint = await run_sync(
                        lambda: client.hint_variant(
                            rsid=rsid,
                            chrom=chrom,
                            start=start,
                            ref=ref,
                            alts=alts,
                            frequencies=True,
                            offline=False,
                        )
                    )
                else:
                    key = {
                        k: v
                        for k, v in (
                            ("rsid", rsid),
                            ("chrom", chrom),
                            ("start", start),
                            ("ref", ref),
                            ("alts", alts),
                        )
                        if v is not None
                    }
                    batch = await run_sync(lambda: client.hint_variants(keys=[key]))
                    # `results` is the field, pinned by a parity test rather than hedged
                    # here. The `or getattr(batch, "hints", …)` this used to carry was a
                    # guess at a second spelling that has never existed, and a guess that
                    # cannot fire is not a fallback — it is a rename arriving as an empty
                    # list, which this path then reports as a registry miss.
                    reports = list(getattr(batch, "results", None) or [])
                    hint = reports[0] if reports else None
                if hint is None:
                    raise LookupError("the batch came back with no report for this key")
                if rsid and not (chrom and start) and not list(getattr(hint, "loci", None) or []):
                    # Structured, never the `offline:` finding's text: an rsID-only key asks
                    # for a placement, and none of the registry's snapshots gave one, so its
                    # answer is unchecked, not absent. Only that key: a coordinate key never
                    # comes back with a locus on either route, and its ClinVar call is the
                    # answer (F193, which this rule once threw away).
                    raise LookupError("no snapshot the registry holds placed this rsID")
            except Exception as exc:  # noqa: BLE001 — any far-side failure falls back
                # Named, never silent. A 503 means the deployment lacks that lane too,
                # so the live service is the only thing left — and the caller has to be
                # told, because the answer is then from no snapshot at all.
                log.info("proxy lookup_variant failed, falling back live: %s", exc)
                route = routing.missed_at_registry(route, detail=f"{type(exc).__name__}: {exc}")
                hint = None

        proxied = route.answered_by == "registry" and hint is not None
        if proxied and not frequencies:
            # F192: the offline batch placed the key from snapshots and asked no one for
            # rsID currency, so a null `rsid_state` here means unasked, not current.
            route.why = (
                f"{route.why} rsID currency (merged or withdrawn) was not asked on this route: "
                "the registry answered from its snapshots offline; `rsid_state` is null for that "
                "reason."
            )
        usage: list[str] = []
        if hint is None:
            hint, usage = await run_sync(
                lambda: answered(
                    lambda: enricher_lookup.lookup_variant(
                        rsid=rsid,
                        chrom=chrom,
                        start=start,
                        ref=ref,
                        alts=alts,
                        ambiguity=ambiguity,
                        frequencies=frequencies,
                        offline=eff_offline,
                        clients=services.lookup_clients,
                    ),
                    services.lookup_clients.answer_store,
                )
            )

        fields = routing.variant_fields(hint, proxied=proxied)
        cost = routing.cost_from(hint) if proxied else None
        findings = to_findings(getattr(hint, "findings", []))
        return VariantLookup(
            rsid=fields["rsid"] or rsid,
            rsid_state=fields["rsid_state"],
            rsid_current=fields["rsid_current"],
            rsid_live_asked=fields["rsid_live_asked"],
            rsid_replayed=fields["rsid_replayed"],
            rsid_warning_code=fields["rsid_warning_code"],
            rsid_source_release=fields["rsid_source_release"],
            rsid_history_targets=fields["rsid_history_targets"],
            source=fields["source"],
            loci=jsonable(fields["loci"]),
            rsid_candidates=fields["rsid_candidates"],
            clin_sig=jsonable(fields["clin_sig"]),
            populations=jsonable(fields["populations"]),
            pubmind=jsonable(fields["pubmind"]),
            vrs_id=fields["vrs_id"],
            ambiguous=fields["ambiguous"],
            findings=findings,
            withheld=_collapse_pubmind(to_alterations(getattr(hint, "alterations", []))),
            checked=fields["checked"],
            offline=eff_offline,
            route=RouteInfo(**route.as_dict()),
            cost=ProxyCost(**cost) if cost else None,
            routes=fields["routes"],
            answer_usage=usage,
            clingen_alleles=(
                await _allele_ids(services, rsid, eff_offline) if allele_ids else None
            ),
        )

    # RM148 (issue #7): the search half of "verify and search the Ensembl snapshot".
    # `lookup_variant` answers one rsID or one position; this lists what the `ensembl`
    # lane records in a GRCh38 window, or in a gene's MANE span. It reads through the
    # enricher's public `variants_in_region` (format S168, their RM489, shipped in 0.12),
    # never the lane's parquet layout, which is theirs.
    #
    # Routed as `lookup_variant` is (RM156): `route_for` decides, and where it sends the
    # call out (no `ensembl` lane here, or JMC_SNAPSHOT_ROUTE=registry) the registry's
    # `lane_range` (registry 0.39, S37) reads the deployment's own copy. The server runs the
    # same upstream reader at the same `limit`, so its `truncated` means what the local one
    # means and the page cut below applies to both unchanged. A registry that cannot answer
    # (an older instance, no lane there, a refusal) is said as such: there is no live leg to
    # fall through to, so `missed_at_registry` has nothing to re-label, and answering from a
    # local lane the caller routed away from would be the silent substitute §2 forbids.
    # There is no live leg at all: Ensembl's REST overlap endpoint is another source, with
    # its own spelling.
    #
    # The gene's window is MANE's transcript span as `gene_span` unions it, not widened:
    # widening is a choice about regulatory reach that belongs to the caller, who can pass
    # coordinates. It is read from this machine's `mane` lane on either route; the registry
    # serves no span, and rebuilding `gene_span`'s union from keyed `mane` rows would be a
    # second implementation of upstream's reader.
    #
    # A cut answer ends before the last position reached, because upstream's cut can fall
    # among one position's ALTs: resuming at that position then repeats nothing and loses
    # nothing, and a position holding `limit` ALTs or more asks for a larger limit instead
    # of a resume that would return the same page forever.
    # 0.14 (RM555): GTEx's eQTL lane. Parity with upstream's `gtex_eqtl.lookup_eqtl` on this
    # machine and, from registry 0.45, with the registry's `GET /hint/eqtl` (`hint_eqtl`), which
    # reads the deployment's copy: routed as `variants_in_region` is (`route_for`, lane
    # `gtex_eqtl`). Three states, kept apart on purpose: `untested` (GTEx never asked) is never
    # folded into `tested_null`, and a lane that cannot be read, or a registry that cannot answer,
    # is a refusal, never an `untested` answer. There is no live leg (GTEx publishes no per-allele
    # API), so a registry miss has nothing to fall through to and `missed_at_registry` does not
    # apply; answering from a local lane the caller routed away from would be the silent
    # substitute §2 forbids. A named `lane` path is the caller's choice and is read as given.
    # `load_dotenv_file=False`: `userconfig.load_env` already layered the environment at start,
    # and upstream's own walk would start from the plugin copy rather than the author's project.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Look up an allele's GTEx eQTLs",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def lookup_eqtl(
        chrom: str,
        start: int,
        ref: str,
        alt: str,
        gene_id: str | None = None,
        tissue: str | None = None,
        lane: str | None = None,
    ) -> EqtlAnswer:
        """What GTEx's eQTL lane says about one placed GRCh38 allele.

        `start` is the 1-based VCF position; `gene_id` (Ensembl, versioned or not) and `tissue`
        narrow the scope. `state` is `significant`, `tested_null` (tested, nothing found) or
        `untested` (GTEx never tested it, which says nothing either way); every slope is on
        `effect_allele`. It reads this machine's lane (`provision_caches(lanes=["gtex_eqtl"])`
        builds it; `lane` points at another), else asks the registry's copy, and `route` says which.
        """
        route = (
            None
            if lane
            else routing.route_for(
                "lookup_eqtl",
                snapshot_route=settings.snapshot_route,
                offline=offline_for(settings, False),
                target=settings.proxy_target,
            )
        )
        scope = " in this scope" if gene_id or tissue else ""
        if route is not None and route.answered_by == "registry":
            return await _registry_eqtl(
                route, chrom=chrom, start=start, ref=ref, alt=alt, gene_id=gene_id, tissue=tissue
            )
        reference = (
            resolve_source(lane, settings)
            if lane
            else resolve_gtex_eqtl_reference(None, load_dotenv_file=False)
        )
        if reference is None:
            why = f" {route.why}" if route is not None else ""
            raise ToolError(
                "No GTEx eQTL lane on this machine, so nothing was looked up (this is not "
                f'"untested").{why} provision_caches(lanes=["gtex_eqtl"]) builds it; online, '
                "with JMC_SNAPSHOT_ROUTE `auto` or `registry`, the registry's copy answers."
            )
        try:
            answer = await run_sync(
                lambda: lookup_eqtl_reader(
                    reference,
                    chrom=chrom,
                    start=start,
                    ref=ref,
                    alt=alt,
                    gene_id=gene_id,
                    tissue=tissue,
                )
            )
        except GtexEqtlReferenceError as exc:
            raise ToolError(
                f"The GTEx eQTL lane at {reference} could not be read: {exc}. Nothing was looked "
                "up, so this is not an answer of `untested`."
            ) from exc
        except ValueError as exc:
            raise ToolError(f"Not a query the lane can answer: {exc}") from exc
        return EqtlAnswer(
            state=answer.state,
            chrom=answer.chrom,
            start=answer.start,
            ref=answer.ref,
            alt=answer.alt,
            gene_id=answer.gene_id,
            tissue=answer.tissue,
            effect_allele=answer.effect_allele,
            other_allele=answer.other_allele,
            tested_pairs=answer.tested_pairs,
            significant=[EqtlEffect(**vars(e)) for e in answer.significant],
            release=answer.release,
            route=RouteInfo(**route.as_dict()) if route is not None else None,
            next_step=_eqtl_next_step(
                answer.state, len(answer.significant), answer.tested_pairs, scope
            ),
        )

    async def _registry_eqtl(
        route: routing.Route,
        *,
        chrom: str,
        start: int,
        ref: str,
        alt: str,
        gene_id: str | None,
        tissue: str | None,
    ) -> EqtlAnswer:
        """`lookup_eqtl` answered by the registry's `hint_eqtl` (registry 0.45)."""
        target = settings.proxy_target
        client = client_for(target, settings)
        try:
            report = await run_sync(
                lambda: client.hint_eqtl(
                    chrom=chrom, start=start, ref=ref, alt=alt, gene_id=gene_id, tissue=tissue
                )
            )
        except (RegistryError, httpx.HTTPError) as exc:
            status = getattr(exc, "status_code", None)
            if status == 503 and "lane_unreadable" in str(exc):
                why = "its GTEx eQTL snapshot could not be read (`lane_unreadable`)"
            elif status == 503:
                why = "it holds no GTEx eQTL snapshot (`snapshot_unavailable`)"
            elif status == 422:
                why = f"it refused the query: {exc}"
            elif status == 404:
                why = "it has no eQTL hint (`GET /hint/eqtl` arrived in registry 0.45)"
            else:
                why = f"it did not answer: {exc}{instance_note(exc)}"
            held = "gtex_eqtl" in route.lanes_local
            raise ToolError(
                f"Nothing was looked up, so this is not \"untested\": the call was routed to "
                f"{describe(target, settings)}, and {why}. {route.why} "
                + (
                    "This machine does hold the `gtex_eqtl` lane: set JMC_SNAPSHOT_ROUTE to "
                    "`auto` or `local` to read it here."
                    if held
                    else 'provision_caches(lanes=["gtex_eqtl"]) builds the lane here.'
                )
            ) from exc
        scope = " in this scope" if gene_id or tissue else ""
        return EqtlAnswer(
            state=report.state,
            chrom=report.chrom,
            start=report.start,
            ref=report.ref,
            alt=report.alt,
            gene_id=report.gene_id,
            tissue=report.tissue,
            effect_allele=report.effect_allele,
            other_allele=report.other_allele,
            tested_pairs=report.tested_pairs,
            significant=[EqtlEffect(**e.model_dump()) for e in report.significant],
            release=report.release,
            route=RouteInfo(**route.as_dict()),
            next_step=_eqtl_next_step(
                report.state, len(report.significant), report.tested_pairs, scope
            ),
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="List the variants in a gene or region",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def variants_in_region(
        gene: str | None = None,
        chrom: str | None = None,
        start: int | None = None,
        end: int | None = None,
        limit: int = 200,
    ) -> RegionSearch:
        """List what the local Ensembl snapshot records in a gene or a GRCh38 window.

        Give a `gene` symbol (its window is MANE's GRCh38 transcript span) or `chrom`,
        `start` and `end` (1-based, inclusive, on a primary contig). Each row is one ALT
        with its rsID, in position order, spelled as `lookup_variant` spells it (trimmed
        alleles, so an indel's `start` is the base before the event). `truncated` true
        means the window holds more than `limit` (at most 1000): the rows then end before
        the last position reached, so no position is split across calls (unless the
        first `limit` all sit at one), and `next_step` gives the exact call for the rest.

        The rows are candidates to check, never cells to copy: a record says a variant
        is catalogued here, not that it bears on the module's claim, and its genotype,
        weight and conclusion stay the author's. Check each one you keep with
        `lookup_variant`.

        It reads this machine's `ensembl` lane. Where that lane is missing, or
        JMC_SNAPSHOT_ROUTE=registry, the registry reads its own copy instead (one request
        per call, nothing uploaded) and `route.answered_by` says which answered; offline
        reads only here. A gene's window always comes from this machine's `mane` lane.
        A registry that cannot answer is refused as such, never an empty list.
        """
        if gene and (chrom or start is not None or end is not None):
            raise ToolError("Give a gene, or chrom with start and end, not both.")
        if not gene and not (chrom and start is not None and end is not None):
            raise ToolError("Give a gene symbol, or chrom with start and end.")
        if not 1 <= limit <= REGION_LIMIT_MAX:
            raise ToolError(f"limit must be between 1 and {REGION_LIMIT_MAX} (got {limit}).")
        if start is not None and start < 1:
            raise ToolError(f"start is 1-based, so it must be at least 1 (got {start}).")
        if start is not None and end is not None and start > end:
            # Said here so both routes refuse alike: the registry would answer `bad_window`.
            raise ToolError(f"The window was refused: start exceeds end ({start} > {end}).")
        if chrom and contig_length(normalize_chrom(chrom)) is None:
            raise ToolError(
                f"{chrom!r} is not a primary GRCh38 contig (1-22, X, Y, MT; a `chr` prefix is "
                "fine), so no window on it can be searched."
            )

        route = routing.route_for(
            "variants_in_region",
            snapshot_route=settings.snapshot_route,
            offline=offline_for(settings, False),
            target=settings.proxy_target,
        )
        reference: Path | None = None
        if route.answered_by == "local":
            if "ensembl" not in route.lanes_local:
                raise ToolError(
                    "Nothing was searched: this machine holds no readable `ensembl` lane. "
                    f"{route.why} Fetch it with `provision_caches(lanes=['ensembl'])` "
                    "(`registry_caches` says its size), or check single variants with "
                    "`lookup_variant`."
                )
            try:
                reference = await run_sync(resolve_ensembl_reference)
            except LaneInspectionError as exc:
                raise ToolError(f"The `ensembl` lane could not be inspected: {exc}") from exc
            if reference is None:
                raise ToolError(
                    "Nothing was searched: the `ensembl` lane is present, but it holds no usable "
                    "Ensembl core (or its manifest withholds it). Re-fetch it with "
                    "`provision_caches(lanes=['ensembl'])`."
                )

        mane_status: list[str] = []
        if gene:
            try:
                looked = await run_sync(lambda: gene_span(gene))
            except GeneSpanError as exc:
                raise ToolError(f"The MANE snapshot could not be read: {exc}") from exc
            if looked.span is None:
                reason = str(looked.reason)
                why = SPAN_REASONS.get(reason, reason)
                here = (
                    "This tool searches primary contigs only, so it has no window for it."
                    if reason == "unplaced_contig"
                    else "Here the interval is `chrom`, `start` and `end`, on a primary contig."
                )
                raise ToolError(f"No window for {gene!r}: {why}. {here}")
            chrom, start, end = looked.span.chrom, looked.span.start, looked.span.end
            mane_status = list(looked.span.mane_status)
        window_chrom = normalize_chrom(str(chrom)) or str(chrom)
        window_start, window_end = int(start or 0), int(end or 0)

        if reference is not None:
            local_ref = reference
            try:
                found = await run_sync(
                    lambda: variants_in_region_reader(
                        local_ref, window_chrom, window_start, window_end, limit=limit
                    )
                )
            except ValueError as exc:
                raise ToolError(f"The window was refused: {exc}") from exc
            except EnsemblReferenceError as exc:
                raise ToolError(f"The Ensembl snapshot could not be read: {exc}") from exc
            rows = [
                RegionVariantRow(rsid=v.id, chrom=v.chrom, start=v.start, ref=v.ref, alt=v.alt)
                for v in found.rows
            ]
            truncated = bool(found.truncated)
        else:
            target = settings.proxy_target
            client = client_for(target, settings)
            try:
                answer = await run_sync(
                    lambda: client.lane_range(
                        "ensembl",
                        "homo_sapiens",
                        window_chrom,
                        window_start,
                        window_end,
                        limit=limit,
                    )
                )
            except (RegistryError, httpx.HTTPError) as exc:
                # An httpx error is the registry unreachable (no answer at all), said the same
                # way as a refusal, so the route and the remedy reach the caller either way.
                held = "ensembl" in route.lanes_local
                raise ToolError(
                    f"Nothing was searched: the call was routed to {describe(target, settings)}, "
                    f"which did not list the window: {exc}{instance_note(exc)} {route.why} "
                    + (
                        "This machine does hold the `ensembl` lane: set JMC_SNAPSHOT_ROUTE to "
                        "`auto` or `local` to read it here."
                        if held
                        else "Fetch the lane with `provision_caches(lanes=['ensembl'])` "
                        "(`registry_caches` says its size), or check single variants with "
                        "`lookup_variant`."
                    )
                ) from exc
            listed = answer.get("rows") if isinstance(answer, dict) else None
            cut = answer.get("truncated") if isinstance(answer, dict) else None
            if not isinstance(listed, list) or not isinstance(cut, bool):
                raise ToolError(
                    f"Nothing was listed: {describe(target, settings)} answered the window "
                    "without `rows` and `truncated` (registry 0.39's range answer), so its "
                    f"answer could not be read. {route.why}"
                )
            try:
                rows = [
                    RegionVariantRow(
                        rsid=r["id"], chrom=r["chrom"], start=r["start"], ref=r["ref"], alt=r["alt"]
                    )
                    for r in listed
                ]
            except (KeyError, TypeError) as exc:
                raise ToolError(
                    f"Nothing was listed: a row from {describe(target, settings)} lacks a field "
                    f"this tool reads (`id`, `chrom`, `start`, `ref`, `alt`): {exc!r}."
                ) from exc
            truncated = cut

        next_step = None
        if truncated and rows:
            last = rows[-1].start
            if rows[0].start < last:
                # The cut may fall inside `last`'s ALTs, so they are left for the next call.
                rows = [row for row in rows if row.start < last]
                next_step = (
                    f"More than {limit} records lie in the window; these are every record "
                    f"before position {last}. For the rest, call again with chrom="
                    f"{window_chrom!r}, start={last}, end={window_end} (no gene)."
                )
            elif limit < REGION_LIMIT_MAX:
                next_step = (
                    f"The first {limit} records all sit at position {last}; call again with "
                    f"a larger limit (at most {REGION_LIMIT_MAX}) to see past it."
                )
            else:
                next_step = (
                    f"The first {REGION_LIMIT_MAX} records all sit at position {last}, and "
                    "this tool cannot page within one position."
                )
        return RegionSearch(
            gene=gene,
            mane_status=mane_status,
            chrom=window_chrom,
            start=window_start,
            end=window_end,
            rows=rows,
            limit=limit,
            truncated=truncated,
            route=RouteInfo(**route.as_dict()),
            next_step=next_step,
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Look up a citation",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def lookup_citation(
        pmid: str | None = None,
        doi: str | None = None,
        pmcid: str | None = None,
        offline: bool = False,
    ) -> CitationLookup:
        """Check a PMID, DOI or PMC id, and read back **which paper it names**.

        Existence alone is a weak guard: PMIDs are densely allocated, so a half-
        remembered number is usually a real record for a different paper and comes back
        `pmid_exists=true`. Fabrication is a failure of *identity*, so read `title` —
        with `journal`, `year` and `first_author` beside it, all from the same
        `esummary` response at no extra request — and a title that disagrees means the
        id is wrong however true `pmid_exists` is. Still take every PMID you write from
        a `literature_search` result: this checks an id you hold, it cannot tell you
        which paper you should be citing. A `null` in `pmid_exists` or `title` means the
        question was not put, and an unasked question is never a passed check; PMIDs are
        1-8 digits, so a nine-digit id is not one. `withheld` carries PubMed's DOI with
        its refusal rather than as a cell to paste, because filling `doi` from the
        record that gave you the PMID makes the DOI cross-check compare PubMed with
        itself. Given a DOI alone, the work it names comes back, and a PMID Europe PMC
        maps it to arrives in `withheld` with the same refusal (`redundancy_bearing`):
        typed in, the DOI cross-check compares that mapping with itself. `pmid` stays null.
        A `pmcid` alone works the same way (PubMed and PMC number articles separately);
        given beside a `pmid`, the two are checked against each other.
        """
        if not pmid and not doi and not pmcid:
            raise ToolError("Provide a pmid, doi or pmcid.")

        eff_offline = offline_for(settings, offline)
        hint, usage = await run_sync(
            lambda: answered(
                lambda: enricher_lookup.lookup_citation(
                    pmid=pmid,
                    doi=doi,
                    pmcid=pmcid,
                    offline=eff_offline,
                    clients=services.lookup_clients,
                ),
                services.lookup_clients.answer_store,
            )
        )
        result = CitationLookup(
            pmid=getattr(hint, "pmid", None) or pmid,
            doi=getattr(hint, "doi", None) or doi,
            pmid_exists=getattr(hint, "pmid_exists", None),
            doi_exists=getattr(hint, "doi_exists", None),
            registry_doi=getattr(hint, "registry_doi", None),
            pmcid=getattr(hint, "pmcid", None) or pmcid,
            open_access=getattr(hint, "open_access", None),
            abstract_available=getattr(hint, "abstract_available", None),
            title=getattr(hint, "title", None),
            journal=getattr(hint, "journal", None),
            year=getattr(hint, "year", None),
            first_author=getattr(hint, "first_author", None),
            findings=to_findings(getattr(hint, "findings", [])),
            withheld=to_alterations(getattr(hint, "alterations", [])),
            answer_usage=usage,
        )
        return result

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Search the literature",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def literature_search(
        query: str | None = None,
        pmids: list[str] | None = None,
        gene: str | None = None,
        rsid: str | None = None,
        trait: str | None = None,
        year_from: int | None = None,
        sources: list[str] | None = None,
        limit: int = 10,
    ) -> LiteratureSearchResult:
        """Find the papers behind a row — and confirm a PMID names the paper you meant.

        **Take every PMID you write from a result here, never from memory**: a recalled
        8-digit number is usually a real record for a *different* paper and existence
        checks pass for it, so only a title settles identity. Pass `pmids=[...]` to read
        back the titles of ids you already hold. Combine `query` with `gene`, `rsid` and
        `trait` — they are ANDed — and `sources` narrows which services are asked, never
        widening what `JMC_LITERATURE_SOURCES` permits. Neither applies to `pmids`: an id
        read-back asks PubMed alone, the only source that can answer it. **Read `sources` before
        believing an empty `papers`**: a source that could not answer reports
        `results=null`, only one that found nothing reports `0`, and a miss is not
        evidence of absence. Three deliberate refusals: `doi` comes back in `withheld`
        rather than as a cell (filling `studies.csv:doi` from the record that gave you
        the PMID makes that cross-check compare a source with itself), there is no
        relevance score across sources (a combined score has no source behind it and
        invites citing the top hit unread), and there is no verdict on whether a paper
        supports your claim. A `preprint` result has no PMID and cannot ground a
        `studies.csv` row on its own.
        """
        eff_offline = offline_for(settings, False)
        if eff_offline:
            raise ToolError(
                "Literature search needs the network and the server is configured offline "
                "(JMC_OFFLINE). There is no offline literature snapshot — upstream is explicit "
                "that once literature.csv is written it IS the pin."
            )

        terms = [t for t in (query, gene, rsid, trait) if t]
        if not terms and not pmids:
            raise ToolError("Provide a query, or gene/rsid/trait, or pmids to look up.")

        return await run_sync(
            lambda: search_literature(
                services=services,
                terms=terms,
                pmids=pmids,
                year_from=year_from,
                requested=sources,
                limit=limit,
            )
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Search the module registry",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_search(
        target: RegistryTarget,
        query: str | None = None,
        gene: str | None = None,
        category: str | None = None,
        group: str | None = None,
        namespace: str | None = None,
        pgs_id: str | None = None,
        species: int | None = None,
        has_heritability: bool | None = None,
        has_condition_facts: bool | None = None,
        has_ancestry_panel: bool | None = None,
        page: int = 1,
        per_page: int = 20,
    ) -> RegistrySearchResult:
        """Search the published module registry. Read-only, no token needed.

        Run this before authoring: an existing module covering the same genes is
        either the thing to extend or the reason not to start. Filter by free
        text (`query`), by `gene`, or by `category`. `pgs_id` (registry 0.31)
        finds the modules whose `pgs` table names that PGS Catalog score; an older
        instance is refused rather than asked, since it ignores the filter and
        answers the whole listing. `species` (registry 0.44) is an NCBI taxon id
        (`9606` human, `9615` dog) and keeps the modules about that organism; a module whose
        organism cannot be said matches none, human included. An older instance is refused.
        `has_heritability`, `has_condition_facts` and `has_ancestry_panel` (registry 0.46)
        keep the modules whose latest version carries that table, or with `false` those
        without it; unset does not filter, and an older instance is refused.

        `target` is REQUIRED and has no default. `prod` is the published world
        this question is usually about; `test` is the polygon, where a publish is
        a rehearsal. A search that guessed would answer confidently about the
        wrong instance.

        **A default listing is not a listing of the instance.** Both instances
        leave their test/sandbox namespaces out of an unfiltered listing — that is
        the registry's own documented policy, not a defect — while `/health`
        counts every namespace, which is how `registry_health` and this tool can
        disagree about the same instance. On the polygon those namespaces are
        usually where everything is, so a rehearsal you just published comes back
        `total: 0` from a plain search.

        Two ways past it, and neither is a default here: `group="test"` selects
        those namespaces instead of excluding them, and an explicit `namespace`
        reaches one directly. **No single `group` lists an instance whole**, so a
        zero from a plain search is never evidence that nothing is published —
        `next_step` says so on the result. `group` is the registry's own
        vocabulary: `registry_health` lists the groups the instance defines, and an
        unknown one is refused with them.

        Nothing here infers `group` from `target`: no rule forces the `test-`
        prefix on a polygon namespace, so a silent default would hide an
        unprefixed one and reproduce the same wrong zero one level up. If you are
        reading back a module you can already name, `registry_get_module` skips
        the listing rules entirely.
        """
        if settings.offline:
            raise ToolError(
                "The server is configured offline (JMC_OFFLINE), so the registry cannot be reached."
            )
        params: dict = {"page": page, "per_page": per_page}
        if query:
            params["q"] = query
        if gene:
            params["gene"] = gene
        if category:
            params["category"] = category
        if group:
            params["group"] = group
        if namespace:
            params["namespace"] = namespace
        if pgs_id:
            params["pgs_id"] = pgs_id
        if species is not None:
            params["species"] = species
        # Tri-state: `False` asks for the modules without the table, so only None is unset.
        carries = {
            "has_heritability": has_heritability,
            "has_condition_facts": has_condition_facts,
            "has_ancestry_panel": has_ancestry_panel,
        }
        params |= {name: value for name, value in carries.items() if value is not None}
        # A server older than a filter ignores it and answers every module, which reads as a
        # filtered result; so the release is read first and the filter never sent to an
        # instance that would drop it. Each asked filter with the release it came in.
        floors = [
            (name, floor)
            for name, floor in (
                ("pgs_id", CLAIMS_RELEASE),
                ("species", SPECIES_RELEASE),
                *((name, CARRIES_RELEASE) for name in carries),
            )
            if name in params
        ]

        def _search() -> tuple[dict | None, VersionInfo | None]:
            client = client_for(target, settings)
            if floors:
                info = client.server_version()
                if not all(serves_release(info, floor) for _, floor in floors):
                    return None, info
            return client.list_modules(**params), None

        refused: RegistryError | None = None
        try:
            payload, refused_by = await run_sync(_search)
        except RegistryError as exc:
            if not (group and exc.status_code == 422):
                raise ToolError(f"Registry error: {exc}") from exc
            refused = exc
            payload, refused_by = None, None
        if refused is not None:
            # An unknown `group` is a 422 naming nothing: the instance's own groups
            # (`GET /modules/groups`) are the vocabulary, read from it, never a list kept here.
            known = await run_sync(lambda: _listing_groups(client_for(target, settings)))
            raise ToolError(
                f"Registry error: {refused}. `group` takes the groups {target} defines: {known}."
                if known
                else f"Registry error: {refused}."
            ) from refused
        if payload is None:
            raise ToolError(
                older_instance(
                    target,
                    refused_by,
                    " and ".join(f"`{name}`" for name, _ in floors),
                    max(floor for _, floor in floors),
                )
                + " An older server ignores the filter and answers the unfiltered listing, so "
                "nothing was asked; search by `query` or `gene` there."
            )

        items = payload.get("items") or payload.get("results") or []
        total = int(payload.get("total", len(items)))
        return RegistrySearchResult(
            total=total,
            page=int(payload.get("page", page)),
            modules=[_module_card(i) for i in items if isinstance(i, dict)],
            target=target,
            registry_url=settings.registry_url_for(target),
            next_step=_search_next_step(total=total, group=group, namespace=namespace),
        )

    # Registry 0.31's variant-level catalog. Two client calls, one tool: the listing pays for
    # every description, and the two answers share every reading that matters (empty is about
    # the spelling, unprojected is silence, a conflict is a fact and not a verdict). The rows
    # pass through as dicts because upstream projects "columns by presence"; a typed row would
    # restate their schema here and drop what a later projector adds.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry: what published modules say about a variant or gene",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_claims(
        target: RegistryTarget,
        variant: str | None = None,
        gene: str | None = None,
        limit: int = 50,
    ) -> PublishedClaims:
        """What published modules say about one variant or one gene. Read-only, no token.

        Pass exactly one: `variant` (an rsID, VRS id or `chrom:start:ref:alt`) or `gene` (the
        symbol rows author). `target` is required, as for every catalog read. Registry 0.31;
        an older instance is refused, naming the release it runs.

        Use it while curating: another module's genotype, direction or trait for the same
        variant is a second reading. **A conflict pair is a fact about two modules'
        statements, never a verdict**, and on its own never a reason to change a row.
        `conflicts.compared` of 0 is not agreement (`incomparable` says why each pair was
        skipped), and a `not_projected` module is silent, not agreeing.

        Since registry 0.32 a spelling is folded onto the stored forms (case, `chr`, separators;
        never strand or build) and `matched` says whether any is stored, so an empty answer
        says which: no module spells it, or modules name it without a claim. A gene answer
        counts authored genes only, never one assigned by position.

        `claims` is cut at `limit` (default 50, at most 1000) in a fixed order; `modules` and
        `claims_by_module` are always whole. The registry computes `conflicts` per variant
        only: a gene answer carries none, so ask each variant in its `claims`.
        """
        if settings.offline:
            raise ToolError(
                "The server is configured offline (JMC_OFFLINE), so the registry cannot be reached."
            )
        if (variant is None) == (gene is None):
            raise ToolError("Pass exactly one of `variant` or `gene`.")
        if not 1 <= limit <= CLAIMS_LIMIT_MAX:
            raise ToolError(f"`limit` is between 1 and {CLAIMS_LIMIT_MAX}.")
        asked = "gene" if gene is not None else "variant"
        key = (gene if gene is not None else variant or "").strip()
        if asked == "gene" and not key:
            # The 0.32 client quotes the symbol into the path (registry S32), so any other
            # character reaches the registry as itself and is answered there.
            raise ToolError("`gene` is empty: pass the symbol rows author.")
        if asked == "variant" and not 3 <= len(key) <= 500:
            raise ToolError(
                "`variant` is 3 to 500 characters: an rsID, VRS id or chrom:start:ref:alt."
            )

        def _ask() -> tuple[dict | None, VersionInfo | None, RegistryError | None]:
            with client_for(target, settings) as client:
                try:
                    reply = (
                        client.gene_claims(key) if asked == "gene" else client.variant_claims(key)
                    )
                except RegistryError as exc:
                    # Both routes answer an unknown key with an empty 200, so a 404 is the
                    # route itself missing: an instance older than 0.31, said as such rather
                    # than as "not found", which would read as an answer about the variant.
                    if exc.status_code != 404:
                        raise
                    return None, client.server_version(), exc
                return reply, None, None

        try:
            payload, info, missing = await run_sync(_ask)
        except RegistryError as exc:
            raise ToolError(f"Registry error: {exc}") from exc
        if payload is None:
            if serves_claims(info):
                raise ToolError(f"Registry error: {missing}")
            raise ToolError(
                older_instance(target, info, "the variant-level catalog")
                + " `registry_search(gene=...)` lists the modules that name a gene there, without"
                " their claims."
            )

        rows = sorted(
            (c for c in payload.get("claims") or [] if isinstance(c, dict)), key=_claim_order
        )
        by_module = Counter(str(c.get("module") or "") for c in rows)
        conflicts = payload.get("conflicts") if asked == "variant" else None
        not_projected = int(payload.get("not_projected") or 0)
        shown = rows[:limit]
        return PublishedClaims(
            target=target,
            registry_url=settings.registry_url_for(target),
            asked=asked,
            key=key,
            variant_keys=[str(k) for k in payload.get("variant_keys") or []],
            spellings=[str(k) for k in payload.get("spellings") or []],
            matched=payload.get("matched") if asked == "variant" else None,
            modules=sorted({str(m) for m in payload.get("modules") or []} | set(by_module)),
            claims_by_module=dict(sorted(by_module.items())),
            claims_total=len(rows),
            claims=shown,
            truncated=len(shown) < len(rows),
            variants=int(payload["variants"])
            if asked == "gene" and "variants" in payload
            else None,
            conflicts=conflicts,
            not_projected=not_projected,
            message=claims_message(
                asked=asked,
                key=key,
                total=len(rows),
                shown=len(shown),
                not_projected=not_projected,
                conflicts=conflicts,
                matched=payload.get("matched") if asked == "variant" else None,
                spellings=[str(k) for k in payload.get("spellings") or []],
            ),
        )

    # `registry_health`'s `catalog` block is the instance's whole catalog; this is the same
    # totals over one namespace or listing group, which is what an author asks of their own
    # work. It inherits the listing's policy on what is shown (upstream says so), so the
    # message names the filter rather than calling the totals the instance's.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry: totals for a namespace",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_stats(
        target: RegistryTarget, namespace: str | None = None, group: str | None = None
    ) -> OpResult:
        """Totals over the modules a listing shows: modules, downloads, stars, views, reviews,
        curated, variants, studies and genes, for a `namespace`, a listing `group`, or what
        is in both.

        Without either it is the instance's listing as a whole. `target` is required:
        `prod` for the catalog, `test` for the polygon.
        """
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")
        try:
            payload = await run_sync(
                lambda: client_for(target, settings).catalog_stats(namespace, group=group)
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused the totals: {exc}",
                data={"target": target},
            )
        # The server applies both filters when both are passed, so both are named (F273).
        named = [f"namespace {namespace}"] if namespace else []
        named += [f"listing group {group}"] if group else []
        scope = " and ".join(named) or "the default listing"
        return OpResult(
            success=True,
            message=f"Totals over {scope} on {describe(target, settings)}: what that listing "
            "shows, never more.",
            data={**jsonable(payload), "target": target, "namespace": namespace, "group": group},
        )

    # Registry 0.32's `upgrade_status`, wrapped under the parity rule: whether the operator's
    # upgrade sweep left an author's published version `held` or `behind` is something the
    # author can act on (republish, or read why). The route lists the whole catalog with a
    # `state` filter only, so a namespace or name is filtered here, over every page.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry: which published versions the upgrade sweep left behind",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_upgrade_status(
        target: RegistryTarget,
        namespace: str | None = None,
        name: str | None = None,
        state: str | None = None,
    ) -> OpResult:
        """Which current published versions the registry's upgrade sweep has not brought up to
        date: per module `state` (`held`, `would_upgrade`, `behind`, `unknown`, `current`), the
        last sweep's verdict on that exact version, and the compiler `gap`.

        `namespace` and `name` narrow the answer here; `state` is the registry's own filter.
        `counts` always covers the whole catalog. Read `swept` and `sweeps_on_record` beside
        it: a sweep before registry 0.28.3 left no record, so its holds read `behind`. Costs
        one request per hundred modules in the catalog. `target` is required. No token.
        """
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        def _all() -> tuple[Any, list[dict[str, Any]]]:
            with client_for(target, settings) as client:
                first = client.upgrade_status(state=state, page=1, per_page=100)
                items = [dict(i) for i in first.items]
                pages = -(-first.total // 100)
                for page in range(2, pages + 1):
                    items += [
                        dict(i)
                        for i in client.upgrade_status(state=state, page=page, per_page=100).items
                    ]
                return first, items

        try:
            first, items = await run_sync(_all)
        except RegistryError as exc:
            note = (
                " That route arrived in registry 0.32; `registry_health` says which release "
                "the instance runs."
                if exc.status_code == 404
                else ""
            )
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused the upgrade status: {exc}.{note}",
                data={"target": target},
            )
        mine = [
            i
            for i in items
            if (namespace is None or i.get("namespace") == namespace)
            and (name is None or i.get("name") == name)
        ]
        # F209: count by state and explain only the states present. "N current version(s)
        # ..., N not current" used upstream's `version` ("current latest") and the state
        # `current` in one sentence, and spent its guidance on states that numbered zero.
        by_state = Counter(i.get("state") or "unknown" for i in mine)
        tally = ", ".join(
            f"{by_state[s]} {s}"
            for s in sorted(by_state, key=lambda s: (_UPGRADE_ORDER.get(s, 9), s))
        )
        message = (
            f"{len(mine)} module(s) match on {describe(target, settings)}, each read at its "
            f"latest version: {tally or 'none'}."
        )
        for s in sorted(by_state, key=lambda s: (_UPGRADE_ORDER.get(s, 9), s)):
            if s in _UPGRADE_MEANS:
                message += f" `{s}`: {_UPGRADE_MEANS[s]}"
        return OpResult(
            success=True,
            message=message,
            data={
                # `model_dump`, not `jsonable`: the report has a field named `items`, which
                # shadows the mapping method `jsonable` would call.
                **first.model_dump(mode="json", exclude={"items"}),
                "items": jsonable(mine),
                "target": target,
                "namespace": namespace,
                "name": name,
            },
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry: is this namespace free",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_namespace_available(
        namespace: str, target: RegistryTarget = DEFAULT_WRITE_TARGET
    ) -> NamespaceAvailability:
        """Check whether a namespace is legal and unclaimed. Read-only, no token needed.

        The pre-flight for `registry_claim_namespace`, which is irreversible: a
        namespace is claimed once and then owns every module published under it.
        Run this first so the claim is a decision rather than a guess.

        `target` follows the claim it precedes and defaults to the polygon. The
        two instances keep separate namespace tables, so an answer about one is
        not an answer about the other — ask twice if you intend to rehearse and
        then publish for real.

        `valid` and `available` are separate answers. An illegal name is not a
        free one — lowercase letters and digits with single hyphens, and
        underscores are rejected rather than normalised, so `my_ns` comes back
        `valid: false` however unclaimed it is.

        **`available: true` with `requires_allow_test_data: true` is not a green
        light.** A `test-`prefixed name on production is unclaimed *and* refused
        there by default; the registry has an explicit override and this server
        does not offer it, so claim such a name on the polygon instead. Read
        `warnings` — they are the instance's own words about what it will do.
        """
        if settings.offline:
            raise ToolError(
                "The server is configured offline (JMC_OFFLINE), so the registry cannot be reached."
            )

        def _check() -> dict:
            with client_for(target, settings) as client:
                return client.namespace_available(namespace)

        try:
            payload = await run_sync(_check)
        except RegistryError as exc:
            raise ToolError(f"Registry error: {exc}") from exc

        valid = bool(payload.get("valid"))
        available = bool(payload.get("available"))
        # null, not False, when the instance is too old to report it: "did not say"
        # is not "does not require it", and the difference decides whether a claim
        # that reads as free will actually be accepted.
        needs_override = payload.get("requires_allow_test_data")
        needs_override = None if needs_override is None else bool(needs_override)
        warnings = [str(w) for w in payload.get("warnings") or []]

        if not valid:
            message = (
                f"{namespace!r} is not a legal namespace, so it cannot be claimed whatever its "
                "availability says. Use lowercase letters and digits with single hyphens; replace "
                "any underscore with a hyphen."
            )
        elif available and needs_override:
            # `available: true` that this surface still cannot act on. Upstream fixed
            # the older contradiction — the pre-flight used to say free where the claim
            # refused — and this is the honest reading of the fix rather than a
            # re-flattening of it: the name IS claimable there, just not by us.
            message = (
                f"{namespace!r} is unclaimed on production, but a `test-`prefixed name is refused "
                "there by default and this server does not offer the override. Claim it on the "
                'polygon (target="test") instead, or drop the prefix if the module is real. Read '
                "`warnings` — they are the instance's own words."
            )
        elif available:
            message = (
                f"{namespace!r} is free. Claiming it is irreversible and it will own every module "
                "you publish under it, so pick the name you want to keep."
            )
        else:
            message = (
                f"{namespace!r} is already owned. Pick another, or ask its owner to add you as a "
                "member — publishing under it needs a role in it, not a second claim."
            )

        return NamespaceAvailability(
            namespace=str(payload.get("namespace") or namespace),
            valid=valid,
            available=available,
            target=target,
            registry_url=settings.registry_url_for(target),
            requires_allow_test_data=needs_override,
            warnings=warnings,
            message=message,
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Get a registry module",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_get_module(target: RegistryTarget, namespace: str, name: str) -> OpResult:
        """Fetch one module's full registry record: card, readme, versions, manifest.

        The best available worked example — the published spec of a real module
        is more instructive than any template. `target` is REQUIRED and has no
        default: `prod` for the catalog everyone installs from, `test` for the
        polygon, where you read back a rehearsal of your own. Reading the wrong
        instance is what makes a module you just published look missing.
        Each `verification.checks[]` entry's `written_here` (registry 0.42): true when the
        registry's own run wrote the record, false when it is the publisher's word, null
        when nobody can say (published before 0.42), never false. Its `missing_ref_count`
        (registry 0.44) counts located rows with no reference base, where nothing was compared;
        null means the check did not report it, never zero.
        `drafted_from` (registry 0.43) lists the sources and releases the latest version's
        own tables were drafted from, as its `licensing.csv` records them: the publisher's
        word, and an entry may name a paper or a person. `dataset: null` means the release
        went unrecorded, `[]` that the ledger names no source, `null` that nobody can say.
        It never says a newer release exists: do not compare labels to infer one.
        """
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        def _get() -> dict:
            client = client_for(target, settings)
            return client.get_module(namespace, name)

        try:
            payload = await run_sync(_get)
        except RegistryError as exc:
            return OpResult(
                success=False, message=f"Registry error: {exc}", data={"target": target}
            )
        return OpResult(
            success=True, message=f"{namespace}/{name}", data={**dict(payload), "target": target}
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry: is this data already published",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_is_published(
        target: RegistryTarget,
        spec_dir: str | None = None,
        signature: str | None = None,
        namespace: str | None = None,
        name: str | None = None,
    ) -> DuplicateCheck:
        """Has this authored data already been published — **under any name**?

        The question an author has well before they are ready to publish, and the
        one a name check cannot answer. It matches on the *content signature* of
        the authored rows, so it catches a rename or a rebrand that a digest
        lookup would miss: the same data under a different module name is still a
        duplicate as far as the registry is concerned. A later version of the module
        that holds the rows is not one, so pass `namespace` and `name` to ask
        whether **this** module may publish them.

        Pass a `spec_dir` and the signature is computed locally — **nothing is
        uploaded and no token is needed**. Pass a `signature` instead to ask about
        one you already hold.

        Why it matters more here than a duplicate check usually would: on
        production a `409 duplicate_content` is permanent. The claim belongs to the
        data, and **yanking the version that made it does not release it** — so a
        match that is already `yanked: true` still blocks. Rehearse on the
        polygon, where `registry_delete_version` frees it.

        `free_to_publish` is a duplicate verdict and nothing else, null where this
        call cannot say. Whether the spec is valid is `validate_module`, and
        `registry_check` is the full dry run.
        """
        if (namespace is None) != (name is None):
            raise ToolError("Pass both namespace and name, or neither.")
        if not spec_dir and not signature:
            raise ToolError("Provide either spec_dir or signature.")
        if spec_dir and signature:
            raise ToolError(
                "Provide spec_dir or signature, not both — two answers to one question, and "
                "nothing here can tell you which one you meant."
            )
        if settings.offline:
            raise ToolError(
                "The server is configured offline (JMC_OFFLINE), so the registry cannot be asked. "
                "`module_signature` computes the signature locally if that is what you need."
            )

        if spec_dir:
            spec = resolve_dir(spec_dir, settings)
            # 0.15 (RM693): `SpecError`, a ValueError, on a spec `load_spec` refuses.
            try:
                sig = await run_sync(lambda: compiler.content_signature(spec))
            except ValueError as exc:
                raise ToolError(
                    f"{spec.name} has no content signature to look up: its spec "
                    f"does not load ({exc}). Fix the spec (validate_module) and ask again."
                ) from exc
        else:
            sig = str(signature)

        def _lookup() -> list:
            with client_for(target, settings) as client:
                return client.lookup_by_signature(sig)

        try:
            matches = await run_sync(_lookup)
        except RegistryError as exc:
            raise ToolError(f"Registry error: {exc}{instance_note(exc)}") from exc

        published = to_published_versions(matches)
        # F257: a hit under the asking module is its own earlier version, which a publish
        # allows. Unnamed, a hit may be that; on the polygon, it may be another account's,
        # which its gate ignores. Neither can be told from here, so neither is a verdict.
        elsewhere = [v for v in published if (v.namespace, v.name) != (namespace, name)]
        free: bool | None = not elsewhere
        if elsewhere and (name is None or target == "test"):
            free = None
        return DuplicateCheck(
            content_signature=sig,
            published_as=published,
            free_to_publish=free,
            target=target,
            registry_url=settings.registry_url_for(target),
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry: instance health and mode",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_health(target: RegistryTarget = DEFAULT_WRITE_TARGET) -> InstanceHealth:
        """Is this registry instance up, and **which instance does it say it is**?

        The write tools already refuse when the instance's mode disagrees with the
        target you named. This is how you *see* that before it matters — it
        reports the deployment's own answer to "am I production or the polygon?",
        so a rehearsal can be confirmed rather than assumed.

        **`mode: null` is not a pass.** An instance too old to report its mode
        cannot have the target verified against it, and the write tools refuse
        rather than guess, so a null here predicts a refused publish. That is the
        cheap direction: the remedy is a server upgrade, where the other
        direction's remedy is nothing, because the publish already happened.

        `mode_matches_target` is null in exactly that case — never false, because
        an instance that did not answer is not an instance that disagreed.

        **`contract_compatible: false` is the answer that matters most and the one
        `status: "ok"` hides.** A registry serves one `just-dna-format` contract and
        refuses a client on a different 0.x minor in either direction. The cheap
        reads — this call, search, whoami, get_module — never touch that guard and
        keep answering, so an instance can look healthy while every publish,
        validate, check and download comes back 409. Read the two format strings
        beside each other, and treat a mismatch as an operator's job: no edit to a
        spec and no recompile changes it.
        """
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        url = settings.registry_url_for(target)

        def _health() -> tuple[dict, VersionInfo | None, VersionInfo, list | None]:
            with client_for(target, settings) as client:
                # Two calls, because they answer different questions and the second is
                # the one a publish actually turns on. `server_version` returns None
                # rather than raising when the deployment predates `/version`. The last
                # is RM172's "or asked for" half (RM178): the groups `registry_search`
                # takes, readable without a refused search; unreadable is None.
                return (
                    client.health(),
                    client.server_version(),
                    client.local_version,
                    _read_groups(client),
                )

        try:
            payload, server_versions, client_versions, groups = await run_sync(_health)
        except RegistryError as exc:
            return InstanceHealth(
                reachable=False,
                target=target,
                registry_url=url,
                message=f"{describe(target, settings)} did not answer: {exc}",
            )

        mode = payload.get("mode")
        matches = None if mode is None else (str(mode) == target)
        if mode is None:
            note = (
                "It reports no mode, so the target cannot be verified against it. Every write "
                "tool will refuse rather than guess — that needs a server upgrade, not a retry."
            )
        elif matches:
            note = f"Confirmed: this really is {describe(target, settings)}."
        else:
            note = (
                f"MISMATCH: you asked for {target!r} and it reports {str(mode)!r}. Writes will "
                "refuse before spending anything; fix the configured URL."
            )
        server_format = getattr(server_versions, "format", None)
        client_format = getattr(client_versions, "format", None)
        contract_note = (
            compatibility_error(server_versions, client_versions)
            if server_versions is not None
            else None
        )
        compatible = None if server_versions is None else contract_note is None
        if compatible is False:
            note = (
                f"{note} But the CONTRACT DOES NOT MATCH: it serves just-dna-format "
                f"{server_format} and this process runs {client_format}, so every publish, "
                "validate, check and download refuses with a 409 while the reads above keep "
                "working. Nothing about a spec changes that — the deployment is upgraded, or "
                "the client is pinned to the contract it serves."
            )
        return InstanceHealth(
            reachable=True,
            target=target,
            registry_url=url,
            status=payload.get("status"),
            version=payload.get("version"),
            mode=str(mode) if mode is not None else None,
            mode_matches_target=matches,
            catalog=dict(payload.get("catalog") or {}),
            server_format=server_format,
            client_format=client_format,
            contract_compatible=compatible,
            contract_note=contract_note,
            groups=groups,
            message=(
                f"{payload.get('status', 'unknown')}, registry {payload.get('version')}. {note}"
            ),
        )

    # ----------------------------------------------------------------- #
    # Identifiers — is the symbol or CURIE you wrote still current
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Look up a gene or trait",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def lookup_identifier(kind: str, identifier: str) -> IdentifierStatus:
        """Check one gene symbol or trait CURIE. `kind` is "gene" or "trait".

        A gene comes back approved / retired / unknown; a trait current /
        obsolete / absent. Writes nothing.

        This is what `trait_efo_id` is for: it tells you a CURIE is real and current,
        never that it names your trait (a current id can name a different one). Find
        candidates with `search_trait_terms` first, never from memory, and read the
        label this returns.
        """
        if kind not in {"gene", "trait"}:
            raise ToolError('kind must be "gene" or "trait".')
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        if kind == "gene":
            status = await run_sync(
                lambda: enricher_lookup.lookup_gene(identifier, clients=services.lookup_clients)
            )
            return IdentifierStatus(
                identifier=status.symbol,
                kind="gene",
                state=status.state,
                current=status.current,
                label=status.hgnc_id,
            )
        status = await run_sync(
            lambda: enricher_lookup.lookup_trait(identifier, clients=services.lookup_clients)
        )
        return IdentifierStatus(
            identifier=status.curie,
            kind="trait",
            state=status.state,
            current=status.replaced_by,
            label=status.label,
            consider=list(status.consider),
        )

    # RM28 (`F79`): `lookup_identifier` verifies a CURIE you already hold, and memory was the
    # only source of one. A recalled `EFO_0007796` verified `current` and named a different trait
    # ("parental longevity"). Obsolete hits are kept, never filtered: in that run the obsolete
    # `EFO_0004300` was the only record pointing at the right term. Ours to build, not upstream's:
    # the ontologies are public and no schema is involved. Its own gate, since OLS4 is EBI's and
    # not NCBI's budget; 0.5 s is courtesy rather than a published limit.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Search trait terms by name",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def search_trait_terms(
        query: str, ontologies: list[str] | None = None, limit: int = 10
    ) -> TraitTermSearch:
        """Find ontology terms for a trait by name, to pick a `trait_efo_id` from candidates.

        Searches OLS4 for current and obsolete terms separately and returns both, each with
        its label and defining ontology; an obsolete term carries the successor its record
        names as replaced-by (not its terms to consider). `ontologies` defaults to EFO,
        MONDO, OBA and HP; any other is checked to exist first. `limit` caps each half, at
        most 100.

        Costs two requests, plus one per obsolete hit to read its successor. The order is
        OLS4's relevance, not a judgement: choosing the term is yours, and
        `lookup_identifier(kind="trait")` confirms the one you choose. Refuses offline.
        """
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")
        if not query.strip():
            raise ToolError("Pass the trait's name as `query`.")
        if not 1 <= limit <= traitsearch.MAX_LIMIT:
            raise ToolError(f"`limit` must be between 1 and {traitsearch.MAX_LIMIT}.")
        chosen = tuple(o.strip().lower() for o in ontologies or () if o.strip()) or (
            traitsearch.DEFAULT_ONTOLOGIES
        )
        service = _ols_service(services)
        extra = tuple(o for o in chosen if o not in traitsearch.DEFAULT_ONTOLOGIES)
        missing = await run_sync(lambda: traitsearch.missing_ontologies(service, extra))
        if missing:
            raise ToolError(
                f"OLS4 holds no ontology named {', '.join(missing)}. Its search would ignore "
                "the name and answer as if no term matched; check the spelling."
            )
        result = await run_sync(
            lambda: traitsearch.search(
                service,
                query.strip(),
                ontologies=chosen,
                limit=limit,
                successor=enricher_lookup.lookup_trait,
            )
        )
        return _trait_term_search(query.strip(), chosen, result)

    # Upstream RM48's recovery, never a liftover: an rs-number authored from an hg19
    # coordinate is resolved onto the module's build by the ordinary chain, which then has a
    # second witness to cross-examine; a converted position would be its own only witness.
    # The registry's `hint_old_assembly` is the same recovery proxied; no snapshot lane stands
    # behind it, so there is no miss to route and we ask the service directly. Several
    # candidates are reported, never picked (upstream's rule). `offline` is passed through, so
    # an offline server answers `skipped_offline` rather than refusing. The client is the
    # server's one (`net.build_services`), so its pacing is one budget across calls.

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Which rs-number is at an hg19 coordinate",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def lookup_old_assembly(
        chrom: str, start: int, ref: str | None = None, alts: str | None = None
    ) -> OldAssemblyRecovery:
        """Which rs-number GRCh37 dbSNP records at an old coordinate, so you author the
        rs-number and let resolution place it on the module's build. It never converts.
        `chrom` is GRCh37's own name (`chr` prefix accepted); hg19's `chrM` is not GRCh37's `MT`.

        A candidate must start exactly at `start`, 1-based; `ref` and `alts` (comma-separated)
        narrow it. An indel is matched only where Ensembl anchors its own record, which can sit a
        base right of a VCF or gnomAD spelling: there `none` is not absence, and without alleles
        the anchor base's SNV can come back instead. Several candidates are reported and never
        picked; `unchecked` or `skipped_offline` means not asked. Writes nothing.
        """
        if start < 1:
            raise ToolError("`start` is the 1-based GRCh37 position, so it is 1 or more.")
        client = services.grch37
        found, usage = await run_sync(
            lambda: answered(
                lambda: recover_rsid(
                    chrom, start, ref=ref, alts=alts, client=client, offline=settings.offline
                ),
                services.lookup_clients.answer_store,
            )
        )
        return OldAssemblyRecovery(
            chrom=found.chrom,
            start=found.start,
            ref=found.ref,
            alts=found.alts,
            outcome=found.outcome,
            rsids=list(found.rsids),
            candidates=jsonable(found.candidates),
            starting_here=jsonable(found.starting_here),
            service_error=found.service_error,
            message=str(found),
            next_step=_old_assembly_next_step(
                found.outcome, chrom=chrom, start=start, ref=ref, alts=alts
            ),
            answer_usage=usage,
        )

    # ----------------------------------------------------------------- #
    # Reading a paper
    # ----------------------------------------------------------------- #
    def _require_network(what: str) -> None:
        if offline_for(settings, False):
            raise ToolError(
                f"{what} needs the network and the server is configured offline (JMC_OFFLINE). "
                "There is no offline literature snapshot."
            )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Find a legal open-access copy",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def lookup_open_access(
        pmid: str | None = None, doi: str | None = None, pmcid: str | None = None
    ) -> OpenAccessResult:
        """Where a paper may legally be read, and **on what terms**.

        The licence is the point, not the URL. **Free to read is not free to
        reuse**: a `bronze` location has no licence recorded at all, and a passage
        copied from a CC-BY-NC article into `studies.csv` is publisher text sitting
        in your module's annotation layer — where `commercial_use=false` actually
        bites on a module you intend to sell.

        These terms are **per article**, not per source, which is why no table on
        our side could answer this and why `licensing.csv` needs a row carrying the
        *article's* licence rather than PubMed's.

        A `null` in `is_open_access` means unchecked. Europe PMC omits ids it does
        not know without an error, so a miss there is "not retrievable", never
        "does not exist".
        """
        _require_network("Open-access lookup")
        if not (pmid or doi or pmcid):
            raise ToolError("Provide a pmid, doi or pmcid.")
        return await run_sync(lambda: open_access(services, pmid=pmid, doi=doi, pmcid=pmcid))

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Fetch a paper's text",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def fetch_fulltext(
        pmid: str | None = None,
        pmcid: str | None = None,
        doi: str | None = None,
        max_chars: int | None = None,
    ) -> FullTextResult:
        """Retrieve a paper's text so **you** can read it — and you may quote it.

        Reversed 2026-08-20. This tool used to refuse to return a passage on the
        grounds that a machine-located quote asserts a reading that never
        happened. It does not: it hands you the article, you read it, and the
        reading is real. What that rule actually protected was a fiction about
        *who* read the paper, and it left `provenance_quote` empty for the only
        reader present. See CLAUDE.md §2.

        So: locate the passage, quote it **verbatim**, and make it the passage
        that supports **this row's own claim** — its variant, its trait, its
        direction. Say who located it. A quote that is right for the article but
        not for the row is not provenance for that row.

        **Never the article's title.** A title occurs in its own fulltext, so
        `quotes_found` matches it every time and reports full coverage over
        metadata nobody had to read. Four published modules carry a quote on all
        3668 rows and every one is the title (`F42`). One identical string across
        every row citing a PMID is the signature — a real passage varies with the
        claim.

        **The honest cost of using this tool**, stated so you can weigh it: having
        read the fulltext here, `quotes_found` on that row is no longer independent
        evidence that the claim is in the paper. It has become a citation-pairing
        check — still useful, since it catches a quote filed against the wrong
        PMID. State that; do not let it stop you quoting.

        `text_source` says what you actually got: `fulltext`, `pmc_bioc` (PMC's
        copy when Europe PMC has none, tables included), `abstract` (named as
        a substitute, never passed off as the article), or `null` — which means
        **nothing was retrieved**, not that the paper has no text. An abstract
        *miss* is not a verdict: the claim may still be in the paper. A `doi` given
        alone is joined to its PMID and PMCID through PubMed first.
        """
        _require_network("Fulltext retrieval")
        if not (pmid or pmcid or doi):
            raise ToolError("Provide a pmid, pmcid or doi.")
        return await run_sync(
            lambda: fulltext(services, pmid=pmid, pmcid=pmcid, doi=doi, max_chars=max_chars)
        )

    # Three tools rather than one, because inventory is cheap and fetching is not:
    # an agent that can see 54 files picks one, and an agent that cannot downloads
    # everything. The bulk route measured 224 MB to reach a 14 KB table.
    #
    # They exist because two agents given the same task independently recorded "no
    # plugin tool fetches supplementary material" and dropped a paper's whole
    # contribution — one then rebuilt the publisher URL pattern over twelve blind
    # probes with no pacing. The ladder was documented in a skill at the time; what
    # was missing was a tool, so the calls went out ungated (`F68`).
    @mcp.tool(
        annotations=ToolAnnotations(
            title="List supplementary files", read_only_hint=True, open_world_hint=True
        )
    )
    async def list_supplementary(
        doi: str | None = None,
        pmid: str | None = None,
        pmcid: str | None = None,
    ) -> SupplementaryList:
        """What a paper published beside itself. Inventory only — fetches no file.

        A GWAS paper's body says *"263 variants across 180 loci"* and lists none of
        them; the rsIDs, effect alleles and per-trait p-values are in the
        supplementary workbook, which `fetch_fulltext` does not return. Call this
        before concluding a paper's numbers are out of reach.

        Two rungs. When the article is in Europe PMC its fulltext XML names every
        file **with its real extension**, which is authoritative — extensions are
        not guessable, and a peer-review PDF and a data workbook sit at adjacent
        indices. Otherwise the publisher's URL pattern is probed (Springer, BMC,
        Nature, PLOS, and Elsevier by the PII Crossref names), which is the common
        case for a paper published this month, and exactly when somebody is writing
        a module about it. The pattern is also
        asked when the XML lists files no host serves, as for an NIH author
        manuscript (`NIHMS…` names); the listed names then go in `notes`. Every
        `url` listed was checked before it was listed; a `null` one is a real file
        no reachable host serves.

        **Read `verdict` as three-valued.** `none_published` says the paper has no
        supplementary material: its own text lists none, or PLOS's numbered endpoint
        has none. `not_determinable` says no rung could answer — no URL pattern for
        this publisher, or nothing under the names we guess — and it is never
        evidence of absence. `notes` says what the answer is bounded by: the
        pattern rung stops enumerating on a guess, so its file list is a floor.
        """
        _require_network("Supplementary listing")
        if not (doi or pmid or pmcid):
            raise ToolError("Provide a doi, pmid or pmcid.")
        return await run_sync(lambda: _supplementary_list(services, doi, pmid, pmcid))

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Fetch one supplementary file", read_only_hint=True, open_world_hint=True
        )
    )
    async def fetch_supplementary(url: str) -> SupplementaryFetch:
        """Download **one** supplementary file to the cache. Parses nothing.

        Takes a `url` from `list_supplementary` rather than an identifier, so the
        file you get is one you chose from an inventory you read. There is
        deliberately no fetch-everything form: Europe PMC's bulk endpoint returns a
        single zip of every file *and every figure* with no way to select, measured
        at **224 MB to reach a 14 KB table**.

        Returns a path. Read the file yourself — for a workbook,
        `describe_supplementary` says which sheets are in it.
        """
        _require_network("Supplementary fetch")
        return await run_sync(lambda: _supplementary_fetch(services, url))

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Describe a supplementary workbook", read_only_hint=True, open_world_hint=False
        )
    )
    async def describe_supplementary(path: str) -> SupplementaryDescription:
        """The sheets in a downloaded workbook, and what they call themselves.

        Offline, and needs no spreadsheet library — it reads the xlsx container
        directly, which is why it works where `openpyxl` is not installed.

        Sheets are commonly named `ST1`…`ST14` while the titles written *inside*
        them read `Supplementary Table S8: …` or `SUPPLEMENTARY DATA 2: …`; both are
        returned because neither alone tells you which sheet holds what. A title is
        a cell that opens with the label, so a footnote citing a table is not one.
        The article's own body is the third half of that map — it cites
        *(Supplementary Table S5)* at the sentence whose claim you are trying to
        support.

        **Returns no rows, on purpose.** Which sheet supports a given row's claim is
        a judgement about that row, the same reason `fetch_fulltext` returns no
        best-matching passage. `read_supplementary` returns the rows once you have
        named a sheet.
        """
        return await run_sync(lambda: _describe_workbook(path, settings))

    # The last rung, and the argument for building it is a measurement rather than a
    # preference. `F68` deferred this as "the wrong layer" — but the thing it was
    # right to refuse is *choosing which sheet answers a row's claim*, and it filed
    # returning the cells under the same heading. Four independent authoring runs
    # then hand-wrote an xlsx parser to get past the gap, two of them with a
    # column-alignment bug, one calling it 40% of the run. Deciding is a judgement;
    # decoding a zip container is not, and this decodes.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Read rows from a supplementary workbook",
            read_only_hint=True,
            open_world_hint=False,
        )
    )
    async def read_supplementary(
        path: str,
        sheet: str,
        offset: int = 0,
        limit: int = 200,
        save_from_row: int | None = None,
        save_to_row: int | None = None,
        save_keep_column: str | None = None,
        save_keep_values: list[str] | None = None,
        save_estimate_column: str | None = None,
        save_header_rows: int = 1,
    ) -> SupplementaryRows:
        """The rows of one sheet in a workbook you already downloaded.

        Offline — a local file, no request. `fetch_supplementary` gets the workbook,
        `describe_supplementary` names its sheets, this reads one of them. Name the
        `sheet` exactly as that inventory spells it; a wrong name lists the real ones
        rather than guessing at the nearest.

        **Rows come back as the sheet has them**, a superscript opened by `^` (`INS^b` is
        INS with footnote b, `10^-7` a power), from row 0: a title line, a blank,
        a two-level header and then the data, in order. Which row is the header is
        yours to read off them — a guess followed silently is worse than no guess.
        Every row is padded to `width`, so zipping against a header cannot shift
        columns.

        **Page on `last_populated_row`, never on `total_rows`.** They disagree
        whenever a producer left trailing blank rows, and on the one real workbook
        measured they disagreed by 734. `truncated` says populated rows remain.

        Costs context rather than egress: a 22-column sheet at `limit=200` is a
        large result, so read the first few rows to find the header before pulling
        the table. Legacy `.xls`, PDF and CSV are not read here, and that is
        reported as this reader's limit — never as a file with no rows.

        **`save_from_row` writes the sheet out as a table `draft_from_supplement` reads**:
        that 0-based row as the header, down to `save_to_row` (default: the last populated
        row), as CSV in the supplementary cache. `saved_path` is the drafter's `file`.
        `save_keep_column` + `save_keep_values` keep only the rows holding one of those values
        there (one trait of a long table); `save_estimate_column` adds `<name> estimate`,
        `lower` and `upper` columns read from cells like `-0.12 (-0.14, -0.097)`. Both name
        a column as the saved header spells it; which column and which values are yours.
        `save_header_rows` takes a header that many rows deep, each column named by its
        non-blank cells top to bottom; `saved_blank_headers` lists columns still saved unnamed.
        """
        return await run_sync(
            lambda: _read_workbook(
                path,
                sheet,
                offset,
                limit,
                settings,
                save_from_row,
                save_to_row,
                keep_column=save_keep_column,
                keep_values=save_keep_values,
                estimate_column=save_estimate_column,
                header_rows=save_header_rows,
            )
        )

    # The one MECHANICAL rung of upstream's `IDENTITY_FROM_A_NAME` handout, and the
    # scope line is deliberate. That procedure reads a variant name, pins a
    # transcript by measurement, generates candidate readings and ranks eight
    # discriminators — and its §08 hands ten decisions back to a human, four of
    # which were needed for the 33 identities it actually produced. Asking a
    # registry is the part with no judgement in it, and it is also the part nothing
    # here could do: `lookup_variant` needs an rsID or a coordinate, which is
    # exactly what a name-only record does not have. The rest stays a skill.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Resolve HGVS expressions to canonical allele ids",
            read_only_hint=True,
            open_world_hint=True,
        )
    )
    async def lookup_allele_identity(expressions: list[str]) -> AlleleIdentityReport:
        """Ask the ClinGen Allele Registry what allele each HGVS expression names.

        The route in when a source publishes a **name** and no identifier —
        `N150fs (c.448delA)`, `IVS2+1G>A`, `D1709N` — where `lookup_variant` cannot
        help because it needs an rsID or a coordinate. Send transcript-level HGVS
        (`NM_000551.3:c.499C>T`) or genomic (`NC_000003.12:g.10142012C>T`).

        **Send every candidate reading at once.** A legacy `c.204insG` does not say
        which side of position 204 the base goes, so both `c.204_205insG` and
        `c.203_204insG` are readings of it — and they usually return the **same**
        id, which is `collapsed: true` and means there was never a choice. Never
        send the legacy form itself: it is a 400, and in one measured corpus
        legacy-spelled insertions resolved 0 of 14 against ~83% overall.

        **Five outcomes, kept apart because they mean different things.**
        `unregistered` is not "does not exist" — registration is not fame, and in
        that survey 9 of 20 resolved identities had no external cross-reference at
        all. `reference_mismatch` is the useful one: it says the base you called
        reference is not there, which is how an inverted ref/alt is caught, and the
        opposite expression is the one the locus can host. `malformed` means no
        allele was asked about, so no negative may be recorded from it.
        A registered answer's `rsids` are the dbSNP ids to pass to `lookup_variant`.

        **This asks; it does not decide.** Constructing the expressions is yours,
        and so is choosing between two that both register — the survey this comes
        from needed a human for four of its 33 identities. Load `find-evidence`
        for the procedure that builds the expressions and ranks the discriminators.
        """
        _require_network("Allele registry lookup")
        if not expressions:
            raise ToolError("Give at least one HGVS expression.")
        service = _allele_service(services)
        answers = [
            await run_sync(lambda expr=expr: alleles.lookup_allele(service, expr))
            for expr in expressions
        ]
        ids, note = alleles.collapse(answers)
        return AlleleIdentityReport(
            answers=[
                AlleleIdentity(
                    expression=a.expression,
                    outcome=a.outcome,
                    caid=a.caid,
                    title=a.title,
                    external_records=a.external_records,
                    rsids=a.rsids,
                    detail=a.detail,
                )
                for a in answers
            ],
            distinct_ids=ids,
            collapsed=len(ids) == 1,
            note=note,
        )

    # RM175: `litvar gene` (registry 0.39's V19). It writes nothing, so it sits here beside
    # the other LitVar read rather than among the checks. `LitvarUnavailable` subclasses
    # `LitvarError`, so it is caught first: parent-first would make the outage arm dead
    # code (`tests/test_passes.py` walks the AST for that). A listing upstream could not
    # parse is unchecked too: nothing is known about what LitVar holds.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="List the variants LitVar holds under a gene",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def lookup_litvar_gene(
        gene: str, limit: int = 50, offline: bool = False
    ) -> LitvarGeneReport:
        """List every node LitVar2 holds under a gene symbol, by tier. One NCBI request.

        A node is one identity LitVar mined from the literature, at the tier upstream gives
        it (an rsID, a ClinGen allele id, the gene itself, or a bare text mention).
        `state` keeps three answers apart: `answered`, `none` (LitVar holds no node under
        this symbol) and `unchecked` (offline, or no readable answer; `reason` says which),
        which says nothing about what LitVar holds.

        Per tier, `paper_node_links` sums the paper counts the listing stated and `counted`
        says how many nodes stated one: a node that stated none is not a zero, and one paper
        under two nodes counts twice. `without_identity` counts nodes with neither an rsID
        nor a ClinGen id, which no row can be joined on. `nodes` holds up to `limit` nodes,
        most papers first; `total_nodes` is the whole count.
        """
        symbol = gene.strip()
        if not symbol:
            raise ToolError("Give a gene symbol, e.g. HFE.")
        if limit < 0:
            raise ToolError("limit is how many nodes to list: 0 or more.")
        if offline_for(settings, offline):
            report = LitvarGeneReport(gene=symbol, state="unchecked", reason="offline")
        else:
            try:
                found = await run_sync(lambda: services.litvar().gene_nodes(symbol))
            except LitvarUnavailable as exc:
                report = LitvarGeneReport(
                    gene=symbol,
                    state="unchecked",
                    reason=could_not_ask_reason(exc),
                    detail=str(exc),
                )
            except LitvarError as exc:
                report = LitvarGeneReport(
                    gene=symbol, state="unchecked", reason="unreadable", detail=str(exc)
                )
            else:
                report = _litvar_gene_report(symbol, found, limit)
        report.next_step = _litvar_gene_next_step(report)
        return report


async def _allele_ids(
    services: NetworkServices, rsid: str | None, offline: bool
) -> RsidAlleleIdsModel:
    """`lookup_variant`'s `clingen_alleles`: LitVar asked by rsID, or why it was not (RM151).

    LitVar is no snapshot lane, so this is always a live NCBI request and never routed:
    the answer names its source rather than borrowing `route`, which describes the locus.
    """
    if offline or not rsid:
        answer = alleles.RsidAlleleIds(
            rsid=rsid or "",
            state="unchecked",
            caids=None,
            reason="offline" if offline else "no_rsid",
        )
    else:
        answer = await run_sync(lambda: alleles.litvar_allele_ids(services.litvar(), rsid))
    return RsidAlleleIdsModel(
        state=answer.state,
        caids=answer.caids,
        node_id=answer.node_id,
        reason=answer.reason,
        refusal=alleles.CAID_REFUSAL,
    )


#: Every `LitvarNode` field, and the `LitvarNodeRow` field that carries it (RM175).
#: `tests/test_litvar_gene.py` holds the keys to upstream's dataclass.
LITVAR_NODE_FIELDS: dict[str, str] = {
    "node_id": "node_id",
    "tier": "tier",
    "rsid": "rsid",
    "clingen_id": "clingen_id",
    "name": "name",
    "genes": "genes",
    "pmid_count": "pmid_count",
}


def _litvar_node_row(node: LitvarNode) -> LitvarNodeRow:
    return LitvarNodeRow(
        **{ours: getattr(node, theirs) for theirs, ours in LITVAR_NODE_FIELDS.items()}
    )


def _litvar_gene_report(gene: str, found: list[LitvarNode], limit: int) -> LitvarGeneReport:
    """Group a gene's nodes by the tier upstream gave each; no tier list of ours."""
    if not found:
        return LitvarGeneReport(gene=gene, state="none", total_nodes=0, without_identity=0)
    by_tier: dict[str, list[LitvarNode]] = {}
    for node in found:
        by_tier.setdefault(node.tier, []).append(node)
    tiers = [
        LitvarTierRow(
            tier=tier,
            nodes=len(nodes),
            counted=sum(1 for n in nodes if n.pmid_count is not None),
            paper_node_links=sum(n.pmid_count for n in nodes if n.pmid_count is not None),
        )
        for tier, nodes in sorted(by_tier.items())
    ]
    ranked = sorted(found, key=lambda n: (n.pmid_count is None, -(n.pmid_count or 0), n.node_id))
    return LitvarGeneReport(
        gene=gene,
        state="answered",
        total_nodes=len(found),
        tiers=tiers,
        without_identity=sum(1 for n in found if not n.rsid and not n.clingen_id),
        nodes=[_litvar_node_row(n) for n in ranked[:limit]],
    )


def _litvar_gene_next_step(report: LitvarGeneReport) -> str:
    if report.state == "unchecked" and report.reason == "offline":
        return (
            "Not asked: offline. LitVar is a live NCBI service with no snapshot, so this "
            "says nothing about what it holds."
        )
    if report.state == "unchecked" and report.reason == "retired":
        # RM178: a retired endpoint is cleared by an upgrade, never by asking again.
        return (
            f"LitVar retired the endpoint this asks (`retired`): {report.detail}. Nothing is "
            "known about what it holds, and a re-run will not help: the enricher has to move "
            "to LitVar's new endpoint first. Report it upstream if no newer just-dna-enricher "
            "release does."
        )
    if report.state == "unchecked" and report.reason == "unreadable":
        return (
            f"LitVar answered with something the enricher could not read: {report.detail}. "
            "Nothing is known about what it holds. Ask once more; if it repeats, LitVar changed "
            "its reply and the enricher has to follow, so report it upstream."
        )
    if report.state == "unchecked":
        return (
            f"No answer from LitVar (`{report.reason}`): {report.detail}. Nothing is known "
            "about what it holds; ask again later."
        )
    if report.state == "none":
        return (
            f"LitVar holds no node under `{report.gene}`. That is LitVar's answer, not the "
            "literature's: check the symbol is current with `lookup_identifier`."
        )
    return (
        f"{report.total_nodes} node(s) at {len(report.tiers)} tier(s); `nodes` lists "
        f"{len(report.nodes)}, most papers first. A count is paper-node links as the listing "
        "stated them, not distinct papers. Which papers back one of your rows is "
        "`check_literature_coverage`'s question, per locus."
    )


def _ols_service(services: NetworkServices) -> HttpService:
    """OLS4's search as a paced service, built once and closed at shutdown."""
    for existing in services._extra:  # noqa: SLF001 — the registry is ours
        if existing.name == "ols4_search":
            return existing
    return services.register(
        HttpService(
            name="ols4_search",
            base_url=traitsearch.OLS4_BASE,
            gate=ServiceGate(interval=0.5),
            headers={"User-Agent": f"just-module-creator (mailto:{services.contact_email()})"},
        )
    )


def _trait_term(hit: traitsearch.TermHit) -> TraitTerm:
    return TraitTerm(
        curie=hit.curie,
        label=hit.label,
        ontology=hit.ontology,
        state=hit.state,
        description=hit.description,
        replaced_by=hit.replaced_by,
        replacement_checked=hit.replacement_checked,
    )


def _trait_term_search(
    query: str, ontologies: tuple[str, ...], result: traitsearch.TermSearch
) -> TraitTermSearch:
    current = None if result.current is None else [_trait_term(h) for h in result.current]
    obsolete = None if result.obsolete is None else [_trait_term(h) for h in result.obsolete]
    if current is None and obsolete is None and result.refused:
        next_step = (
            "OLS4 refused the request (HTTP 4xx): the arguments are at fault, and asking "
            "again gets the same answer. See `failures`."
        )
    elif current is None and obsolete is None:
        next_step = (
            "Neither search could run, so this says nothing about whether a term exists. "
            "Try again later; never write a CURIE from memory meanwhile."
        )
    elif not current and not obsolete:
        unasked = " The other half could not be asked." if result.failures else ""
        next_step = (
            "No term matched this name in these ontologies. Try a broader or differently "
            f"worded name, or another ontology.{unasked}"
        )
    else:
        next_step = "Pick by label and definition, not by position: the order is OLS4's relevance."
        # F243: the successor's own state is never asked, so "current successor" was a claim.
        # A successor this answer also lists as current is known current at no cost.
        hits = obsolete or []
        listed = {t.curie for t in current or []}
        named = [t for t in hits if t.replaced_by]
        if named:
            seen = sorted({t.replaced_by for t in named if t.replaced_by in listed})
            known = f" ({', '.join(seen)} also listed under `current` here)" if seen else ""
            next_step += (
                " An obsolete term's `replaced_by` is the successor its record names, often the "
                f"term you want; its own state is not asked{known}."
            )
        # F249: upstream reads replaced-by only, so an empty one can hide a record's
        # `consider` (MONDO_0001445 -> HP_0000011). Never folded into replaced_by: a term to
        # consider is a candidate, and OBO allows several.
        empty = [t.curie for t in hits if not t.replaced_by and t.replacement_checked == "obsolete"]
        if empty:
            next_step += (
                f" {len(empty)} obsolete term(s) name no replaced-by, which is not a dead end: "
                "the ontology's record may list terms to consider, which this search does not "
                'carry; `lookup_identifier(kind="trait")` on each lists them (`consider`).'
            )
        next_step += ' Confirm the one you choose with lookup_identifier(kind="trait").'
        if result.failures:
            next_step += " One half could not be asked; see `failures`."
    return TraitTermSearch(
        query=query,
        ontologies=list(ontologies),
        current=current,
        obsolete=obsolete,
        current_found=result.current_found,
        obsolete_found=result.obsolete_found,
        failures=result.failures,
        next_step=next_step,
    )


def _allele_service(services: NetworkServices) -> HttpService:
    """The ClinGen Allele Registry as a paced service, built once.

    Its own gate: read-only, credential-free, and not NCBI, so it is not metered
    against the shared budget the enricher and our PubMed search divide. One
    request per second is courtesy rather than a published limit.
    """
    for existing in services._extra:  # noqa: SLF001 — the registry is ours
        if existing.name == "clingen_allele_registry":
            return existing
    return services.register(
        HttpService(
            name="clingen_allele_registry",
            base_url=alleles.REGISTRY_HOST,
            gate=ServiceGate(interval=1.0),
            headers={"User-Agent": f"just-module-creator (mailto:{services.contact_email()})"},
        )
    )


def _esm_service(services: NetworkServices) -> HttpService:
    """The ESM host as a paced service, built once and closed at shutdown.

    Its own gate rather than a shared one: this is an object store, not an API with
    a published budget, and it is nobody else's rate limit to spend.
    """
    for existing in services._extra:  # noqa: SLF001 — the registry is ours
        if existing.name == "publisher_esm":
            return existing
    return services.register(
        HttpService(
            name="publisher_esm",
            base_url=supplementary.ESM_HOST,
            gate=ServiceGate(interval=0.5),
            headers={"User-Agent": f"just-module-creator (mailto:{services.contact_email()})"},
        )
    )


def _supplementary_list(
    services: NetworkServices, doi: str | None, pmid: str | None, pmcid: str | None
) -> SupplementaryList:
    client = services.lookup_clients.europepmc or EuropePmcClient()
    if pmid and not (pmcid and doi):
        record = client.lookup([pmid]).get(pmid) or {}
        pmcid = pmcid or record.get("pmcid")
        doi = doi or record.get("doi")
    notes: list[str] = []
    if doi and not pmid and not pmcid:
        # The article's own file list is reached by PMCID alone, so a DOI is joined to it first.
        asked: list[LintFinding] = []
        _, pmcid = doi_ids(services, doi, asked)
        notes += [finding.message for finding in asked if finding.level == "warning"]

    xml: str | None = None
    xml_base: str | None = None
    if pmcid:
        service = services.register(
            HttpService(
                name="europepmc_xml",
                base_url=DEFAULT_EUROPEPMC_BASE,
                gate=ServiceGate(interval=0.5),
                headers={"User-Agent": f"just-module-creator (mailto:{services.contact_email()})"},
            )
        )
        try:
            body = service.get(f"{pmcid}/fullTextXML").text
            refusal = supplementary.europepmc_refusal(body)
            if refusal is None:
                xml = body
                xml_base = f"https://europepmc.org/articles/{pmcid}/bin"
            else:
                log.warning("fullTextXML for %s is not the article: %s", pmcid, refusal)
                notes.append(
                    f"Europe PMC's text of {pmcid}, which would name every file, could not be "
                    f"read ({refusal}). A retry later may get through, but for some articles the "
                    "route stays shut for hours; this answer is not from it."
                )
        except ServiceUnavailable as exc:
            log.warning("fullTextXML unavailable for %s: %s", pmcid, exc)
            notes.append(
                f"Europe PMC's text of {pmcid}, which would name every file, could not be read "
                f"({exc.reason}), so this answer is not from it."
            )

    result = supplementary.inventory(
        doi=doi,
        xml=xml,
        xml_base_url=xml_base,
        probe=_esm_service(services),
        elsevier_pii=lambda d: _elsevier_pii(services, d),
    )
    return SupplementaryList(
        doi=result.doi,
        pmcid=pmcid,
        verdict=result.verdict,
        rung=result.rung,
        publisher=result.publisher,
        why_not=result.why_not,
        notes=[*notes, *result.notes],
        files=[
            SupplementaryFileInfo(
                name=f.name,
                url=f.url,
                extension=f.extension,
                caption=f.caption,
                size_bytes=f.size_bytes,
            )
            for f in result.files
        ],
    )


def _elsevier_pii(services: NetworkServices, doi: str) -> str | None:
    """The article's PII from Crossref's ``alternative-id``; None when the record names none.

    Upstream's ``CrossrefClient.work`` keeps no ``alternative-id``, so the record is read here,
    paced like Crossref's polite pool. Raises ``ServiceUnavailable`` when Crossref cannot answer.
    """
    service = next(
        (s for s in services._extra if s.name == "crossref_works"),  # noqa: SLF001 — ours
        None,
    ) or services.register(
        HttpService(
            name="crossref_works",
            base_url="https://api.crossref.org/works",
            gate=ServiceGate(interval=1.0),
            headers={"User-Agent": f"just-module-creator (mailto:{services.contact_email()})"},
        )
    )
    try:
        message = service.get(f"/{doi}").json().get("message") or {}
    except ValueError as exc:
        # A maintenance page under HTTP 200 is not Crossref's answer.
        raise ServiceUnavailable("crossref_works", "the answer was not Crossref JSON") from exc
    return supplementary.pii_from_alternative_ids(message.get("alternative-id") or [])


def _host_service(services: NetworkServices, url: str) -> HttpService:
    """A paced service for the host a supplementary URL is on, built once per host.

    Springer's object store keeps its own entry, since the listing probes it too.
    """
    host = urlparse(url).netloc
    if url.startswith(supplementary.ESM_HOST):
        return _esm_service(services)
    name = f"supplementary:{host}"
    for existing in services._extra:  # noqa: SLF001 — the registry is ours
        if existing.name == name:
            return existing
    return services.register(
        HttpService(
            name=name,
            base_url=f"https://{host}",
            gate=ServiceGate(interval=0.5),
            headers={"User-Agent": f"just-module-creator (mailto:{services.contact_email()})"},
        )
    )


def _supplementary_fetch(services: NetworkServices, url: str) -> SupplementaryFetch:
    if not url.startswith(("http://", "https://")):
        raise ToolError("Pass a url from list_supplementary.")
    on_esm_host = url.startswith(supplementary.ESM_HOST)
    try:
        response = _host_service(services, url).probe(url)
    except ServiceUnavailable as exc:
        return SupplementaryFetch(url=url, retrieved=False, note=f"{exc}")
    if response.status_code >= 400:
        # The 403 reading is measured on Springer's store only (`F114`: it used to be
        # attached to every status on every host, so a 404 was explained as a 403).
        note = (
            f"HTTP {response.status_code}. On this host a 403 means no such object — "
            "the file is not published under that name, which is not the same as the "
            "article having no supplementary material."
            if on_esm_host and response.status_code == 403
            else f"HTTP {response.status_code} from {urlparse(url).netloc}: nothing was "
            "served at this URL."
        )
        return SupplementaryFetch(url=url, retrieved=False, note=note)
    # The name is the last segment of where the bytes came from: PLOS answers on a
    # `file?type=…&id=…` URL and redirects to the file under its real name.
    name = str(response.url).split("?", 1)[0].rsplit("/", 1)[-1] or "download"
    content_type = response.headers.get("content-type")
    if content_type and content_type.startswith("text/html") and not name.endswith(".html"):
        # PMC's file links answer a script with a bot-challenge page under HTTP 200.
        return SupplementaryFetch(
            url=url,
            retrieved=False,
            content_type=content_type,
            note=(
                f"{urlparse(url).netloc} answered with a web page, not the file (a bot "
                "challenge or a landing page). Nothing was saved."
            ),
        )
    target = supplementary_cache_dir(services.settings)
    target.mkdir(parents=True, exist_ok=True)
    destination = target / name
    destination.write_bytes(response.content)
    return SupplementaryFetch(
        url=url,
        path=str(destination),
        retrieved=True,
        size_bytes=len(response.content),
        content_type=content_type,
    )


def _describe_workbook(path: str, settings: Settings) -> SupplementaryDescription:
    # RM168: through `resolve_source`, so `JMC_WORKSPACE` contains what is read too.
    resolved = resolve_source(path, settings)
    if not resolved.is_file():
        raise ToolError(f"No such file: {path}")
    sheets, titles = supplementary.workbook_sheets(resolved)
    if not sheets and not titles:
        return SupplementaryDescription(
            path=str(resolved),
            is_workbook=False,
            note=(
                "Not an xlsx workbook, or a workbook with no sheet table. A PDF, CSV or text "
                "supplement is read directly — this tool describes spreadsheet structure only."
            ),
        )
    return SupplementaryDescription(
        path=str(resolved),
        is_workbook=True,
        sheets=sheets,
        table_titles=titles,
        note=None
        if titles
        else "No cell opens with a table label this reader knows, which does not mean the sheets "
        "are untitled: read the first rows of each with `read_supplementary`.",
    )


# The step F295 found missing: the ladder ends in workbooks and the drafter reads text
# tables. It writes the range the caller names and picks no header itself, for the reason the
# docstring gives for returning rows as the sheet has them. The file goes to the cache rather
# than beside the workbook: a hand-placed workbook may sit inside a spec directory, where an
# invented file is dropped by the next server-side rebuild.
def _read_workbook(
    path: str,
    sheet: str,
    offset: int,
    limit: int,
    settings: Settings,
    save_from_row: int | None = None,
    save_to_row: int | None = None,
    *,
    keep_column: str | None = None,
    keep_values: list[str] | None = None,
    estimate_column: str | None = None,
    header_rows: int = 1,
) -> SupplementaryRows:
    resolved = resolve_source(path, settings)
    if not resolved.is_file():
        raise ToolError(f"No such file: {path}")
    if offset < 0 or limit < 1:
        raise ToolError("`offset` is 0-based and `limit` is at least 1.")
    if save_to_row is not None and save_from_row is None:
        raise ToolError("`save_to_row` ends a range `save_from_row` starts; give both or neither.")
    shaping = (
        keep_column is not None
        or bool(keep_values)
        or estimate_column is not None
        or header_rows != 1
    )
    if shaping and save_from_row is None:
        raise ToolError(
            "`save_keep_column`, `save_keep_values`, `save_estimate_column` and "
            "`save_header_rows` shape the saved table; give `save_from_row` with them."
        )
    if (keep_column is None) != (not keep_values):
        raise ToolError(
            "`save_keep_column` and `save_keep_values` go together: the column, and the values "
            "whose rows to keep."
        )
    saved: supplementary.SavedSheet | None = None
    try:
        window = supplementary.workbook_rows(resolved, sheet, offset=offset, limit=limit)
        if save_from_row is not None:
            slug = re.sub(r"[^A-Za-z0-9]+", "_", sheet).strip("_") or "sheet"
            until = "" if save_to_row is None else f"_to{save_to_row}"
            shape = _shape_tag(keep_column, keep_values, estimate_column)
            # A deeper header names the columns differently, so it is a different file.
            depth = "" if header_rows == 1 else f"_h{header_rows}"
            name = f"{resolved.stem}.{slug}.from_row{save_from_row}{depth}{until}{shape}.csv"
            saved = supplementary.sheet_to_csv(
                resolved,
                sheet,
                save_from_row,
                save_to_row,
                supplementary_cache_dir(settings) / name,
                estimate_column=estimate_column,
                keep_column=keep_column,
                keep_values=keep_values,
                header_rows=header_rows,
            )
    except supplementary.SupplementaryError as exc:
        raise ToolError(str(exc)) from exc
    last = window.last_populated_row
    return SupplementaryRows(
        path=str(resolved),
        sheet=sheet,
        sheets_available=window.sheet_names,
        rows=window.rows,
        offset=offset,
        width=window.width,
        total_rows=window.total_rows,
        last_populated_row=last,
        # Against the last POPULATED row: trailing blanks are not rows anybody is
        # waiting for, and counting them would report every sheet as truncated.
        truncated=last is not None and last >= offset + limit,
        saved_path=str(saved.path) if saved else None,
        saved_last_row=saved.last_row if saved else None,
        saved_data_rows=saved.data_rows if saved else None,
        saved_blank_rows_skipped=saved.blank_rows_skipped if saved else None,
        saved_renamed_headers=saved.renamed_headers if saved else [],
        saved_blank_headers=saved.blank_headers if saved else [],
        saved_filtered_out=saved.filtered_out if saved else None,
        saved_estimate_columns=saved.estimate_columns if saved else [],
        saved_estimates_split=saved.estimates_split if saved else None,
        saved_estimates_plain=saved.estimates_plain if saved else None,
        saved_estimates_empty=saved.estimates_empty if saved else None,
        saved_estimates_unread=saved.estimates_unread if saved else None,
        saved_unread_examples=saved.unread_examples if saved else [],
    )


# Two saves of one sheet with different shaping (one trait, then another) must not share a
# file name, or a `saved_path` the agent already handed on would change under it. The readable
# part says what was kept; the digest makes the name unique to the exact options.
def _shape_tag(
    keep_column: str | None, keep_values: list[str] | None, estimate_column: str | None
) -> str:
    if keep_column is None and estimate_column is None:
        return ""
    options = json.dumps([keep_column, sorted(keep_values or []), estimate_column])
    digest = hashlib.sha256(options.encode("utf-8")).hexdigest()[:8]
    readable = "_".join(sorted(keep_values or []))
    readable = re.sub(r"[^A-Za-z0-9]+", "_", readable).strip("_")[:40]
    keep = f".keep_{readable}" if readable else ""
    split = ".split" if estimate_column is not None else ""
    return f"{keep}{split}.{digest}"
