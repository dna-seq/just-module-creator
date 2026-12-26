"""Re-deriving one derived sidecar without destroying what a human put in it.

Every derived sidecar this tool can refresh is **merge-not-clobber** (those it refuses
include the ones that are not: `REWRITTEN_WHOLE`, the Open Targets tables and
`ld_pairs.csv`): a pass that finds a row already recorded leaves it exactly as it is.
That is what makes a hand-corrected number
survive a re-run, and it is also why a re-run refreshes *nothing*. To ask a
source whether it still says what the file says, the file has to be **deleted
first** — and deleting it discards the author's rows along with the stale ones.
`resolution.csv`'s `source="manual"` rows are the case that is not recoverable by
re-running: nothing fetches them, because a human worked them out.

So the only upstream-drift detector this format has is a destructive,
irreversible, manual sequence. `refresh_sidecar` turns it into a reversible
reported one:

1. **capture** the file to a durable location *outside* the spec directory, and
   read the copy back and hash it before anything is deleted;
2. **delete** it — never without a verified capture;
3. **re-derive** it by running the upstream pass (or passes) that own it;
4. **classify** every row by subject and by fact;
5. **reapply** only what is provably the author's, and **report** the rest.

Three decisions are worth stating here, because each is a place where a more
helpful-looking tool would be a worse one.

**The capture never goes into the spec directory.** An invented file there is not
in `just_dna_registry.specfiles.RECOGNIZED_SPEC_FILES`, so a server-side rebuild
drops it silently — the failure that lost `licensing.csv` before registry 0.16.2
and README files before 0.14. It goes to a resolved cache/workspace path, through
`_shared.resolve_dir`, so `JMC_WORKSPACE` containment still holds.

**A conflict is reported and not resolved — and RM15 asked whether that is
physics or inherited policy. It is physics, but conditionally, and the condition
is worth knowing.** When a subject is present in both copies with differing
facts, the fetched row is *either* a cell the author edited *or* a revision the
source published. With only the captured value and the fresh value, nothing can
separate those: it is two data points and three explanations. So nothing here
guesses, prefers a side or merges.

**The condition:** it is two data points because we do not keep a third. An
authoring log recording that this cell was edited, by whom and why, would settle
it outright — and CLAUDE.md §2 now requires exactly that of every authoring
move. **Half of that third point now exists**: `record_override` writes a reason
into `provenance.json` and the move into `logs/authoring.log` (RM16). What it
does not yet carry is a **sidecar** subject — its records are keyed by
`variant_key` and a column, which fits `variants.csv` and not `gene_metrics.csv`
keyed by gene or a `resolution.csv` row keyed by locus. So the refusal below is
still honest, and it is now honest for a *narrower and nameable* reason: the
record exists, the subject mapping does not. **Do not harden it into a
principle** — when the mapping lands, a conflict whose edit is recorded stops
being ambiguous and this tool should read it.

Where `source` proves a human wrote the row, that is surfaced per row and is
still not acted on, for a reason the log does not touch: knowing *who* wrote a
row does not settle *which of two answers about the world* is right. The source
may equally be the stale one — an archive lags the edge — so preferring it
because it is the source would be the mindless correction §2 forbids.

**A partial re-derivation is never classified against.** If a pass is offline, a
source is unreachable, or the fresh table comes back empty, the captured bytes go
back verbatim and the run reports why. Classifying against a table that was never
filled would report every real row as one the source had withdrawn — which is the
exact false negative this tool exists to prevent.

**Nothing here is gated, and the cost is said out loud instead.** The measurement
behind the old gate stands — a refresh runs whichever pass owns the sidecar, and
`gwas_effects.csv`'s is measured at 382 requests for one real module — but that
is true of the one sidecar marked `corpus_sized` and not of the other six. The
gate moved from the tool to its argument on 2026-08-22 and left entirely with the
mode axis in 0.21.0; what replaces it is a `ctx.info` warning and a paragraph in
the tool's own docstring. Re-deriving `resolution.csv` was the highest-value
action either of the 2026-08-21 unattended runs took, and both spelled it
`rm resolution.csv` because neither could see this tool.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from anyio.to_thread import run_sync
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from just_dna_compiler import hints
from just_dna_compiler.compiler import load_csv_rows
from just_dna_compiler.compiler.tables import CATALOG_SCORE_TERMS_CSV
from just_dna_compiler.hints import DERIVED_TABLE_MODELS
from just_dna_enricher.assertions import ClinicalAssertionError, enrich_clinical_assertions
from just_dna_enricher.clingen import ClinGenError, ClinGenUnavailable, enrich_dosage_sensitivity
from just_dna_enricher.concordance import AUTHORITY_CALLS_CSV, CONCORDANCE_CSV
from just_dna_enricher.enrich import EnrichmentError, IdentifierUnavailable, enrich
from just_dna_enricher.frequencies import (
    FrequencyEnrichmentError,
    FrequencyUnavailable,
    enrich_frequencies,
)
from just_dna_enricher.gene_metrics import (
    GeneMetricsEnrichmentError,
    GeneMetricsUnavailable,
    enrich_gene_metrics,
)
from just_dna_enricher.gene_validity import (
    GeneValidityError,
    GeneValidityUnavailable,
    enrich_gene_validity,
)
from just_dna_enricher.gwas import GwasError, enrich_gwas
from just_dna_enricher.ld_pairs import LdError, LdUnavailable, enrich_ld_pairs
from just_dna_enricher.literature import (
    LiteratureEnrichmentError,
    LiteratureUnavailable,
    enrich_literature,
)
from just_dna_enricher.opentargets import OpenTargetsError, enrich_opentargets
from just_dna_enricher.strchive_validity import enrich_strchive_validity
from just_dna_format.assertions import CLINICAL_ASSERTION_FACT_FIELDS, ClinicalAssertionRow
from just_dna_format.consequences import CONSEQUENCE_FACT_FIELDS, ConsequenceRow
from just_dna_format.frequency import FREQUENCY_FACT_FIELDS, FrequencyRow
from just_dna_format.gene_metrics import GENE_METRICS_FACT_FIELDS, GeneMetricsRow
from just_dna_format.gene_validity import GENE_VALIDITY_FACT_FIELDS, GeneValidityRow
from just_dna_format.gwas import GWAS_FACT_FIELDS, GwasEffectRow
from just_dna_format.integrity import (
    catalog_score_term_signature,
    clinical_assertion_signature,
    colocalisation_signature,
    consequence_signature,
    frequency_signature,
    gene_metrics_signature,
    gene_validity_signature,
    gwas_effect_signature,
    ld_pair_signature,
    literature_signature,
    locus_to_gene_signature,
    resolution_signature,
)
from just_dna_format.layout import (
    SidecarCollision,
    preferred_spelling,
    resolve_sidecar,
    sidecar_write_path,
)
from just_dna_format.ld_pairs import LD_PAIR_FACT_FIELDS, LdPairRow
from just_dna_format.literature import LITERATURE_FACT_FIELDS, LiteratureRow
from just_dna_format.locus_genes import (
    COLOCALISATION_FACT_FIELDS,
    LOCUS_TO_GENE_FACT_FIELDS,
    ColocalisationRow,
    LocusToGeneRow,
)
from just_dna_format.pgs import CATALOG_SCORE_TERM_FACT_FIELDS, CatalogScoreTermRow
from just_dna_format.resolution import RESOLUTION_FACT_FIELDS, ResolutionRow
from just_dna_format.vocab import VALID_DECLARED_USE
from just_dna_registry.specfiles import FACT_CSVS, LICENSING_CSV, RESOLUTION_CSV, SOURCES_CSV
from mcp.types import ToolAnnotations
from pydantic import BaseModel

from just_module_creator.audit import unauthored
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import (
    UPSTREAM,
    LintFinding,
    SidecarConflict,
    SidecarRefreshReport,
    SidecarRow,
    SubjectDriftEntry,
)
from just_module_creator.net import NetworkServices
from just_module_creator.settings import Settings
from just_module_creator.tools._shared import (
    answered,
    binds_catalog_scores,
    frequency_differences_warning,
    narrate,
    normalize_declared_use,
    offline_for,
    resolve_dir,
    resolve_source,
    schema_versions,
)

log = get_logger()

#: How many rows of any one bucket are listed. The counts are always complete; a
#: real `gwas_effects.csv` refresh can move thousands of rows and a full listing
#: would cost more context than the answer is worth.
MAX_LISTED = 40

#: The in-flight capture. Named rather than timestamped so a crashed run leaves
#: something a later run can *find*: a timestamped file would be indistinguishable
#: from the audit trail beside it.
PENDING_CSV = "pending.csv"
PENDING_STATE = "pending.json"

#: Where captures go when no workspace is configured. Deliberately under the
#: user's cache root rather than anywhere near a spec directory.
CACHE_SUBPATH = (".cache", "just-module-creator", "sidecar-captures")

#: Directory name used for captures when `JMC_WORKSPACE` is set. The cache root
#: would be outside the containment boundary, and a workspace is a boundary
#: rather than a preference.
WORKSPACE_SUBDIR = ".jmc-sidecar-captures"


# --------------------------------------------------------------------------- #
# The roster: which pass owns which sidecar
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class SidecarPass:
    """One upstream pass, and how its outage is told apart from its failure.

    ``unavailable`` and ``error`` are separate tuples and are caught **narrow
    first**. Since enricher 0.6.2 each ``*Unavailable`` is a subclass of the type
    beside it, so a parent-first pair of arms sends every outage into the parent
    arm and leaves the outage arm dead — silently, raising nothing. An empty
    ``unavailable`` tuple is a pass whose family publishes no outage type; ``except
    ():`` matches nothing, which is the honest encoding of "there is none".
    """

    name: str
    run: Callable[..., Any]
    unavailable: tuple[type[BaseException], ...] = ()
    error: tuple[type[BaseException], ...] = ()
    #: The upstream pass takes ``declared_use`` and writes it into the licence row it adds
    #: for its source (F201: not whether the source's terms gate anything; neither ClinGen's
    #: pass nor the GWAS Catalog's consults upstream's fetch gate). Generated facts would be
    #: better; `tests/test_refresh.py` holds this to the upstream signature instead.
    records_declared_use: bool = False
    #: The pass takes ``declared_use`` but writes it only when this holds for the spec
    #: directory, online (0.12's `enrich`: only a module binding a PGS Catalog score gets a
    #: licence row from it). ``records_declared_use`` stays the unconditional case.
    declared_use_when: Callable[[Path], bool] | None = None
    #: The rows this pass writes, as ``(column, value)``, when it shares a table with
    #: another pass. Its outage then stops the refresh only if the captured table holds
    #: such a row; otherwise nothing it owns could read as withdrawn, and the outage is
    #: reported in ``passes_not_asked`` instead.
    owns: tuple[str, str] | None = None
    #: Reads the pass's result and names what it was asked and did not answer, or None.
    #: For a pass that reports a per-subject outage on its result instead of raising: after
    #: the delete, such a subject has no rows, so it would read as one the source withdrew.
    unanswered: Callable[[Any], str | None] | None = None
    #: Reads the pass's result and names a finding it reports beside its rows, or None. Said
    #: as a warning on a completed refresh; it never stops one (RM177).
    advisory: Callable[[Any], str | None] | None = None


@dataclass(frozen=True)
class Sidecar:
    """A derived sidecar, its row model, its fact contract and its producers."""

    csv: str
    model: type[BaseModel]
    fact_fields: tuple[str, ...]
    signature: Callable[[Sequence[BaseModel]], str]
    passes: tuple[SidecarPass, ...]
    #: Its pass is sized by how much has been published rather than by what you
    #: named — one of the seven, `gwas_effects.csv`. (`literature.csv` is not: its
    #: pass checks the PMIDs the module cites, so it is bounded by your own rows;
    #: F203.) Nothing refuses it any more: the tier that did is
    #: gone (0.21.0), and hiding the tool never made the pass cheaper, it only made
    #: the bounded entries unreachable through the same door. What the marker
    #: does now is make the cost visible *before* the call — `refresh_sidecar` says
    #: it in `ctx.info` and names both in its own docstring, and
    #: `tests/test_refresh.py` pins the docstring against this set so the warning
    #: cannot drift away from the data.
    corpus_sized: bool = False


def _run_resolution(
    spec_dir: Path, mode: str, offline: bool, use: str, services: Any, **catalog_inputs: Any
) -> Any:
    # `enrich`'s own defaults everywhere else. Note this is not `compile_module`'s
    # `resolve_with_ensembl` trap: `enrich` has no such master switch. `use` is `unstated`
    # (upstream's default) unless the module binds a Catalog score, where `check_use` asked it.
    return enrich(
        spec_dir,
        mode=mode,
        offline=offline,
        write=True,
        declared_use=use,
        **services.enrich_clients(),
        # `pgs_file` / `max_score_terms`, given only on a catalog_score_terms.csv refresh.
        **catalog_inputs,
    )


def _catalog_scores_unanswered(result: Any) -> str | None:
    # `prepare_catalog_terms` keeps a score's prior rows when the Catalog cannot serve its
    # file, and reports it with no digest rather than raising. After the capture's delete
    # there are no prior rows, so that score would come back empty: a partial table.
    reports = getattr(result, "catalog_scores", None) or {}
    missing = sorted(score for score, report in reports.items() if report.digest is None)
    if not missing:
        return None
    return "; ".join(f"{score}: {reports[score].reason or 'no reason given'}" for score in missing)


def _gnomad_did_not_answer(field: str) -> Callable[[Any], str | None]:
    # RM173. `enrich_frequencies` puts an allele gnomAD answered with an error in `unanswered`
    # (never in `missing`), and `enrich_gene_metrics` a gene no route answered in `unconsulted`
    # (in `missing` too); best effort raises for neither. After the capture's delete such a
    # subject has no rows, so it would read as withdrawn. `uncovered` is deliberately not read:
    # gnomAD never covers those alleles, so the capture holds no row of theirs to lose.
    def unanswered(result: Any) -> str | None:
        subjects = sorted(getattr(result, field))
        if not subjects:
            return None
        return f"gnomAD left {len(subjects)} without an answer: {', '.join(subjects)}"

    return unanswered


def _frequency_differences(result: Any) -> str | None:
    # RM177: the frequencies pass compares each model term's stated `effect_allele_frequency`
    # with gnomAD's global one and reports what differs on its result, never in a row.
    # `from_disk` is False by construction (RM178): an advisory reaches the report only on a
    # completed refresh, and a pass that skipped offline sends the refresh to its restore.
    return frequency_differences_warning(
        list(getattr(result, "model_frequency_differences", None) or []), from_disk=False
    )


def _run_frequencies(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    return enrich_frequencies(spec_dir, mode=mode, offline=offline, write=True)


def _run_gene_metrics(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    return enrich_gene_metrics(spec_dir, mode=mode, offline=offline, write=True)


def _run_dosage(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    return enrich_dosage_sensitivity(
        spec_dir, mode=mode, declared_use=use, offline=offline, write=True
    )


def _run_literature(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    return enrich_literature(
        spec_dir,
        mode=mode,
        offline=offline,
        write=True,
        eutils=services.lookup_clients.eutils,
        europepmc=services.lookup_clients.europepmc,
        crossref=services.lookup_clients.crossref,
    )


def _run_gene_validity(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    return enrich_gene_validity(spec_dir, mode=mode, offline=offline, write=True)


def _run_strchive_validity(
    spec_dir: Path, mode: str, offline: bool, use: str, services: Any
) -> Any:
    return enrich_strchive_validity(spec_dir, offline=offline, write=True)


def _run_clinical_assertions(
    spec_dir: Path, mode: str, offline: bool, use: str, services: Any
) -> Any:
    return enrich_clinical_assertions(spec_dir, mode=mode, offline=offline, write=True)


def _assertions_not_asked(result: Any) -> str | None:
    """Alleles the assertions pass never asked ClinVar (0.12 C1, RM518), or None.

    Such an allele gets no row, so after the delete a captured row for it would read as one
    ClinVar withdrew: a right-shifted indel whose leftmost spelling this run could not read.
    """
    keys = sorted(set(getattr(result, "not_asked", None) or []))
    if not keys:
        return None
    return (
        f"never asked, its ClinVar spelling unreadable this run: {', '.join(keys)}; an online "
        "run reads the leftmost spelling from the reference"
    )


def _run_opentargets(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    # Reads the provisioned snapshot only; it asks nothing live, so `offline` changes nothing.
    return enrich_opentargets(spec_dir, mode=mode, write=True, declared_use=use)


def _opentargets_unanswered(result: Any) -> str | None:
    """A skipped Open Targets pass (no snapshot, or one it could not read) answered nothing."""
    skipped = getattr(result, "skipped", None)
    return f"the pass was skipped ({skipped}): no snapshot answered" if skipped else None


def _run_ld_pairs(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    return enrich_ld_pairs(spec_dir, offline=offline, write=True)


def _ld_pairs_unanswered(result: Any) -> str | None:
    """Pairs the LD pass could not ask: after the delete they would read as withdrawn."""
    unasked = getattr(result, "unasked", None) or []
    return f"{len(unasked)} pair(s) not asked" if unasked else None


def _run_gwas(spec_dir: Path, mode: str, offline: bool, use: str, services: Any) -> Any:
    return enrich_gwas(spec_dir, mode=mode, offline=offline, write=True, declared_use=use)


#: The sidecars a pass can re-derive, and every pass that writes each one.
#:
#: **`gene_metrics.csv` has TWO producers and both have to run.** The constraint
#: pass fills the gnomAD columns; `enrich_dosage_sensitivity` writes ClinGen's
#: haploinsufficiency / triplosensitivity onto the *same* file rather than one of
#: its own. Re-deriving with only the first would rebuild half the table and then
#: report every dosage row as one the source had withdrawn.
#:
#: The models are paired with the file names by hand, because there is no public
#: `csv -> row model` route for the machine-written tables (upstream `S47`; the
#: private `compiler._FACT_TABLES` is exactly this and is not ours to import).
#: `test_refresh.py` pins the roster's keys against the public roster, so an
#: eighth fact table fails the suite rather than being silently unsupported.
#: Everything *inside* each entry is upstream's own public constant.
ROSTER: dict[str, Sidecar] = {
    RESOLUTION_CSV: Sidecar(
        csv=RESOLUTION_CSV,
        model=ResolutionRow,
        fact_fields=RESOLUTION_FACT_FIELDS,
        signature=resolution_signature,
        passes=(
            SidecarPass(
                "enrich",
                _run_resolution,
                unavailable=(IdentifierUnavailable,),
                error=(EnrichmentError,),
                declared_use_when=binds_catalog_scores,
            ),
        ),
    ),
    # 0.12's `enrich` writes each bound score's Catalog terms and keeps a stored score's rows
    # unless it is re-derived, so deleting the file is how a score is asked again; the
    # Catalog's per-score outage is on the result, read by `unanswered`.
    CATALOG_SCORE_TERMS_CSV: Sidecar(
        csv=CATALOG_SCORE_TERMS_CSV,
        model=CatalogScoreTermRow,
        fact_fields=CATALOG_SCORE_TERM_FACT_FIELDS,
        signature=catalog_score_term_signature,
        passes=(
            SidecarPass(
                "enrich",
                _run_resolution,
                unavailable=(IdentifierUnavailable,),
                error=(EnrichmentError,),
                declared_use_when=binds_catalog_scores,
                unanswered=_catalog_scores_unanswered,
            ),
        ),
    ),
    "frequencies.csv": Sidecar(
        csv="frequencies.csv",
        model=FrequencyRow,
        fact_fields=FREQUENCY_FACT_FIELDS,
        signature=frequency_signature,
        passes=(
            SidecarPass(
                "enrich_frequencies",
                _run_frequencies,
                unavailable=(FrequencyUnavailable,),
                error=(FrequencyEnrichmentError,),
                unanswered=_gnomad_did_not_answer("unanswered"),
                advisory=_frequency_differences,
            ),
        ),
    ),
    "gene_metrics.csv": Sidecar(
        csv="gene_metrics.csv",
        model=GeneMetricsRow,
        fact_fields=GENE_METRICS_FACT_FIELDS,
        signature=gene_metrics_signature,
        passes=(
            SidecarPass(
                "enrich_gene_metrics",
                _run_gene_metrics,
                unavailable=(GeneMetricsUnavailable,),
                error=(GeneMetricsEnrichmentError,),
                unanswered=_gnomad_did_not_answer("unconsulted"),
            ),
            SidecarPass(
                "enrich_dosage_sensitivity",
                _run_dosage,
                unavailable=(ClinGenUnavailable,),
                error=(ClinGenError,),
                records_declared_use=True,
            ),
        ),
    ),
    "literature.csv": Sidecar(
        # `enrich_literature` checks each PMID the module cites (PubMed, plus a DOI and a
        # full-text check per PMID): sized by the author's citations, not by a corpus.
        csv="literature.csv",
        model=LiteratureRow,
        fact_fields=LITERATURE_FACT_FIELDS,
        signature=literature_signature,
        passes=(
            SidecarPass(
                "enrich_literature",
                _run_literature,
                unavailable=(LiteratureUnavailable,),
                error=(LiteratureEnrichmentError,),
            ),
        ),
    ),
    # 0.8's Open Targets lane (the 0.8 ledger's gap 3): one pass writes all three tables, so
    # re-deriving one re-runs it and the other two merge unchanged. It reads the provisioned
    # snapshot only; a skip (no snapshot) stops the refresh before anything is classified.
    **{
        csv_name: Sidecar(
            csv=csv_name,
            model=model,
            fact_fields=fact_fields,
            signature=signature,
            passes=(
                SidecarPass(
                    "enrich_opentargets",
                    _run_opentargets,
                    error=(OpenTargetsError,),
                    records_declared_use=True,
                    unanswered=_opentargets_unanswered,
                ),
            ),
        )
        for csv_name, model, fact_fields, signature in (
            (
                "locus_to_gene.csv",
                LocusToGeneRow,
                LOCUS_TO_GENE_FACT_FIELDS,
                locus_to_gene_signature,
            ),
            (
                "colocalisations.csv",
                ColocalisationRow,
                COLOCALISATION_FACT_FIELDS,
                colocalisation_signature,
            ),
            ("consequences.csv", ConsequenceRow, CONSEQUENCE_FACT_FIELDS, consequence_signature),
        )
    },
    "ld_pairs.csv": Sidecar(
        csv="ld_pairs.csv",
        model=LdPairRow,
        fact_fields=LD_PAIR_FACT_FIELDS,
        signature=ld_pair_signature,
        passes=(
            SidecarPass(
                "enrich_ld_pairs",
                _run_ld_pairs,
                unavailable=(LdUnavailable,),
                error=(LdError,),
                unanswered=_ld_pairs_unanswered,
            ),
        ),
    ),
    "gene_validity.csv": Sidecar(
        csv="gene_validity.csv",
        model=GeneValidityRow,
        fact_fields=GENE_VALIDITY_FACT_FIELDS,
        signature=gene_validity_signature,
        passes=(
            SidecarPass(
                "enrich_gene_validity",
                _run_gene_validity,
                unavailable=(GeneValidityUnavailable,),
                error=(GeneValidityError,),
            ),
            # Since 0.10 (RM498) STRchive's locus grades arrive as rows of this table too,
            # submitter `STRchive`; without this pass a re-derivation would report every one
            # of them as withdrawn. It shares the ClinGen pass's exception family.
            SidecarPass(
                "enrich_strchive_validity",
                _run_strchive_validity,
                unavailable=(GeneValidityUnavailable,),
                error=(GeneValidityError,),
                owns=("submitter", "STRchive"),
            ),
        ),
    ),
    "clinical_assertions.csv": Sidecar(
        csv="clinical_assertions.csv",
        model=ClinicalAssertionRow,
        fact_fields=CLINICAL_ASSERTION_FACT_FIELDS,
        signature=clinical_assertion_signature,
        passes=(
            SidecarPass(
                "enrich_clinical_assertions",
                _run_clinical_assertions,
                error=(ClinicalAssertionError,),
                unanswered=_assertions_not_asked,
            ),
        ),
    ),
    "gwas_effects.csv": Sidecar(
        # A request per page of associations for each variant, plus one per distinct
        # study they name (175 for rs1800562's 186 associations).
        corpus_sized=True,
        csv="gwas_effects.csv",
        model=GwasEffectRow,
        fact_fields=GWAS_FACT_FIELDS,
        signature=gwas_effect_signature,
        passes=(
            SidecarPass(
                "enrich_gwas",
                _run_gwas,
                error=(GwasError,),
                records_declared_use=True,
            ),
        ),
    ),
}

#: `licensing.csv` / `sources.csv` is the one derived sidecar with **no**
#: re-deriving pass. Nothing fetches a licence row on its own: each is written as
#: a side effect of a pass that *took* data, and a row copied out of a source by
#: hand has no producer at all. So deleting it discards the entire declaration the
#: compile gate reads, with nothing to put back. Refused rather than attempted.
UNREFRESHABLE = {
    SOURCES_CSV: (
        "no pass derives this table. Every other sidecar has a producer that can be re-run; "
        "licence rows are written as a side effect of a pass that took data, and a row you "
        "copied out of a source by hand has no producer at all. Deleting the file would "
        "discard the whole declaration the compile gate reads, and nothing would rebuild it. "
        "It is also the one table whose `source` column is its own subject rather than its "
        "provenance, so the authorship test the other seven use does not exist here. Edit it "
        "in place instead, at the spelling that is already there."
    ),
}
UNREFRESHABLE[LICENSING_CSV] = UNREFRESHABLE[SOURCES_CSV]

#: The concordance pair is refused for a **different** reason from the licence rows, and
#: collapsing the two reasons into one would be the mistake. `sources.csv` is refused
#: because nothing can put it back. These two are refused because there is nothing here
#: to protect and the refresh shape is wrong for them.
#:
#: Every other derived sidecar gap-fills on re-derivation, which is the entire premise
#: of this tool: a recorded row might carry a curator's judgement, so the delete that
#: re-deriving needs has to be preceded by a verified capture. `write_concordance_tables`
#: **replaces both tables whole**, by design and with the reason stated upstream: a
#: subject the authorities stopped contesting has to *leave* the record, because a
#: conflict that stops being reported is how an author learns the archive caught up with
#: them. Merging would be actively wrong.
#:
#: And the judgement an author makes about a contested subject goes in `overrides.csv`,
#: never into these files — so the curation a capture exists to save is, for this pair,
#: somewhere else entirely. Capturing them would protect nothing and the classification
#: pass afterwards would be meaningless: with no merge, every row is "the source
#: withdrew it" or "the source added it" on every run.
#:
#: The route that does work is named rather than left for the caller to find, which is
#: the whole point of refusing with a sentence: `enrich_module` rewrites them as the
#: clin_sig leg of its own run. A run where nobody could be consulted writes nothing at
#: all, so a previous record survives a run that could not replace it — which is the one
#: case where the old bytes matter, and upstream already holds it.
_CONCORDANCE_REFUSAL = (
    "this table is rewritten whole rather than merged, so there is no capture to make and "
    "nothing to classify against. Its producer replaces both concordance tables on every "
    "run by design: a subject the authorities stopped contesting has to LEAVE the record, "
    "because a conflict that stops being reported is how you learn the archive caught up "
    "with you. It also holds no curation to lose — the judgement about a contested subject "
    "goes in `overrides.csv`, never here. Re-derive it by re-running `enrich_module`, whose "
    "clin_sig leg writes both tables; a run where no authority could be consulted writes "
    "nothing, so the previous record survives rather than being emptied."
)
#: The sidecars whose producer replaces them whole on every run instead of merging, so a
#: row typed into one is erased by the next `enrich_module`, whatever it is marked with.
#: Named from upstream's own constants; `describe_machine_table` reads it to give these two
#: a refusal of their own (F253), and `test_authoring.py` holds it against upstream's
#: writer by erasing a hand row on a copy of the HFE reference.
REWRITTEN_WHOLE: frozenset[str] = frozenset({CONCORDANCE_CSV, AUTHORITY_CALLS_CSV})
for _name in REWRITTEN_WHOLE:
    UNREFRESHABLE[_name] = _CONCORDANCE_REFUSAL

#: A third kind of refusal, and it is neither of the two above. `sources.csv` has no
#: producer anywhere; the concordance pair has one whose shape makes a capture pointless.
#: `expression_effects.csv` has a producer that works and that this server now wraps —
#: `enrich_expression_effects`, over `just_dna_enricher.expression.enrich_expression`.
#:
#: **The reason recorded here until 2026-09-13 was that no tool of ours called the pass,
#: and that on a credential-less install the re-derivation would write nothing and the
#: classification would measure the credential rather than the source. Both halves of that
#: are now false**, and leaving them would have made this the third *"the surface names a
#: thing it cannot do"* defect. The wrap exists; and the empty-table half was **measured**
#: rather than reasoned about, 2026-09-13, by neutralizing the credential with
#: `ALPHAGENOME_API_KEY=""` (present-but-empty outranks `.env`, which is
#: `missing_credential_reason`'s own point) and calling `enrich_expression` on a scaffolded
#: spec: it raised `ExpressionError` and wrote **no file at all**. So `SidecarPass`'s
#: narrow-first `unavailable` arm would catch it and nothing would ever be classified
#: against a blank. The same probe with the credential present returned 12,003 rows for a
#: 4 kb window, which is the other half of why the reason below is the interval.
#:
#: **What actually stands is narrower and is about the QUERY, not the credential.** Every
#: other sidecar's pass takes the spec directory and re-asks the same question: the subject
#: list is in the module. This one takes a *gene and an interval you aim*, and the rows
#: record `dataset` — the query's date — and no `chrom`/`start`/`end`, no `min_score`, no
#: `max_rows`. So the question that filled the file is not recoverable from the file. A
#: refresh could only default to the gene-wide interval, which is a **different** question
#: from a 4 kb window and ~47 minutes rather than seconds, and §2's *never classify against
#: a partial re-derivation* then bites from the other side: rows outside the window that was
#: actually queried would read as ones the source withdrew. Min/max of the rows on disk does
#: not recover it either — they are filtered by `min_score` and truncated by `max_rows`.
#:
#: It would also have to pass a `declared_use`, and that is an assertion about how the
#: module will be used. `enrich_expression_effects` makes the author state it; a refresh
#: restating it on their behalf is the one cell in this pass nobody else may fill.
#:
#: **The reversal is an interval the row records, not a wrap.** If `ExpressionEffectRow`
#: ever carries the queried window — or `ExpressionResult` writes it somewhere a refresh can
#: read — delete this entry and add a `ROSTER` member with `EXPRESSION_FACT_FIELDS`
#: (`just_dna_format.expression`) as its `fact_fields` and a `SidecarPass` whose
#: `unavailable` is `(ExpressionUnavailable,)` **before** its `error` of `(ExpressionError,)`,
#: because the first subclasses the second and a parent-first pair goes dead silently.
UNREFRESHABLE["expression_effects.csv"] = (
    "this table records what was derived and not which question derived it, so a refresh "
    "cannot re-ask it. Every other sidecar's pass re-reads the module's own subjects; this "
    "one answers for a gene and an INTERVAL you aim, and a row carries `dataset` (the "
    "query's date) with no chrom/start/end, no min_score and no max_rows. Re-deriving "
    "could only default to the whole gene plus its flanks — a different question from the "
    "window you asked, ~47 minutes rather than seconds, and rows outside your original "
    "window would then read as ones the source withdrew. It would also have to declare a "
    "licence use on your behalf, and that assertion is yours to make. Run "
    "`enrich_expression_effects` yourself with the interval you want, then validate_module "
    "and compile_module. It MERGES rather than clobbers, so delete this file first if you "
    "want a clean derivation."
)


#: `gwas_summary_stats.csv` (0.14, RM609) is refused for the expression table's kind of reason:
#: its pass answers for the STUDIES the author names, and the file cannot give them back. A study
#: holding none of the module's variants writes no row, so the accessions in the rows are a subset
#: of the question; re-deriving from them would drop that study and then read its absence as
#: nothing withdrawn. Each study is also a range read or a whole-file stream of up to
#: `max_stream_mb` against the Catalog's FTP host. Reversal: a `SidecarPass` that takes the
#: studies from a recorded run, once the table (or `logs/`) records which studies were asked.
UNREFRESHABLE["gwas_summary_stats.csv"] = (
    "this table records the rows the named studies held and not which studies were asked, so a "
    "refresh cannot re-ask it: a study holding none of the module's variants left no row. Run "
    "`enrich_gwas_summary_stats` yourself with the same studies, then validate_module and "
    "compile_module. It MERGES rather than clobbers, so delete this file first if you want a "
    "clean derivation."
)

# --------------------------------------------------------------------------- #
# Row identity, derived from the live models
# --------------------------------------------------------------------------- #
def subject_key(sidecar: Sidecar) -> hints.TableKey | None:
    """The merge key the writing pass itself keys on, or None if the kind declares none.

    **Upstream's, as of 0.6.5** — our `S51`, their RM115. `hints.key_fields` reads the
    row model's own `_KEY_FIELDS`, and every pass keys its `existing` map through
    `base.merge_key`, which reads the same declaration: the two cannot drift by
    construction rather than by agreement.

    What stood here before was an approximation — the table's `*_FACT_FIELDS` narrowed
    to the required columns — and it was exact on three of the seven, coarser on two and
    simply *different* on the two where one subject legitimately carries several rows.
    It keyed `clinical_assertions.csv` on `(variant_key, dataset)` where the pass keys
    `(variant_key, variation_id)`, so two ClinVar assertions on one variant collapsed
    into one subject and were reported as a conflict; and it keyed `gene_validity.csv`
    on `(gene, dataset)` against a real key of `assertion_id`, which is the two-level
    case `subject_of` below exists for.
    """
    return hints.key_fields(sidecar.csv)


def subject_fields(sidecar: Sidecar) -> tuple[str, ...]:
    """The merge key's columns, for the report. Empty when the kind declares no key."""
    key = subject_key(sidecar)
    return tuple(key.columns) if key is not None else ()


