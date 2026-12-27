"""F335: rows a fixed drafter no longer writes stay in the table, so something must name them.

The table is the tester's: `test_clawbio_pgx_cyp2c9`, drafted from CPIC before upstream's RM754.
Its 12 phenytoin rows give CYP2C9-only advice CPIC keys on CYP2C9 and HLA-B together.
"""

import csv
import shutil
from pathlib import Path

import pytest
from conftest import offline_settings

from just_module_creator.authored_checks import findings_for_csv_text, findings_for_spec_dir

ASSETS = Path(__file__).resolve().parent.parent / "assets"
OLD = ASSETS / "cpic_redraft_keeps_withdrawn_rows" / "diplotypes_before.csv"
FRESH = ASSETS / "cpic_redraft_keeps_withdrawn_rows" / "diplotypes_fresh_draft.csv"


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture
def spec(tmp_path: Path) -> Path:
    spec = tmp_path / "cyp2c9"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("schema_version: '1.0'\nmodule:\n  name: cyp2c9\n")
    shutil.copy(OLD, spec / "diplotypes.csv")
    return spec


def test_advice_that_names_another_genes_allele_is_reported_once_per_drug() -> None:
    held = sum(r["drug"] == "phenytoin" for r in _rows(OLD))
    assert held == 12
    [finding] = findings_for_csv_text("diplotypes.csv", OLD.read_text(encoding="utf-8"))
    assert finding.level == "warning"
    assert finding.message.startswith(f"CYP2C9, phenytoin: {held} row(s)")
    assert "HLA-B" in finding.message


def test_the_same_module_without_those_rows_is_silent() -> None:
    # The denominator: 30 drug rows and 6 phenotype rows, every one read and none reported.
    assert len(_rows(FRESH)) == 36
    assert findings_for_csv_text("diplotypes.csv", FRESH.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize(
    "conclusion", ["Applies to CYP2C9*3 carriers.", "HLA-B is a different gene."]
)
def test_the_rows_own_gene_and_a_bare_gene_name_are_not_reported(conclusion: str) -> None:
    text = f"gene,drug,conclusion\nCYP2C9,phenytoin,{conclusion}\n"
    assert findings_for_csv_text("diplotypes.csv", text) == []


async def test_validate_module_names_the_rows(make_client, spec: Path) -> None:
    assert findings_for_spec_dir(spec)
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        out = (await client.call_tool("validate_module", {"spec_dir": str(spec)})).data
    assert any("phenytoin: 12 row(s)" in f.message for f in out.authored_findings)


def _prune(spec: Path, keep: list[str], key_column: str = "drug", **extra) -> dict:
    return {
        "spec_dir": str(spec),
        "table": "diplotypes.csv",
        "key_column": key_column,
        "keep": keep,
        "reason": "CPIC keys phenytoin on CYP2C9 and HLA-B together",
        "recorded_by": "test-suite",
        "source_name": "cpic",
        **extra,
    }


async def test_an_empty_keep_value_keeps_the_rows_that_name_no_drug(
    make_client, spec: Path
) -> None:
    before = _rows(spec / "diplotypes.csv")
    others = sorted({r["drug"] for r in before} - {"phenytoin", ""})
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        without = (await client.call_tool("prune_rows", _prune(spec, others, dry_run=True))).data
        assert (without.dropped, without.blank_key_rows) == (18, 6)
        out = (await client.call_tool("prune_rows", _prune(spec, [*others, ""]))).data
    assert (out.dropped, out.blank_key_rows, out.dropped_keys) == (12, 0, ["phenytoin"])
    assert _rows(spec / "diplotypes.csv") == [r for r in before if r["drug"] != "phenytoin"]
    assert findings_for_spec_dir(spec) == []


async def test_an_empty_keep_value_that_matches_nothing_is_refused_like_any_other(
    make_client, spec: Path
) -> None:
    before = (spec / "diplotypes.csv").read_bytes()
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        out = (await client.call_tool("prune_rows", _prune(spec, ["CYP2C9", ""], "gene"))).data
    # Every row names the gene, so here `""` is the typo case the refusal exists for, and it is
    # shown rather than printed as nothing.
    assert out.unmatched_keep == [""]
    assert out.refused and '""' in out.refused
    assert (spec / "diplotypes.csv").read_bytes() == before
