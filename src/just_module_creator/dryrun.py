"""A registry dry run's enrichment tier, projected whole: the tier that always runs, and the
optional passes.

`registry_check` asks the registry for up to five passes beyond the publish gates. Until
0.48.40 our projection read one of the five blocks that came back and dropped the rest, so
`literature=true` on a module whose every quote was its article's title answered
`verdict: true` with nothing beside it, while the registry's own answer named the three
papers (`F44`, `assets/registry_check_title_quotes`). None of the optional passes moves the
verdict, because the registry's publish runs none of them.

The tier that always runs had the same gap (`RM154`): an author read "N position(s) did not
resolve" while the registry had said, per rsID, which remedy applied (re-run, check the
strand, author the coordinate). `read_always_run` carries those answers. It adds no blocking
line of its own: what blocks is upstream's `_would_publish` (reference mismatches, withdrawn
rsIDs, and under strict any unresolved key), and the causes explain the unresolved line.

Typed against upstream's models on purpose, not read through ``getattr``: a default hides
a field that was renamed or never read, which is the defect this module repairs.
`tests/test_dryrun.py` holds every field of `EnrichmentReport`, `PlacementSummary`,
`SpellingSummary` and `VrsCoverage` to "read here" or "left out, with the reason".
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from just_dna_registry.config import Settings as RegistryServerSettings
from just_dna_registry.models.api import (
    AcmgCheck,
    AlleleMismatchEntry,
    AnswerUsageEntry,
    ClinSigComparisonSummary,
    EnrichmentReport,
    FrequencyCheck,
    HlaAssignmentSummary,
    IdentifierCheck,
    LaneAgreementCheck,
    LiteratureCheck,
    LitvarCheck,
    PgxCheck,
    PlacementSummary,
    SpeciesLinkReport,
    SpellingSummary,
    VrsCoverage,
)

#: How many examples a line carries before it only counts the rest.
_EXAMPLES = 5

#: The registry's default cap on an ONLINE `/check` (its `enrich_max_variants`), read from the
#: installed server package's settings rather than written here. A deployment may change it, so
#: the sentence that names it says so (RM178).
ONLINE_CHECK_CAP_DEFAULT: int = RegistryServerSettings.model_fields["enrich_max_variants"].default


@dataclass
class PassReading:
    """What the optional passes said: a status each, and the lines an author reads."""

    statuses: dict[str, str] = field(default_factory=dict)
    non_blocking: list[str] = field(default_factory=list)
    unchecked: list[str] = field(default_factory=list)


def _listed(items: Sequence[str], sep: str = ", ") -> str:
    tail = f"{sep}and {len(items) - _EXAMPLES} more" if len(items) > _EXAMPLES else ""
    return sep.join(items[:_EXAMPLES]) + tail


def _literature(block: LiteratureCheck) -> tuple[list[str], list[str]]:
    found: list[str] = []
    unchecked: list[str] = []
    if block.missing_pmids:
        found.append(
            f"{len(block.missing_pmids)} PMID(s) do not exist in PubMed: "
            f"{_listed(block.missing_pmids)}. Do not ship these."
        )
    if block.missing_dois:
        found.append(
            f"{len(block.missing_dois)} DOI(s) did not resolve: {_listed(block.missing_dois)}."
        )
    if block.doi_conflicts:
        found.append(
            f"{len(block.doi_conflicts)} authored DOI(s) disagree with the one on record for their "
            f"PMID, so one of the two names another paper: {_listed(block.doi_conflicts, '; ')}."
        )
    if block.titles_as_quotes:
        found.append(
            f"{len(block.titles_as_quotes)} paper(s) are quoted by their own title (PMID "
            f"{_listed(block.titles_as_quotes)}). A title is always in its own article, so it "
            "witnesses nothing about a claim. Quote the passage that states the finding, or leave "
            "the cell empty."
        )
    # Registry 0.40 (its note's §3): `quotes_found` is out of `quotes_checked`, the quotes a
    # retrieved text settled; the rest of those are definite misses. `fulltext_misses` is another
    # set: rows whose full text was read and lacks a quote that is still unsettled (enricher's
    # `pinned > settled`), so their quotes sit in `quotes_unchecked`, never in that difference.
    # Registry 0.44: where such an article's supplementary files went unread, the quote may be in
    # them, so it is named as unchecked with upstream's reason, not as the claim to look at first.
    # Registry 0.46: `quotes_not_found` names the settled misses, which until then were only a
    # count; those are the claim to look at first, and every `fulltext_misses` row is still open.
    missed = block.quotes_checked - block.quotes_found
    if missed > 0:
        found.append(
            f"{missed} of {block.quotes_checked} quote(s) a retrieved text could settle were not "
            "found in it."
        )
    unread = block.unread_supplements
    unexplained = [pmid for pmid in block.fulltext_misses if pmid not in unread]
    unsettled = [pmid for pmid in block.fulltext_misses if pmid in unread]
    if block.quotes_not_found:
        found.append(
            "The text and every supplementary file were read and lack an authored quote for "
            f"{_listed(block.quotes_not_found)} (a PMID, or a DOI cited alone): look at those "
            "first."
        )
    if unexplained:
        unchecked.append(
            f"The full text lacks the quote for PMID {_listed(unexplained)}, and the registry "
            "leaves it open without naming a file it did not read, so the quote is unchecked, "
            "not missing."
        )
    if unsettled:
        unchecked.append(
            f"The full text lacks the quote for PMID {_listed(unsettled)}, but supplementary files "
            + ("of those articles" if len(unsettled) > 1 else "of that article")
            + " were not read ("
            + "; ".join(f"{pmid}: {', '.join(sorted(unread[pmid]))}" for pmid in unsettled)
            + "), so the quote is unchecked, not missing."
        )
    if block.quotes_unchecked:
        unexamined = (
            f" {block.quotes_unexamined} of them were never looked up: `literature.csv` pins their "
            "citation at another quote count, so re-run `enrich_literature_pass` online to "
            "re-derive it."
            if block.quotes_unexamined
            else ""
        )
        unchecked.append(
            f"{block.quotes_unchecked} of {block.quotes_authored} quote(s) could not be checked: "
            "no text that could settle them was retrieved, or only an abstract, where a miss is "
            f"not a verdict. Not failures, and not passes.{unexamined}"
        )
    # Beside `missing_pmids`: a work cited by DOI alone, or a row cited `pmid=NONE`, is outside
    # every PubMed lookup, so an empty `missing_pmids` says nothing about it.
    if block.citations_without_pmid:
        quoted = (
            f", {block.quotes_without_pmid} of them quoted" if block.quotes_without_pmid else ""
        )
        unchecked.append(
            f"{block.citations_without_pmid} row(s) are cited with `pmid=NONE`{quoted}: no PubMed "
            "lookup reaches them, so `missing_pmids` says nothing about them."
        )
    unasked = sorted(c.doi for c in block.doi_citations if c.exists is None)
    if unasked:
        unchecked.append(
            f"{len(unasked)} work(s) cited by DOI alone were not established: {_listed(unasked)}."
        )
    return found, unchecked


def _frequencies(block: FrequencyCheck) -> tuple[list[str], list[str]]:
    found: list[str] = []
    unchecked: list[str] = []
    # Offline, `missing` is what nothing pinned, not what gnomAD lacks; the pass's own warning
    # says that, so the list is not repeated as an absence.
    if block.missing and not block.skipped_offline:
        found.append(
            f"{len(block.missing)} allele(s) gnomAD was asked about and does not hold: "
            f"{_listed(block.missing)}. A fact about gnomAD, not a defect in the row."
        )
    if block.uncovered:
        unchecked.append(
            f"{len(block.uncovered)} allele(s) gnomAD cannot cover: {_listed(block.uncovered)}."
        )
    # Registry 0.40: an allele gnomAD answered with an error, never in `missing`.
    if block.unanswered:
        unchecked.append(
            f"{len(block.unanswered)} allele(s) gnomAD answered with an error rather than a "
            f"record, so nothing is established about them: {_listed(block.unanswered)}. "
            "Re-run to ask again."
        )
    return found, unchecked


def _identifiers(block: IdentifierCheck) -> tuple[list[str], list[str]]:
    found: list[str] = []
    stale = block.stale_traits + block.stale_genes + block.stale_pgs
    if stale:
        found.append(
            f"{len(stale)} identifier(s) are stale: {_listed(stale, '; ')}. This NEVER moves the "
            "verdict — a publish does not run this pass, so a finding predicts nothing about one."
        )
    if block.gene_loci:
        found.append(
            f"{len(block.gene_loci)} row(s) name a gene on a different chromosome than their own "
            f"variant: {_listed(block.gene_loci, '; ')}. Not a publish gate, and the most likely "
            "sign of a fabricated row: read these."
        )
    unchecked = list(block.unchecked)
    if block.gene_loci_not_checked:
        unchecked.append(
            f"the gene/chromosome comparison did not run: {block.gene_loci_not_checked}"
        )
    return found, unchecked


def _acmg(block: AcmgCheck) -> tuple[list[str], list[str]]:
    found = []
    if block.mismatches:
        found.append(
            f"{len(block.mismatches)} gene(s) carry an `acmg_sf` flag the ACMG list "
            f"{block.list_version or '(version not stated)'} disagrees with: "
            f"{_listed(block.mismatches, '; ')}."
        )
    return found, list(block.unverifiable)


def _pgx(block: PgxCheck) -> tuple[list[str], list[str]]:
    found = []
    if block.conflicts:
        lines = [
            f"{c.gene} {c.allele}: you say {c.authored or 'nothing'}, {c.source} reports "
            f"{c.reported or 'nothing'}"
            for c in block.conflicts
        ]
        found.append(
            f"{len(lines)} allele function(s) disagree with an authority: {_listed(lines, '; ')}."
        )
    return found, list(block.skipped)


def _consulted(block: PgxCheck) -> int:
    """PGx sources that answered. A leg can list a source it routed as `skipped`."""
    return sum(1 for source in block.sources if block.routes.get(source) != "skipped")


def _lane_agreement(block: LaneAgreementCheck) -> tuple[list[str], list[str]]:
    """Registry 0.40's three lane legs (`repeat_bands`, `drug_labels`, `variant_impact`): claims
    against a snapshot. `withheld` is never an absence, and `not_checked` says why nothing was."""
    found = [f"{line}" for line in block.findings]
    unchecked: list[str] = []
    if block.not_checked:
        unchecked.append(f"nothing was compared: {block.not_checked}.")
    if block.withheld_count:
        unchecked.append(
            f"{block.withheld_count} claim(s) had nothing to compare with"
            + (f": {_listed(block.withheld, '; ')}" if block.withheld else "")
            + ". Not an absence."
        )
    # Registry 0.44 (RM658): with `impact_threshold`, which side of it each scored allele is on.
    # A straddling allele is undecided, and only a live, non-commercial run asks the Atlas.
    counts = block.side_counts
    if counts:
        found.append(
            "against the threshold: "
            + ", ".join(f"{counts[side]} {side}" for side in sorted(counts))
            + "."
        )
    straddling = [s.variant for s in block.sides if s.side == "straddles"]
    if counts.get("straddles"):
        unchecked.append(
            f"{counts['straddles']} allele(s) straddle the threshold, undecided"
            + (f": {_listed(straddling)}" if straddling else "")
            + ". Only `offline=false` with `declared_use=\"non_commercial\"` asks the Atlas "
            "to decide them."
        )
    return found, unchecked


def _litvar(block: LitvarCheck) -> tuple[list[str], list[str]]:
    """Registry 0.40: LitVar's papers per locus, by the tier that answered. A count of papers is
    evidence beside a row, never a verdict on it; a locus with none at all is worth reading."""
    found: list[str] = []
    unchecked: list[str] = []
    absent = [locus.rsid for locus in block.loci if locus.tier == "absent"]
    if absent:
        found.append(
            f"{len(absent)} locus/loci have no paper in LitVar at the position or the allele: "
            f"{_listed(absent)}. Evidence to read, not a defect in the row."
        )
    unasked = [locus.rsid for locus in block.loci if locus.tier == "unchecked"]
    if unasked:
        unchecked.append(f"{len(unasked)} locus/loci were not established: {_listed(unasked)}.")
    if block.without_rsid:
        unchecked.append(
            f"{len(block.without_rsid)} locus/loci carry no rsID, which LitVar cannot be asked: "
            f"{_listed(block.without_rsid)}."
        )
    return found, unchecked


@dataclass(frozen=True)
class _Pass:
    read: Callable[[Any], tuple[list[str], list[str]]]
    #: How much the pass compared. Above zero, an outage or a warning beside it is partial.
    compared: Callable[[Any], int]


#: Every optional pass a dry run can be asked for, in the order the registry runs them.
#: `tests/test_dryrun.py` compares the keys with `EnrichmentReport`'s own optional blocks, so a
#: sixth pass upstream fails there rather than being dropped here.
PASSES: Mapping[str, _Pass] = {
    "frequencies": _Pass(_frequencies, lambda b: b.covered),
    "literature": _Pass(_literature, lambda b: b.quotes_authored),
    "identifiers": _Pass(_identifiers, lambda b: b.checked_traits + b.checked_genes),
    "acmg": _Pass(_acmg, lambda b: b.checked),
    "pgx": _Pass(_pgx, _consulted),
    # Registry 0.40's four `/check` legs, off by default like the five above.
    "repeat_bands": _Pass(_lane_agreement, lambda b: b.compared),
    "drug_labels": _Pass(_lane_agreement, lambda b: b.compared),
    "variant_impact": _Pass(_lane_agreement, lambda b: b.compared),
    "litvar": _Pass(_litvar, lambda b: sum(1 for x in b.loci if x.tier != "unchecked")),
}


def _status(name: str, block: Any) -> str:
    if getattr(block, "skipped_offline", False):
        return "skipped_offline"
    skipped = getattr(block, "skipped", [])
    compared = PASSES[name].compared(block) > 0
    short = bool(block.unreachable or block.retired or skipped or block.warnings)
    if compared:
        return "partial" if short else "ran"
    if block.unreachable:
        return "unreachable"
    if block.retired:
        return "retired"
    if skipped:
        return "skipped"
    # PGx reports no reason when a module has nothing any of its sources reads; a lane leg
    # that compared nothing says why as `not_checked`.
    if block.warnings or name == "pgx" or getattr(block, "not_checked", None):
        return "could_not_run"
    return "ran"


def read_passes(enrichment: EnrichmentReport | None, requested: Iterable[str]) -> PassReading:
    """Project every optional pass, and say of each whether it was asked and whether it ran.

    ``requested`` is what the caller asked for: the report alone cannot tell a pass nobody
    asked for from one that was asked for and never reached, and the second is not a pass.
    """
    wanted = set(requested)
    out = PassReading()
    for name, spec in PASSES.items():
        block = getattr(enrichment, name) if enrichment is not None else None
        if block is None:
            out.statuses[name] = "no_answer" if name in wanted else "not_requested"
            if name in wanted:
                out.unchecked.append(f"{name}: asked for, and the dry run returned nothing for it.")
            continue
        out.statuses[name] = _status(name, block)
        found, unchecked = spec.read(block)
        out.non_blocking += [f"{name}: {line}" for line in found]
        # The pass's own sentence says why it fell short; a bare list of sources is the fallback.
        unchecked = unchecked + list(block.warnings)
        if not block.warnings:
            if block.unreachable:
                unchecked.append(f"no answer from {_listed(block.unreachable)}. Re-run.")
            if block.retired:
                unchecked.append(
                    f"{_listed(block.retired)} retired its endpoint; a re-run will not help."
                )
        out.unchecked += [f"{name}: {line}" for line in unchecked]
    return out


# --------------------------------------------------------------------------- #
# The tier that always runs
# --------------------------------------------------------------------------- #

#: `EnrichmentReport` fields `read_always_run` reads. The optional passes are `PASSES`.
ALWAYS_RUN_READ: frozenset[str] = frozenset(
    {
        "unresolved",
        "unreachable_rsids",
        "unanchored_rsids",
        "non_nucleotide_rsids",
        "allele_mismatches",
        "reference_rejected_loci",
        "placement",
        "spelling",
        "ref_mismatches",
        "clin_sig_conflicts",
        "clin_sig_not_checked",
        "stale_rsids",
        "rsid_warnings",
        "par_twins_dropped",
        "vrs",
        "notes",
        "clin_sig_comparison",
        "hla_assignment",
        "answer_usage",
        "declined",
        "species_link",
        "spellable_deletions",
        "spellable_deletions_not_checked",
        "subjects",
        "withheld_rsids",
        "partially_withheld_rsids",
    }
)

#: `EnrichmentReport` fields left out, each with the reason.
ALWAYS_RUN_LEFT_OUT: Mapping[str, str] = {
    "mode": "the enricher's own mode; the grading an author reads is `strict`, from the "
    "validation half",
    "offline": "never a line of its own: it decides how `unreachable_rsids` reads, since offline "
    "that list is what the snapshot could not place and only an online re-run asks (RM170)",
    "sources": "the lanes the tier read, not a finding; `registry_url` names who answered",
}

#: The `withheld_rsids` reasons a re-run may clear, in the registry's own words for the field
#: ("worth a re-run; the others are answers"). A reason it adds later reads as an answer.
RERUN_REASONS: frozenset[str] = frozenset({"ref_unreadable", "unanchored"})

#: `PlacementSummary` fields read, and those left out with the reason.
PLACEMENT_READ: frozenset[str] = frozenset(
    {
        "witnesses",
        "placed",
        "contested",
        "withheld",
        "undecided",
        "single_witness",
        "not_asked",
        "not_checked",
    }
)
PLACEMENT_LEFT_OUT: Mapping[str, str] = {
    "compared": "a count of rsIDs a second authority also placed; the lines name what was not "
    "compared (`single_witness`), which is the actionable half",
    "notes": "upstream's sentences restating the same classes, one per class",
}

#: `SpellingSummary` fields read, and those left out with the reason.
SPELLING_READ: frozenset[str] = frozenset({"checked", "unknown", "findings"})
SPELLING_LEFT_OUT: Mapping[str, str] = {
    "respelled": "fills the registry's own run wrote left-aligned, not authored coordinates; a "
    "local `enrich_module` writes the same fills",
}

#: `VrsCoverage` fields read. None is left out.
VRS_READ: frozenset[str] = frozenset({"alleles", "identified", "complete", "unmintable_reasons"})


@dataclass
class AlwaysRunReading:
    """What the always-run tier said, sorted by what the registry does with it."""

    blocking: list[str] = field(default_factory=list)
    non_blocking: list[str] = field(default_factory=list)
    unchecked: list[str] = field(default_factory=list)
    #: rsIDs whose failure a re-run may clear: unreachable, or an anchor base not read.
    rerun: list[str] = field(default_factory=list)
    #: Cause -> the rsIDs or loci the registry named for it. Each is in `unresolved`.
    causes: dict[str, list[str]] = field(default_factory=dict)
    #: Something a re-run repeats blocks the publish (so "re-run" is not the whole answer).
    settled: bool = False
    #: The check ran offline, so only an online re-run can ask about the unreachable rsIDs.
    rerun_online: bool = False


def _mismatch(entry: AlleleMismatchEntry) -> str:
    offered = "/".join(entry.offered) or "nothing"
    return f"{entry.rsid} (genotype {entry.genotype}; the source offers {offered})"


def _causes(e: EnrichmentReport) -> list[tuple[str, list[str], str]]:
    """Why a key the sources answered was withheld, each with upstream's remedy.

    The cases and their remedies are the registry's own (`services.enrich.unresolved_hint`,
    which only the publish path prints): only `unanchored` is transient, so none of the
    others may say re-run.
    """
    flipped = [m for m in e.allele_mismatches if m.strand_flip]
    other = [m for m in e.allele_mismatches if not m.strand_flip]
    withheld = e.placement.withheld if e.placement is not None else []
    return [
        (
            "allele_mismatch_other_strand",
            [_mismatch(m) for m in flipped],
            "the source has the rsID, and the genotype fits only on the other strand. Write it "
            "on the reference's strand",
        ),
        (
            # `strand_flip` false is *not established*, never "established otherwise".
            "allele_mismatch",
            [_mismatch(m) for m in other],
            "the source has the rsID, at alleles the authored genotype cannot sit on. Check the "
            "genotype against the alleles it offers",
        ),
        (
            "placement_withheld",
            list(withheld),
            "two authorities place the indel as different events, so neither placement was "
            "written. A re-run asks the same sources; author chrom/start for the event you mean",
        ),
        (
            "non_nucleotide",
            list(e.non_nucleotide_rsids),
            "every allele the sources give is not a base: dbSNP records no variation there. "
            "Check the rsID, or author the coordinate",
        ),
        (
            "reference_rejected",
            list(e.reference_rejected_loci),
            "the reference shows the indel at that locus is a different event of the same size "
            "from the authored genotype. Check the genotype's spelling against the locus",
        ),
        *(
            (
                f"species_withheld_{reason}",
                list(rsids),
                f"Ensembl's own species answered and gave no usable position (`{reason}`). A "
                "re-run asks the same source. Check the rsID against the module's assembly, and "
                "delete a `resolution.csv` row that still places it before enriching again",
            )
            for reason, rsids in sorted(e.withheld_rsids.items())
            if reason not in RERUN_REASONS
        ),
    ]


def _species_withheld(e: EnrichmentReport, out: AlwaysRunReading) -> None:
    """Registry 0.46 (enricher RM731): an animal module's rsIDs Ensembl gave no usable position.

    The settled reasons are in `_causes`, beside `unresolved`. Here are the ones a re-run may
    clear, and the partial half, which is about rsIDs that DID resolve and so is said even when
    nothing is unresolved.
    """
    for reason in sorted(RERUN_REASONS & set(e.withheld_rsids)):
        # `unanchored_rsids` has its own line; the same rsID is not said twice.
        rsids = [r for r in e.withheld_rsids[reason] if r not in e.unanchored_rsids]
        if rsids:
            out.causes[f"species_withheld_{reason}"] = rsids
            out.rerun += [r for r in rsids if r not in out.rerun]
            out.unchecked.append(
                f"unresolved: {len(rsids)} ({_listed(rsids)}): the reference could not be read "
                f"there (`{reason}`), so no locus was written. Re-run once before changing "
                "anything."
            )
    partial = {reason: rsids for reason, rsids in e.partially_withheld_rsids.items() if rsids}
    if partial:
        out.non_blocking.append(
            "some rsIDs were placed while another position of theirs was left out: "
            + "; ".join(f"{reason} ({_listed(rsids)})" for reason, rsids in sorted(partial.items()))
            + ". They are not in `unresolved`; check the position written is the one you mean."
        )


def _placement(block: PlacementSummary, out: AlwaysRunReading) -> None:
    contested = [r for r in block.contested if r not in set(block.withheld)]
    if contested:
        out.non_blocking.append(
            f"placement: {len(contested)} rsID(s) have a placement two authorities disagree on, "
            f"and another placement of theirs was written: {_listed(contested)}. Read which source "
            "is right before trusting the locus."
        )
    if block.undecided:
        out.unchecked.append(
            f"placement: {len(block.undecided)} rsID(s) have a respelling nothing could settle: "
            f"{_listed(block.undecided)}."
        )
    if block.not_asked:
        out.unchecked.append(
            f"placement: a second authority due to be asked about {len(block.not_asked)} rsID(s) "
            f"did not answer: {_listed(block.not_asked)}. Re-run to compare them."
        )
    # `nothing_to_check` is upstream's honest non-answer (the module has no rsID to place;
    # `just_dna_enricher.verdict`), not a comparison that fell short.
    if block.not_checked and block.not_checked != "nothing_to_check":
        out.unchecked.append(f"placement: the comparison did not run: {block.not_checked}")
    elif block.placed and not block.witnesses:
        out.unchecked.append(
            f"placement: no second authority was loaded or asked, so none of the {block.placed} "
            "placement(s) was compared."
        )
    elif block.single_witness:
        out.unchecked.append(
            f"placement: {len(block.single_witness)} of {block.placed} placed rsID(s) had no "
            f"independent second authority, so agreement was not tested: "
            f"{_listed(block.single_witness)}."
        )


def _spelling(block: SpellingSummary, out: AlwaysRunReading) -> None:
    if block.findings:
        out.non_blocking.append(
            f"spelling: {len(block.findings)} of {block.checked} authored coordinate(s) differ "
            f"from their leftmost spelling: {_listed(block.findings, '; ')}."
        )
    if block.unknown:
        out.unchecked.append(
            f"spelling: {block.unknown} of {block.checked} authored coordinate(s) the reference "
            "could not settle."
        )


def _vrs(block: VrsCoverage, out: AlwaysRunReading) -> None:
    # `complete` is None when there are no alleles: complete out of zero is vacuous, not False.
    if block.complete is not False:
        return
    reasons = "; ".join(
        f"{reason} ({count})" for reason, count in sorted(block.unmintable_reasons.items())
    )
    out.non_blocking.append(
        f"vrs: {block.alleles - block.identified} of {block.alleles} allele(s) got no VRS id"
        + (f": {reasons}" if reasons else "")
        + ". Never blocks; a reason that names the registry's own reference is its limit, not "
        "your row's."
    )


def _species(e: EnrichmentReport, out: AlwaysRunReading) -> None:
    """Registry 0.44 (format 0.14, RM667/RM683): what a module about another organism was not
    asked, what Ensembl's own species answered, in the registry's terms. `declined` comes first:
    beside it every empty list above means *not checked*, never *nothing found*."""
    if e.declined is not None:
        d = e.declined
        out.unchecked.insert(
            0,
            f"species: the module states taxon {d.species}, which {d.source} do not cover, so "
            f"{d.pass_name} asked none of them: every empty finding of theirs here means not "
            "checked, not nothing found"
            + (
                ", positions excepted where Ensembl's own species was asked."
                if e.species_link is not None and e.species_link.outcome == "asked"
                else "."
            ),
        )
    if e.species_link is None:
        return
    answered, sentence = species_link_sentence(e.species_link, "Re-run with `offline=false`.")
    (out.non_blocking if answered else out.unchecked).append(sentence)
    out.rerun_online = out.rerun_online or e.species_link.outcome == "not_asked"


def species_link_sentence(link: SpeciesLinkReport, online_rerun: str) -> tuple[bool, str]:
    """Whether Ensembl's own species answered, and the sentence that says what it did.

    Shared by `registry_check` and `remote_derive`, which differ only in how a run is asked to go
    online (`online_rerun`). An outcome a later registry adds reads as not asked, never answered.
    """
    where = f"Ensembl's {link.species} on {link.genome_build}"
    if link.outcome == "asked":
        return True, (
            f"species: the module's rsIDs were looked up at {where}. A position found this way "
            "is not applied: the compiler reads no resolution table outside GRCh38, so author "
            "chrom/start/ref/alts in variants.csv from it, as a logged edit."
        )
    if link.outcome == "other_build":
        return False, (
            f"species: Ensembl serves {link.species} on {link.served or 'another assembly'}, not "
            f"{link.genome_build}, so nothing was asked and nothing lifted over. Author the "
            "positions on the module's own assembly."
        )
    if link.outcome == "not_asked":
        return False, (
            f"species: {where} was not asked: the run was offline and no snapshot covers an "
            f"animal. {online_rerun}"
        )
    if link.outcome == "unreachable":
        return False, f"species: {where} did not answer. Re-run."
    return False, f"species: {where}: `{link.outcome}`, read here as not asked."


def _spellable_deletions(e: EnrichmentReport, out: AlwaysRunReading) -> None:
    """Registry 0.44 (RM656): a symbolic deletion a VCF states as plain alleles never matches."""
    if e.spellable_deletions:
        spelled = [
            f"{d.chrom}:{d.start} {d.token} = {d.ref}>{d.alt}" for d in e.spellable_deletions
        ]
        out.non_blocking.append(
            f"{len(spelled)} symbolic deletion(s) the reference can spell as plain alleles, which "
            f"a sample's VCF states and the symbol does not match: {_listed(spelled, '; ')}. "
            "Check the position is the anchor base, then author the alleles; nothing is "
            "rewritten."
        )
    if e.spellable_deletions_not_checked:
        out.unchecked.append(
            "symbolic deletions: "
            + ("the list above is partial: " if e.spellable_deletions else "not all were checked: ")
            + e.spellable_deletions_not_checked
        )


#: The causes a re-run may clear (`read_always_run` puts them in `rerun`). Every other cause is
#: an answer the same sources give again.
TRANSIENT_CAUSES: frozenset[str] = frozenset(
    {"unreachable", "unanchored", *(f"species_withheld_{reason}" for reason in RERUN_REASONS)}
)

#: The compiler's strict refusal of rows left with no position
#: (`just_dna_compiler.compiler.resolution_step.unplaced_refusal`), which upstream gives no code,
#: so it is matched on its wording. One anchor for both readers of it: `compile_module`'s
#: next step (F171, `tools/authoring.py`) and `registry_check`'s line beside it (F284).
#: `tests/test_pipeline.py` drives the real compiler to produce it and `tests/test_dryrun.py`
#: builds it with that function, so a rewording upstream fails there.
UNPLACED_REFUSAL = "unresolved genomic positions after resolution"


def cache_remedy_misapplied(
    errors: Sequence[str], causes: Mapping[str, Sequence[str]]
) -> str | None:
    """F284: the strict refusal's remedy, said not to apply where the registry gave the cause.

    The compiler's sentence names every unplaced row. In 0.11 it offered two cures, a complete
    Ensembl reference or a compile without strict; since 0.12 (RM584) it words a remedy per
    table state and calls the non-strict compile an author's choice, not a fix. It still cannot
    see what the registry's sources answered, so this line quotes neither wording: it names the
    rows a source answered and says what does not cure them, which holds under both.
    For a row under an answered cause (an allele mismatch, a withheld placement, a rejected
    reference) neither cures it: no tool here injects a cache (`compile_pinned` pins it off),
    the registry compiles strict at publish whatever the dry run asked, and the sources gave
    their answer. Upstream's sentence stays verbatim in `errors`; this line sits beside it.
    """
    if not any(UNPLACED_REFUSAL in e for e in errors):
        return None
    named = sorted(
        {
            item.split(" ", 1)[0]
            for key, items in causes.items()
            if key not in TRANSIENT_CAUSES
            for item in items
        }
    )
    if not named:
        return None
    return (
        f"An Ensembl cache or a compile without strict, whatever `errors` suggests, does not "
        f"cure {len(named)} of those rows: {_listed(named)}. The sources answered them, and "
        "the `unresolved:` lines say why; no tool here injects a "
        "cache, and the registry compiles with strict at publish. Fix those rows in the spec as "
        "the `unresolved:` lines say."
    )


def _history_answered(live_asked: bool | None, replayed: bool | None = None) -> str:
    """Registry 0.40: `false` is dbSNP's history answering while dbSNP was out, so the state
    may be older than dbSNP's; `null` (no live batch asked) and `true` add nothing.

    Registry 0.44: `replayed: true` is the server's stored answer from an earlier run, kept under
    the dbSNP build NCBI reported this time; `false` (asked now) and `null` (cannot be said) add
    nothing, since an unknown is not a claim either way."""
    said = ", from dbSNP's history while dbSNP was out" if live_asked is False else ""
    if replayed is True:
        said += ", a stored answer replayed for the dbSNP build in force"
    return said


def _clin_sig_comparison(c: ClinSigComparisonSummary | None, out: AlwaysRunReading) -> None:
    """Registry 0.40: what the clin_sig cross-check compared, beside the conflicts it found.

    Null means it did not run, which `clin_sig_not_checked` says. The values it never asked
    reach `notes` as the registry's own "partial" sentence, so they are not said twice here; the
    ones ClinVar holds no record for are said nowhere else, and an empty conflict list over them
    is a comparison with nothing, never agreement.
    """
    if c is None:
        return
    if c.no_record:
        out.unchecked.append(
            f"{c.no_record} authored clin_sig value(s) were put to ClinVar, which holds no record "
            "at their coordinates: nothing was compared for them, so no conflict is not agreement."
        )


def _hla_assignment(h: HlaAssignmentSummary | None, out: AlwaysRunReading) -> None:
    """Registry 0.40: whether the module's HLA allele names are ones IPD-IMGT/HLA assigns.

    Null when the module authors no HLA allele name. `findings: null` means nothing was
    compared (`skipped` says why), never none found.
    """
    if h is None:
        return
    if h.findings is None:
        why = h.skipped or "no reason given"
        operator = (
            " Only the instance's operator can build the allele lists."
            if h.skipped == "no_reference"
            else ""
        )
        out.unchecked.append(
            f"the HLA allele-name check compared none of {h.subjects} name(s) ({why}).{operator} "
            f"{h.detail}".rstrip()
        )
        return
    if h.findings:
        against = f" {h.release}" if h.release else ""
        out.non_blocking.append(
            f"{h.findings} of {h.subjects} HLA allele name(s) are deleted or never assigned in "
            f"IPD-IMGT/HLA{against}: {h.detail}"
        )


def _answer_usage(usage: Sequence[AnswerUsageEntry], out: AlwaysRunReading) -> None:
    """Registry 0.40: which subjects came from the instance's stored answers, per source.

    Said only where some did: a stored answer is as old as its release, so a check answered
    from one says what that release said, not what the source says today.
    """
    stored = [u for u in usage if u.stored]
    if not stored:
        return
    each = [
        f"{u.source} {u.release or '(release not stated)'}: {u.stored} stored, {u.live} live"
        for u in sorted(stored, key=lambda u: (u.source, u.release or ""))
    ]
    out.non_blocking.append(
        "some subjects were answered from the registry's stored answers rather than asked live "
        f"({_listed(each, '; ')}); a stored answer is as old as its release."
    )


def read_always_run(e: EnrichmentReport, *, strict: bool) -> AlwaysRunReading:
    """Project the tier every `registry_check` runs, whatever passes were asked for.

    Under strict each unresolved key blocks a publish, so the causes go beside the unresolved
    line in `blocking`; otherwise in `non_blocking`. Transient causes go to `unchecked` and
    `rerun`, because an answer nobody got is not an answer.
    """
    out = AlwaysRunReading()
    if e.ref_mismatches:
        examples = [f"{m.variant_key} {m.claimed}>{m.actual}" for m in e.ref_mismatches]
        out.blocking.append(
            f"{len(e.ref_mismatches)} authored reference allele(s) disagree with the genome — this "
            f"blocks in both modes: {_listed(examples)}."
        )
        out.settled = True
    fatal = [s for s in e.stale_rsids if s.fatal]
    if fatal:
        out.blocking.append(
            f"{len(fatal)} rsID(s) have been withdrawn — this blocks in both modes: "
            f"{_listed([s.rsid for s in fatal])}."
        )
        out.settled = True
    moved = [
        f"{s.rsid} is {s.state}"
        + (f" (now {s.current})" if s.current else "")
        + _history_answered(s.live_asked, s.replayed)
        for s in e.stale_rsids
        if not s.fatal and s.state != "live"
    ]
    if moved:
        out.non_blocking.append(
            f"{len(moved)} rsID(s) are no longer current: {_listed(moved, '; ')}. Not a publish "
            "gate; the current rsID is the one other sources will name."
        )
    # 0.39 (format 0.12, RM546): a withdrawn rsID that a resolution row still places warns in
    # both modes instead of refusing, and lands here rather than in `stale_rsids`. Upstream's
    # own words carry the reason, so they are passed through, never re-worded.
    if e.rsid_warnings:
        warned = [
            f"{w.rsid} ({w.state}{_history_answered(w.live_asked, w.replayed)}): {w.warning}"
            for w in e.rsid_warnings
        ]
        out.non_blocking.append(
            f"{len(warned)} rsID(s) drew a currency warning that does not refuse: "
            f"{_listed(warned, '; ')}."
        )

    answered = [(key, items, advice) for key, items, advice in _causes(e) if items]
    unresolved_list = out.blocking if strict and e.unresolved else out.non_blocking
    if e.unresolved:
        why = (
            " The lines beginning `unresolved:` say why, where the registry said."
            if (answered or e.unanchored_rsids or e.unreachable_rsids)
            else ""
        )
        if strict:
            out.blocking.append(
                f"{len(e.unresolved)} position(s) did not resolve, which blocks under strict.{why}"
            )
        else:
            out.non_blocking.append(
                f"{len(e.unresolved)} position(s) did not resolve — not blocking here, but the "
                f"registry compiles with strict, so it will block a real publish.{why}"
            )
    # Registry 0.45 (enricher RM686): how many variants the run considered. Zero beside an empty
    # `unresolved` means nothing needed a position, never that every one was found; null is
    # not counted, and says nothing.
    if e.subjects == 0 and not e.unresolved:
        out.non_blocking.append(
            "The always-run tier considered no variant (`subjects: 0`), so its empty "
            "`unresolved` means nothing needed a position, not that every one was found."
        )
    for key, items, advice in answered:
        out.causes[key] = items
        unresolved_list.append(f"unresolved: {len(items)} ({_listed(items, '; ')}): {advice}.")
    if answered and strict and e.unresolved:
        out.settled = True

    if e.unreachable_rsids and e.offline:
        # Offline, upstream folds the rsIDs an unreadable Ensembl lane (or a ClinVar-only batch)
        # left unplaced into this list (`snapshot_unreachable`, enricher 0.12): no live service was
        # asked, so the same call offline gives the same answer (registry V1, RM170).
        out.causes["unreachable"] = list(e.unreachable_rsids)
        out.rerun_online = True
        out.unchecked.append(
            f"{len(e.unreachable_rsids)} rsID(s) could not be ASKED about — the check ran "
            "offline and the registry's snapshot could not place them (an unreadable Ensembl "
            "lane, or a batch only ClinVar answered), so their absence is unchecked rather than "
            "established. An offline re-run gives the same answer: re-run with `offline=false`, "
            "and look for an `unreadable` lane in `registry_caches`, which the registry's "
            "operator repairs. An online check is refused (HTTP 422) over the instance's "
            f"`enrich_max_variants` subjects ({ONLINE_CHECK_CAP_DEFAULT} unless its operator "
            "changed it); over that, these stay unchecked until the lane is repaired."
        )
    elif e.unreachable_rsids:
        out.causes["unreachable"] = list(e.unreachable_rsids)
        out.unchecked.append(
            f"{len(e.unreachable_rsids)} rsID(s) could not be ASKED about — live Ensembl did not "
            "answer, so their absence is unchecked rather than established. Re-run before "
            "treating a false verdict as something to fix in the spec."
        )
    if e.unanchored_rsids:
        out.causes["unanchored"] = list(e.unanchored_rsids)
        out.unchecked.append(
            f"unresolved: {len(e.unanchored_rsids)} ({_listed(e.unanchored_rsids)}): the sequence "
            "service did not return the indel's anchor base, so no locus was written. Re-run once "
            "before changing anything: this one is transient."
        )
    out.rerun = list(dict.fromkeys([*e.unreachable_rsids, *e.unanchored_rsids]))
    _species_withheld(e, out)

    if e.clin_sig_not_checked:
        out.unchecked.append(
            f"the ClinVar clin_sig cross-check did not run: {e.clin_sig_not_checked}"
        )
    if e.clin_sig_conflicts:
        of = (
            f" (of {e.clin_sig_comparison.compared} compared)"
            if e.clin_sig_comparison is not None
            else ""
        )
        out.non_blocking.append(
            f"{len(e.clin_sig_conflicts)} clin_sig call(s){of} disagree with ClinVar — never "
            "blocking, and worth reading: the compiler leaves your row alone."
        )
    _clin_sig_comparison(e.clin_sig_comparison, out)
    _hla_assignment(e.hla_assignment, out)
    _answer_usage(e.answer_usage, out)
    if e.par_twins_dropped:
        out.non_blocking.append(
            f"{len(e.par_twins_dropped)} pseudoautosomal spelling(s) were recorded once on X and "
            f"their Y twin dropped: {_listed(e.par_twins_dropped)}."
        )
    if e.placement is not None:
        _placement(e.placement, out)
    if e.spelling is not None:
        _spelling(e.spelling, out)
    _vrs(e.vrs, out)
    _spellable_deletions(e, out)
    _species(e, out)
    out.unchecked += [str(note) for note in e.notes]
    return out