def subject_of(row: BaseModel, key: hints.TableKey) -> str:
    """One row reduced to its merge key, dropping to the second level where there is one.

    `gene_validity.csv` is keyed on `assertion_id` and falls back to
    `(gene, disease_id, moi, submitter, dataset)` on a row that carries none — a real
    shape, since a hand-written ClinGen row has no assertion id to give. Reducing such a
    row over the absent column alone would make every one of them the same subject.
    """
    columns = key.columns
    if key.fallback and any(getattr(row, name, None) in (None, "") for name in key.columns):
        columns = key.fallback
    return canonical(row, columns)


def canonical(row: BaseModel, fields: Sequence[str]) -> str:
    """One row reduced to ``fields``, nulls dropped, canonically encoded.

    The same normalization ``integrity.fact_signature`` hashes, so a fact key
    computed here and the signature published in the manifest agree about what
    "the same fact" means rather than being two conventions.
    """
    wanted = set(fields)
    dumped = row.model_dump(mode="json")
    return json.dumps(
        {key: value for key, value in dumped.items() if key in wanted and value is not None},
        sort_keys=True,
        separators=(",", ":"),
    )


@dataclass(frozen=True)
class Table:
    """A sidecar read twice: as validated models, and as the text on disk."""

    path: Path
    header: list[str]
    raw: list[dict[str, str]]
    rows: list[BaseModel]


