"""What a `prune_rows` keep value names, and what a trim leaves uncited (F231, F232).

A drafted `variants.csv` carries two key shapes in one file: rsID rows with no position, and
positional rows with no rsID, because the drafter writes a multi-allelic or indel variant by its
full coordinate (RM449). Matching one column cannot name both, so a keep value is matched against a
row's **variant identity**: its rsID, `chrom:start:ref`, `chrom:start:ref:alts`, and its
`variant_key` (stamped, or derived as upstream derives it). The key spellings are upstream's
(`coordinate_key`, `derive_variant_key`, `position_key`); nothing here invents a format.

**A value that reaches several alleles is refused, never resolved.** `17:43124027:A` names five
alleles of a ClinVar BRCA1 draft; keeping all five, or picking one, would be the tool deciding which
variant the author meant. The refusal lists the alleles so the author names one.
"""

from __future__ import annotations

import csv
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from just_dna_compiler.compiler.subjects import MODULE_LOCUS_TABLES, position_key
from just_dna_format.base import IDENTITY_FIELDS, coordinate_key
from just_dna_format.spec import derive_variant_key

#: What `PruneResult.key_column` and the published log say was matched, in identity mode.
IDENTITY_LABEL = "variant identity"

STUDIES = "studies.csv"

# `chrom:start:ref:alts` as `coordinate_key` writes it. A VRS id (`ga4gh:VA.…`) never matches: its
# second segment is not a number.
_ALLELE_KEY = re.compile(r"^([^:\s]+):(\d+):([A-Za-z]*):([A-Za-z,]+)$")


def _cell(row: Mapping[str, str | None], name: str) -> str:
    return (row.get(name) or "").strip()


def _start(row: Mapping[str, str | None]) -> int | None:
    text = _cell(row, "start")
    return int(text) if text.isdigit() else None


def _alts(row: Mapping[str, str | None]) -> str | None:
    parts = sorted(a.strip() for a in _cell(row, "alts").split(",") if a.strip())
    return ",".join(parts) or None


def identity_mode(header: Iterable[str]) -> bool:
    """Whether a table carries a variant identity: an `rsid` column, or `chrom` and `start`."""
    columns = set(header) & set(IDENTITY_FIELDS)
    return "rsid" in columns or {"chrom", "start"} <= columns


def identities(row: Mapping[str, str | None]) -> frozenset[str]:
    """Every spelling a keep value may use to name this row. Empty for a row naming no variant."""
    rsid = _cell(row, "rsid") or None
    chrom = _cell(row, "chrom") or None
    ref = _cell(row, "ref") or None
    start, alts = _start(row), _alts(row)
    out: set[str] = set()
    if rsid:
        out.add(rsid)
    if chrom and start is not None:
        position = position_key(chrom, start, ref)
        if position:
            out.add(position)
        if alts:
            out.add(coordinate_key(chrom, start, ref, alts))
    stamped = _cell(row, "variant_key")
    if stamped:
        out.add(stamped)
    if rsid or (chrom and start is not None):
        out.add(derive_variant_key(rsid, chrom, start, ref, alts))
    return frozenset(i for i in out if i)


def allele(row: Mapping[str, str | None]) -> str | None:
    """The one key naming this row's allele: its rsID, else `chrom:start:ref[:alts]`."""
    rsid = _cell(row, "rsid")
    if rsid:
        return rsid
    chrom, start = _cell(row, "chrom"), _start(row)
    if not chrom or start is None:
        return None
    return coordinate_key(chrom, start, _cell(row, "ref") or None, _alts(row))


def forms(value: str, header: Iterable[str]) -> frozenset[str]:
    """The spellings one keep value matches in this table.

    A table without an `alts` column (`studies.csv`) keys a variant at its position, as upstream's
    study join does, so `chrom:start:ref:alts` also matches there as `chrom:start:ref`: the
    keep-list that trimmed `variants.csv` trims its studies too.
    """
    out = {value}
    match = _ALLELE_KEY.match(value)
    if match and "alts" not in set(header):
        chrom, start, ref, _ = match.groups()
        projected = position_key(chrom, int(start), ref or None)
        if projected:
            out.add(projected)
    return frozenset(out)


@dataclass
class Selection:
    kept: list[dict[str, str]]
    gone: list[dict[str, str]]
    unmatched: list[str]
    ambiguous: dict[str, list[str]]
    unkeyed_kept: int


def select(rows: list[dict[str, str]], header: list[str], keep: Iterable[str]) -> Selection:
    """Apply a keep-list by variant identity.

    A row naming no variant is kept: a list of variants does not decide it."""
    wanted = {value: forms(value, header) for value in keep}
    every = frozenset().union(*wanted.values()) if wanted else frozenset()
    reached: dict[str, set[str]] = {value: set() for value in wanted}
    kept: list[dict[str, str]] = []
    gone: list[dict[str, str]] = []
    unkeyed = 0
    for row in rows:
        ids = identities(row)
        if not ids:
            kept.append(row)
            unkeyed += 1
            continue
        if ids & every:
            kept.append(row)
            name = allele(row) or ""
            for value, spellings in wanted.items():
                if ids & spellings:
                    reached[value].add(name)
        else:
            gone.append(row)
    return Selection(
        kept=kept,
        gone=gone,
        unmatched=sorted(v for v, alleles in reached.items() if not alleles),
        ambiguous={v: sorted(a) for v, a in sorted(reached.items()) if len(a) > 1},
        unkeyed_kept=unkeyed,
    )


def _read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _carried(locus_rows: Iterable[Mapping[str, str | None]]) -> frozenset[str]:
    return frozenset().union(*(identities(r) for r in locus_rows))


def orphaned_studies(
    spec_dir: Path, table: str, before: list[dict[str, str]], after: list[dict[str, str]]
) -> tuple[list[str] | None, str | None]:
    """The `studies.csv` keys this trim leaves citing no row of any locus table, or `(None, why)`.

    Counted as upstream's `study_variant_orphan` joins (a shared rsID or `chrom:start:ref`, over
    every table on `MODULE_LOCUS_TABLES`), and only the studies the trim orphaned: one already
    uncited before it is not this trim's. Read from raw cells, so a draft whose placeholder cells
    do not parse yet is still answered.
    """
    if table not in MODULE_LOCUS_TABLES:
        return None, f"{table} is not a table studies cite a variant in, so no study can lose one."
    studies_path = spec_dir / STUDIES
    if not studies_path.is_file():
        return [], None
    others = [
        row
        for name in MODULE_LOCUS_TABLES
        if name != table and (spec_dir / name).is_file()
        for row in _read(spec_dir / name)
    ]
    was, now = _carried([*others, *before]), _carried([*others, *after])
    lost: list[str] = []
    for study in _read(studies_path):
        ids = identities(study)
        if ids & was and not ids & now:
            lost.append(allele(study) or "")
    return lost, None
