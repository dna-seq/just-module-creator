"""The loci a literature-coverage pass did not ask (F234).

Upstream's LitVar pass is keyed on rsIDs: `module_loci` builds its roster from the rsIDs the
authored tables name, and a row authored by coordinate alone is left out on purpose. Which loci to
ask is upstream's call. What is ours is the count: our tool reported `len(report.loci)` as the
module's loci and wrote "10 of 10 loci were answered" on a module with eleven, so `total_loci -
answered`, the number the docstring tells a reader to trust, read 0 while one locus was never asked.

This reads the same tables upstream read (its `tables_read`, through upstream's own row loader) and
lists every coordinate a row names with no rsID, beside any rsID `resolution.csv` already holds for
it. It asks nothing and writes nothing.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from just_dna_compiler.compiler import load_csv_rows
from just_dna_enricher.litvar import rsid_bearing_tables
from just_dna_format.layout import SidecarCollision, resolve_sidecar
from just_dna_format.resolution import ResolutionRow

RESOLUTION_CSV = "resolution.csv"


@dataclass
class UnaskedLocus:
    """One coordinate the module authors with no rsID, so the pass never asked it."""

    locus: str
    tables: list[str] = field(default_factory=list)
    resolved_rsids: list[str] = field(default_factory=list)


def unasked_loci(spec_dir: Path, tables_read: list[str], asked: set[str]) -> list[UnaskedLocus]:
    """Coordinates named by rows without an rsID, in the rsID-bearing tables the pass read.

    A coordinate whose rsID in `resolution.csv` another row names, and so the pass asked, is not
    listed. Sorted by chromosome text then position, so the answer is stable. A row with neither an
    rsID nor a coordinate (a study naming no variant) names no locus and is not counted.
    """
    found: dict[tuple[str, int], UnaskedLocus] = {}
    for name, model in sorted(rsid_bearing_tables().items()):
        if name not in tables_read:
            continue
        for row in _rows(spec_dir, name, model):
            if (getattr(row, "rsid", None) or "").strip():
                continue
            chrom, start = getattr(row, "chrom", None), getattr(row, "start", None)
            if not chrom or not isinstance(start, int):
                continue
            key = (str(chrom).strip(), start)
            locus = found.setdefault(key, UnaskedLocus(locus=f"{key[0]}:{key[1]}"))
            if name not in locus.tables:
                locus.tables.append(name)
    if found and RESOLUTION_CSV in tables_read:
        for row in _rows(spec_dir, RESOLUTION_CSV, ResolutionRow):
            rsid = (row.rsid or "").strip()
            key = (str(row.chrom or "").strip(), row.start)
            if rsid and key in found and rsid not in found[key].resolved_rsids:
                found[key].resolved_rsids.append(rsid)
    return [found[key] for key in sorted(found) if not set(found[key].resolved_rsids) & asked]


def _rows(spec_dir: Path, name: str, model: type) -> list:
    """The table's rows, or none. Upstream already read it; a table it could not read is not
    in `tables_read`, so a failure here leaves the count where upstream left it."""
    try:
        path = resolve_sidecar(spec_dir, name) or spec_dir / name
    except SidecarCollision:
        return []
    if not path.exists():
        return []
    rows, errors, _ = load_csv_rows(path, model, path.name)
    return [] if errors else list(rows)