def read_table(path: Path, sidecar: Sidecar) -> tuple[Table | None, list[str]]:
    """Read a sidecar as models *and* as raw cells, or report why it cannot be.

    Both, because the two answer different questions: the models decide identity,
    and the raw cells are what gets written back — a reapplied row keeps the text
    it had, so nothing here can reformat `1.00` into `1.0` on a row it promised
    not to touch.
    """
    rows, errors, _ = load_csv_rows(path, sidecar.model, path.name)
    if errors:
        return None, errors
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        header = list(reader.fieldnames or [])
        raw = [{k: (v or "") for k, v in row.items() if k is not None} for row in reader]
    if len(raw) != len(rows):
        return None, [
            f"{path.name}: {len(raw)} line(s) on disk but {len(rows)} validated row(s) — "
            "the two cannot be aligned, so nothing here will classify or delete it."
        ]
    return Table(path=path, header=header, raw=raw, rows=rows), []


def to_sidecar_rows(
    table: Table,
    sidecar: Sidecar,
    key: hints.TableKey,
    fetcher_sources: frozenset[str] | None,
) -> list[SidecarRow]:
    """Project a table's rows for the report, one `SidecarRow` per line.

    ``fetcher_sources`` is the set of `source` values the *freshly derived* table
    uses — derived from the data, never a written-down list of provider names. A
    row whose `source` is outside it was not written by this pass. ``None`` means
    the fresh table named no source at all, so the question could not be put and
    the answer stays `null` rather than becoming `false`.
    """
    out: list[SidecarRow] = []
    for row, raw in zip(table.rows, table.raw, strict=True):
        source = getattr(row, "source", None)
        # Three-valued on purpose: `None` where the question could not be put.
        proves: bool | None = (
            None if fetcher_sources is None else bool(source) and source not in fetcher_sources
        )
        out.append(
            SidecarRow(
                subject=subject_of(row, key),
                fact_key=canonical(row, sidecar.fact_fields),
                source=source,
                source_proves_authored=proves,
                cells=dict(raw),
            )
        )
    return out


