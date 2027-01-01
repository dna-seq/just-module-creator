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
from typing import Any, get_args

import pytest
from just_dna_compiler.compiler.resolution_step import unplaced_refusal
from just_dna_format.spec import VariantRow
from just_dna_registry.models.api import (
    AcmgCheck,
    AlleleMismatchEntry,
    AnswerUsageEntry,
    CheckReport,
    ClinSigComparisonSummary,
    ClinSigConflictEntry,
    DoiCitationEntry,
    EnrichmentReport,
    FrequencyCheck,
    FunctionConflictEntry,
    HlaAssignmentSummary,
    IdentifierCheck,
    LaneAgreementCheck,
    LiteratureCheck,
    PgxCheck,
    PlacementSummary,
    RefMismatchEntry,
    RsidWarningEntry,
    SpeciesDeclined,
    SpeciesLinkReport,
    SpellableDeletionEntry,
    SpellingSummary,
    StaleRsidEntry,
    ThresholdSideEntry,
    VrsCoverage,
)
from pydantic import BaseModel

from just_module_creator import dryrun
from just_module_creator.dryrun import PASSES, read_passes
from just_module_creator.settings import Settings
from just_module_creator.tools import registry
from just_module_creator.tools.registry import _preflight

REPO = Path(__file__).resolve().parent.parent


def _report(**fields: Any) -> EnrichmentReport:
    """The registry's report from keyword fields. Its 0.44 fields default by a positional
    `Field(None, ...)`, which pyright reads as required, so tests validate instead of calling."""
    return EnrichmentReport.model_validate(fields)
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
        "repeat_bands": "not_requested",
        "drug_labels": "not_requested",
        "variant_impact": "not_requested",
        "litvar": "not_requested",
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
    reading = read_passes(_report(**block), [name])

    assert reading.statuses[name] == status
    # Whatever fell short says so, except the arm whose list is the pass's own silence.
    if status not in ("ran", "skipped_offline", "could_not_run"):
        assert any(line.startswith(f"{name}: ") for line in reading.unchecked)


