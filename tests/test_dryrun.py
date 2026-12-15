"""A registry dry run's optional passes reach the author whole (`RM152`, `F44`).

The record under `assets/registry_check_title_quotes` is the polygon's own answer, kept
from a `registry_check(literature=true, acmg=true)` on a module with 69 quotes over three
papers, each quote its paper's title. The registry named all three papers; our projection
dropped the block, and the author read `verdict: true` beside three empty lists.
"""

from __future__ import annotations

import csv
import shutil
from pathlib import Path
from types import UnionType
from typing import get_args

import pytest
from just_dna_registry.models.api import (
    AcmgCheck,
    CheckReport,
    EnrichmentReport,
    FrequencyCheck,
    FunctionConflictEntry,
    IdentifierCheck,
    LiteratureCheck,
    PgxCheck,
)
from pydantic import BaseModel

from just_module_creator.dryrun import PASSES, read_passes
from just_module_creator.settings import Settings

REPO = Path(__file__).resolve().parent.parent
RECORD = REPO / "assets" / "registry_check_title_quotes" / "check_report.json"
TITLED = ["20585324", "24489884", "29500382"]


def _recorded() -> CheckReport:
    return CheckReport.model_validate_json(RECORD.read_text(encoding="utf-8"))


def test_every_optional_pass_upstream_reports_is_projected() -> None:
    """A sixth pass must fail here, not vanish the way four of the five did.

    The optional passes are the `<Something>Check | None` fields of `EnrichmentReport`;
    `placement` and `spelling` are summaries of the always-run tier, not passes.
    """
    blocks = {
        name
        for name, info in EnrichmentReport.model_fields.items()
        if isinstance(info.annotation, UnionType)
        and any(
            isinstance(arg, type) and issubclass(arg, BaseModel) and arg.__name__.endswith("Check")
            for arg in get_args(info.annotation)
        )
    }
    assert "literature" in blocks, "the instrument no longer finds the block it was built for"
    assert set(PASSES) == blocks


def test_the_recorded_title_quotes_are_named() -> None:
    reading = read_passes(_recorded().enrichment, ["literature", "acmg"])

    titles = [line for line in reading.non_blocking if "own title" in line]
    assert len(titles) == 1
    assert titles[0].startswith("literature: 3 paper(s)")
    assert all(pmid in titles[0] for pmid in TITLED)
    # 69 quotes nothing settled is not a pass, and never a finding against the row.
    assert any("69 of 69 quote(s) could not be checked" in line for line in reading.unchecked)
    assert not any("not found in their article" in line for line in reading.non_blocking)
    assert reading.statuses == {
        "frequencies": "not_requested",
        "literature": "ran",
        "identifiers": "not_requested",
        "acmg": "ran",
        "pgx": "not_requested",
    }


def test_a_pass_asked_for_and_never_reached_is_not_one_nobody_asked_for() -> None:
    """On an invalid spec the registry enriches nothing, so the report cannot tell the two."""
    reading = read_passes(None, ["literature"])

    assert reading.statuses["literature"] == "no_answer"
    assert reading.statuses["acmg"] == "not_requested"
    assert len(reading.unchecked) == 1 and reading.unchecked[0].startswith("literature:")


@pytest.mark.parametrize(
    ("block", "status"),
    [
        ({"literature": LiteratureCheck(unreachable=["pubmed"], warnings=["no"])}, "unreachable"),
        ({"literature": LiteratureCheck(retired=["crossref"])}, "retired"),
        ({"literature": LiteratureCheck(warnings=["no studies.csv"])}, "could_not_run"),
        ({"literature": LiteratureCheck(skipped_offline=True)}, "skipped_offline"),
        ({"literature": LiteratureCheck()}, "ran"),
        ({"frequencies": FrequencyCheck(covered=4, skipped_offline=True)}, "skipped_offline"),
        ({"acmg": AcmgCheck(warnings=["no variants.csv"])}, "could_not_run"),
        (
            {"identifiers": IdentifierCheck(checked_genes=3, warnings=["PGS not checked"])},
            "partial",
        ),
        ({"pgx": PgxCheck(skipped=["cpic: declared_use is unstated"])}, "skipped"),
        (
            {"pgx": PgxCheck(sources=["cpic"], routes={"cpic": "skipped"}, skipped=["cpic"])},
            "skipped",
        ),
        (
            {"pgx": PgxCheck(sources=["cpic"], routes={"cpic": "live"}, unreachable=["pharmvar"])},
            "partial",
        ),
        ({"pgx": PgxCheck()}, "could_not_run"),
    ],
)
def test_a_pass_that_did_not_run_never_reads_as_one_that_found_nothing(
    block: dict, status: str
) -> None:
    (name,) = block
    reading = read_passes(EnrichmentReport(**block), [name])

    assert reading.statuses[name] == status
    # Whatever fell short says so, except the arm whose list is the pass's own silence.
    if status not in ("ran", "skipped_offline", "could_not_run"):
        assert any(line.startswith(f"{name}: ") for line in reading.unchecked)


