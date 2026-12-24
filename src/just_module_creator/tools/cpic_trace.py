"""The trace a CPIC draft leaves of the defining positions it did not draft (RM184, issue #19).

CPIC gives some star-allele positions as a value `haplotypes.csv` cannot hold: an IUPAC ambiguity
code (`R`, "A or G"), or a notation the drafter could not spell this run. Upstream's drafter skips
each and says so in one aggregated warning per reason, three examples deep. Once the draft is
written, the module keeps no record of what it left out, so a later reader cannot tell a position
CPIC gave as "either base" from one CPIC never listed, and a matcher that reads an absent position
as the reference base reads the opposite of what CPIC says there (compiler S259, answered as RM669:
an optional table of open positions, written by the drafter itself; until it ships, this trace).

**Read from the source the draft used, at no extra request.** `draft_gene` takes `client=`; the
tool opens the client the way upstream picks one (a built snapshot first, else the live API when
online), wraps it so the defining variants it hands the drafter are kept, and closes it. Where
upstream would warn or refuse instead (an unreadable snapshot, offline with none), no client is
passed, upstream says why itself, and the trace is null: not read, never "nothing dropped".

**Dropped is measured, not classified.** A defining variant counts as drafted when the module
holds a `haplotypes.csv` row for its haplotype at its rsID, or at its position or the base before
it (a spelled insertion or deletion is anchored there). The written file is read after the draft;
a dry run, which writes nothing, is read against the rows its outcomes would add. So a notation
row the drafter spelled is not reported, and one it withheld this run (no reference to spell it
with) is, with its reason, until a run that can spell it writes it.
"""

from __future__ import annotations

import csv
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

from just_dna_enricher.cpic import (
    CpicClient,
    CpicDefiningVariant,
    CpicSnapshotClient,
    unusable_allele_reason,
)
from just_dna_enricher.cpic_notation import draft_name
from just_dna_enricher.lane_io import LaneInspectionError
from just_dna_enricher.locations import resolve_cpic_reference

from just_module_creator import overrides
from just_module_creator.models import DroppedPosition
from just_module_creator.tools.provenance import AUTHORING_LOG, append_move

#: The log line's verb. A reader greps for it; the dedupe below compares what follows the stamp.
LOG_VERB = "cpic-not-drafted"


class RecordingClient:
    """A CPIC client that keeps the defining variants it hands the drafter, and nothing else.

    Every other attribute is the wrapped client's, so the draft runs exactly as it would.
    """

    def __init__(self, inner: CpicClient | CpicSnapshotClient) -> None:
        self._inner = inner
        self.defining: list[CpicDefiningVariant] | None = None

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)

    def defining_variants(self, gene: str) -> tuple[list[CpicDefiningVariant], list[str]]:
        variants, warnings = self._inner.defining_variants(gene)
        self.defining = list(variants)
        return variants, warnings

    def close(self) -> None:
        self._inner.close()


def open_client(*, offline: bool) -> RecordingClient | None:
    """The client upstream's `draft_gene` would open, wrapped; None where upstream says why itself.

    An unreadable snapshot (upstream warns, then falls back or refuses) and offline with no
    snapshot (upstream refuses) both answer None, so those words stay upstream's.
    """
    try:
        reference = resolve_cpic_reference(None)
    except LaneInspectionError:
        return None
    if reference is not None:
        return RecordingClient(CpicSnapshotClient(reference))
    if offline:
        return None
    return RecordingClient(CpicClient())


def _csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _outcome_keys(result: Any, csv_name: str) -> list[tuple]:
    """The keys a draft added to one table (rows a dry run would add, too)."""
    keys: list[tuple] = []
    for report in getattr(result, "reports", None) or []:
        if getattr(report, "csv_name", None) != csv_name:
            continue
        keys.extend(o.key for o in report.added if isinstance(o.key, tuple))
    return keys