def differing_fact_fields(
    left: Sequence[SidecarRow], right: Sequence[SidecarRow], fields: Sequence[str]
) -> list[str]:
    """Which fact columns the two sides of a conflict disagree on, sorted."""

    def values(rows: Sequence[SidecarRow], name: str) -> frozenset[str]:
        return frozenset(row.cells.get(name, "") for row in rows)

    return sorted(name for name in fields if values(left, name) != values(right, name))


# --------------------------------------------------------------------------- #
# The durable capture
# --------------------------------------------------------------------------- #
def capture_root(settings: Settings) -> Path:
    """Where captures live: inside the workspace when one is set, else the cache.

    A configured ``JMC_WORKSPACE`` is a containment boundary rather than a
    preference, and the user's cache root sits outside it — so a workspace moves
    the captures rather than being ignored. Either way it is **never** the spec
    directory: a file invented there is not in the registry's recognised set and a
    server-side rebuild drops it without saying so.
    """
    if settings.workspace:
        return Path(settings.workspace).expanduser() / WORKSPACE_SUBDIR
    return Path.home().joinpath(*CACHE_SUBPATH)


def capture_dir(settings: Settings, spec_dir: Path, csv_name: str) -> Path:
    """One directory per (spec directory, sidecar), stable across runs.

    The spec directory's absolute path is hashed into the name so two modules with
    the same folder name cannot share a capture, while the readable half keeps the
    tree navigable by a human looking for their rows back.

    Resolved through ``_shared.resolve_dir`` like every other path this server
    writes to, so a configured workspace contains the captures too and a symlinked
    cache root cannot escape it.
    """
    digest = hashlib.sha256(str(spec_dir).encode("utf-8")).hexdigest()[:12]
    wanted = capture_root(settings) / f"{spec_dir.name}-{digest}" / Path(csv_name).stem
    return resolve_dir(str(wanted), settings, must_exist=False)


def capture_now(directory: Path, source: Path, state: dict[str, Any]) -> tuple[Path, bool]:
    """Copy ``source`` into ``directory``, then read it back and verify the bytes.

    Verification is the point, not ceremony: the caller deletes the original next,
    and a capture nobody read back is a promise rather than a copy. Returns the
    capture path and whether the two hashes agreed — on `False` the caller must
    not delete anything.
    """
    directory.mkdir(parents=True, exist_ok=True)
    original = source.read_bytes()
    pending = directory / PENDING_CSV
    pending.write_bytes(original)
    verified = (
        hashlib.sha256(pending.read_bytes()).hexdigest() == hashlib.sha256(original).hexdigest()
    )
    (directory / PENDING_STATE).write_text(
        json.dumps(state, indent=2, sort_keys=True), encoding="utf-8"
    )
    return pending, verified


def finalize_capture(directory: Path, stamp: str) -> Path:
    """Retire the in-flight capture into the audit trail, keeping its bytes.

    Renamed rather than removed. The capture is the only copy of a row this run
    reported but did not put back, so deleting it here would quietly close the one
    route back to it — that deletion is the author's to make.
    """
    pending = directory / PENDING_CSV
    state = directory / PENDING_STATE
    kept = directory / f"{stamp}.csv"
    if pending.is_file():
        pending.replace(kept)
    if state.is_file():
        state.replace(directory / f"{stamp}.json")
    return kept


