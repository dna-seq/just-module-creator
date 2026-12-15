"""F104: `prune_rows` applies an author's keep-list and decides nothing.

Fixture: the real `pharm_variants.csv` of the ClawBio DPYD rehearsal — ClinPGx rows
for rs3918290 (*2A), rs55886062 (*13) and rs67376798 (c.2846A>T).
"""

from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError

from just_module_creator.tools import provenance

FIXTURE = Path(__file__).resolve().parent.parent / "assets" / "pgx" / "dpyd_pharm_variants.csv"
KEEP = ["rs3918290", "rs55886062"]


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture
def spec(tmp_path: Path) -> Path:
    spec = tmp_path / "dpyd"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("schema_version: '1.0'\nmodule:\n  name: dpyd\n")
    shutil.copy(FIXTURE, spec / "pharm_variants.csv")
    return spec


def _args(spec: Path, **extra) -> dict:
    return {
        "spec_dir": str(spec),
        "table": "pharm_variants.csv",
        "keep": KEEP,
        "reason": "ClawBio panel: the two DPYD alleles the reporter calls",
        "recorded_by": "test-suite",
        "source_name": "clinpgx",
        **extra,
    }


def _expected() -> tuple[int, int]:
    rows = _rows(FIXTURE)
    kept = sum(1 for r in rows if r["rsid"] in KEEP)
    return kept, len(rows) - kept


async def test_a_dry_run_counts_and_touches_nothing(make_client, spec: Path) -> None:
    before = (spec / "pharm_variants.csv").read_bytes()
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        out = (await client.call_tool("prune_rows", _args(spec, dry_run=True))).data
    kept, dropped = _expected()
    assert kept > 0 and dropped > 0
    assert (out.kept, out.dropped) == (kept, dropped)
    assert out.dropped_keys == ["rs67376798"]
    assert out.capture is None and out.record is None
    assert (spec / "pharm_variants.csv").read_bytes() == before
    assert not (spec / "logs").exists()


async def test_a_trim_keeps_the_list_captures_first_and_logs_once(make_client, spec: Path) -> None:
    original = (spec / "pharm_variants.csv").read_bytes()
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        out = (await client.call_tool("prune_rows", _args(spec))).data
    after = _rows(spec / "pharm_variants.csv")
    assert {r["rsid"] for r in after} == set(KEEP)
    assert after == [r for r in _rows(FIXTURE) if r["rsid"] in KEEP]
    capture = Path(out.capture)
    assert capture.read_bytes() == original
    assert spec not in capture.parents, "the capture must never sit in the spec directory"
    logged = (spec / "logs" / "authoring.log").read_text()
    assert logged.count("\n") == 1
    assert "table pharm_variants.csv rows='kept " in logged
    provenance = json.loads((spec / "provenance.json").read_text())
    assert "pharm_variants.csv" in json.dumps(provenance)


async def test_a_keep_value_matching_no_row_refuses(make_client, spec: Path) -> None:
    """rs391829 is rs3918290 with a digit lost — the typo that would drop *2A."""
    before = (spec / "pharm_variants.csv").read_bytes()
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        out = (
            await client.call_tool("prune_rows", _args(spec, keep=["rs391829", "rs55886062"]))
        ).data
    assert out.unmatched_keep == ["rs391829"]
    assert out.refused and "match no row" in out.refused
    assert (spec / "pharm_variants.csv").read_bytes() == before


async def test_a_derived_sidecar_is_refused(make_client, spec: Path) -> None:
    (spec / "resolution.csv").write_text("variant_key,rsid\nrs3918290,rs3918290\n")
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        with pytest.raises(ToolError, match="refresh_sidecar"):
            await client.call_tool("prune_rows", _args(spec, table="resolution.csv"))


async def test_a_missing_key_column_names_the_real_ones(make_client, spec: Path) -> None:
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        with pytest.raises(ToolError, match="columns are rsid, gene"):
            await client.call_tool("prune_rows", _args(spec, key_column="variant_key"))


