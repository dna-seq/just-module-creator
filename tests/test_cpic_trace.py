"""RM184 (issue #19): a CPIC draft keeps a trace of the defining positions it did not draft.

The rows are CPIC's as its snapshot publishes them (read from a built snapshot on 2026-12-24 and
again on 2026-12-25). CYP2C19 `*2` carries three positions CPIC gives as the ambiguity code `R`
beside its definite `rs4244285` A: since 0.14 the drafter writes them to
`haplotype_open_positions.csv` (compiler RM669), so they are drafted and must not be traced or
logged as dropped (RM694: the log publishes). TPMT `*1` and `*42` give `rs759836180` as the
notations `DEL` and `INST`, which an offline run with no FASTA cannot spell: those are dropped.
They go through upstream's real `draft_gene`; only the client is a stub, so nothing reaches the
network and the drafter's own decisions are the ones measured.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, cast

from conftest import offline_settings
from just_dna_compiler import scaffold
from just_dna_enricher.cpic import (
    CpicAllele,
    CpicDefiningVariant,
    CpicDiplotype,
    unusable_allele_reason,
)
from just_dna_enricher.pgx_draft import PgxDraftResult

from just_module_creator.models import DroppedPosition
from just_module_creator.tools import cpic_trace, passes
from just_module_creator.tools.provenance import AUTHORING_LOG

#: (allele, rsid, start, CPIC's value), CYP2C19 on chromosome 10, GRCh38.
_CYP2C19 = [
    ("*1", "rs3758581", 94842866, "G"),
    ("*2", "rs12769205", 94775367, "R"),
    ("*2", "rs58973490", 94775507, "R"),
    ("*2", "rs4244285", 94781859, "A"),
    ("*2", "rs3758581", 94842866, "R"),
]
_AMBIGUOUS = {(a, rsid) for a, rsid, _, value in _CYP2C19 if value == "R"}

#: TPMT on chromosome 6, GRCh38: `*1`'s first site, and the site `*1` and `*42` give as notations.
_TPMT = [
    ("*1", "rs1142345", 18130687, "T"),
    ("*1", "rs759836180", 18149032, "DEL"),
    ("*42", "rs759836180", 18149032, "INST"),
]
_NOTATIONS = {(a, rsid) for a, rsid, _, value in _TPMT if unusable_allele_reason(value)}

_GENES = {
    "CYP2C19": (
        "10",
        _CYP2C19,
        [("*1", "normal_function"), ("*2", "no_function")],
        [
            ("*1/*1", "Normal Metabolizer"),
            ("*1/*2", "Intermediate Metabolizer"),
            ("*2/*2", "Poor Metabolizer"),
        ],
    ),
    "TPMT": (
        "6",
        _TPMT,
        [("*1", "normal_function"), ("*42", "no_function")],
        [
            ("*1/*1", "Normal Metabolizer"),
            ("*1/*42", "Intermediate Metabolizer"),
            ("*42/*42", "Poor Metabolizer"),
        ],
    ),
}


class _Cpic:
    """Answers as CPIC's snapshot does for the genes above, restricted to the alleles listed."""

    dataset = "cpic_2026-12-24"

    def alleles_for_gene(self, gene):
        return [CpicAllele(gene=gene, allele=a, function_status=f) for a, f in _GENES[gene][2]]

    def diplotypes_for_gene(self, gene):
        return [CpicDiplotype(gene=gene, diplotype=d, phenotype=p) for d, p in _GENES[gene][3]]

    def defining_variants(self, gene):
        # Classified by upstream's own `unusable_allele_reason`, as both of its clients do. Since
        # 0.14 neither reports an ambiguity or a notation (the drafter's to write): no warnings,
        # as the real snapshot answered for both genes on 2026-12-25.
        chrom, rows, _, _ = _GENES[gene]
        variants = [
            CpicDefiningVariant(
                gene=gene,
                allele=allele,
                rsid=rsid,
                chrom=chrom,
                start=start,
                variant_allele=value,
                unusable=unusable_allele_reason(value),
            )
            for allele, rsid, start, value in rows
        ]
        return variants, []

    def recommendations(self, gene, drug):
        return []

    def close(self):
        pass


def _spec(path: Path) -> Path:
    scaffold.scaffold_module(path, kinds=[], name="cpic_trace", rows=1)
    spec = path / "module_spec.yaml"
    spec.write_text(re.sub(r"<<REPLACE>>", "cpic trace", spec.read_text()))
    return path