def test_what_each_pass_found_is_named() -> None:
    report = _report(
        frequencies=FrequencyCheck(covered=1, missing=["16:53786615:T:A"]),
        literature=LiteratureCheck(
            missing_pmids=["99999999"],
            quotes_authored=5,
            quotes_checked=4,
            quotes_found=2,
            quotes_unchecked=1,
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
        "literature: 2 of 4 quote(s) a retrieved text could settle were not found",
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


# --------------------------------------------------------------------------- #
# The tier that always runs (RM154)
# --------------------------------------------------------------------------- #


def _partition(model: type[BaseModel], read: set[str], left_out: set[str], anchor: str) -> None:
    fields = set(model.model_fields)
    assert anchor in fields, "the instrument no longer finds the field it was built for"
    assert anchor in read
    assert not read & left_out, "a field is both read and left out"
    assert fields == read | left_out, (
        f"{model.__name__}: unaccounted {sorted(fields - read - left_out)}, "
        f"gone upstream {sorted((read | left_out) - fields)}"
    )


def test_every_field_of_the_always_run_tier_is_read_or_left_out_with_a_reason() -> None:
    """A field upstream adds fails here, rather than being dropped the way RM154 found them."""
    _partition(
        EnrichmentReport,
        set(dryrun.ALWAYS_RUN_READ) | set(PASSES),
        set(dryrun.ALWAYS_RUN_LEFT_OUT),
        "allele_mismatches",
    )
    assert not set(dryrun.ALWAYS_RUN_READ) & set(PASSES)
    _partition(
        PlacementSummary, set(dryrun.PLACEMENT_READ), set(dryrun.PLACEMENT_LEFT_OUT), "withheld"
    )
    _partition(
        SpellingSummary, set(dryrun.SPELLING_READ), set(dryrun.SPELLING_LEFT_OUT), "findings"
    )
    _partition(VrsCoverage, set(dryrun.VRS_READ), set(), "unmintable_reasons")
    for reason in [
        *dryrun.ALWAYS_RUN_LEFT_OUT.values(),
        *dryrun.PLACEMENT_LEFT_OUT.values(),
        *dryrun.SPELLING_LEFT_OUT.values(),
    ]:
        assert len(reason) > 20, "a field left out carries its reason"


_MISMATCH = AlleleMismatchEntry(
    rsid="rs1801133", genotype="C/T", loci=["1:11796321 G>A"], offered=["G/A"], strand_flip=True
)

#: One populated value per field read: each alone must yield a line of its own.
_ONE_EACH = {
    # Registry 0.45 (RM686): zero is the reading that needs a line; a count above it does not.
    "subjects": 0,
    "unresolved": ["rs1801133"],
    "unreachable_rsids": ["rs6567160"],
    "unanchored_rsids": ["rs1799945"],
    "non_nucleotide_rsids": ["rs1800562"],
    "allele_mismatches": [_MISMATCH],
    "reference_rejected_loci": ["rs1800562 6:26092913"],
    "placement": PlacementSummary(contested=["rs1800562"]),
    "spelling": SpellingSummary(checked=3, findings=["variants.csv rs1800562 6:26092913"]),
    "ref_mismatches": [
        RefMismatchEntry(
            variant_key="6:26092913:G:A", chrom="6", start=26092913, claimed="A", actual="G",
            genome_build="GRCh38",
        )
    ],
    "clin_sig_conflicts": [
        ClinSigConflictEntry(
            variant_key="6:26092913:G:A", chrom="6", start=26092913, authored="benign",
            clinvar="pathogenic", opposed=True, confidence="reviewed by expert panel",
        )
    ],
    "clin_sig_not_checked": "no_snapshot",
    "stale_rsids": [
        StaleRsidEntry(rsid="rs1800562", state="merged", current="rs1800563", fatal=False)
    ],
    "rsid_warnings": [
        RsidWarningEntry(
            rsid="rs1800562", state="withdrawn", code="rsid_retracted_but_placed",
            warning="dbSNP withdrew rs1800562, but a resolution row still places it",
        )
    ],
    "par_twins_dropped": ["rs2534636 Y:2786855"],
    "vrs": VrsCoverage(
        alleles=4, identified=3, complete=False, unmintable_reasons={"no refget table": 1}
    ),
    "notes": ["no local snapshot for ensembl; resolution used the live APIs instead"],
    "clin_sig_comparison": ClinSigComparisonSummary(compared=0, no_record=1, not_asked=0),
    "hla_assignment": HlaAssignmentSummary(
        subjects=2, findings=None, skipped="no_reference", detail="no allele lists held"
    ),
    "answer_usage": [
        AnswerUsageEntry(
            source="clinvar", release="2026-12-08", stored=12, live=3, store_enabled=True
        )
    ],
    "declined": SpeciesDeclined(pass_name="enrich", source="ClinVar, dbSNP", species=9615),
    "species_link": SpeciesLinkReport(
        species="canis_lupus_familiaris", genome_build="ROS_Cfam_1.0", served="ROS_Cfam_1.0",
        outcome="asked",
    ),
    # CFTR F508del at its GRCh38 anchor, written as the symbol a VCF never uses for it.
    "spellable_deletions": [
        SpellableDeletionEntry(chrom="7", start=117559590, token="<DEL:3>", ref="ATCT", alt="A")
    ],
    "spellable_deletions_not_checked": "no_reference",
    "withheld_rsids": {"ref_mismatch": ["rs850683"]},
    "partially_withheld_rsids": {"off_contig": ["rs850683"]},
}


def _lines(reading: dryrun.AlwaysRunReading) -> list[str]:
    return reading.blocking + reading.non_blocking + reading.unchecked


@pytest.mark.parametrize("name", sorted(dryrun.ALWAYS_RUN_READ))
def test_each_field_read_yields_a_line_of_its_own(name: str) -> None:
    """Declared read is not read: an empty report against the same with one field filled."""
    value = _ONE_EACH[name]
    empty = _lines(dryrun.read_always_run(_report(), strict=True))
    filled = _lines(dryrun.read_always_run(_report(**{name: value}), strict=True))
    assert empty == [], "an empty report says nothing"
    assert filled, f"{name} filled alone yields no line"


def test_a_declined_species_says_its_empty_findings_are_not_checked() -> None:
    """Registry 0.44: beside `declined` every empty list means not asked, so that line leads the
    unchecked ones; Ensembl's species link reads by outcome, an unknown one as not asked."""

    def reading(**fields) -> dryrun.AlwaysRunReading:
        return dryrun.read_always_run(_report(**fields), strict=True)

    declined = _ONE_EACH["declined"]
    first = reading(declined=declined, notes=["a later note"])
    assert "taxon 9615" in first.unchecked[0] and "not checked" in first.unchecked[0]
    assert "positions excepted" not in first.unchecked[0]
    asked = reading(declined=declined, species_link=_ONE_EACH["species_link"])
    assert "positions excepted" in asked.unchecked[0]
    assert any("author" in line and "GRCh38" in line for line in asked.non_blocking)

    def link(outcome: str) -> SpeciesLinkReport:
        return SpeciesLinkReport(
            species="canis_lupus_familiaris", genome_build="CanFam3.1", served="ROS_Cfam_1.0",
            outcome=outcome,
        )

    other = reading(species_link=link("other_build"))
    assert "ROS_Cfam_1.0" in other.unchecked[0] and not other.non_blocking
    offline = reading(species_link=link("not_asked"))
    assert offline.rerun_online and "offline=false" in offline.unchecked[0]
    assert "Re-run" in reading(species_link=link("unreachable")).unchecked[0]
    assert "not asked" in reading(species_link=link("lifted")).unchecked[0]


def test_a_partial_deletion_check_says_its_list_is_partial() -> None:
    both = dryrun.read_always_run(
        _report(
            spellable_deletions=_ONE_EACH["spellable_deletions"],
            spellable_deletions_not_checked="no_reference",
        ),
        strict=True,
    )
    assert "7:117559590 <DEL:3> = ATCT>A" in both.non_blocking[0]
    assert both.unchecked == ["symbolic deletions: the list above is partial: no_reference"]


def test_the_clin_sig_comparison_hla_check_and_stored_answers_say_only_what_they_add() -> None:
    """Registry 0.40's three always-run fields. An empty conflict list over values ClinVar
    has no record for is a comparison with nothing; the values never asked reach `notes` as
    the registry's own sentence, so they get no second line; an HLA check with `findings:
    null` compared nothing, while `0` is an answer; stored answers are said only where some
    subject came from one."""
    def lines(**fields) -> list[str]:
        return _lines(dryrun.read_always_run(_report(**fields), strict=True))

    conflict = _ONE_EACH["clin_sig_conflicts"]
    counted = lines(
        clin_sig_conflicts=conflict,
        clin_sig_comparison=ClinSigComparisonSummary(compared=7, no_record=0, not_asked=0),
    )
    assert counted == [
        "1 clin_sig call(s) (of 7 compared) disagree with ClinVar — never blocking, and worth "
        "reading: the compiler leaves your row alone."
    ]
    no_record = " ".join(
        lines(clin_sig_comparison=ClinSigComparisonSummary(compared=0, no_record=3, not_asked=0))
    )
    assert "3 authored clin_sig value(s)" in no_record and "no record" in no_record
    assert lines(
        clin_sig_comparison=ClinSigComparisonSummary(
            compared=5, no_record=0, not_asked=2, not_asked_reasons={"no_locus": 2}
        )
    ) == [], "the registry's own partial sentence arrives in notes"

    skipped = lines(hla_assignment=_ONE_EACH["hla_assignment"])
    assert len(skipped) == 1 and "compared none of 2" in skipped[0]
    assert "no_reference" in skipped[0] and "operator" in skipped[0]
    clean = HlaAssignmentSummary(subjects=2, findings=0, release="3.62.0", detail="")
    assert lines(hla_assignment=clean) == [], "0 is an answer: nothing deleted"
    found = HlaAssignmentSummary(
        subjects=2, findings=1, release="3.62.0", detail="HLA-B*57:01:99 is not assigned"
    )
    assert lines(hla_assignment=found) == [
        "1 of 2 HLA allele name(s) are deleted or never assigned in IPD-IMGT/HLA 3.62.0: "
        "HLA-B*57:01:99 is not assigned"
    ]

    live_only = AnswerUsageEntry(source="ensembl", release="115", stored=0, live=9)
    assert lines(answer_usage=[live_only]) == [], "every subject asked live: nothing to add"
    stored = " ".join(lines(answer_usage=[live_only, *_ONE_EACH["answer_usage"]]))
    assert "clinvar 2026-12-08: 12 stored, 3 live" in stored and "ensembl" not in stored


def test_literature_counts_misses_out_of_what_a_text_settled_and_names_what_it_never_read() -> None:
    """Registry 0.40's note, §3: `quotes_found` is out of `quotes_checked`, not
    `quotes_authored`. The old arithmetic (authored - found - unchecked) agreed with it only
    while every quote was either settled or unchecked; with unexamined quotes and DOI-only
    citations the counts beside `missing_pmids` are what an empty list must be read against."""
    block = LiteratureCheck(
        quotes_authored=9,
        quotes_checked=4,
        quotes_found=3,
        quotes_unchecked=5,
        quotes_unexamined=2,
        fulltext_misses=["11788828"],
        citations_without_pmid=3,
        quotes_without_pmid=1,
        doi_citations=[
            DoiCitationEntry(doi="10.1038/ng.3654", exists=True, asked=True),
            DoiCitationEntry(doi="10.1007/s00125-019-4880-7", exists=None, asked=False),
        ],
    )
    reading = read_passes(_report(literature=block), PASSES)
    found = "\n".join(reading.non_blocking)
    unchecked = "\n".join(reading.unchecked)
    assert "1 of 4 quote(s) a retrieved text could settle were not found" in found
    assert "PMID 11788828, and the registry leaves it open" in unchecked
    assert "look at those first" not in found, "an open case is not the claim to look at first"
    assert "5 of 9 quote(s) could not be checked" in unchecked
    assert "2 of them were never looked up" in unchecked and "enrich_literature_pass" in unchecked
    assert "3 row(s) are cited with `pmid=NONE`, 1 of them quoted" in unchecked
    assert "10.1007/s00125-019-4880-7" in unchecked and "10.1038/ng.3654" not in unchecked


def test_a_miss_on_an_article_with_unread_supplements_is_unchecked() -> None:
    """Registry 0.44, in the state enricher 0.14 emits: `fulltext_misses` are rows whose quotes are
    still unsettled (counted in `quotes_unchecked`), apart from the settled misses. One settled miss
    on a third paper, which registry 0.46 names in `quotes_not_found`: the one to look at first.
    11788828's text lacks its quote and no unread file is named; 20231535's supplements went
    unread. Both are still open, so both are unchecked."""
    block = LiteratureCheck(
        quotes_authored=4,
        quotes_checked=2,
        quotes_found=1,
        quotes_unchecked=2,
        fulltext_misses=["11788828", "20231535"],
        quotes_not_found=["17554300"],
        unread_supplements={"20231535": {"size cap": ["MOESM1_ESM.xlsx"]}},
    )
    reading = read_passes(_report(literature=block), PASSES)
    found = "\n".join(reading.non_blocking)
    unchecked = "\n".join(reading.unchecked)
    assert "1 of 2 quote(s) a retrieved text could settle were not found in it." in found
    [first] = [line for line in reading.non_blocking if "look at those first" in line]
    assert "17554300" in first and "11788828" not in found and "20231535" not in found
    assert "17554300" not in unchecked and "PMID 11788828, and" in unchecked
    assert "PMID 20231535, but supplementary files of that article" in unchecked
    assert "size cap" in unchecked and "unchecked, not missing" in unchecked


def test_a_withheld_animal_rsid_is_an_answer_or_a_rerun_by_its_reason() -> None:
    """Registry 0.46 (RM731): a settled reason is a cause to fix, an unreadable base a re-run, and
    an rsID with another position is reported though nothing is unresolved."""
    report = _report(
        unresolved=["rs850683", "rs24748362"],
        withheld_rsids={"ref_mismatch": ["rs850683"], "ref_unreadable": ["rs24748362"]},
    )
    reading = dryrun.read_always_run(report, strict=True)
    [settled] = [line for line in reading.blocking if "rs850683" in line]
    assert "`ref_mismatch`" in settled and "resolution.csv" in settled and reading.settled
    assert reading.rerun == ["rs24748362"] and "rs24748362" not in " ".join(reading.blocking)
    assert any("rs24748362" in line and "Re-run" in line for line in reading.unchecked)
    remedy = dryrun.cache_remedy_misapplied([dryrun.UNPLACED_REFUSAL], reading.causes)
    assert remedy and "rs850683" in remedy and "rs24748362" not in remedy

    partial = dryrun.read_always_run(
        _report(partially_withheld_rsids={"off_contig": ["rs850683"]}), strict=True
    )
    assert partial.blocking == [] and "off_contig (rs850683)" in " ".join(partial.non_blocking)


def test_variant_impact_says_each_side_of_the_threshold_and_what_decides_a_straddle() -> None:
    """Registry 0.44 (RM658): `sides` and `side_counts`; a straddling allele is undecided."""
    block = LaneAgreementCheck(
        compared=3,
        sides=[
            ThresholdSideEntry(
                variant="6:26001343 G>A", side="straddles", tier="snapshot",
                phred_lo=2.80, phred_hi=2.81,
            ),
            ThresholdSideEntry(
                variant="6:26090951 C>G", side="below", tier="snapshot", phred_lo=0.4, phred_hi=0.4
            ),
        ],
        side_counts={"above": 1, "below": 1, "straddles": 1},
    )
    reading = read_passes(_report(variant_impact=block), PASSES)
    found = "\n".join(reading.non_blocking)
    unchecked = "\n".join(reading.unchecked)
    assert "1 above, 1 below, 1 straddles" in found
    assert "1 allele(s) straddle the threshold, undecided: 6:26001343 G>A" in unchecked
    assert "6:26090951" not in unchecked
    assert "`offline=false`" in unchecked and "non_commercial" in unchecked


def test_an_allele_gnomad_answered_with_an_error_is_unchecked_never_missing() -> None:
    """Registry 0.40: `frequencies.unanswered` holds what gnomAD answered with an error."""
    block = FrequencyCheck(covered=3, missing=["16:53786615:T:A"], unanswered=["11:5227002:T:A"])
    reading = read_passes(_report(frequencies=block), PASSES)
    assert any("16:53786615:T:A" in line for line in reading.non_blocking), "the instrument"
    unchecked = [line for line in reading.unchecked if "11:5227002:T:A" in line]
    assert len(unchecked) == 1 and "error" in unchecked[0] and "Re-run" in unchecked[0]
    assert not any("11:5227002:T:A" in line for line in reading.non_blocking)


def test_an_rsid_state_from_dbsnps_history_says_so() -> None:
    """Registry 0.40: `live_asked: false` is dbSNP's history answering while dbSNP was out."""
    report = _report(
        stale_rsids=[
            StaleRsidEntry(
                rsid="rs1800562", state="merged", current="rs1800563", fatal=False,
                live_asked=False,
            ),
            StaleRsidEntry(rsid="rs1799945", state="merged", current="rs1799946", fatal=False),
        ]
    )
    said = " ".join(dryrun.read_always_run(report, strict=True).non_blocking)
    assert "rs1800562 is merged (now rs1800563), from dbSNP's history while dbSNP was out" in said
    assert "rs1799945 is merged (now rs1799946)" in said
    assert said.count("from dbSNP's history") == 1, "null `live_asked` adds nothing"


def test_a_replayed_rsid_state_says_it_was_stored() -> None:
    """Registry 0.44: `replayed: true` is the server's stored answer for the dbSNP build in force,
    on `stale_rsids` and on `rsid_warnings`; `false` and `null` add nothing."""
    for model in (StaleRsidEntry, RsidWarningEntry):
        assert "replayed" in model.model_fields, f"upstream's field name on {model.__name__}"
    report = _report(
        declined=None,
        species_link=None,
        stale_rsids=[
            StaleRsidEntry(
                rsid="rs1800562", state="merged", current="rs1800563", fatal=False, replayed=True
            ),
            StaleRsidEntry(
                rsid="rs1799945", state="merged", current="rs1799946", fatal=False, replayed=False
            ),
        ],
        rsid_warnings=[
            RsidWarningEntry(
                rsid="rs1800562", state="withdrawn", warning="withdrawn, still placed",
                replayed=True,
            )
        ],
    )
    said = " ".join(dryrun.read_always_run(report, strict=True).non_blocking)
    stored = ", a stored answer replayed for the dbSNP build in force"
    assert f"rs1800562 is merged (now rs1800563){stored}" in said, said
    assert f"rs1800562 (withdrawn{stored}): withdrawn, still placed" in said, said
    assert "rs1799945 is merged (now rs1799946)" in said, "the instrument: the row is read"
    assert said.count("a stored answer replayed") == 2, "`replayed: false` adds nothing"


def test_an_unresolved_position_names_its_cause_and_upstreams_remedy() -> None:
    """Under strict the author read only "N position(s) did not resolve"; the registry said more."""
    report = _report(
        unresolved=["rs1801133", "rs1800562", "rs1799945"],
        allele_mismatches=[_MISMATCH],
        placement=PlacementSummary(withheld=["rs1800562"], contested=["rs1800562"]),
        unanchored_rsids=["rs1799945"],
    )
    reading = dryrun.read_always_run(report, strict=True)

    assert reading.causes == {
        "allele_mismatch_other_strand": [
            "rs1801133 (genotype C/T; the source offers G/A)"
        ],
        "placement_withheld": ["rs1800562"],
        "unanchored": ["rs1799945"],
    }
    blocking = " ".join(reading.blocking)
    assert "3 position(s) did not resolve" in blocking
    assert "other strand" in blocking and "author chrom/start" in blocking
    # A withheld rsID is contested too; it is said once, as the cause.
    assert not any(line.startswith("placement:") for line in reading.non_blocking)
    # Only the transient cause says re-run, and it is not a blocker of its own.
    assert reading.rerun == ["rs1799945"]
    assert any("transient" in u for u in reading.unchecked)
    assert "transient" not in blocking
    assert reading.settled


def test_causes_ride_with_the_unresolved_line_outside_strict() -> None:
    report = _report(unresolved=["rs1801133"], allele_mismatches=[_MISMATCH])
    reading = dryrun.read_always_run(report, strict=False)
    assert reading.blocking == []
    assert any(line.startswith("unresolved: 1 (rs1801133") for line in reading.non_blocking)
    assert not reading.settled


def _check_with(enrichment: dict, *, validation: dict | None = None, would_publish: bool):
    recorded = _recorded()
    assert recorded.enrichment is not None
    report = recorded.model_copy(
        update={
            "enrichment": recorded.enrichment.model_copy(update=enrichment),
            "validation": recorded.validation.model_copy(update=validation or {}),
            "would_publish": would_publish,
        }
    )
    return _preflight(
        report,
        spec_dir="/tmp/spec",
        namespace="test-ns",
        name="m",
        target="test",
        registry_url="https://polygon",
        requested=(),
    )


def test_the_recorded_clean_report_lists_no_shortfall_of_the_always_run_tier() -> None:
    """`nothing_to_check` and a complete VRS coverage are answers, not gaps."""
    out = _check_with({}, would_publish=True)
    joined = " ".join(out.unchecked + out.non_blocking)
    assert "placement:" not in joined and "vrs:" not in joined and "spelling:" not in joined
    assert out.unresolved_causes == {}


def test_an_unanchored_refusal_says_rerun_and_a_mixed_one_says_both() -> None:
    strict = {"strict": True}
    only_transient = _check_with(
        {"unresolved": ["rs1799945"], "unanchored_rsids": ["rs1799945"]},
        validation=strict,
        would_publish=False,
    )
    assert only_transient.rerun_rather_than_fix == ["rs1799945"]
    assert "before changing the spec" in only_transient.next_step

    mixed = _check_with(
        {
            "unresolved": ["rs6567160", "rs1801133"],
            "unreachable_rsids": ["rs6567160"],
            "allele_mismatches": [_MISMATCH],
        },
        validation=strict,
        would_publish=False,
    )
    assert mixed.rerun_rather_than_fix == ["rs6567160"]
    assert "before changing the spec" not in mixed.next_step
    assert "two kinds of reason" in mixed.next_step


def test_a_format_advisory_reaches_a_bare_validate() -> None:
    validation = _recorded().validation.model_copy(
        update={"format_advisory": "the caller runs just-dna-format 0.11.2, this instance 0.11.0"}
    )
    out = _preflight(
        validation,
        spec_dir="/tmp/spec",
        namespace="test-ns",
        name="m",
        target="test",
        registry_url="https://polygon",
    )
    assert out.verdict is None
    assert any(line.startswith("format: the caller runs") for line in out.non_blocking)


def test_the_strict_refusals_cache_remedy_is_said_not_to_apply_to_an_answered_cause() -> None:
    """F284: `errors` prescribed a cache or a looser gate for rows the registry had diagnosed.

    The refusal is the compiler's own (`unplaced_refusal`), so a rewording upstream fails here.
    The tester's polygon run: rs429358 fits only on the other strand; a transient rsID beside it
    keeps the re-run remedy and is not named.
    """
    rows = [
        VariantRow(rsid=rsid, genotype="A/G", state="risk", conclusion="probe")
        for rsid in ("rs1801133", "rs6567160")
    ]
    # Compiler 0.12 (RM584) words the refusal per cause and needs to know the table's state;
    # the registry's dry run compiles with the resolution table it derived, which lacks these keys.
    refusal = unplaced_refusal(rows, {})
    assert refusal and dryrun.UNPLACED_REFUSAL in refusal[0], "the anchor left upstream's sentence"

    out = _check_with(
        {
            "unresolved": ["rs1801133", "rs6567160"],
            "allele_mismatches": [_MISMATCH],
            "unreachable_rsids": ["rs6567160"],
        },
        validation={"strict": True, "errors": refusal},
        would_publish=False,
    )
    assert out.errors == refusal, "upstream's sentence stays verbatim"
    assert out.blocking[0].startswith("1 validation error(s)")
    line = out.blocking[1]
    assert "does not cure 1 of those rows: rs1801133." in line
    assert "rs6567160" not in line

    # Without the refusal, or with only a transient cause, nothing is added.
    assert dryrun.cache_remedy_misapplied([], out.unresolved_causes) is None
    assert dryrun.cache_remedy_misapplied(refusal, {"unreachable": ["rs6567160"]}) is None


def test_a_withdrawn_rsid_still_placed_warns_and_never_blocks() -> None:
    """0.39 (format 0.12, RM546): the enricher moves a placed withdrawal out of `stale_rsids`."""
    report = _report(rsid_warnings=_ONE_EACH["rsid_warnings"])
    reading = dryrun.read_always_run(report, strict=True)
    assert reading.blocking == []
    assert not reading.settled
    assert reading.non_blocking == [
        "1 rsID(s) drew a currency warning that does not refuse: rs1800562 (withdrawn): "
        "dbSNP withdrew rs1800562, but a resolution row still places it."
    ]