# --------------------------------------------------------------------------- #
# F231: a keep value names a row by its variant identity, so one list can mix the
# rsID rows and positional rows `draft_from_clinvar` writes into one variants.csv.
# F232: the dry run answers the real run's refusal, and a trim names the studies it
# orphans. Fixtures: the HFE reference example (rsID rows plus two alleles at
# 6:26091590, G>A and G>T) and the BRCA draft rows at the three Ashkenazi founder
# positions (`assets/prune_rows_one_key_column`).
# --------------------------------------------------------------------------- #
HFE = (
    Path(__file__).resolve().parent.parent / "assets" / "reference_examples" / "hfe_hemochromatosis"
)
BRCA = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "prune_rows_one_key_column"
    / "brca_founder_positions.csv"
)
#: c.68_69del, c.5266dup (BRCA1) and c.5946del (BRCA2), by the allele key the draft carries.
FOUNDERS = ["17:43124027:ACT:A", "17:43057062:T:TG", "13:32340300:GT:G"]
#: The pinned prefix of upstream's `study_variant_orphan` warning (`@warning-text-is-api`).
ORPHAN = "Studies reference variants not in variants.csv"


@pytest.fixture
def hfe(tmp_path: Path) -> Path:
    spec = tmp_path / "hfe"
    shutil.copytree(HFE, spec)
    return spec


@pytest.fixture
def brca(tmp_path: Path) -> Path:
    spec = tmp_path / "brca"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("schema_version: '1.0'\nmodule:\n  name: brca\n")
    shutil.copy(BRCA, spec / "variants.csv")
    return spec


def _hfe_args(spec: Path, table: str, keep: list[str], **extra) -> dict:
    return {
        "spec_dir": str(spec),
        "table": table,
        "keep": keep,
        "reason": "C282Y and the G>A allele at 6:26091590",
        "recorded_by": "test-suite",
        "source_name": "clinvar",
        **extra,
    }


async def test_one_list_keeps_an_rsid_row_and_a_positional_allele(make_client, hfe: Path) -> None:
    rows = _rows(hfe / "variants.csv")
    want = [
        r for r in rows if r["rsid"] == "rs1800562" or (r["start"], r["alts"]) == ("26091590", "A")
    ]
    assert {r["rsid"] for r in want} == {"rs1800562", ""}, "the fixture must mix both shapes"
    async with make_client(offline_settings(workspace=str(hfe.parent))) as client:
        out = (
            await client.call_tool(
                "prune_rows",
                _hfe_args(hfe, "variants.csv", ["rs1800562", "6:26091590:G:A"]),
            )
        ).data
    assert out.refused is None and out.key_column == "variant identity"
    assert _rows(hfe / "variants.csv") == want
    assert "6:26091590:G:T" in out.dropped_keys


async def test_a_position_reaching_two_alleles_is_refused_dry_and_real(
    make_client, hfe: Path
) -> None:
    before = (hfe / "variants.csv").read_bytes()
    args = _hfe_args(hfe, "variants.csv", ["rs1800562", "6:26091590:G"])
    async with make_client(offline_settings(workspace=str(hfe.parent))) as client:
        dry = (await client.call_tool("prune_rows", {**args, "dry_run": True})).data
        real = (await client.call_tool("prune_rows", args)).data
    assert dry.ambiguous_keep == {"6:26091590:G": ["6:26091590:G:A", "6:26091590:G:T"]}
    assert dry.refused and dry.refused == real.refused
    assert (hfe / "variants.csv").read_bytes() == before


async def test_a_dry_run_answers_the_refusal_an_unmatched_value_gets(
    make_client, spec: Path
) -> None:
    args = _args(spec, keep=["rs391829", "rs55886062"])
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        dry = (await client.call_tool("prune_rows", {**args, "dry_run": True})).data
        real = (await client.call_tool("prune_rows", args)).data
    assert real.refused and "match no row" in real.refused
    assert dry.refused == real.refused


async def test_the_founders_keep_one_row_each_where_start_kept_ten(make_client, brca: Path) -> None:
    rows = _rows(brca / "variants.csv")
    starts = {k.split(":")[1] for k in FOUNDERS}
    assert sum(1 for r in rows if r["start"] in starts) == 10
    async with make_client(offline_settings(workspace=str(brca.parent))) as client:
        out = (
            await client.call_tool(
                "prune_rows",
                {
                    "spec_dir": str(brca),
                    "table": "variants.csv",
                    "keep": FOUNDERS,
                    "reason": "the three Ashkenazi founder variants",
                    "recorded_by": "test-suite",
                    "source_name": "clinvar",
                    "dry_run": True,
                },
            )
        ).data
    assert out.refused is None and out.unmatched_keep == []
    assert out.kept == len(FOUNDERS)
    assert out.dropped == len(rows) - len(FOUNDERS)
    assert out.dropped_distinct == len(out.dropped_keys) and not out.dropped_keys_truncated