def _call(spec: Path, gene: str, **extra) -> dict:
    return {
        "spec_dir": str(spec),
        "gene": gene,
        "use": "non_commercial",
        "offline": True,
        **extra,
    }


def _stub(monkeypatch) -> None:
    monkeypatch.setattr(
        cpic_trace, "open_client", lambda offline: cpic_trace.RecordingClient(cast(Any, _Cpic()))
    )


def _logged(spec: Path) -> list[str]:
    log = spec / AUTHORING_LOG
    if not log.is_file():
        return []
    return [line for line in log.read_text().splitlines() if cpic_trace.LOG_VERB in line]


async def test_an_open_position_the_drafter_wrote_is_neither_traced_nor_logged(
    make_client, tmp_path, monkeypatch
):
    """RM669/RM694: an ambiguity code drafted as an open position is drafted, not dropped.

    Before 0.14's open positions were read, all three of `*2`'s `R` positions were listed and
    logged `cpic-not-drafted` to `logs/authoring.log`, which publishes: a false line.
    """
    spec = _spec(tmp_path / "spec")
    _stub(monkeypatch)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_cpic", _call(spec, "CYP2C19"))).data

    # The instrument: the definite position is a defining row, the three codes are open rows,
    # written by upstream's drafter (the producer this trace is checked against).
    haplotypes = (spec / "haplotypes.csv").read_text()
    assert re.search(r"^\*2,rs4244285,", haplotypes, re.M), haplotypes
    with (spec / "haplotype_open_positions.csv").open(newline="") as handle:
        open_rows = list(csv.DictReader(handle))
    assert {(r["haplotype_name"], r["rsid"]) for r in open_rows} == _AMBIGUOUS
    assert {r["allowed"] for r in open_rows} == {"A,G"}

    assert report.dropped_positions == [], report.dropped_positions
    assert not any("haplotype_open_positions.csv row" in w for w in report.warnings)
    assert _logged(spec) == []


async def test_a_dry_run_reads_the_open_rows_it_would_write(make_client, tmp_path, monkeypatch):
    spec = _spec(tmp_path / "spec")
    _stub(monkeypatch)
    async with make_client(offline_settings()) as client:
        preview = (
            await client.call_tool("draft_from_cpic", _call(spec, "CYP2C19", dry_run=True))
        ).data
    assert not (spec / "haplotype_open_positions.csv").exists()
    assert preview.dropped_positions == [], preview.dropped_positions


async def test_a_cpic_draft_names_and_logs_each_position_it_did_not_draft_once(
    make_client, tmp_path, monkeypatch
):
    spec = _spec(tmp_path / "spec")
    _stub(monkeypatch)
    async with make_client(offline_settings()) as client:
        first = (await client.call_tool("draft_from_cpic", _call(spec, "TPMT"))).data
        again = (await client.call_tool("draft_from_cpic", _call(spec, "TPMT"))).data

    # The instrument: `*1`'s definite position was drafted, so the haplotype is in the file.
    haplotypes = (spec / "haplotypes.csv").read_text()
    assert re.search(r"^\*1,rs1142345,", haplotypes, re.M), haplotypes
    assert "rs759836180" not in haplotypes

    dropped = {(d.haplotype, d.rsid) for d in first.dropped_positions}
    assert dropped == _NOTATIONS
    assert {(d.reason, d.chrom) for d in first.dropped_positions} == {("notation", "6")}
    # Two producers agree: upstream's own warnings (one per reason) count the notations it could
    # not spell.
    unspelled = [
        int(m.group(1))
        for w in first.warnings
        if (m := re.match(r"TPMT: (\d+) defining allele\(s\) in CPIC's notation not spelled", w))
    ]
    assert sum(unspelled) == len(_NOTATIONS), first.warnings
    assert any("2 newly logged" in w and "*42" in w for w in first.warnings), first.warnings

    lines = _logged(spec)
    assert len(lines) == len(_NOTATIONS), "a re-run writes no second copy"
    assert any("TPMT *42 rs759836180 cpic_allele=INST reason=notation" in x for x in lines)
    assert {(d.haplotype, d.rsid) for d in again.dropped_positions} == _NOTATIONS
    assert any("0 newly logged" in w and "2 already there" in w for w in again.warnings)


