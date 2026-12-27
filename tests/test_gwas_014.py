"""RM186: 0.14's GWAS drafter and summary-statistics pass, through the in-memory client.

The lane is a real one: upstream's own builder (`gwas_catalog_build.build_snapshot`) builds it in
`tmp_path` from `assets/gwas_catalog_slice/`, a slice of the GWAS Catalog's 2026-11-19 release that
upstream keeps for its reader's tests, and the tool reads it through its `lane` argument. Nothing is
patched: upstream's reader, drafter and `gwas` pass run as an author's call runs them.

Expected values are read off the slice's own rows, never typed as counts.
"""

import csv
import json
import shutil
import threading
from pathlib import Path

import polars as pl
import pytest
from conftest import REFERENCE_EXAMPLES, offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher import gwas_catalog_build, gwas_sumstats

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


def _closest_intergenic(rsid: str) -> list[str]:
    """Genes the slice's own contexts name as closest to `rsid` while it lies between genes."""
    contexts = json.loads((_SLICE / "genomic-contexts.json").read_text())
    return sorted(
        c["gene"]["gene_name"]
        for c in contexts
        if c["rs_id"] == rsid and c["is_intergenic"] and c["is_closest_gene"]
    )


async def test_a_flank_stub_says_its_gene_is_only_the_nearest(
    make_client, tmp_path: Path, lane: Path
) -> None:
    """RM704 (fixed in 0.15): a stub drawn between genes has an empty `gene` cell, since the
    queried gene is only the nearest one, and the draft names the stub; one drawn inside its
    gene keeps the gene and draws no such sentence."""
    closest = _closest_intergenic(_RS1800562)
    assert closest, "the slice must place rs1800562 between genes, closest to some gene"
    spec_dir = _spec(tmp_path)
    flanked = await _draft(make_client, spec_dir, lane, gene=closest[0], include_flank=True)
    assert [(t.csv, t.added) for t in flanked.tables] == [("variants.csv", 1)]
    named = [f for f in flanked.source_findings if "empty `gene` cell" in f]
    assert len(named) == 1 and _RS1800562 in named[0], flanked.source_findings
    with (spec_dir / "variants.csv").open(encoding="utf-8", newline="") as stream:
        stubs = [row for row in csv.DictReader(stream) if row["rsid"] == _RS1800562]
    assert len(stubs) == 1 and stubs[0]["gene"] == "", stubs
    (tmp_path / "b").mkdir()
    inside = await _draft(make_client, _spec(tmp_path / "b"), lane, gene="HFE", dry_run=True)
    assert [(t.csv, t.added) for t in inside.tables] == [("variants.csv", 1)]
    assert not [f for f in inside.source_findings if "empty `gene` cell" in f]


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


def _hfe(tmp_path: Path) -> Path:
    """The HFE reference module without its gwas_effects.csv, so every row is this run's."""
    spec_dir = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec_dir)
    (spec_dir / "gwas_effects.csv").unlink()
    return spec_dir


async def _effects(make_client, spec_dir: Path, settings=None, **extra: object):
    async with make_client(settings or offline_settings()) as client:
        return (
            await client.call_tool(
                "enrich_gwas_effects",
                {"spec_dir": str(spec_dir), "use": "non_commercial", **extra},
            )
        ).data


async def test_the_effects_pass_offline_reads_the_lane(
    make_client, tmp_path: Path, lane: Path
) -> None:
    """RM607 (enricher 0.14): offline reads the `gwas_catalog` lane, so it is no longer a no-op."""
    spec_dir = _hfe(tmp_path)
    slice_rsids = {rsid for a in _associations() for rsid in _linked(a)}
    result = await _effects(make_client, spec_dir, lane=str(lane))
    assert result.success and not result.skipped_offline, result.warnings
    assert result.skipped_reason is None
    assert _RS1800562 in result.covered
    # The slice is the second producer: nothing it links is called not_found.
    assert result.missing and not set(result.missing) & slice_rsids, result.missing
    with (spec_dir / "gwas_effects.csv").open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert result.rows == len(rows)
    assert {r["dataset"] for r in rows} == {f"gwas_catalog_{'-'.join(_RELEASE)}"}
    assert not any("did NOTHING" in w for w in result.warnings)


async def test_the_effects_pass_offline_with_no_lane_says_why(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(tmp_path / "empty-cache"))
    monkeypatch.setenv("JUST_DNA_GWAS_CATALOG_CACHE", "")
    spec_dir = _hfe(tmp_path)
    result = await _effects(make_client, spec_dir)
    assert result.success and result.skipped_offline
    assert result.skipped_reason == "no local GWAS Catalog lane"
    assert result.rows is None and result.covered is None and result.missing is None
    line = next(w for w in result.warnings if "did NOTHING" in w)
    assert "no local GWAS Catalog lane" in line
    assert 'provision_caches(lanes=["gwas_catalog"])' in line
    assert "no snapshot" not in line
    assert not (spec_dir / "gwas_effects.csv").exists()


async def test_the_effects_pass_refuses_a_lane_online(
    make_client, tmp_path: Path, lane: Path
) -> None:
    """Online the pass never reads a lane, so naming one would be a flag nothing reads."""
    with pytest.raises(ToolError, match="offline=true"):
        await _effects(make_client, _hfe(tmp_path), routed_settings(), lane=str(lane))


async def test_a_run_limit_reaches_upstream(make_client, tmp_path: Path) -> None:
    """RM691: `run_seconds` is upstream's argument; its own check refuses a non-positive one."""
    async with make_client(offline_settings()) as client:
        result = (
            await client.call_tool(
                "enrich_gwas_summary_stats",
                {"spec_dir": str(_spec(tmp_path)), "studies": ["GCST90448601"], "run_seconds": 0},
            )
        ).data
    assert result.success is False
    assert any("run_seconds must be finite and positive" in w for w in result.warnings)
    assert result.rows is None


async def test_each_unread_study_carries_its_reason(
    make_client, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """RM691: the report hands over upstream's reason word per study, and the warning names it.

    Only the network-facing pass is replaced, by one returning upstream's own result type built
    through its own constructor (which checks each reason against its vocabulary).
    """
    seen: dict[str, object] = {}

    def fake(spec_dir, studies, **kwargs):
        seen.update(kwargs)
        return gwas_sumstats.SummaryStatsResult(
            unread={"GCST90448601": "not asked: the run's time limit passed"},
            unread_reasons={"GCST90448601": "time_limit"},
        )

    monkeypatch.setattr(gwas_sumstats, "enrich_gwas_summary_stats", fake)
    async with make_client(offline_settings()) as client:
        result = (
            await client.call_tool(
                "enrich_gwas_summary_stats",
                {
                    "spec_dir": str(_spec(tmp_path)),
                    "studies": ["GCST90448601"],
                    "study_seconds": 30,
                },
            )
        ).data
    assert result.unread_reasons == {"GCST90448601": "time_limit"}
    assert set(result.unread_reasons) == set(result.unread)
    assert any("GCST90448601 (time_limit)" in w for w in result.warnings)
    assert seen["study_seconds"] == 30
    assert seen["run_seconds"] == gwas_sumstats.DEFAULT_RUN_SECONDS
    assert isinstance(seen["stop"], threading.Event) and not seen["stop"].is_set()