async def test_a_trim_names_the_studies_it_orphans_as_validate_does(make_client, hfe: Path) -> None:
    keep = ["rs1800562", "6:26091590:G:A"]
    async with make_client(offline_settings(workspace=str(hfe.parent))) as client:
        dry = (
            await client.call_tool("prune_rows", _hfe_args(hfe, "variants.csv", keep, dry_run=True))
        ).data
        real = (await client.call_tool("prune_rows", _hfe_args(hfe, "variants.csv", keep))).data
        report = (await client.call_tool("validate_module", {"spec_dir": str(hfe)})).data
    assert dry.orphaned_studies == real.orphaned_studies
    assert real.orphaned_studies and real.next_step and "studies.csv" in real.next_step
    orphan_warnings = [w for w in report.warnings if ORPHAN in w]
    assert len(orphan_warnings) == 1, "upstream's own orphan check is the independent producer"
    for key in real.orphaned_study_keys:
        assert f"'{key}'" in orphan_warnings[0]
    cited = {
        r["rsid"] or f"{r['chrom']}:{r['start']}:{r['ref']}" for r in _rows(hfe / "studies.csv")
    }
    assert set(real.orphaned_study_keys) == cited - {"rs1800562", "6:26091590:G"}


async def test_the_orphan_list_says_how_many_it_leaves_out(
    make_client, hfe: Path, monkeypatch
) -> None:
    """F235: on the BRCA draft 4,457 distinct study keys were orphaned and the list showed
    50 with no count, reading as 50 BRCA2 positions. The cut is lowered so the real HFE
    studies cross it; the count is checked against the untruncated run."""
    keep = ["rs1800562", "6:26091590:G:A"]
    async with make_client(offline_settings(workspace=str(hfe.parent))) as client:
        whole = (
            await client.call_tool("prune_rows", _hfe_args(hfe, "variants.csv", keep, dry_run=True))
        ).data
        monkeypatch.setattr(provenance, "DROPPED_KEYS_SHOWN", 3)
        cut = (
            await client.call_tool("prune_rows", _hfe_args(hfe, "variants.csv", keep, dry_run=True))
        ).data
    assert whole.orphaned_study_keys_distinct == len(whole.orphaned_study_keys) > 3
    assert not whole.orphaned_study_keys_truncated
    assert cut.orphaned_study_keys == whole.orphaned_study_keys[:3]
    assert cut.orphaned_study_keys_distinct == whole.orphaned_study_keys_distinct
    assert cut.orphaned_study_keys_truncated
    assert f"one of {whole.orphaned_study_keys_distinct} variant" in cut.next_step


async def test_the_same_list_then_trims_the_studies_and_nothing_is_orphaned(
    make_client, hfe: Path
) -> None:
    keep = ["rs1800562", "6:26091590:G:A"]
    studies = _rows(hfe / "studies.csv")
    kept_studies = [
        r
        for r in studies
        if r["rsid"] == "rs1800562" or (r["start"], r["ref"]) == ("26091590", "G")
    ]
    assert kept_studies and len(kept_studies) < len(studies)
    async with make_client(offline_settings(workspace=str(hfe.parent))) as client:
        await client.call_tool("prune_rows", _hfe_args(hfe, "variants.csv", keep))
        between = (await client.call_tool("validate_module", {"spec_dir": str(hfe)})).data
        out = (await client.call_tool("prune_rows", _hfe_args(hfe, "studies.csv", keep))).data
        after = (await client.call_tool("validate_module", {"spec_dir": str(hfe)})).data
    assert out.refused is None and out.orphans_not_counted
    assert _rows(hfe / "studies.csv") == kept_studies
    assert any(ORPHAN in w for w in between.warnings), "the instrument must see the orphans first"
    assert not any(ORPHAN in w for w in after.warnings)
