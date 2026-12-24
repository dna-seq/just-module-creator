"""RM184 (issue #19): a CPIC draft keeps a trace of the defining positions it did not draft.

The rows are CYP2C19's as CPIC publishes them (read from a built snapshot on 2026-12-24): `*2`
carries three positions CPIC gives as the ambiguity code `R` beside its definite `rs4244285` A.
They go through upstream's real `draft_gene`; only the client is a stub, so nothing reaches the
network and the drafter's own decisions are the ones measured.
"""

from __future__ import annotations

import re
from pathlib import Path

from conftest import offline_settings
from just_dna_compiler import scaffold
from just_dna_enricher.cpic import (
    CpicAllele,
    CpicDefiningVariant,
    CpicDiplotype,
    unusable_allele_reason,
)
from just_dna_enricher.pgx_draft import PgxDraftResult

from just_module_creator.tools import cpic_trace, passes
from just_module_creator.tools.provenance import AUTHORING_LOG

#: (allele, rsid, start, CPIC's value), CYP2C19 on chromosome 10, GRCh38.
_DEFINING = [
    ("*1", "rs3758581", 94842866, "G"),
    ("*2", "rs12769205", 94775367, "R"),
    ("*2", "rs58973490", 94775507, "R"),
    ("*2", "rs4244285", 94781859, "A"),
    ("*2", "rs3758581", 94842866, "R"),
]
_AMBIGUOUS = {(a, rsid) for a, rsid, _, value in _DEFINING if value == "R"}


class _Cyp2c19:
    """Answers as CPIC's snapshot does for CYP2C19, restricted to `*1` and `*2`."""

    dataset = "cpic_2026-12-24"

    def alleles_for_gene(self, gene):
        return [
            CpicAllele(gene=gene, allele="*1", function_status="normal_function"),
            CpicAllele(gene=gene, allele="*2", function_status="no_function"),
        ]

    def diplotypes_for_gene(self, gene):
        return [
            CpicDiplotype(gene=gene, diplotype="*1/*1", phenotype="Normal Metabolizer"),
            CpicDiplotype(gene=gene, diplotype="*1/*2", phenotype="Intermediate Metabolizer"),
            CpicDiplotype(gene=gene, diplotype="*2/*2", phenotype="Poor Metabolizer"),
        ]

    def defining_variants(self, gene):
        # Classified by upstream's own `unusable_allele_reason`, as both of its clients do.
        variants = [
            CpicDefiningVariant(
                gene=gene,
                allele=allele,
                rsid=rsid,
                chrom="10",
                start=start,
                variant_allele=value,
                unusable=unusable_allele_reason(value),
            )
            for allele, rsid, start, value in _DEFINING
        ]
        return variants, [f"{gene}: {len(_AMBIGUOUS)} defining allele(s) skipped (stub)"]

    def recommendations(self, gene, drug):
        return []

    def close(self):
        pass


def _spec(path: Path) -> Path:
    scaffold.scaffold_module(path, kinds=[], name="cyp2c19_trace", rows=1)
    spec = path / "module_spec.yaml"
    spec.write_text(re.sub(r"<<REPLACE>>", "cyp2c19 trace", spec.read_text()))
    return path


def _call(spec: Path, **extra) -> dict:
    return {
        "spec_dir": str(spec),
        "gene": "CYP2C19",
        "use": "non_commercial",
        "offline": True,
        **extra,
    }


async def test_a_cpic_draft_names_and_logs_each_position_it_did_not_draft_once(
    make_client, tmp_path, monkeypatch
):
    spec = _spec(tmp_path / "spec")
    monkeypatch.setattr(
        cpic_trace, "open_client", lambda offline: cpic_trace.RecordingClient(_Cyp2c19())
    )
    async with make_client(offline_settings()) as client:
        first = (await client.call_tool("draft_from_cpic", _call(spec))).data
        again = (await client.call_tool("draft_from_cpic", _call(spec))).data

    # The instrument: `*2`'s definite position was drafted, so the haplotype is in the file.
    haplotypes = (spec / "haplotypes.csv").read_text()
    assert re.search(r"^\*2,rs4244285,", haplotypes, re.M), haplotypes
    for allele, rsid in _AMBIGUOUS:
        assert not re.search(rf"^{re.escape(allele)},{rsid},", haplotypes, re.M)

    dropped = {(d.haplotype, d.rsid) for d in first.dropped_positions}
    assert dropped == _AMBIGUOUS
    assert {(d.cpic_allele, d.reason, d.chrom) for d in first.dropped_positions} == {
        ("R", "ambiguity", "10")
    }
    # Two producers agree: upstream's own warning counts the ambiguity codes it skipped.
    assert any(f"{len(_AMBIGUOUS)} defining allele(s) skipped" in w for w in first.warnings)
    assert any("3 newly logged" in w and "*2" in w for w in first.warnings), first.warnings

    lines = [
        line
        for line in (spec / AUTHORING_LOG).read_text().splitlines()
        if cpic_trace.LOG_VERB in line
    ]
    assert len(lines) == len(_AMBIGUOUS), "a re-run writes no second copy"
    assert any("CYP2C19 *2 rs12769205 cpic_allele=R reason=ambiguity" in line for line in lines)
    assert {(d.haplotype, d.rsid) for d in again.dropped_positions} == _AMBIGUOUS
    assert any("0 newly logged" in w and "3 already there" in w for w in again.warnings)


async def test_a_dry_run_names_the_positions_and_logs_nothing(make_client, tmp_path, monkeypatch):
    spec = _spec(tmp_path / "spec")
    monkeypatch.setattr(
        cpic_trace, "open_client", lambda offline: cpic_trace.RecordingClient(_Cyp2c19())
    )
    async with make_client(offline_settings()) as client:
        preview = (await client.call_tool("draft_from_cpic", _call(spec, dry_run=True))).data
    assert not (spec / "haplotypes.csv").exists() or "rs4244285" not in (
        spec / "haplotypes.csv"
    ).read_text()
    assert {(d.haplotype, d.rsid) for d in preview.dropped_positions} == _AMBIGUOUS
    assert not (spec / AUTHORING_LOG).exists() or cpic_trace.LOG_VERB not in (
        spec / AUTHORING_LOG
    ).read_text()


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
        report = (await client.call_tool("draft_from_cpic", _call(spec))).data
    assert seen == [None], "upstream was left to pick, and to say why"
    assert report.dropped_positions is None