def _position(text: str | None) -> int | None:
    """A position from a `start` cell, or from a key's `chrom:start:ref` locus."""
    if not text:
        return None
    parts = str(text).split(":")
    candidate = parts[1] if len(parts) >= 2 else parts[0]
    return int(candidate) if candidate.isdigit() else None


def dropped_positions(
    spec_dir: Path, gene: str, defining: Sequence[CpicDefiningVariant], result: Any
) -> list[DroppedPosition]:
    """Defining positions of the alleles this module holds that no haplotype row carries."""
    haplotype_rows = _csv_rows(spec_dir / "haplotypes.csv")
    held_at: dict[str, set[str]] = {}
    for row in haplotype_rows:
        if (row.get("gene") or gene) != gene:
            continue
        name = row.get("haplotype_name") or ""
        spots = held_at.setdefault(name, set())
        if row.get("rsid"):
            spots.add(row["rsid"])
        if (pos := _position(row.get("start"))) is not None:
            spots.add(str(pos))
    for key in _outcome_keys(result, "haplotypes.csv"):
        # (haplotype_name, rsid or `chrom:start:ref`, allele), as the drafter keys it.
        if len(key) < 2:
            continue
        spots = held_at.setdefault(str(key[0]), set())
        spots.add(str(key[1]))
        if (pos := _position(str(key[1]))) is not None:
            spots.add(str(pos))
    alleles = {
        row.get("allele") or ""
        for row in _csv_rows(spec_dir / "allele_function.csv")
        if (row.get("gene") or gene) == gene
    } | {str(k[1]) for k in _outcome_keys(result, "allele_function.csv") if len(k) >= 2}
    held_names = set(held_at) | alleles

    out: list[DroppedPosition] = []
    for variant in defining:
        name = draft_name(variant.allele) or variant.allele
        if name not in held_names:
            continue  # an allele this module does not hold (`alleles` left it out)
        spots = held_at.get(name, set())
        at_rsid = bool(variant.rsid) and variant.rsid in spots
        at_start = variant.start is not None and (
            str(variant.start) in spots or str(variant.start - 1) in spots
        )
        if at_rsid or at_start:
            continue
        value = variant.variant_allele or ""
        out.append(
            DroppedPosition(
                gene=variant.gene or gene,
                haplotype=name,
                rsid=variant.rsid,
                chrom=variant.chrom,
                start=variant.start,
                cpic_allele=value or None,
                reason=unusable_allele_reason(value) if value else None,
            )
        )
    return sorted(
        out, key=lambda d: (d.haplotype, d.start or 0, d.rsid or "", d.cpic_allele or "")
    )


def _line_body(position: DroppedPosition) -> str:
    where = position.rsid or f"{position.chrom}:{position.start}"
    return (
        f"{LOG_VERB} {position.gene} {position.haplotype} {where} "
        f"cpic_allele={position.cpic_allele or '-'} reason={position.reason or 'unclassified'}"
    )


def log_dropped(spec_dir: Path, positions: Iterable[DroppedPosition]) -> tuple[int, int]:
    """Append one line per position not already on file; (appended, already there).

    The draft is additive and re-run often, and the log publishes, so a position already logged
    (the same text after the stamp) is not written again. The log travels with the module, so
    the one read here may hold bytes another machine wrote: they are replaced, as `logscan` reads
    them, and only our own lines need to match (F325).
    """
    log_path = spec_dir / AUTHORING_LOG
    on_file: set[str] = set()
    if log_path.is_file():
        for line in log_path.read_text(encoding="utf-8", errors="replace").splitlines():
            stamp, _, body = line.partition(" ")
            if body.startswith(LOG_VERB):
                on_file.add(body)
    appended = already = 0
    stamp = overrides.utc_now()
    for position in positions:
        body = _line_body(position)
        if body in on_file:
            already += 1
            continue
        append_move(spec_dir, f"{stamp} {body}")
        on_file.add(body)
        appended += 1
    return appended, already