# --------------------------------------------------------------------------- #
# Writing the refreshed file
# --------------------------------------------------------------------------- #
def write_merged(path: Path, fresh: Table, extra: Sequence[dict[str, str]]) -> None:
    """Put ``extra`` rows back into the freshly derived file, cells verbatim.

    A CSV writer, never string concatenation: several cells legitimately contain
    commas, and a hand-built line surfaces three columns away as a validation
    error about something else entirely.

    The header is the fresh file's plus any column only the reapplied rows fill.
    When it has to grow the whole file is rewritten from the text already in it,
    so an existing cell keeps its exact spelling and only its line number moves.
    """
    union = list(fresh.header) + [name for row in extra for name in row if name not in fresh.header]
    seen: list[str] = []
    for name in union:
        if name not in seen:
            seen.append(name)
    if seen == list(fresh.header) and fresh.header:
        with path.open("a", encoding="utf-8", newline="") as handle:
            # A file whose last line has no terminator would glue the first
            # reapplied row onto it — a row this function promised not to touch.
            if not path.read_bytes().endswith(b"\n"):
                handle.write(csv.excel.lineterminator)
            writer = csv.DictWriter(handle, fieldnames=seen, restval="", extrasaction="ignore")
            writer.writerows(extra)
        return
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=seen, restval="", extrasaction="ignore")
        writer.writeheader()
        writer.writerows(list(fresh.raw) + list(extra))


def aggregate(counted: Sequence[tuple[int, str]]) -> list[str]:
    """One warning per reason, with its count. Never one line per row."""
    return [f"{count} {reason}" for count, reason in counted if count]


# --------------------------------------------------------------------------- #
# Argument checks
# --------------------------------------------------------------------------- #
def check_sidecar(name: str) -> Sidecar:
    """Resolve a sidecar name, with a usable error and the honest refusals.

    Every entry in the roster resolves. The tier gate that used to sit here — two
    of the seven refused unless the server was started in extended — went with the
    mode axis in 0.21.0. It had already been narrowed from the tool to its argument
    on 2026-08-22, after two unattended runs each concluded that re-deriving a stale
    sidecar has no tool and that ``rm resolution.csv`` is the sanctioned interface,
    because neither could see this one; `resolution.csv` was never the expensive
    entry, and refreshing it with a verified capture and the ``signature_moved``
    canary was the highest-value action either run took.

    What is left of the cost argument is a warning rather than a refusal: see
    ``Sidecar.corpus_sized``.
    """
    wanted = name.strip()
    if not wanted.endswith(".csv"):
        wanted = f"{wanted}.csv"
    if wanted in ROSTER:
        return ROSTER[wanted]
    if wanted in UNREFRESHABLE:
        raise ToolError(f"{wanted} cannot be refreshed: {UNREFRESHABLE[wanted]}")
    raise ToolError(
        f"Unknown sidecar {name!r}. Refreshable: {', '.join(sorted(ROSTER))}. "
        f"Authored tables are not refreshable at all — nothing re-derives a row you wrote."
    )


def records_use(one: SidecarPass, spec_dir: Path, offline: bool) -> bool:
    """Whether this pass, run on `spec_dir`, writes `declared_use` into a licence row."""
    if one.records_declared_use:
        return True
    return one.declared_use_when is not None and not offline and one.declared_use_when(spec_dir)


def check_use(sidecar: Sidecar, use: str | None, spec_dir: Path, offline: bool) -> str:
    """Validate the licence declaration where a pass records one. Never defaulted.

    The value becomes the `declared_use` cell of the licence row the pass writes,
    which publishes with the module, so it is the author's position to state, and
    `unstated` is a position too. It does not skip anything here: neither pass that
    records it asks upstream's fetch gate (F201: the old text said `unstated`
    silently skipped the source; it wrote ClinGen's rows and 200 GWAS ones). The
    vocabulary is the format's own ``VALID_DECLARED_USE``, not a list written here.
    """
    needed = [p.name for p in sidecar.passes if records_use(p, spec_dir, offline)]
    if not needed:
        return "unstated"
    if use is None:
        raise ToolError(
            f"`use` is required for {sidecar.csv}: {', '.join(needed)} writes it as the "
            f"declared_use of its source's licence row, which publishes with the module. Pass "
            f"one of {', '.join(sorted(VALID_DECLARED_USE))}; 'unstated' records that you "
            f"declare none and the pass still runs. There is no default because the cell is "
            f"your licence position."
        )
    return normalize_declared_use(use)


