"""RM186: 0.14's GWAS drafter and summary-statistics pass, through the in-memory client.

The drafter reads a lane behind upstream's `GwasLane` seam; these tests hand it a lane built here
(the data source, not the transformation) and let upstream's drafter and `gwas` pass run for real.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher import gwas_draft
from just_dna_enricher.gwas_draft import GeneContext, LaneAssociation
from pydantic.config import JsonDict

#: APOE's two defining SNPs, both inside the gene, and a haplotype association joining them.
_RS429358 = "rs429358"
_RS7412 = "rs7412"
_ALZHEIMER = "MONDO_0004975"


@dataclass
class _Client:
    """The `gwas` pass's client over this lane: one empty page per rsID, the Catalog's empty
    answer."""

    records: dict[str, list[JsonDict]] = field(default_factory=dict)

    def release(self) -> str | None:
        return "2026-12-01"

    def association_pages(self, rsid: str) -> list[list[JsonDict]]:
        return [self.records.get(rsid, [])]

    def follow(self, url: str) -> JsonDict:
        return {}

    def study_ancestries_url(self, accession: str) -> str:
        return accession

    @property
    def size_refusals(self) -> int:
        return 0

    def close(self) -> None:
        """Nothing to release."""


class _Lane:
    release = "2026-12-01"

    def gene_contexts(self, gene: str) -> list[GeneContext]:
        if gene.upper() != "APOE":
            return []
        return [
            GeneContext(_RS429358, "APOE", is_intergenic=False, is_closest_gene=True),
            GeneContext(_RS7412, "APOE", is_intergenic=False, is_closest_gene=True),
        ]

    def rsid_contexts(self, rsids: Sequence[str]) -> list[GeneContext]:
        return [c for c in self.gene_contexts("APOE") if c.rsid in rsids]

    def associations_for_rsids(self, rsids: Sequence[str]) -> list[LaneAssociation]:
        return [a for a in self._all() if set(a.rsids) & set(rsids)]

    def associations_for_trait(self, efo_id: str) -> list[LaneAssociation]:
        return [a for a in self._all() if efo_id in a.efo_ids]

    def pass_client(self, rsids: Sequence[str]) -> _Client:
        return _Client()

    @staticmethod
    def _all() -> list[LaneAssociation]:
        return [
            LaneAssociation("1", (_RS429358,), (_ALZHEIMER,), 1e-300, multi_snp=False),
            LaneAssociation("2", (_RS429358, _RS7412), (_ALZHEIMER,), 1e-50, multi_snp=True),
        ]


def _spec(tmp_path: Path) -> Path:
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    (spec_dir / "module_spec.yaml").write_text(
        "schema_version: '1.0'\n"
        "module:\n"
        "  name: apoe_gwas\n"
        "  title: APOE GWAS loci\n"
        "  description: APOE variants the GWAS Catalog associates with traits.\n"
        "  report_title: APOE GWAS loci\n"
        "species: 9606\n"
        "genome_build: GRCh38\n"
    )
    return spec_dir


@pytest.fixture
def lane(monkeypatch) -> _Lane:
    built = _Lane()
    monkeypatch.setattr(gwas_draft, "open_gwas_lane", lambda reference=None: built)
    return built


async def test_a_gene_draft_stubs_identity_and_withholds_the_haplotype(
    make_client, tmp_path: Path, lane: _Lane
) -> None:
    """Only rs429358 has a single-variant association; the haplotype association drafts nothing."""
    spec_dir = _spec(tmp_path)
    async with make_client(offline_settings()) as client:
        result = (
            await client.call_tool(
                "draft_from_gwas",
                {
                    "spec_dir": str(spec_dir),
                    "gene": "APOE",
                    "use": "non_commercial",
                    "dry_run": True,
                },
            )
        ).data
    assert result.source == "gwas_catalog"
    assert [(t.csv, t.added) for t in result.tables] == [("variants.csv", 1)]
    assert result.withheld == {"multi_snp": 1, "without_association": 1}
    assert result.candidates == 2
    assert not (spec_dir / "variants.csv").exists(), "a dry run writes nothing"


async def test_an_applied_draft_writes_stubs_then_runs_the_pass(
    make_client, tmp_path: Path, lane: _Lane
) -> None:
    """The stub carries rsid and gene only, and the pass records the Catalog's empty answer."""
    spec_dir = _spec(tmp_path)
    async with make_client(offline_settings()) as client:
        result = (
            await client.call_tool(
                "draft_from_gwas",
                {"spec_dir": str(spec_dir), "gene": "APOE", "use": "non_commercial"},
            )
        ).data
    variants = (spec_dir / "variants.csv").read_text()
    assert _RS429358 in variants and _RS7412 not in variants
    assert "<<REPLACE>>" in variants
    assert (spec_dir / "gwas_effects.csv").is_file()
    assert any("gwas_effects.csv" in f for f in result.source_findings)
    assert not result.warnings, result.warnings


async def test_a_draft_names_exactly_one_subject(make_client, tmp_path: Path, lane: _Lane) -> None:
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="exactly one"):
            await client.call_tool(
                "draft_from_gwas",
                {
                    "spec_dir": str(_spec(tmp_path)),
                    "gene": "APOE",
                    "trait": _ALZHEIMER,
                    "use": "non_commercial",
                },
            )


async def test_with_no_lane_the_draft_names_the_tool_that_builds_one(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(tmp_path / "empty-cache"))
    monkeypatch.setenv("JUST_DNA_GWAS_CATALOG_CACHE", "")
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match=r'provision_caches\(lanes=\["gwas_catalog"\]\)'):
            await client.call_tool(
                "draft_from_gwas",
                {"spec_dir": str(_spec(tmp_path)), "gene": "APOE", "use": "non_commercial"},
            )


async def test_the_summary_statistics_pass_offline_is_a_no_op(make_client, tmp_path: Path) -> None:
    """Offline asks nothing, and nothing it would have counted is reported as zero."""
    spec_dir = _spec(tmp_path)
    async with make_client(offline_settings()) as client:
        result = (
            await client.call_tool(
                "enrich_gwas_summary_stats",
                {"spec_dir": str(spec_dir), "studies": ["GCST90448601"]},
            )
        ).data
    assert result.success and result.skipped_offline
    assert result.rows is None and result.found is None and result.not_in_study is None
    assert any("did NOTHING" in w for w in result.warnings)
    assert not (spec_dir / "gwas_summary_stats.csv").exists()


async def test_a_wrong_accession_fails_with_null_counters(make_client, tmp_path: Path) -> None:
    async with make_client(offline_settings()) as client:
        result = (
            await client.call_tool(
                "enrich_gwas_summary_stats",
                {"spec_dir": str(_spec(tmp_path)), "studies": ["rs429358"]},
            )
        ).data
    assert result.success is False
    assert any("not a GWAS Catalog study accession" in w for w in result.warnings)
    assert result.rows is None and result.bytes_read is None