async def test_a_dry_run_names_the_positions_and_logs_nothing(make_client, tmp_path, monkeypatch):
    spec = _spec(tmp_path / "spec")
    _stub(monkeypatch)
    async with make_client(offline_settings()) as client:
        preview = (
            await client.call_tool("draft_from_cpic", _call(spec, "TPMT", dry_run=True))
        ).data
    assert not (spec / "haplotypes.csv").exists() or "rs1142345" not in (
        spec / "haplotypes.csv"
    ).read_text()
    assert {(d.haplotype, d.rsid) for d in preview.dropped_positions} == _NOTATIONS
    assert _logged(spec) == []


async def test_no_client_of_ours_means_no_trace_not_an_empty_one(
    make_client, tmp_path, monkeypatch
):
    """Where upstream picks its own client (offline with no snapshot), nothing was read."""
    spec = _spec(tmp_path / "spec")
    monkeypatch.setattr(cpic_trace, "open_client", lambda offline: None)
    seen: list[object] = []

    def _draft(*_a, client=None, **_k):
        seen.append(client)
        return PgxDraftResult(warnings=["CPIC draft skipped: --offline"], skipped=True)

    monkeypatch.setattr(passes, "draft_gene", _draft)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_cpic", _call(spec, "CYP2C19"))).data
    assert seen == [None], "upstream was left to pick, and to say why"
    assert report.dropped_positions is None


async def test_a_log_that_cannot_be_written_keeps_the_positions_and_says_so(
    make_client, tmp_path, monkeypatch
):
    """F324: the trace needs no log, so a failed append loses the log line, never the list."""
    spec = _spec(tmp_path / "spec")
    _stub(monkeypatch)

    def _refuse(spec_dir, positions):
        raise PermissionError(13, "Permission denied", str(spec_dir / AUTHORING_LOG))

    monkeypatch.setattr(cpic_trace, "log_dropped", _refuse)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_cpic", _call(spec, "TPMT"))).data
    assert {(d.haplotype, d.rsid) for d in report.dropped_positions} == _NOTATIONS
    line = next(w for w in report.warnings if "*42" in w and "haplotypes.csv or" in w)
    assert "not logged" in line and "Permission denied" in line, line
    assert "could not be traced" not in " ".join(report.warnings)


async def test_a_log_that_is_not_utf8_is_still_deduped_and_appended(
    make_client, tmp_path, monkeypatch
):
    """F325: one bad byte in a travelled log raised out of the tool after the draft was written."""
    spec = _spec(tmp_path / "spec")
    log = spec / AUTHORING_LOG
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_bytes(b"2026-12-24T11:27:00Z note \xff from elsewhere\n")
    _stub(monkeypatch)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_cpic", _call(spec, "TPMT"))).data
    assert {(d.haplotype, d.rsid) for d in report.dropped_positions} == _NOTATIONS
    line = next(w for w in report.warnings if "*42" in w and "haplotypes.csv or" in w)
    assert f"{len(_NOTATIONS)} newly logged" in line, line
    assert log.read_bytes().startswith(b"2026-12-24T11:27:00Z note \xff from elsewhere\n")


def _dropped(*rows: tuple[str, str, str]) -> list[DroppedPosition]:
    return [
        DroppedPosition(gene="TPMT", haplotype=h, rsid="rs759836180", cpic_allele=v, reason=r)
        for h, v, r in rows
    ]


def test_the_consequence_sentence_follows_the_reasons_the_run_reported() -> None:
    """F323: TPMT's and NUDT15's drops are notations, so an ambiguity code is not their story."""
    notation = passes._dropped_line("TPMT", _dropped(("*1", "DEL", "notation")), logged="x")
    assert "ambiguity" not in notation, notation
    assert "1 given as a notation" in notation and "only where CPIC's value" in notation

    ambiguity = passes._dropped_line("CYP2C19", _dropped(("*2", "R", "ambiguity")), logged="x")
    assert "wrong for the 1 given as an ambiguity code" in ambiguity, ambiguity
    assert "notation" not in ambiguity

    both = passes._dropped_line(
        "X",
        _dropped(("*2", "R", "ambiguity"), ("*3", "M", "ambiguity"), ("*4", "DEL", "notation")),
        logged="x",
    )
    assert "2 given as an ambiguity code" in both and "1 given as a notation" in both, both
    assert "compiler RM669" in both