# --------------------------------------------------------------------------- #
# The tool
# --------------------------------------------------------------------------- #
def register_refresh(mcp: FastMCP, settings: Settings, services: NetworkServices) -> None:
    """Register the non-destructive sidecar refresh.

    Every sidecar in the roster is reachable. The two whose pass a corpus sizes
    warn rather than refuse — the cost is real, and the caller is the one who can
    weigh it against what they are doing.
    """
    # The conflict limit is the EVIDENCE available, not a rule against acting: a record saying
    # you edited this cell and why would settle it. `record_override` writes such records but
    # keys them by variant_key + column, and a sidecar subject is keyed otherwise, so nothing
    # here can look one up yet — read `review_queue` beside this report until it can. The old
    # tier hid the cheap five sidecars along with the two expensive ones, which is what the last
    # paragraph is there to stop anyone reinventing.

    @mcp.tool(
        task=True,
        annotations=ToolAnnotations(
            title="Refresh a derived sidecar",
            read_only_hint=False,
            idempotent_hint=False,
            open_world_hint=True,
        ),
    )
    async def refresh_sidecar(
        spec_dir: str,
        sidecar: str,
        use: str | None = None,
        strict: bool = False,
        offline: bool = False,
        subjects: list[str] | None = None,
        pgs_file: str | None = None,
        max_score_terms: int | None = None,
        ctx: Context | None = None,
    ) -> SidecarRefreshReport:
        """Re-derive one derived sidecar against its source, keeping your own rows.

        A sidecar it refreshes is **merge-not-clobber** (the tables a re-run does take rows
        out of are among those it refuses): a re-run adds rows and refreshes nothing already
        recorded, so asking a source whether it still says what the file
        says means deleting the file first — which discards the rows a human worked out
        along with the stale ones. This does that sequence reversibly: it copies the
        file somewhere durable *outside* the spec directory and verifies the copy before
        deleting anything, re-runs the pass that owns the table, classifies every row,
        puts back what is provably yours, and reports the rest. A crash cannot lose your
        rows — the capture is hashed before the delete and a run that dies mid-cycle
        continues from it, and a sidecar with no verified capture is never deleted.

        **Read `signature_moved` first. It is the canary.** A moved fact signature with
        nothing reapplied and no conflict means the upstream source changed its answer —
        the only drift this format can detect at all — while an unmoved one means the
        source still says exactly what your file said.

        **It does not resolve a conflict**, because it cannot: a subject in both copies
        whose facts differ is either a cell you edited or a revision the source
        published, and two values cannot separate those. `conflicts` lists both sides
        and you decide; `source_proves_authored` narrows what happened per row without
        settling it, and the captured copy stays at `capture` for as long as you keep
        it. **What is put back is a narrow, provable set** — rows whose subject the
        fresh derivation does not mention at all AND whose `source` proves a human wrote
        them. For `resolution.csv` specifically, an online run writes a
        `status="not_found"` row for an rsID it cannot resolve, so a `source="manual"`
        row for that variant lands in `conflicts` rather than `reapplied`.

        **Nothing is classified against a partial re-derivation**: an unreachable
        source, a pass that did nothing or an empty fresh table restores the captured
        bytes verbatim and `restored` says so, since a table that was never filled would
        report every real row as one the source withdrew. `offline` refuses up front for
        the same reason. `use` is required for `gene_metrics.csv` and
        `gwas_effects.csv`, whose passes write it into their source's licence row
        (`unstated` is accepted and skips nothing), and for `resolution.csv` and
        `catalog_score_terms.csv` when pgs.csv binds a PGS Catalog score to a local model, and
        `licensing.csv` cannot be refreshed at all because no pass derives it.
        `subjects` (a list of `variant_key`s, `resolution.csv` only) re-asks just those, in
        place: every other row is carried byte for byte, `drift` names what moved, and a named
        subject's `source=manual` row is replaced and named in `conflicts`. `pgs_file` and
        `max_score_terms` (`catalog_score_terms.csv` only) are `enrich_module`'s: a stored score
        is re-read from the harmonized file you hold.

        **One entry is expensive and nothing stops you.** `gwas_effects.csv` runs a pass
        sized by how much has been published rather than by the rows you wrote, measured
        at 382 requests for one real module. The others are bounded by your own rows;
        `literature.csv`'s spends a few requests per PMID your module cites. A budget to
        weigh, not a refusal.
        """
        target = resolve_dir(spec_dir, settings)
        chosen = check_sidecar(sidecar)
        # 0.14 (RM574): upstream refuses a scoring file over stored terms without a re-derive,
        # and this capture-then-delete is our re-derive, so the file is taken here too. Only
        # for the table whose pass reads it: anywhere else it would be a dropped argument.
        catalog_inputs: dict[str, Any] = {}
        if pgs_file is not None or max_score_terms is not None:
            if chosen.csv != CATALOG_SCORE_TERMS_CSV:
                raise ToolError(
                    f"`pgs_file` and `max_score_terms` are read by {CATALOG_SCORE_TERMS_CSV}'s "
                    f"pass only, not {chosen.csv}'s: drop them, or refresh that table."
                )
            if pgs_file is not None:
                catalog_inputs["pgs_file"] = resolve_source(pgs_file, settings)
            if max_score_terms is not None:
                catalog_inputs["max_score_terms"] = max_score_terms
        if chosen.corpus_sized and ctx is not None:
            await narrate(
                ctx,
                f"{chosen.csv}'s pass is sized by how much has been published, not by the rows "
                "you wrote — expect a long run and a large request budget.",
            )
        eff_offline = offline_for(settings, offline)
        declared = check_use(chosen, use, target, eff_offline)
        mode = "strict" if strict else "best_effort"
        key = subject_key(chosen)
        subject_columns = subject_fields(chosen)
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")

        # Filled as passes run; read by `report` at each return (0.10, RM468).
        usage: list[str] = []

        def report(**fields: Any) -> SidecarRefreshReport:
            base: dict[str, Any] = {
                "spec_dir": str(target),
                "sidecar": chosen.csv,
                "offline": eff_offline,
                "fact_fields": list(chosen.fact_fields),
                "subject_fields": list(subject_columns),
                "declared_use_applied_to": [
                    p.name for p in chosen.passes if records_use(p, target, eff_offline)
                ],
                "note": _NOTE,
                "produced_by": schema_versions(),
                "answer_usage": list(usage),
            }
            base.update(fields)
            return SidecarRefreshReport(**base)

        if key is None:
            return report(
                success=False,
                refused=(
                    f"{chosen.csv} declares no merge key in this release, so two rows cannot be "
                    "told apart and nothing here can classify one as yours or as the source's. "
                    "Nothing was touched. Refresh it by hand, or upgrade the toolchain."
                ),
            )

        if eff_offline:
            return report(
                success=False,
                refused=(
                    "Offline, so nothing was touched. A refresh exists to ask the SOURCE whether "
                    "it still says what your file says; offline it would compare it against a "
                    "local cache, and an empty re-derivation would read like 'upstream has "
                    "nothing'. Re-run with network access. (JMC_OFFLINE is a ceiling: a per-call "
                    "offline=false cannot lift it.)"
                ),
            )

        try:
            existing = resolve_sidecar(target, chosen.csv)
        except SidecarCollision as exc:
            return report(success=False, refused=str(exc))

        directory = capture_dir(settings, target, chosen.csv)
        pending = directory / PENDING_CSV
        state_file = directory / PENDING_STATE

        if subjects is not None:
            return await _scoped_rederive(
                subjects,
                report=report,
                chosen=chosen,
                target=target,
                existing=existing,
                directory=directory,
                pending=pending,
                mode=mode,
                declared=declared,
                stamp=stamp,
                key=key,
                usage=usage,
                services=services,
            )

        captured: Table | None = None
        capture_path: Path | None = None
        verified = False
        resumed = False
        read_from = existing

        # ------------------------------------------------------------------ #
        # 1. Capture, or resume from one a crashed run left behind.
        # ------------------------------------------------------------------ #
        if pending.is_file() and state_file.is_file():
            stored = json.loads(state_file.read_text(encoding="utf-8"))
            recorded = stored.get("read_from")
            read_from = Path(recorded) if recorded else existing
            same_bytes = bool(
                existing and existing.is_file() and existing.read_bytes() == pending.read_bytes()
            )
            captured, errors = read_table(pending, chosen)
            if captured is None:
                return report(
                    success=False,
                    capture=str(pending),
                    refused=(
                        f"A capture from a previous run is at {pending} and does not validate, so "
                        f"nothing here will act on it: {errors[0]}. Nothing was touched."
                    ),
                    findings=_as_errors(errors),
                )
            capture_path = pending
            verified = True
            if existing is not None and existing.is_file() and not same_bytes:
                # The pass already ran; the file on disk IS the fresh derivation.
                resumed = True
            elif existing is not None and existing.is_file():
                existing.unlink()
            else:
                resumed = True
        elif existing is not None and existing.is_file():
            captured, errors = read_table(existing, chosen)
            if captured is None:
                return report(
                    success=False,
                    read_from=str(existing),
                    refused=(
                        f"{chosen.csv} does not validate, so it cannot be classified — and a file "
                        f"this tool cannot classify is a file it will not delete. Nothing was "
                        f"touched. First error: {errors[0]}"
                    ),
                    findings=_as_errors(errors),
                )
            capture_path, verified = capture_now(
                directory,
                existing,
                {
                    "spec_dir": str(target),
                    "sidecar": chosen.csv,
                    "read_from": str(existing),
                    "captured_at": datetime.now(UTC).isoformat(),
                    "rows": len(captured.rows),
                    "fact_signature": chosen.signature(captured.rows),
                },
            )
            if not verified:
                return report(
                    success=False,
                    read_from=str(existing),
                    capture=str(capture_path),
                    capture_verified=False,
                    refused=(
                        f"The capture at {capture_path} did not read back byte-identical, so "
                        f"{chosen.csv} was NOT deleted and nothing was refreshed. A sidecar "
                        f"with no verified capture is never deleted."
                    ),
                )
            existing.unlink()

        if ctx:
            await narrate(ctx, f"Re-deriving {chosen.csv} in {target.name} (mode={mode})")
            await ctx.report_progress(progress=1, total=len(chosen.passes) + 2)

        # ------------------------------------------------------------------ #
        # 2. Re-derive. A partial derivation is never classified against.
        # ------------------------------------------------------------------ #
        ran: list[str] = []
        broke: str | None = None
        did_nothing: list[str] = []
        not_asked: list[str] = []
        advised: list[str] = []
        if not resumed or existing is None or not existing.is_file():
            for index, step in enumerate(chosen.passes, start=1):
                if ctx:
                    await ctx.report_progress(progress=1 + index, total=len(chosen.passes) + 2)
                # Narrow-first, always: since enricher 0.6.2 each `*Unavailable` is a
                # subclass of the type beside it, so a parent-first pair would catch
                # every outage in the parent arm and leave this one dead.
                try:
                    # One answer run per pass, so a store-backed client asks its source's
                    # release once and its stored/live count reaches the report. `enrich`
                    # opens a distinct run of its own and returns that count on its result.
                    result, lines = await run_sync(
                        lambda s=step: answered(
                            lambda: s.run(
                                target, mode, eff_offline, declared, services, **catalog_inputs
                            ),
                            services.lookup_clients.answer_store,
                        )
                    )
                    usage.extend(lines)
                    usage.extend(str(u) for u in getattr(result, "answer_usage", None) or [])
                except step.unavailable as exc:
                    if step.owns is not None and not _holds_rows_of(captured, step.owns):
                        not_asked.append(f"{step.name}: {exc}")
                        continue
                    broke = (
                        f"{step.name}: the source never answered ({exc}). Nothing was classified "
                        f"— a table that was never filled would report every real row as one the "
                        f"source withdrew."
                    )
                    break
                except step.error as exc:
                    broke = (
                        f"{step.name} failed on something that is not an outage ({exc}). The "
                        f"source answered; the problem is not upstream's reachability."
                    )
                    break
                if step.unanswered is not None and (missed := step.unanswered(result)):
                    broke = (
                        f"{step.name}: the source did not answer every subject ({missed}). "
                        f"Nothing was classified: a subject with no fresh rows would read as one "
                        f"the source withdrew."
                    )
                    break
                ran.append(step.name)
                if step.advisory is not None and (said := step.advisory(result)):
                    advised.append(said)
                if getattr(result, "skipped_offline", False):
                    did_nothing.append(step.name)

        fresh_path = sidecar_write_path(target, chosen.csv)
        fresh: Table | None = None
        fresh_errors: list[str] = []
        if broke is None and fresh_path.is_file():
            fresh, fresh_errors = read_table(fresh_path, chosen)

        if broke is None and did_nothing:
            broke = (
                f"These passes did nothing: {', '.join(did_nothing)}. A no-op derivation is not "
                f"evidence about the source."
            )
        if broke is None and fresh is None:
            broke = (
                f"The re-derived {chosen.csv} could not be read back"
                + (f": {fresh_errors[0]}" if fresh_errors else " — no file was written")
                + "."
            )
        elif broke is None and fresh is not None and not fresh.rows:
            broke = (
                f"The re-derivation produced an EMPTY {chosen.csv} while online. That is itself "
                f"worth reading — it can mean the source now publishes nothing for this module — "
                f"but it is not something to classify against. Compare against a run you trust "
                f"before concluding anything."
            )

        if broke is not None or fresh is None:
            restored = _restore(capture_path, read_from, fresh_path)
            if captured is not None:
                # Report where the copy IS, not the in-flight name it no longer has.
                capture_path = finalize_capture(directory, stamp)
            # The restoration sentence is appended AFTER the restore, from what it
            # actually returned. Baked into the message above it would claim a
            # restoration that had not happened yet — and would be plainly false on
            # a module that had no sidecar to begin with, where there is nothing to
            # put back and `restored` says so one field over.
            outcome = (
                " Your file was restored exactly as it was."
                if restored
                else " There was no prior file to restore, so nothing was lost and nothing "
                "was put back."
            )
            return report(
                success=False,
                read_from=str(read_from) if read_from else None,
                capture=str(capture_path) if capture_path else None,
                capture_verified=verified,
                resumed=resumed,
                restored=restored,
                refused=(broke or f"{chosen.csv} could not be read after the pass ran.") + outcome,
                # Only a copy that exists is pointed at: with no prior file `capture` is null,
                # and "your copy is at `capture`" sent the reader to nothing (F199).
                next_step=(
                    "Nothing was refreshed and nothing was lost. Fix what the refusal names "
                    "(`on_this_surface` says which tool here does a CLI step it names) and run "
                    "this again"
                    + (
                        "; your copy is at `capture` either way."
                        if capture_path
                        else "; there was no prior file, so there is no copy to keep."
                    )
                ),
                passes_run=ran,
                passes_not_asked=not_asked,
                rows_before=len(captured.rows) if captured else None,
                fact_signature_before=chosen.signature(captured.rows) if captured else None,
                findings=_as_errors(fresh_errors),
            )

        # ------------------------------------------------------------------ #
        # 3. Classify.
        # ------------------------------------------------------------------ #
        fetched_sources = frozenset(
            str(s) for s in (getattr(row, "source", None) for row in fresh.rows) if s
        )
        available: frozenset[str] | None = fetched_sources or None
        fresh_rows = to_sidecar_rows(fresh, chosen, key, available)
        captured_rows = to_sidecar_rows(captured, chosen, key, available) if captured else []

        fresh_by_subject: dict[str, list[SidecarRow]] = {}
        for row in fresh_rows:
            fresh_by_subject.setdefault(row.subject, []).append(row)
        captured_by_subject: dict[str, list[SidecarRow]] = {}
        for row in captured_rows:
            captured_by_subject.setdefault(row.subject, []).append(row)

        only_capture: list[SidecarRow] = []
        conflicts: list[SidecarConflict] = []
        for subject in sorted(captured_by_subject):
            mine = captured_by_subject[subject]
            theirs = fresh_by_subject.get(subject)
            if theirs is None:
                only_capture.extend(mine)
                continue
            if {r.fact_key for r in mine} == {r.fact_key for r in theirs}:
                continue
            conflicts.append(
                SidecarConflict(
                    subject=subject,
                    captured=mine,
                    rederived=theirs,
                    differing_fact_fields=differing_fact_fields(mine, theirs, chosen.fact_fields),
                    unresolvable=_UNRESOLVABLE,
                )
            )
        # F202: with no copy (a first fill) there is nothing to compare against, so no
        # row is "added by the source"; listing them all would read as drift and cost
        # tens of KB of answer. `rows_rederived` carries the count.
        only_fresh = (
            []
            if captured is None
            else [row for row in fresh_rows if row.subject not in captured_by_subject]
        )

        reapplied = [row for row in only_capture if row.source_proves_authored]
        withheld = [row for row in only_capture if not row.source_proves_authored]
        # F138: a row can be missing from the fresh derivation because the source
        # withdrew it, or because the author no longer names its subject anywhere. The
        # second is told apart here, generously: any identity of the row found in any
        # authored table counts as still named, so the claim is made only when nothing
        # matches.
        unnamed = [withheld[i] for i in unauthored(target, [row.cells for row in withheld])]

        # ------------------------------------------------------------------ #
        # 4. Reapply the provable set, and put the file back where it lived.
        # ------------------------------------------------------------------ #
        if reapplied:
            write_merged(fresh_path, fresh, [row.cells for row in reapplied])
        final_path = _relocate(fresh_path, read_from)
        after, after_errors = read_table(final_path, chosen)

        before_signature = chosen.signature(captured.rows) if captured else None
        if after is None:
            # The capture is deliberately NOT finalized here: the file on disk does
            # not validate, so the audit copy is the only readable version of the
            # table and its in-flight name is what a re-run looks for.
            return report(
                success=False,
                read_from=str(read_from) if read_from else None,
                capture=str(capture_path) if capture_path else None,
                capture_verified=verified,
                resumed=resumed,
                passes_run=ran,
                passes_not_asked=not_asked,
                rows_before=len(captured.rows) if captured else None,
                rows_rederived=len(fresh.rows),
                fact_signature_before=before_signature,
                next_step=(
                    "Do not compile this. Read the finding, then either repair the file or put "
                    "your captured copy back — its path is in `capture` and it was left in place."
                ),
                refused=(
                    f"{final_path} does not validate after the refresh, so nothing about it is "
                    f"reported as a finding about your rows. Your captured copy is intact at "
                    f"{capture_path} and this run's capture was left in place, so re-running "
                    f"continues from it. First error: "
                    f"{after_errors[0] if after_errors else 'unreadable'}"
                ),
                findings=_as_errors(after_errors),
            )
        after_signature = chosen.signature(after.rows)
        moved: bool | None = None
        if before_signature is not None:
            moved = before_signature != after_signature

        if captured is not None:
            capture_path = finalize_capture(directory, stamp)

        warnings = aggregate(
            [
                (
                    len(conflicts),
                    "subject(s) are described by both copies with differing facts and were LEFT "
                    "ALONE: an author's cell edit and an upstream revision are indistinguishable "
                    "from two data points, so this is yours to decide.",
                ),
                (
                    len(withheld) - len(unnamed),
                    "row(s) present only in your copy were NOT put back, because their `source` is "
                    "a value the fresh derivation also writes — so nothing proves a human wrote "
                    "them rather than the source having withdrawn them. They are in the capture.",
                ),
                (
                    len(unnamed),
                    "row(s) present only in your copy name a subject no authored table names any "
                    "more, so the author removed it and the source withdrew nothing. They were "
                    "left out, which is what this refresh is for; they are in the capture.",
                ),
                (
                    len(only_fresh),
                    "row(s) are on subjects your copy did not have. The source added these.",
                ),
            ]
        )
        warnings.extend(advised)
        if available is None:
            warnings.append(
                "The re-derived table names no `source` at all, so the authorship question could "
                "not be put on any row and nothing was put back. `source_proves_authored` is null "
                "rather than false throughout — a question that could not be asked is not a "
                "question answered no."
            )
        if read_from is not None and final_path != fresh_path:
            warnings.append(
                f"The pass wrote to {fresh_path.name} at the spec root because the file it would "
                f"have followed was deleted; it has been moved back to {final_path} so this "
                f"refresh does not migrate the module's layout."
            )
        truncated = any(
            len(bucket) > MAX_LISTED
            for bucket in (only_capture, only_fresh, conflicts, reapplied, withheld)
        )
        if truncated:
            warnings.append(
                f"Row listings are capped at {MAX_LISTED} each. Every COUNT above is complete; "
                f"only the listings are cut."
            )

        if ctx:
            await ctx.report_progress(progress=len(chosen.passes) + 2, total=len(chosen.passes) + 2)
        return report(
            success=True,
            read_from=str(read_from) if read_from else None,
            capture=str(capture_path) if capture_path else None,
            capture_verified=verified,
            resumed=resumed,
            passes_run=ran,
            passes_not_asked=not_asked,
            fact_signature_before=before_signature,
            fact_signature_after=after_signature,
            signature_moved=moved,
            rows_before=len(captured.rows) if captured else None,
            rows_rederived=len(fresh.rows),
            rows_after=len(after.rows),
            only_in_capture=only_capture[:MAX_LISTED],
            only_in_rederived=only_fresh[:MAX_LISTED],
            conflicts=conflicts[:MAX_LISTED],
            reapplied=reapplied[:MAX_LISTED],
            withheld=withheld[:MAX_LISTED],
            no_longer_authored=len(unnamed),
            listing_truncated=truncated,
            findings=_as_errors(after_errors),
            warnings=warnings,
            next_step=_next_step(
                moved,
                conflicts,
                reapplied,
                captured is None,
                removed=len(unnamed),
                ran=ran,
                not_asked=not_asked,
            ),
        )


