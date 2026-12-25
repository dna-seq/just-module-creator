"""RM186: 0.14's GWAS drafter and summary-statistics pass, through the in-memory client.

The lane is a real one: upstream's own builder (`gwas_catalog_build.build_snapshot`) builds it in
`tmp_path` from `assets/gwas_catalog_slice/`, a slice of the GWAS Catalog's 2026-11-19 release that
upstream keeps for its reader's tests, and the tool reads it through its `lane` argument. Nothing is
patched: upstream's reader, drafter and `gwas` pass run as an author's call runs them.

Expected values are read off the slice's own rows, never typed as counts.
"""

import json
from pathlib import Path

import polars as pl
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher import gwas_catalog_build

_SLICE = Path(__file__).resolve().parent.parent / "assets" / "gwas_catalog_slice"
#: The slice's release folder date; the builder reads the label off the folder's path.
_RELEASE = ("2026", "11", "19")
#: HFE's C282Y, the one rsID inside HFE by Ensembl's mapping in the slice.
_RS1800562 = "rs1800562"
#: C2's rsID in the slice: a genomic context and no association.
_RS7772063 = "rs7772063"
#: The trait of the slice's one haplotype association (nine SNPs).
_HAPLOTYPE_TRAIT = "HP_0001873"
_SNP_LINK = "/single-nucleotide-polymorphisms/"


def _associations() -> list[dict]:
    return json.loads((_SLICE / "parquet_associations.json").read_text())


def _linked(record: dict) -> set[str]:
    return {link["href"].rsplit(_SNP_LINK, 1)[-1] for link in record["_links"]["snp"]}


@pytest.fixture
def lane(tmp_path: Path) -> Path:
    """The slice laid out as EBI publishes a release, then built by upstream's builder."""
    folder = tmp_path.joinpath("release", *_RELEASE)
    parquet = folder / "experimental" / "parquet"
    parquet.mkdir(parents=True)
    pl.DataFrame(_associations(), infer_schema_length=None).write_parquet(
        parquet / "associations.parquet"
    )
    contexts = json.loads((_SLICE / "genomic-contexts.json").read_text())
    pl.DataFrame(contexts, infer_schema_length=None).write_parquet(
        parquet / "genomic-contexts.parquet"
    )
    (folder / "gwas-catalog-ancestry.tsv").write_bytes(
        (_SLICE / "gwas-catalog-ancestry.tsv").read_bytes()
    )
    built = tmp_path / "gwas_catalog"
    assert gwas_catalog_build.build_snapshot(built, source=folder) == (
        f"gwas_catalog_{'-'.join(_RELEASE)}"
    )
    return built


def _spec(tmp_path: Path) -> Path:
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    (spec_dir / "module_spec.yaml").write_text(
        "schema_version: '1.0'\n"
        "module:\n"
        "  name: hfe_gwas\n"
        "  title: HFE GWAS loci\n"
        "  description: HFE variants the GWAS Catalog associates with traits.\n"
        "  report_title: HFE GWAS loci\n"
        "species: 9606\n"
        "genome_build: GRCh38\n"
    )
    return spec_dir


async def _draft(make_client, spec_dir: Path, lane: Path, **subject: object):
    async with make_client(offline_settings()) as client:
        return (
            await client.call_tool(
                "draft_from_gwas",
                {"spec_dir": str(spec_dir), "use": "non_commercial", "lane": str(lane), **subject},
            )
        ).data


async def test_a_gene_draft_stubs_the_variant_inside_it(
    make_client, tmp_path: Path, lane: Path
) -> None:
    """HFE drafts rs1800562 once, however many of the slice's associations link it."""
    spec_dir = _spec(tmp_path)
    linking = [a for a in _associations() if _RS1800562 in _linked(a)]
    assert len(linking) > 1, "the slice must hold several associations for one rsID"
    result = await _draft(make_client, spec_dir, lane, gene="HFE", dry_run=True)
    assert result.source == "gwas_catalog"
    assert [(t.csv, t.added) for t in result.tables] == [("variants.csv", 1)]
    assert result.candidates == len(linking)
    assert not result.withheld, result.withheld
    assert not (spec_dir / "variants.csv").exists(), "a dry run writes nothing"


async def test_a_variant_with_no_association_is_withheld(
    make_client, tmp_path: Path, lane: Path
) -> None:
    """C2's rsID has a genomic context and no association at this release: no stub, counted."""
    assert not [a for a in _associations() if _RS7772063 in _linked(a)]
    result = await _draft(make_client, _spec(tmp_path), lane, gene="C2", dry_run=True)
    assert result.withheld == {"without_association": 1}
    assert not [t for t in result.tables if t.added]


async def test_a_haplotype_association_drafts_nothing(
    make_client, tmp_path: Path, lane: Path
) -> None:
    haplotypes = [
        a
        for a in _associations()
        if a["multi_snp_haplotype"] and _HAPLOTYPE_TRAIT in {t["efo_id"] for t in a["efo_traits"]}
    ]
    assert len(haplotypes) == 1 and len(_linked(haplotypes[0])) > 1
    result = await _draft(make_client, _spec(tmp_path), lane, trait=_HAPLOTYPE_TRAIT, dry_run=True)
    assert result.withheld.get("multi_snp") == 1
    assert not [t for t in result.tables if t.added]


async def test_an_applied_draft_writes_stubs_then_runs_the_pass(
    make_client, tmp_path: Path, lane: Path
) -> None:
    """The stub carries rsid and gene only, and the pass writes the rsID's effects from the lane."""
    spec_dir = _spec(tmp_path)
    result = await _draft(make_client, spec_dir, lane, gene="HFE")
    variants = (spec_dir / "variants.csv").read_text()
    assert _RS1800562 in variants and "HFE" in variants
    assert "<<REPLACE>>" in variants
    effects = (spec_dir / "gwas_effects.csv").read_text()
    assert _RS1800562 in effects
    assert any("gwas_effects.csv" in f for f in result.source_findings)
    assert not result.warnings, result.warnings


async def test_a_draft_names_exactly_one_subject(make_client, tmp_path: Path, lane: Path) -> None:
    with pytest.raises(ToolError, match="exactly one"):
        await _draft(make_client, _spec(tmp_path), lane, gene="HFE", trait=_HAPLOTYPE_TRAIT)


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
