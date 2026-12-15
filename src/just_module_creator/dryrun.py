"""The optional passes of a registry dry run, projected whole.

`registry_check` asks the registry for up to five passes beyond the publish gates. Until
0.48.40 our projection read one of the five blocks that came back and dropped the rest, so
`literature=true` on a module whose every quote was its article's title answered
`verdict: true` with nothing beside it, while the registry's own answer named the three
papers (`F44`, `assets/registry_check_title_quotes`). Everything here reports; none of it
moves the verdict, because the registry's publish runs none of these passes.

Typed against upstream's models on purpose, not read through ``getattr``: a default hides
a field that was renamed or never read, which is the defect this module repairs.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from just_dna_registry.models.api import (
    AcmgCheck,
    EnrichmentReport,
    FrequencyCheck,
    IdentifierCheck,
    LiteratureCheck,
    PgxCheck,
)

#: How many examples a line carries before it only counts the rest.
_EXAMPLES = 5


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
    missed = block.quotes_authored - block.quotes_found - block.quotes_unchecked
    if missed > 0:
        found.append(
            f"{missed} of {block.quotes_authored} quote(s) were not found in their article's text."
        )
    if block.quotes_unchecked:
        unchecked.append(
            f"{block.quotes_unchecked} of {block.quotes_authored} quote(s) could not be checked: "
            "no text that could settle them was retrieved. Not failures, and not passes."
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
    # PGx reports no reason when a module has nothing any of its sources reads.
    if block.warnings or name == "pgx":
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