# --------------------------------------------------------------------------- #
# Helpers used by the tool body
# --------------------------------------------------------------------------- #
_UNRESOLVABLE = (
    "Left exactly as both sides wrote it. A fetched row whose facts differ from your captured "
    "copy is either a cell you edited or a revision the source published, and two data points "
    "cannot tell those apart — so nothing here prefers a side, merges them or guesses. Read both "
    "lists and decide; your copy is in the capture. Where `source_proves_authored` is true on a "
    "captured row it proves a human wrote that row, which narrows what happened and still does "
    "not settle which of the two answers about the world is right."
)

_NOTE = (
    "Row identity here is UPSTREAM's: `subject_fields` is the merge key the writing pass keys on, "
    "read from the row model's own declaration (`hints.key_fields`), so a row this reports as the "
    "same row is a row the pass would have merged. Where a kind has a second-level key it is used "
    "on a row that lacks the first. `fact_fields` is the format's own fact tuple. "
    "`fact_signature_*` comes from the same "
    "function the manifest publishes, so it is comparable with what a compile recorded. It is a "
    "content identity and not a correctness gate: an unmoved signature means the source still "
    "says what your file said, never that the file is right. `artifact.digest` may move on the "
    "next compile for a reason that is not a content change — reapplied rows are appended, so "
    "sidecar row order can differ while every fact is the same."
)


def _as_errors(messages: Sequence[str]) -> list[LintFinding]:
    """Upstream's parse errors as findings, `level` kept at what they are."""
    return [LintFinding(source=UPSTREAM, level="error", message=str(m)) for m in messages]


def _holds_rows_of(table: Table | None, owns: tuple[str, str]) -> bool:
    """Whether a captured table holds a row the pass identified by ``owns`` writes."""
    column, value = owns
    return table is not None and any(row.get(column) == value for row in table.raw)