def test_what_each_pass_found_is_named() -> None:
    report = EnrichmentReport(
        frequencies=FrequencyCheck(covered=1, missing=["16:53786615:T:A"]),
        literature=LiteratureCheck(
            missing_pmids=["99999999"], quotes_authored=5, quotes_found=2, quotes_unchecked=1
        ),
        identifiers=IdentifierCheck(checked_traits=1, stale_pgs=["PGS000001 is absent"]),
        acmg=AcmgCheck(checked=2, list_version="3.3", mismatches=["HFE is listed (rows 1, 2)"]),
        pgx=PgxCheck(
            sources=["cpic"],
            conflicts=[
                FunctionConflictEntry(
                    gene="CYP2C19", allele="*2", authored="normal", reported="none", source="cpic"
                )
            ],
        ),
    )
    said = "\n".join(read_passes(report, PASSES).non_blocking)

    for expected in (
        "frequencies: 1 allele(s)",
        "16:53786615:T:A",
        "99999999",
        "literature: 2 of 5 quote(s) were not found",
        "PGS000001 is absent",
        "acmg: 1 gene(s)",
        "CYP2C19 *2: you say normal, cpic reports none",
    ):
        assert expected in said


class _Registry:
    """Answers one dry run with a recorded report, and keeps what it was asked."""

    def __init__(self, report: CheckReport) -> None:
        self.report = report
        self.asked: dict = {}

    def check(self, namespace, name, spec_dir, **kwargs):
        self.asked = kwargs
        return self.report

    def validate(self, namespace, name, spec_dir, **kwargs):
        return self.report.validation


def _spec(tmp_path: Path, quotes: list[str]) -> Path:
    """`assets/fto_bmi` with one studies row per quote, all citing its own first paper."""
    spec = tmp_path / "fto_bmi"
    shutil.copytree(REPO / "assets" / "fto_bmi", spec)
    path = spec / "studies.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = list(reader.fieldnames or [])
        first = next(iter(reader))
    assert "pmid" in columns
    if "provenance_quote" not in columns:
        columns.append("provenance_quote")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows({**first, "provenance_quote": quote} for quote in quotes)
    return spec


async def _call(make_client, monkeypatch, tmp_path, tool: str, spec: Path, **extra):
    from just_module_creator.tools import registry

    stub = _Registry(_recorded())
    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: stub)
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args = {"namespace": "test-sheep", "name": "fto_bmi", "spec_dir": str(spec), **extra}
    async with make_client(settings=settings) as client:
        payload = (await client.call_tool(tool, args)).structured_content
    return payload, stub


async def test_registry_check_names_the_title_quotes_the_registry_found(
    make_client, monkeypatch, tmp_path
) -> None:
    """The F44 probe itself, over the wire: the call that came back with three empty lists."""
    title = "Item-level analyses reveal genetic heterogeneity in neuroticism."
    spec = _spec(tmp_path, [title, title, title])
    payload, stub = await _call(
        make_client, monkeypatch, tmp_path, "registry_check", spec, literature=True, acmg=True
    )

    assert stub.asked["literature"] is True and stub.asked["pgx"] is False
    assert payload["verdict"] is True and payload["blocking"] == []
    assert payload["passes"]["literature"] == "ran"
    assert payload["passes"]["frequencies"] == "not_requested"
    said = payload["non_blocking"]
    assert any("own title" in line and "29500382" in line for line in said)
    ours = [line for line in said if "not by the registry" in line]
    assert len(ours) == 1 and "3 rows" in ours[0] and "Item-level analyses" in ours[0]


@pytest.mark.parametrize("tool", ["registry_check", "registry_validate"])
async def test_distinct_quotes_yield_no_line_of_ours(
    make_client, monkeypatch, tmp_path, tool
) -> None:
    spec = _spec(tmp_path, ["The first passage.", "A second passage.", ""])
    payload, _ = await _call(make_client, monkeypatch, tmp_path, tool, spec)

    assert payload["valid"] is True
    assert not any("not by the registry" in line for line in payload["non_blocking"])


async def test_registry_validate_says_it_too_and_claims_no_pass(
    make_client, monkeypatch, tmp_path
) -> None:
    spec = _spec(tmp_path, ["One sentence.", "One sentence."])
    payload, _ = await _call(make_client, monkeypatch, tmp_path, "registry_validate", spec)

    assert any("2 rows" in line for line in payload["non_blocking"])
    assert payload["passes"] == {} and payload["verdict"] is None


async def test_a_studies_csv_that_will_not_decode_leaves_the_answer_to_the_registry(
    make_client, monkeypatch, tmp_path
) -> None:
    spec = _spec(tmp_path, ["One sentence.", "One sentence."])
    (spec / "studies.csv").write_bytes(b"pmid,provenance_quote\n11788828,\xff\xfe\n")
    payload, _ = await _call(make_client, monkeypatch, tmp_path, "registry_check", spec)

    assert payload["verdict"] is True
    assert not any("not by the registry" in line for line in payload["non_blocking"])