async def _scoped_rederive(
    subjects: list[str],
    *,
    report: Callable[..., SidecarRefreshReport],
    chosen: Sidecar,
    target: Path,
    existing: Path | None,
    directory: Path,
    pending: Path,
    mode: str,
    declared: str,
    stamp: str,
    key: hints.TableKey | None,
    usage: list[str],
    services: NetworkServices,
) -> SidecarRefreshReport:
    """Upstream's scoped re-derive (`enrich(rederive_subjects=...)`, 0.9 RM467), behind a capture.

    Nothing is deleted: upstream re-asks only the named subjects, replaces each one's loci
    together and carries every other row byte for byte, so deleting first would leave every
    unnamed subject unresolved. The capture still comes first and is verified, because a named
    subject's `source=manual` row is replaced with the rest of its loci. A recorded subject
    upstream did not re-ask, or a source that never answered, puts the captured bytes back.
    """
    named = sorted({s.strip() for s in subjects if s and s.strip()})
    if chosen.csv != RESOLUTION_CSV:
        return report(
            success=False,
            refused=(
                f"`subjects` scopes a re-derive of {RESOLUTION_CSV} only (upstream's "
                f"`enrich --rederive-subject`); {chosen.csv}'s pass takes no subject list. "
                "Nothing was touched."
            ),
        )
    if not named or key is None:
        return report(
            success=False,
            refused="`subjects` names no subject. Nothing was touched.",
        )
    if pending.is_file():
        return report(
            success=False,
            capture=str(pending),
            refused=(
                f"A previous refresh left a capture at {pending}. Run this once without "
                "`subjects` to finish it first. Nothing was touched."
            ),
        )
    if existing is None or not existing.is_file():
        return report(
            success=False,
            refused=(
                f"There is no {RESOLUTION_CSV} to carry, so there is nothing to scope: "
                "`enrich_module` fills a first table. Nothing was touched."
            ),
        )
    strangers = [named[i] for i in unauthored(target, [{"variant_key": k} for k in named])]
    if strangers:
        return report(
            success=False,
            refused=(
                f"No authored table names {', '.join(strangers)}, so there is no subject to "
                "re-ask. Subjects are `variant_key` values as the module writes them. "
                "Nothing was touched."
            ),
        )
    captured, errors = read_table(existing, chosen)
    if captured is None:
        return report(
            success=False,
            read_from=str(existing),
            refused=(
                f"{chosen.csv} does not validate, so a re-derive could not be compared against "
                f"it. Nothing was touched. First error: {errors[0]}"
            ),
            findings=_as_errors(errors),
        )
    capture_path, verified = capture_now(
        directory,
        existing,
        {
            "spec_dir": str(target),
            "sidecar": chosen.csv,
            "read_from": str(existing),
            "captured_at": datetime.now(UTC).isoformat(),
            "rows": len(captured.rows),
            "fact_signature": chosen.signature(captured.rows),
            "scoped_to": named,
        },
    )
    if not verified:
        return report(
            success=False,
            read_from=str(existing),
            capture=str(capture_path),
            capture_verified=False,
            refused=(
                f"The capture at {capture_path} did not read back byte-identical, so nothing "
                "was re-derived. A sidecar with no verified capture is never rewritten."
            ),
        )
    step = chosen.passes[0]
    captured_rows = to_sidecar_rows(captured, chosen, key, None)
    recorded = {_variant_key_of(row) for row in captured_rows}
    broke: str | None = None
    result: Any = None
    try:
        result, lines = await run_sync(
            lambda: answered(
                lambda: enrich(
                    target,
                    mode=mode,
                    offline=False,
                    write=True,
                    declared_use=declared,
                    rederive_subjects=named,
                    **services.enrich_clients(),
                ),
                services.lookup_clients.answer_store,
            )
        )
        usage.extend(lines)
        usage.extend(str(u) for u in getattr(result, "answer_usage", None) or [])
    except step.unavailable as exc:
        broke = f"{step.name}: the source never answered ({exc})."
    except step.error as exc:
        broke = f"{step.name} refused ({exc})."
    if broke is None:
        unasked = sorted((set(named) & recorded) - set(result.reasked or []))
        if unasked:
            broke = (
                f"Upstream did not re-ask {', '.join(unasked)}, recorded and named, so this is "
                "a partial answer and nothing was classified."
            )
    after_path = resolve_sidecar(target, chosen.csv) if broke is None else None
    after, after_errors = read_table(after_path, chosen) if after_path is not None else (None, [])
    if broke is None and after is None:
        broke = f"The re-derived {chosen.csv} could not be read back" + (
            f": {after_errors[0]}." if after_errors else "."
        )
    if broke is not None or after is None or after_path is None:
        restored = _restore(capture_path, existing, existing)
        capture_path = finalize_capture(directory, stamp)
        return report(
            success=False,
            read_from=str(existing),
            capture=str(capture_path),
            capture_verified=verified,
            restored=restored,
            scoped_to=named,
            refused=(broke or f"{chosen.csv} could not be read after the pass ran.")
            + (" Your file was restored exactly as it was." if restored else ""),
            passes_run=[],
            rows_before=len(captured.rows),
            fact_signature_before=chosen.signature(captured.rows),
            findings=_as_errors(after_errors),
        )
    capture_path = finalize_capture(directory, stamp)
    after_rows = to_sidecar_rows(after, chosen, key, None)
    mine: dict[str, list[SidecarRow]] = {}
    theirs: dict[str, list[SidecarRow]] = {}
    # Grouped by the `variant_key` cell: `SidecarRow.subject` is the encoded merge key.
    for row in captured_rows:
        mine.setdefault(_variant_key_of(row), []).append(row)
    for row in after_rows:
        theirs.setdefault(_variant_key_of(row), []).append(row)
    conflicts = [
        SidecarConflict(
            subject=subject,
            captured=mine[subject],
            rederived=theirs.get(subject, []),
            differing_fact_fields=differing_fact_fields(
                mine[subject], theirs.get(subject, []), chosen.fact_fields
            ),
            unresolvable=_UNRESOLVABLE,
        )
        for subject in named
        if subject in mine
        and {r.fact_key for r in mine[subject]} != {r.fact_key for r in theirs.get(subject, [])}
    ]
    carried_moved = sorted(
        subject
        for subject in (set(mine) | set(theirs)) - set(named)
        if {r.fact_key for r in mine.get(subject, [])}
        != {r.fact_key for r in theirs.get(subject, [])}
    )
    replaced_manual = sum(
        1
        for subject in named
        for row in mine.get(subject, [])
        if (row.cells.get("source") or "") == "manual"
        and row.fact_key not in {r.fact_key for r in theirs.get(subject, [])}
    )
    drift = [
        SubjectDriftEntry(
            variant_key=d.variant_key,
            case=d.case,
            respelled=d.respelled,
            before=d.before,
            after=d.after,
        )
        for d in (result.rederived or [])
    ]
    warnings: list[str] = []
    if replaced_manual:
        warnings.append(
            f"{replaced_manual} `source=manual` row(s) of a named subject were replaced by the "
            "source's answer; they are in `conflicts` and in the capture. Put one back by hand, "
            "through a tool that logs, if it outranks the source."
        )
    if carried_moved:
        warnings.append(
            f"Rows of subjects you did not name changed: {', '.join(carried_moved[:MAX_LISTED])}. "
            "A scoped re-derive carries them byte for byte, so read this as a defect upstream."
        )
    before_signature = chosen.signature(captured.rows)
    after_signature = chosen.signature(after.rows)
    return report(
        success=True,
        read_from=str(existing),
        capture=str(capture_path),
        capture_verified=verified,
        scoped_to=named,
        reasked=sorted(result.reasked or []),
        drift=drift,
        passes_run=[step.name],
        fact_signature_before=before_signature,
        fact_signature_after=after_signature,
        signature_moved=before_signature != after_signature,
        rows_before=len(captured.rows),
        rows_after=len(after.rows),
        conflicts=conflicts[:MAX_LISTED],
        listing_truncated=len(conflicts) > MAX_LISTED,
        findings=_as_errors(after_errors),
        warnings=warnings,
        next_step=(
            "Read `drift` and `conflicts`: each is a subject the source now answers differently "
            "from your copy. Keep the fresh answer, or put yours back by hand and log why it "
            "outranks the source. Nothing to read means the source still says what you had."
            if conflicts or drift
            else "The named subjects came back as recorded; nothing moved."
        ),
    )


def _variant_key_of(row: SidecarRow) -> str:
    """A `resolution.csv` row's `variant_key` cell, the unit `rederive_subjects` names."""
    return str(row.cells.get("variant_key") or "")


def _restore(capture: Path | None, read_from: Path | None, fresh_path: Path) -> bool:
    """Put the captured bytes back where the file was. Returns whether it happened.

    Reads from the **capture**, never from the original: by this point the original
    is gone, which is the whole reason the capture is written and hashed first.

    Anything the pass managed to write is removed first: leaving a half-derived
    file beside the restored one is two claims about the same table, which is the
    collision `layout.resolve_sidecar` refuses for exactly this reason.
    """
    if capture is None or read_from is None or not capture.is_file():
        return False
    if fresh_path.is_file() and fresh_path != read_from:
        fresh_path.unlink()
    read_from.parent.mkdir(parents=True, exist_ok=True)
    read_from.write_bytes(capture.read_bytes())
    return True


def _relocate(fresh_path: Path, read_from: Path | None) -> Path:
    """Move the refreshed file back to where the module kept it.

    With the original deleted, `sidecar_write_path` creates the preferred spelling
    at the spec root — correct for a fresh file and wrong here, because a module
    that keeps its sidecars under `derived/`, or under the deprecated spelling,
    would have its layout migrated by a refresh. Write to the file you read.
    """
    if read_from is None or read_from == fresh_path or not fresh_path.is_file():
        return fresh_path
    read_from.parent.mkdir(parents=True, exist_ok=True)
    fresh_path.replace(read_from)
    return read_from


def _next_step(
    moved: bool | None,
    conflicts: Sequence[SidecarConflict],
    reapplied: Sequence[SidecarRow],
    fresh_start: bool,
    *,
    removed: int = 0,
    ran: Sequence[str] = (),
    not_asked: Sequence[str] = (),
) -> str:
    """What to do with this result, in the order it matters."""
    # A pass that did not run leaves part of the table unwritten; the sentence an
    # agent acts on must say so, or "commit the file" reads as "the table is whole"
    # while the field beside it says the opposite (F200).
    partial = _partial_table(ran, not_asked)
    if fresh_start:
        return " ".join(
            [
                "There was no sidecar to capture, so this was a plain derivation and nothing was "
                "at risk.",
                *([partial] if partial else []),
                "Commit the file; from here a refresh has something to compare against.",
            ]
        )
    parts: list[str] = []
    if conflicts:
        parts.append(
            f"Read the {len(conflicts)} conflict(s) first — they are the only thing here that "
            "needs a decision, and nothing was changed on either side."
        )
    if partial:
        parts.append(partial)
    if removed:
        parts.append(
            f"{removed} captured row(s) name a subject no authored table names any more: you "
            "removed it, and the source withdrew nothing. The fresh table leaves them out, as it "
            "should."
        )
    if moved is True and removed:
        parts.append(
            "The fact signature MOVED, at least partly for those removed subjects. Anything "
            "else that moved, with nothing reapplied and nothing conflicting, is the source "
            "having changed its answer."
        )
    elif moved is True:
        parts.append(
            "The fact signature MOVED. If nothing was reapplied and nothing conflicts, that is "
            "the source having changed its answer, which is the whole point of running this."
        )
    elif moved is False:
        parts.append(
            "The fact signature did not move: the source still says exactly what your file said."
        )
    if reapplied:
        parts.append(
            f"{len(reapplied)} row(s) of yours were appended back; they are at the end of the "
            "file rather than in the pass's sort order."
        )
    parts.append("Then re-run validate_module and compile_module — the sidecar changed.")
    return " ".join(parts)


def _partial_table(ran: Sequence[str], not_asked: Sequence[str]) -> str | None:
    """The sentence saying a table is part-written, or None when every pass ran."""
    if not not_asked:
        return None
    missing = ", ".join(line.split(":", 1)[0] for line in not_asked)
    wrote = ", ".join(ran) if ran else "no pass"
    return (
        f"{len(not_asked)} pass(es) did not run ({missing}; each reason is in "
        f"`passes_not_asked`), so the file holds only what {wrote} wrote: part of the table, "
        "not all of it. Run refresh_sidecar again once that source answers, and it adds the "
        "missing rows."
    )


#: The public roster this module must cover, for the test that pins it. Derived
#: from the registry's recognised fact set and the compiler's derived tables rather
#: than restated: a new derived table then fails our suite instead of being silently
#: unrefreshable. The compiler's half was added when 0.12's `catalog_score_terms.csv`
#: reached neither roster here nor the registry's set, and `refresh_sidecar` called it
#: authored.
REFRESHABLE_ROSTER = frozenset(FACT_CSVS) | {RESOLUTION_CSV} | frozenset(DERIVED_TABLE_MODELS)

#: The one member of that roster with no producer, so its absence from `ROSTER` is
#: a decision rather than an omission. Read through `preferred_spelling` so the
#: 0.6 rename is followed rather than restated.
UNPRODUCED = {SOURCES_CSV, preferred_spelling(SOURCES_CSV)}
