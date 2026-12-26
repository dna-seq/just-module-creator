"""Refreshing a derived sidecar: what survives, what is refused, what is recoverable.

Hermetic. The offline ceiling means no pass here reaches a source, and the tool
refuses outright when it is offline — so the classification half is exercised by
substituting the *pass invoker*, which is the network boundary, exactly as
`test_passes.py` substitutes `_run_pass` for a gnomAD outage. The transformation
under test is ours: capture, verify, delete, classify, reapply. The models, the
fact-field tuples and the signature functions are the real upstream ones
throughout, and every expectation is computed from them rather than pasted.
"""

from __future__ import annotations

import ast
import csv
import inspect
import io
import json
import shutil
from dataclasses import fields, replace
from importlib import metadata
from pathlib import Path
from types import SimpleNamespace

import pytest
from conftest import KNOWN_REGISTRY_LAG, REFERENCE_EXAMPLES, offline_settings, registry_lag
from fastmcp.exceptions import ToolError
from just_dna_compiler import hints
from just_dna_enricher.answer_store import AnswerRun, AnswerUsage
from just_dna_enricher.assertions import ClinicalAssertionResult
from just_dna_enricher.catalog_terms import ScoreReport, prepare_catalog_terms
from just_dna_enricher.enrich import EnrichmentError, SubjectDrift
from just_dna_enricher.frequencies import (
    FrequencyEnrichmentError,
    FrequencyResult,
    FrequencyUnavailable,
)
from just_dna_enricher.gene_metrics import GeneMetricsResult
from just_dna_enricher.gene_validity import GeneValidityUnavailable
from just_dna_enricher.identifiers import IdentifierUnavailable
from just_dna_format.frequency import FrequencyRow
from just_dna_format.gene_metrics import GeneMetricsRow
from just_dna_format.gene_validity import GeneValidityRow
from just_dna_format.integrity import resolution_signature
from just_dna_format.layout import DERIVED_SUBDIR, preferred_spelling
from just_dna_format.resolution import RESOLUTION_FACT_FIELDS, ResolutionRow
from just_dna_registry.specfiles import RECOGNIZED_SPEC_FILES, SOURCES_CSV

from just_module_creator.net import build_services
from just_module_creator.settings import Settings
from just_module_creator.tools import refresh as module
from just_module_creator.tools._shared import binds_catalog_scores
from just_module_creator.tools.refresh import (
    PENDING_CSV,
    PENDING_STATE,
    REFRESHABLE_ROSTER,
    ROSTER,
    UNPRODUCED,
    UNREFRESHABLE,
    canonical,
    capture_dir,
    check_sidecar,
    check_use,
    subject_fields,
    subject_of,
)

# --------------------------------------------------------------------------- #
# Fixture data. Real rsIDs; the module fixture in conftest uses rs4988235.
# --------------------------------------------------------------------------- #
#: A resolution table as the enricher would have written it, plus one row a human
#: worked out by hand. `source` is the only column that separates them, and it is
#: outside `RESOLUTION_FACT_FIELDS` — so the two hash identically as facts.
ENSEMBL_ROW = {
    "variant_key": "rs4988235",
    "rsid": "rs4988235",
    "chrom": "2",
    "start": "135851076",
    "ref": "G",
    "alts": "A",
    "genome_build": "GRCh38",
    "locus_index": "0",
    "source": "ensembl",
    "status": "resolved",
}
MANUAL_ROW = {
    "variant_key": "rs1801133",
    "rsid": "rs1801133",
    "chrom": "1",
    "start": "11796321",
    "ref": "G",
    "alts": "A",
    "genome_build": "GRCh38",
    "locus_index": "0",
    "source": "manual",
    "status": "resolved",
}
#: Same subject as `ENSEMBL_ROW`, different coordinate: the shape of both an
#: upstream revision and an author's cell edit, which is why it is unresolvable.
REVISED_ROW = ENSEMBL_ROW | {"start": "135851077"}

HEADER = list(ENSEMBL_ROW)


def write_csv(path: Path, rows: list[dict[str, str]], header: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = header or HEADER
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, restval="")
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return [{k: (v or "") for k, v in row.items()} for row in csv.DictReader(handle)]


class Died(Exception):
    """An unhandled failure inside the pass — nothing the tool knows how to catch.

    It is in none of the roster's `unavailable`/`error` tuples, so it escapes the
    tool body exactly as an unexpected crash would. What is under test is the
    state a run leaves ON DISK when it does not reach the reapply, which is the
    same state a killed process leaves.
    """


def fake_pass(rows: list[dict[str, str]], *, crash: str | None = None):
    """A stand-in for the network pass: writes the table a source would have given.

    Substituting here and nowhere else keeps the real models, the real fact
    tuples and the real signature functions in the path — only the fetch is
    replaced, which is what the offline ceiling forbids anyway.

    `crash="before"` dies with the sidecar deleted and nothing written;
    `crash="after"` dies with the fresh table on disk and the reapply still owed.
    Those are the two distinguishable states between the delete and the reapply.
    """

    def run(spec_dir, mode, offline, use, services):
        if crash == "before":
            raise Died("died after the delete, before the pass wrote anything")
        write_csv(spec_dir / "resolution.csv", rows)
        if crash == "after":
            raise Died("died after the pass wrote, before the reapply")

        class Result:
            skipped_offline = False

        return Result()

    return run


def _never_fetch(spec_dir, mode, offline, use, services):
    """The stand-in every pass gets while the offline ceiling is down.

    Hermetic by mechanism rather than by discipline: a test that lowers the
    ceiling and forgets to substitute the pass it exercises fails here instead of
    opening a socket.
    """
    raise AssertionError(
        "a pass ran for real with the offline ceiling down — substitute it in the test"
    )


@pytest.fixture
def online(tmp_path, monkeypatch) -> Settings:
    """Settings whose offline ceiling is DOWN, with every roster pass neutralized.

    `refresh_sidecar` refuses offline on purpose, so a test of the classification
    has to say it is online. `_never_fetch` is what keeps that safe; the test then
    substitutes the one pass it means to exercise.

    The workspace is `tmp_path`, which contains the `spec_dir` fixture — so the
    captures land under `tmp_path` too rather than in the developer's cache.
    """
    for name, sidecar in list(module.ROSTER.items()):
        monkeypatch.setitem(
            module.ROSTER,
            name,
            replace(
                sidecar,
                passes=tuple(replace(step, run=_never_fetch) for step in sidecar.passes),
            ),
        )
    # Not `offline_settings`, which forces the ceiling up. The autouse hermetic
    # fixture still points `env_file` at nothing and clears the environment, so
    # this reads no developer configuration.
    # `_env_file` is a pydantic-settings init kwarg, absent from the generated
    # __init__ signature, so pyright cannot see it — same note as `offline_settings`.
    return Settings(
        offline=False,
        api_key=None,
        workspace=str(tmp_path),
        _env_file=None,  # type: ignore[call-arg]
    )


def patch_resolution_pass(monkeypatch, run) -> None:
    """Point `resolution.csv`'s single pass at `run`, leaving the roster shape alone."""
    sidecar = module.ROSTER["resolution.csv"]
    monkeypatch.setitem(
        module.ROSTER,
        "resolution.csv",
        replace(sidecar, passes=(replace(sidecar.passes[0], run=run),)),
    )


# --------------------------------------------------------------------------- #
# Row identity is derived, not written down
# --------------------------------------------------------------------------- #
def test_the_subject_key_is_the_one_the_writing_pass_merges_on() -> None:
    """Row identity is upstream's merge key since 0.6.5, not an approximation of it.

    What stood here recomputed the format's fact tuple narrowed to the required columns,
    which is what `S51` was filed about: it was *different* on the two tables where one
    subject legitimately carries several rows. Both are asserted by name because both
    were wrong in a way that changed what the tool reported — `clinical_assertions.csv`
    keyed on `dataset` collapsed two ClinVar assertions on one variant into one subject
    and called them a conflict, and `gene_validity.csv` keyed on `(gene, dataset)` did the
    same to two ClinGen curations of one gene.
    """
    for csv_name in ROSTER:
        key = hints.key_fields(csv_name)
        assert key is not None, f"{csv_name} declares no merge key"
        assert subject_fields(ROSTER[csv_name]) == tuple(key.columns)

    assert subject_fields(ROSTER["clinical_assertions.csv"]) == ("variant_key", "variation_id")
    assert subject_fields(ROSTER["gene_validity.csv"]) == ("assertion_id",)


def test_a_two_level_key_falls_back_rather_than_making_every_row_one_subject() -> None:
    """`gene_validity.csv` keys on `assertion_id` and a hand-written row has none.

    Reducing such a row over the absent column alone leaves `{}` — every id-less
    curation the same subject, so the first one captured would answer for all of them.
    The fallback level is upstream's own (`TableKey.fallback`), and this is the row shape
    it exists for.
    """
    key = hints.key_fields("gene_validity.csv")
    assert key is not None and key.fallback
    rows = [
        GeneValidityRow(
            gene=gene,
            disease_id="MONDO:0007739",
            classification="definitive",
            dataset="clingen",
            source="clingen",
        )
        for gene in ("HFE", "MLH1")
    ]
    assert all(row.assertion_id is None for row in rows)
    subjects = {subject_of(row, key) for row in rows}
    assert len(subjects) == 2, "two id-less curations of different genes are two subjects"


def test_provenance_moves_no_fact_signature_which_is_why_source_is_the_only_proof() -> None:
    """The premise the whole classification rests on, asserted rather than assumed.

    `source` sits outside every fact set but `sources.csv`'s, so a hand-authored
    row and a fetched row with identical facts are the SAME fact. That is what
    makes `source` the one column able to prove who wrote a row — and what makes
    fact equality unable to.
    """
    fetched = ResolutionRow.model_validate(ENSEMBL_ROW)
    by_hand = ResolutionRow.model_validate(ENSEMBL_ROW | {"source": "manual"})

    assert "source" not in RESOLUTION_FACT_FIELDS
    assert resolution_signature([fetched]) == resolution_signature([by_hand])
    assert canonical(fetched, RESOLUTION_FACT_FIELDS) == canonical(by_hand, RESOLUTION_FACT_FIELDS)
    assert fetched.source != by_hand.source


#: The sidecars whose producer replaces them whole instead of gap-filling, so
#: `refresh_sidecar`'s capture-then-classify shape does not apply. Intersected rather
#: than asserted outright, because they are in `FACT_CSVS` only from registry 0.25.0 and
#: this suite runs on both toolchains.
_WHOLE_REWRITE_SIDECARS = frozenset({"clin_sig_concordance.csv", "clin_sig_authority_calls.csv"})

#: The third recorded kind, and it is intersected with the live roster for the same reason
#: the pair above is: the name reached the registry's `FACT_CSVS` in the AlphaGenome round
#: (our `S22`), so an install on PyPI 0.18.2 does not see it and an equality written
#: without the intersection would pass on one toolchain and fail on the other.
#:
#: **Named for the query, not for the credential — renamed 2026-09-13.** It was
#: `_CREDENTIAL_GATED_SIDECARS` while the recorded reason was that no tool of ours called
#: the pass and a credential-less re-derivation would write an empty table. Both are false
#: now: `enrich_expression_effects` wraps it, and `enrich_expression` raises rather than
#: returning blank. What refuses it is that a row records the query's date and not its
#: interval, so the question cannot be re-asked from the file.
#: `gwas_summary_stats.csv` joined it in 0.14 (RM609): the studies asked are the question, and a
#: study holding none of the module's variants leaves no row to read them back from.
_UNREPRODUCIBLE_QUERY_SIDECARS = frozenset({"expression_effects.csv", "gwas_summary_stats.csv"})
#: Empty since the 0.8 ledger's gap 3 wrapped the Open Targets and LD-pair producers; kept so a
#: future unwrapped producer has its kind to join.
_UNWRAPPED_PRODUCER_SIDECARS: frozenset[str] = frozenset()


def test_the_roster_covers_every_public_sidecar_or_says_why_not() -> None:
    """A new fact table must fail this suite, not be silently unrefreshable.

    **Every uncovered name owes a reason in `UNREFRESHABLE`, and the reasons are not
    interchangeable.** `sources.csv` is refused because nothing can put it back; the
    concordance pair is refused because there is nothing to protect and the refresh shape
    is wrong for them — their producer replaces both tables whole, and the judgement about
    a contested subject lives in `overrides.csv`; `expression_effects.csv` is refused
    because its pass answers for an interval the author aims and the rows record the
    query's date rather than its window, so a delete-then-re-derive cannot re-ask the
    question and would classify a gene-wide answer against a windowed one. A future table
    that lands in `FACT_CSVS` fails here until somebody writes down which of those it is,
    or gives it a pass.
    """
    # The compiler's derived tables are on the right of the roster, so an empty enumeration
    # of them cannot pass for coverage: anchor a member first.
    assert "resolution.csv" in hints.DERIVED_TABLE_MODELS
    assert "catalog_score_terms.csv" in hints.DERIVED_TABLE_MODELS
    assert set(hints.DERIVED_TABLE_MODELS) <= set(REFRESHABLE_ROSTER)
    # Nothing is refreshable that the producers' own roster does not name.
    assert set(ROSTER) - UNPRODUCED <= set(REFRESHABLE_ROSTER), (
        f"a roster entry no public roster names: {sorted(set(ROSTER) - set(REFRESHABLE_ROSTER))}"
    )
    # And every public name we do not cover is one of exactly four recorded kinds.
    uncovered = set(REFRESHABLE_ROSTER) - set(ROSTER)
    accounted = (
        (UNPRODUCED & set(REFRESHABLE_ROSTER))
        | (_WHOLE_REWRITE_SIDECARS & set(REFRESHABLE_ROSTER))
        | (_UNREPRODUCIBLE_QUERY_SIDECARS & set(REFRESHABLE_ROSTER))
        | (_UNWRAPPED_PRODUCER_SIDECARS & set(REFRESHABLE_ROSTER))
    )
    assert uncovered == accounted, f"an unaccounted-for fact table: {sorted(uncovered - accounted)}"
    assert uncovered <= set(UNREFRESHABLE), (
        "a fact table with neither a refresh pass nor a written reason: "
        f"{sorted(uncovered - set(UNREFRESHABLE))}"
    )
    for name, sidecar in ROSTER.items():
        assert sidecar.csv == name
        assert sidecar.passes, f"{name} is in the roster with no pass to re-derive it"
        assert sidecar.fact_fields
        # Every roster member is a file the registry recognises, in some spelling, save one
        # the registry lags on: that gap has one gate, in test_authoring.
        if name in registry_lag() - KNOWN_REGISTRY_LAG:
            continue
        assert any(
            spelling in RECOGNIZED_SPEC_FILES for spelling in (name, preferred_spelling(name))
        )


def test_gene_metrics_runs_both_of_its_producers() -> None:
    """Two passes write this one file, and re-deriving with one rebuilds half a table.

    `enrich_dosage_sensitivity` puts ClinGen's haploinsufficiency and
    triplosensitivity onto `gene_metrics.csv` rather than a file of its own, so a
    refresh that ran only the constraint pass would report every dosage row as one
    the source had withdrawn.
    """
    names = [p.name for p in ROSTER["gene_metrics.csv"].passes]
    assert names == ["enrich_gene_metrics", "enrich_dosage_sensitivity"]
    licensed = [p.name for p in ROSTER["gene_metrics.csv"].passes if p.records_declared_use]
    assert licensed == ["enrich_dosage_sensitivity"]


def test_gene_validity_runs_both_of_its_producers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Since 0.10 STRchive's locus grades are rows of `gene_validity.csv` too (RM498).

    A refresh that ran only the ClinGen/GenCC pass would report every STRchive row as one
    the source had withdrawn. The STRchive pass is run here through the roster, offline,
    against the HTT fixture's catalogue, and it must write the row a refresh compares.
    """
    names = [p.name for p in ROSTER["gene_validity.csv"].passes]
    assert names == ["enrich_gene_validity", "enrich_strchive_validity"]

    assets = Path(__file__).resolve().parent.parent / "assets"
    monkeypatch.setenv("JUST_DNA_STRCHIVE_CACHE", str(assets / "strchive_htt"))
    spec = tmp_path / "htt"
    shutil.copytree(assets / "htt_cag_repeats", spec)
    step = ROSTER["gene_validity.csv"].passes[1]
    step.run(spec, "best_effort", True, "unstated", None)
    with (spec / "gene_validity.csv").open(newline="") as fh:
        rows = list(csv.DictReader(fh))
    assert {(r["gene"], r["submitter"], r["assertion_id"]) for r in rows} == {
        ("HTT", "STRchive", "HD_HTT")
    }


# --------------------------------------------------------------------------- #
# The refusals
# --------------------------------------------------------------------------- #
def test_licensing_is_refused_with_the_reason_rather_than_attempted() -> None:
    """No pass derives it, so deleting it would discard the whole declaration."""
    for spelling in (SOURCES_CSV, preferred_spelling(SOURCES_CSV)):
        with pytest.raises(ToolError) as excinfo:
            check_sidecar(spelling)
        message = str(excinfo.value)
        assert "no pass derives this table" in message
        assert "compile gate" in message


def test_an_unknown_sidecar_names_the_refreshable_ones() -> None:
    with pytest.raises(ToolError) as excinfo:
        check_sidecar("variants.csv")
    message = str(excinfo.value)
    for name in ROSTER:
        assert name in message


def test_use_is_required_exactly_where_a_pass_reads_a_licence(tmp_path: Path) -> None:
    """Never defaulted: the value is the author's licence position, recorded in the row."""
    with pytest.raises(ToolError) as excinfo:
        check_use(ROSTER["gene_metrics.csv"], None, tmp_path, False)
    assert "enrich_dosage_sensitivity" in str(excinfo.value)

    with pytest.raises(ToolError):
        check_use(ROSTER["gwas_effects.csv"], None, tmp_path, False)

    # A module binding no Catalog score gets no licence row from `enrich`, so it needs none.
    assert check_use(ROSTER["resolution.csv"], None, tmp_path, False) == "unstated"
    folded = check_use(ROSTER["gene_metrics.csv"], "NON-COMMERCIAL", tmp_path, False)
    assert folded == "non_commercial"
    with pytest.raises(ToolError):
        check_use(ROSTER["gene_metrics.csv"], "free", tmp_path, False)


# Two real PGS Catalog scores (coronary artery disease), one bound to a local model and one not.
_PGS_ONE_BOUND = "pgs_id,model\nPGS000013,cad_local\nPGS000018,\n"


def test_resolution_asks_use_only_when_a_catalog_score_is_bound_online(tmp_path: Path) -> None:
    """0.12's `enrich` writes `declared_use` only into the licence row of a bound Catalog score
    (RM542 C2), so the resolution refresh asks for it there, online, and nowhere else."""
    sidecar = ROSTER["resolution.csv"]
    (tmp_path / "pgs.csv").write_text("pgs_id\nPGS000018\n")
    assert check_use(sidecar, None, tmp_path, False) == "unstated", "an unbound score needs none"
    (tmp_path / "pgs.csv").write_text(_PGS_ONE_BOUND)
    with pytest.raises(ToolError) as excinfo:
        check_use(sidecar, None, tmp_path, False)
    assert "enrich writes it" in str(excinfo.value)
    assert check_use(sidecar, "commercial", tmp_path, False) == "commercial"
    # Offline the pass fetches no scoring file and records no licence.
    assert check_use(sidecar, None, tmp_path, True) == "unstated"


def test_our_binding_predicate_agrees_with_upstreams_catalog_plan(tmp_path: Path) -> None:
    """Two producers: our `binds_catalog_scores` and the scores `prepare_catalog_terms` plans
    for (offline, so it asks nothing and writes nothing). Floored on the bound one."""
    (tmp_path / "pgs.csv").write_text(_PGS_ONE_BOUND)
    plan = prepare_catalog_terms(
        tmp_path,
        "GRCh38",
        offline=True,
        rederive=False,
        strict=False,
        client=None,
        error=RuntimeError,
    )
    assert sorted(plan.reports) == ["PGS000013"]
    assert binds_catalog_scores(tmp_path) is True
    (tmp_path / "pgs.csv").write_text("pgs_id\nPGS000018\n")
    plan = prepare_catalog_terms(
        tmp_path,
        "GRCh38",
        offline=True,
        rederive=False,
        strict=False,
        client=None,
        error=RuntimeError,
    )
    assert plan.reports == {}
    assert binds_catalog_scores(tmp_path) is False


async def test_offline_refuses_before_anything_is_touched(make_client, spec_dir) -> None:
    """A cache-relative refresh answers a different question, so it does not run.

    And the file has to be exactly where it was afterwards: the refusal is only
    honest if nothing was deleted on the way to it.
    """
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW])
    before = original.read_bytes()

    async with make_client(offline_settings(workspace=str(spec_dir.parent))) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is False
    assert data.offline is True
    assert data.refused is not None and "Offline" in data.refused
    assert original.read_bytes() == before
    assert data.capture is None


async def test_a_sidecar_that_does_not_validate_is_refused_before_the_delete(
    make_client, online, spec_dir, tmp_path
) -> None:
    """A file this tool cannot classify is a file it will not delete."""
    original = spec_dir / "resolution.csv"
    original.write_text("variant_key,start\nrs4988235,not-a-number\n", encoding="utf-8")
    before = original.read_bytes()

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is False
    assert data.capture is None and data.capture_verified is False
    assert original.read_bytes() == before, "an unclassifiable sidecar must not be deleted"
    assert any(f.level == "error" for f in data.findings)


# --------------------------------------------------------------------------- #
# The three the task names
# --------------------------------------------------------------------------- #
async def test_a_captured_override_survives_a_refresh(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """The whole point: a hand-worked row is still there after the file is re-derived.

    The source is made to return only its own row, so the manual row's subject is
    absent from the fresh table and its `source` proves a human wrote it — the one
    combination that is put back.
    """
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW])
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is True
    assert data.restored is False
    assert [row.source for row in data.reapplied] == ["manual"]
    assert data.reapplied[0].source_proves_authored is True
    assert data.withheld == []
    assert data.conflicts == []
    # On disk, not merely in the report.
    keys = {row["variant_key"] for row in read_csv(original)}
    assert keys == {ENSEMBL_ROW["variant_key"], MANUAL_ROW["variant_key"]}
    # And the reapplied cells are the ones that were captured, verbatim.
    restored = next(r for r in read_csv(original) if r["source"] == "manual")
    assert {k: restored[k] for k in MANUAL_ROW} == MANUAL_ROW
    # The fact signature is unchanged, because the table's facts are unchanged.
    assert data.signature_moved is False
    # The reported capture must EXIST. It said `pending.csv` until the in-flight
    # copy was renamed into the audit trail on success — a path in a report that
    # is not on disk is worse than no path, because it reads as recoverable.
    assert data.capture is not None and Path(data.capture).is_file()
    assert Path(data.capture).name != PENDING_CSV


async def test_an_ambiguous_row_is_reported_and_never_resolved(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """Same subject, different facts: an author's edit and a revision look alike.

    So neither side is preferred, nothing is merged, and the file keeps exactly
    what the source now says while the captured version stays readable in the
    capture. The report names the differing fact column.
    """
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW])
    patch_resolution_pass(monkeypatch, fake_pass([REVISED_ROW]))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is True
    assert len(data.conflicts) == 1
    conflict = data.conflicts[0]
    assert conflict.differing_fact_fields == ["start"]
    assert [r.cells["start"] for r in conflict.captured] == [ENSEMBL_ROW["start"]]
    assert [r.cells["start"] for r in conflict.rederived] == [REVISED_ROW["start"]]
    assert "cannot tell those apart" in conflict.unresolvable
    # Not resolved: nothing was reapplied, nothing was merged, one row on disk.
    assert data.reapplied == [] and data.only_in_capture == []
    on_disk = read_csv(original)
    assert len(on_disk) == 1 and on_disk[0]["start"] == REVISED_ROW["start"]
    # A moved signature with no reapplied row is the canary this tool exists for.
    assert data.signature_moved is True
    assert any("LEFT ALONE" in w for w in data.warnings)


async def test_a_crash_between_delete_and_reapply_leaves_the_capture_recoverable(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """The durability claim, exercised by actually dying mid-cycle.

    The capture is written and hashed BEFORE the delete, so a process that stops
    after the delete has already lost nothing — and a re-run continues from the
    capture rather than capturing over it, which is what makes the second attempt
    a repair instead of a second loss.
    """
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW])
    captured_bytes = original.read_bytes()
    settings = online
    directory = capture_dir(settings, spec_dir.resolve(), "resolution.csv")

    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW], crash="after"))
    async with make_client(settings) as client:
        with pytest.raises(ToolError, match="died"):
            await client.call_tool(
                "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
            )

    # The author's rows are recoverable from disk with no tool at all.
    pending = directory / PENDING_CSV
    assert pending.is_file(), "a capture that does not survive the crash is not insurance"
    assert pending.read_bytes() == captured_bytes
    state = json.loads((directory / PENDING_STATE).read_text())
    assert state["read_from"] == str(original)
    assert state["fact_signature"].startswith("sha256:")

    # A re-run continues from it rather than capturing the half-derived file over it.
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))
    async with make_client(settings) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.resumed is True
    assert [row.source for row in data.reapplied] == ["manual"]
    keys = {row["variant_key"] for row in read_csv(original)}
    assert keys == {ENSEMBL_ROW["variant_key"], MANUAL_ROW["variant_key"]}
    # The capture is retired into the audit trail, never deleted.
    assert not pending.is_file()
    assert [p.name for p in directory.glob("*.csv")], "the audit copy must be kept"


async def test_a_crash_before_the_pass_wrote_anything_resumes_by_re_deriving(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """The other half of the window: deleted, nothing written, process gone.

    Here there is no fresh table to classify, so the resume runs the pass. What
    must not happen is the second run capturing the *absence* over a good capture,
    which would be the loss the capture exists to prevent.
    """
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW])
    captured_bytes = original.read_bytes()
    settings = online
    directory = capture_dir(settings, spec_dir.resolve(), "resolution.csv")

    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW], crash="before"))
    async with make_client(settings) as client:
        with pytest.raises(ToolError, match="died"):
            await client.call_tool(
                "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
            )

    assert not original.exists(), "the delete is what makes this the dangerous window"
    assert (directory / PENDING_CSV).read_bytes() == captured_bytes

    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))
    async with make_client(settings) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.resumed is True
    assert data.passes_run == ["enrich"], "with nothing on disk the pass has to run"
    assert {row["variant_key"] for row in read_csv(original)} == {
        ENSEMBL_ROW["variant_key"],
        MANUAL_ROW["variant_key"],
    }


# --------------------------------------------------------------------------- #
# Degrading honestly
# --------------------------------------------------------------------------- #
async def test_an_empty_re_derivation_restores_rather_than_reporting_a_withdrawal(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """A table that was never filled would report every real row as withdrawn."""
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW])
    before = original.read_bytes()
    patch_resolution_pass(monkeypatch, fake_pass([]))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is False
    assert data.restored is True
    assert data.refused is not None and "EMPTY" in data.refused
    # The restoration sentence is appended from what the restore actually did, not
    # baked into the message before it ran — on a module with no prior sidecar the
    # same refusal has to say the opposite.
    assert "restored exactly as it was" in data.refused
    assert original.read_bytes() == before, "the captured bytes must go back verbatim"
    assert data.only_in_capture == [] and data.conflicts == []


def _catalog_pass(terms: bytes, reports: dict[str, ScoreReport]):
    """`enrich` as the Catalog terms see it: writes the score's rows, reports each score."""

    def run(spec_dir, mode, offline, use, services):
        (spec_dir / "catalog_score_terms.csv").write_bytes(terms)

        class Result:
            skipped_offline = False
            catalog_scores = reports

        return Result()

    return run


def _metaprs_cad(tmp_path: Path) -> Path:
    spec = tmp_path / "metaprs_cad"
    shutil.copytree(REFERENCE_EXAMPLES / "metaprs_cad", spec)
    return spec


def _patch_catalog_pass(monkeypatch, run) -> None:
    sidecar = module.ROSTER["catalog_score_terms.csv"]
    monkeypatch.setitem(
        module.ROSTER,
        "catalog_score_terms.csv",
        replace(sidecar, passes=(replace(sidecar.passes[0], run=run),)),
    )


async def test_catalog_terms_the_catalog_still_serves_are_classified_unmoved(
    make_client, online, tmp_path, monkeypatch
) -> None:
    """0.12's Catalog terms are refreshable: the real PGS002262 rows, served back the same,
    classify as the source still saying what the file says (until 0.12 the call said the
    table was authored and touched nothing)."""
    spec = _metaprs_cad(tmp_path)
    terms = (spec / "catalog_score_terms.csv").read_bytes()
    assert terms.count(b"PGS002262") >= 500
    served = ScoreReport(outcome="verified", digest="jdf1:served")
    _patch_catalog_pass(monkeypatch, _catalog_pass(terms, {"PGS002262": served}))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar",
            {"spec_dir": str(spec), "sidecar": "catalog_score_terms.csv", "use": "unstated"},
        )
    data = result.data

    assert data.success is True, data.refused
    assert data.signature_moved is False
    assert data.only_in_capture == [] and data.conflicts == []


async def test_a_score_the_catalog_did_not_serve_restores_rather_than_reading_as_withdrawn(
    make_client, online, tmp_path, monkeypatch
) -> None:
    """`enrich` reports a score the Catalog could not serve on its result and raises nothing.
    After the delete that score has no rows, so classifying would call them withdrawn.

    Two scores, one served whole: the fresh table is not empty, so only this guard stops
    the classification (with one score unserved, the empty-table refusal answers first)."""
    spec = _metaprs_cad(tmp_path)
    original = spec / "catalog_score_terms.csv"
    before = original.read_bytes()
    served = ScoreReport(outcome="verified", digest="jdf1:served")
    unserved = ScoreReport(reason="HTTP 503 from the PGS Catalog")
    reports = {"PGS002262": served, "PGS000013": unserved}
    _patch_catalog_pass(monkeypatch, _catalog_pass(before, reports))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar",
            {"spec_dir": str(spec), "sidecar": "catalog_score_terms.csv", "use": "unstated"},
        )
    data = result.data

    assert data.success is False
    assert data.restored is True
    assert data.refused is not None and "PGS000013: HTTP 503" in data.refused
    assert original.read_bytes() == before, "the captured bytes must go back verbatim"
    assert data.only_in_capture == [] and data.conflicts == []


async def test_a_catalog_refresh_reads_the_scoring_file_the_author_holds(
    make_client, online, tmp_path, monkeypatch
) -> None:
    """0.14 (RM574): upstream refuses `pgs_file` over stored terms without a re-derive, and this
    capture-then-delete is ours, so the file and the ceiling reach the pass here; any other
    table refuses them rather than dropping them."""
    spec = _metaprs_cad(tmp_path)
    terms = (spec / "catalog_score_terms.csv").read_bytes()
    held = tmp_path / "PGS002262_hmPOS_GRCh38.txt.gz"
    held.write_bytes(b"")
    seen: list[dict] = []
    served = ScoreReport(outcome="verified", digest="jdf1:served", source="pgs_file")
    write = _catalog_pass(terms, {"PGS002262": served})

    def run(spec_dir, mode, offline, use, services, **catalog_inputs):
        seen.append(catalog_inputs)
        return write(spec_dir, mode, offline, use, services)

    _patch_catalog_pass(monkeypatch, run)
    base = {"spec_dir": str(spec), "use": "unstated"}
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar",
            {**base, "sidecar": "catalog_score_terms.csv", "pgs_file": str(held),
             "max_score_terms": 2000},
        )
        refused = await client.call_tool(
            "refresh_sidecar",
            {**base, "sidecar": "resolution.csv", "pgs_file": str(held)},
            raise_on_error=False,
        )
    assert result.data.success is True, result.data.refused
    assert seen == [{"pgs_file": held.resolve(), "max_score_terms": 2000}]
    assert refused.is_error and "catalog_score_terms.csv's pass only" in str(refused.content)
    assert len(seen) == 1, "the refused call ran no pass"


def test_the_resolution_runner_hands_the_catalog_inputs_to_enrich(monkeypatch, tmp_path) -> None:
    """`_run_resolution` forwards them to upstream's `enrich`, and sends nothing unasked."""
    calls: list[dict] = []
    monkeypatch.setattr(module, "enrich", lambda *_a, **kw: calls.append(kw))

    class _Services:
        def enrich_clients(self) -> dict:
            return {}

    held = tmp_path / "PGS002262_hmPOS_GRCh38.txt.gz"
    module._run_resolution(tmp_path, "best_effort", False, "unstated", _Services(), pgs_file=held)
    module._run_resolution(tmp_path, "best_effort", False, "unstated", _Services())
    assert calls[0]["pgs_file"] == held
    assert "pgs_file" not in calls[1] and "max_score_terms" not in calls[1]


_FREQUENCY_HEADER = list(FrequencyRow.model_fields)
# The two LCT alleles the `spec_dir` fixture authors, at their GRCh38 positions.
_LCT_PERSISTENCE = {
    "variant_key": "rs4988235",
    "rsid": "rs4988235",
    "chrom": "2",
    "start": "135851076",
    "ref": "G",
    "alt": "A",
    "genome_build": "GRCh38",
    "population": "global",
    "allele_count": "40000",
    "allele_number": "150000",
    "dataset": "gnomad_r4",
    "source": "gnomad",
    "status": "resolved",
}
_LCT_SECOND = {
    **_LCT_PERSISTENCE,
    "variant_key": "rs182549",
    "rsid": "rs182549",
    "start": "135859184",
    "ref": "C",
    "alt": "T",
}


def _patch_single_pass(monkeypatch, csv_name: str, run, index: int = 0) -> None:
    sidecar = module.ROSTER[csv_name]
    passes = list(sidecar.passes)
    passes[index] = replace(passes[index], run=run)
    monkeypatch.setitem(module.ROSTER, csv_name, replace(sidecar, passes=tuple(passes)))


async def test_an_allele_gnomad_answered_with_an_error_restores_rather_than_reading_as_withdrawn(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """RM173: `enrich_frequencies` reports an allele gnomAD answered with an error on its
    result (`unanswered`, RM361 upstream) and raises nothing under best effort. After the
    capture's delete that allele has no rows, so classifying would call it withdrawn.

    Two alleles, one served back: the fresh table is not empty, so only this guard stops
    the classification. The result is upstream's own dataclass, so a renamed field fails
    here rather than reading as an empty list."""
    assert "unanswered" in {f.name for f in fields(FrequencyResult)}
    original = spec_dir / "frequencies.csv"
    write_csv(original, [_LCT_PERSISTENCE, _LCT_SECOND], header=_FREQUENCY_HEADER)
    before = original.read_bytes()

    def run(spec_dir_, mode, offline, use, services):
        write_csv(spec_dir_ / "frequencies.csv", [_LCT_PERSISTENCE], header=_FREQUENCY_HEADER)
        return FrequencyResult(rows=[], covered=["rs4988235"], unanswered=["rs182549"])

    _patch_single_pass(monkeypatch, "frequencies.csv", run)
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "frequencies.csv"}
        )
    data = result.data

    assert data.success is False
    assert data.restored is True
    assert data.refused is not None and "rs182549" in data.refused
    assert original.read_bytes() == before, "the captured bytes must go back verbatim"
    assert data.only_in_capture == [] and data.conflicts == []


async def test_an_allele_gnomad_does_not_cover_is_not_a_reason_to_refuse(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """`uncovered` is a standing answer (never askable), not an outage: such an allele had no
    row in the capture either, so a guard on it would refuse every refresh of a module with
    a pseudoautosomal or mitochondrial allele."""
    original = spec_dir / "frequencies.csv"
    write_csv(original, [_LCT_PERSISTENCE], header=_FREQUENCY_HEADER)

    def run(spec_dir_, mode, offline, use, services):
        write_csv(spec_dir_ / "frequencies.csv", [_LCT_PERSISTENCE], header=_FREQUENCY_HEADER)
        return FrequencyResult(rows=[], covered=["rs4988235"], uncovered=["rs182549"])

    _patch_single_pass(monkeypatch, "frequencies.csv", run)
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "frequencies.csv"}
        )
    data = result.data

    assert data.success is True, data.refused
    assert data.only_in_capture == [] and data.conflicts == []


async def test_a_refresh_says_which_stated_model_frequencies_gnomad_contradicts(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """RM177: the frequencies pass reports on its result, never in a row, each model term
    whose stated `effect_allele_frequency` gnomAD's global frequency contradicts. A refresh
    dropped it; now a completed refresh says it as a warning, and it does not stop one."""
    assert "model_frequency_differences" in {f.name for f in fields(FrequencyResult)}
    original = spec_dir / "frequencies.csv"
    write_csv(original, [_LCT_PERSISTENCE], header=_FREQUENCY_HEADER)
    stated = "LCT_lactase 2:135851076:A stated 0.25, gnomAD global 0.267"

    def run(spec_dir_, mode, offline, use, services):
        write_csv(spec_dir_ / "frequencies.csv", [_LCT_PERSISTENCE], header=_FREQUENCY_HEADER)
        return FrequencyResult(rows=[], covered=["rs4988235"], model_frequency_differences=[stated])

    _patch_single_pass(monkeypatch, "frequencies.csv", run)
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "frequencies.csv"}
        )
    data = result.data

    assert data.success is True, data.refused
    told = " ".join(data.warnings)
    assert stated in told and "Check both sides" in told and "on disk" not in told


async def test_a_gene_no_constraint_route_answered_restores_rather_than_reading_as_withdrawn(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """The gene twin: `enrich_gene_metrics` puts a gene the live route answered with an error
    (and one no route was consulted about) in `unconsulted`, and in `missing` too. Neither
    leaves a row, so after the delete it would read as withdrawn."""
    assert "unconsulted" in {f.name for f in fields(GeneMetricsResult)}
    header = list(GeneMetricsRow.model_fields)
    lct = {"gene": "LCT", "dataset": "gnomad_r4", "source": "gnomad", "pli": "0.0"}
    mcm6 = {**lct, "gene": "MCM6", "pli": "0.99"}
    original = spec_dir / "gene_metrics.csv"
    write_csv(original, [lct, mcm6], header=header)
    before = original.read_bytes()

    def run(spec_dir_, mode, offline, use, services):
        write_csv(spec_dir_ / "gene_metrics.csv", [lct], header=header)
        return GeneMetricsResult(rows=[], covered=["LCT"], missing=["MCM6"], unconsulted=["MCM6"])

    def dosage(spec_dir_, mode, offline, use, services):
        # The second producer of the table; it adds a column, not a gene, so it leaves the
        # file as the constraint pass wrote it.
        return SimpleNamespace(skipped_offline=False)

    _patch_single_pass(monkeypatch, "gene_metrics.csv", run)
    _patch_single_pass(monkeypatch, "gene_metrics.csv", dosage, index=1)
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar",
            {"spec_dir": str(spec_dir), "sidecar": "gene_metrics.csv", "use": "unstated"},
        )
    data = result.data

    assert data.success is False
    assert data.restored is True
    assert data.refused is not None and "MCM6" in data.refused
    assert original.read_bytes() == before, "the captured bytes must go back verbatim"


async def test_an_unreachable_source_restores_and_is_told_apart_from_a_failure(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """`unavailable` and `error` are different answers; both leave the file intact."""

    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW])
    before = original.read_bytes()

    def outage(spec_dir_, mode, offline, use, services):
        raise IdentifierUnavailable("Ensembl returned 503")

    patch_resolution_pass(monkeypatch, outage)
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is False and data.restored is True
    assert data.refused is not None and "never answered" in data.refused
    assert original.read_bytes() == before


_GV_HEADER = list(GeneValidityRow.model_fields)
_CLINGEN_GV = {
    "gene": "HTT",
    "disease_id": "MONDO:0007739",
    "disease_label": "Huntington disease",
    "moi": "autosomal_dominant",
    "classification": "definitive",
    "classification_raw": "Definitive",
    "submitter": "ClinGen",
    "dataset": "clingen",
    "source": "clingen",
    "status": "resolved",
}
_STRCHIVE_GV = {
    **_CLINGEN_GV,
    "submitter": "STRchive",
    "assertion_id": "HD_HTT",
    "dataset": "strchive",
    "source": "strchive",
}


def _patch_gene_validity(monkeypatch, clingen_rows: list[dict[str, str]]) -> None:
    """ClinGen's pass writes `clingen_rows`; STRchive's never answers (no lane, offline)."""
    sidecar = module.ROSTER["gene_validity.csv"]

    def clingen(spec_dir_, mode, offline, use, services):
        write_csv(spec_dir_ / "gene_validity.csv", clingen_rows, header=_GV_HEADER)

        class Result:
            skipped_offline = False

        return Result()

    def strchive_outage(spec_dir_, mode, offline, use, services):
        raise GeneValidityUnavailable("no local STRchive snapshot")

    clingen_step, strchive_step = sidecar.passes
    monkeypatch.setitem(
        module.ROSTER,
        "gene_validity.csv",
        replace(
            sidecar,
            passes=(
                replace(clingen_step, run=clingen),
                replace(strchive_step, run=strchive_outage),
            ),
        ),
    )


async def test_a_strchive_outage_does_not_stop_a_refresh_of_a_table_with_no_strchive_row(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """Nothing STRchive owns was captured, so nothing can read as withdrawn: proceed, and say so."""
    write_csv(spec_dir / "gene_validity.csv", [_CLINGEN_GV], header=_GV_HEADER)
    _patch_gene_validity(monkeypatch, [_CLINGEN_GV])
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "gene_validity.csv"}
        )
    data = result.data
    assert data.success is True, data.refused
    assert data.passes_run == ["enrich_gene_validity"]
    assert len(data.passes_not_asked) == 1
    assert data.passes_not_asked[0].startswith("enrich_strchive_validity: ")
    # The sentence an agent acts on says the table is partial, and which pass is missing (F200).
    assert "part of the table" in data.next_step
    assert "enrich_strchive_validity" in data.next_step


async def test_a_first_fill_with_a_pass_not_run_does_not_call_the_file_whole(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """F200: no file before, STRchive down. The first fill is half a table and must say so."""
    assert not (spec_dir / "gene_validity.csv").exists()
    _patch_gene_validity(monkeypatch, [_CLINGEN_GV])
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "gene_validity.csv"}
        )
    data = result.data
    assert data.success is True, data.refused
    assert data.capture is None and data.rows_after == 1
    assert [line.split(":", 1)[0] for line in data.passes_not_asked] == ["enrich_strchive_validity"]
    assert "plain derivation" in data.next_step
    assert "part of the table" in data.next_step
    assert "enrich_strchive_validity" in data.next_step
    assert "enrich_gene_validity wrote" in data.next_step


async def test_a_first_fill_with_every_pass_run_says_nothing_about_a_partial_table(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """The partial sentence is conditional: a whole first fill keeps the plain wording."""
    sidecar = module.ROSTER["gene_validity.csv"]

    def clingen(spec_dir_, mode, offline, use, services):
        write_csv(spec_dir_ / "gene_validity.csv", [_CLINGEN_GV], header=_GV_HEADER)

        class Result:
            skipped_offline = False

        return Result()

    def strchive(spec_dir_, mode, offline, use, services):
        rows = [_CLINGEN_GV, _STRCHIVE_GV]
        write_csv(spec_dir_ / "gene_validity.csv", rows, header=_GV_HEADER)

        class Result:
            skipped_offline = False

        return Result()

    clingen_step, strchive_step = sidecar.passes
    monkeypatch.setitem(
        module.ROSTER,
        "gene_validity.csv",
        replace(
            sidecar,
            passes=(replace(clingen_step, run=clingen), replace(strchive_step, run=strchive)),
        ),
    )
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "gene_validity.csv"}
        )
    data = result.data
    assert data.success is True, data.refused
    assert data.passes_not_asked == [] and data.rows_after == 2
    assert "plain derivation" in data.next_step
    assert "part of the table" not in data.next_step


async def test_a_strchive_outage_stops_a_refresh_of_a_table_holding_strchive_rows(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """A captured STRchive row would read as withdrawn, so the refresh restores instead."""
    original = spec_dir / "gene_validity.csv"
    write_csv(original, [_CLINGEN_GV, _STRCHIVE_GV], header=_GV_HEADER)
    before = original.read_bytes()
    _patch_gene_validity(monkeypatch, [_CLINGEN_GV])
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "gene_validity.csv"}
        )
    data = result.data
    assert data.success is False and data.restored is True
    assert data.refused is not None and "enrich_strchive_validity" in data.refused
    assert data.passes_not_asked == []
    assert original.read_bytes() == before


async def test_a_row_whose_source_proves_nothing_is_withheld_not_reapplied(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """A vanished row with a fetcher-valued `source` may be one the source withdrew.

    Nothing separates that from an authored addition, so it is reported and left
    out — and the capture is named so it can be put back by hand.
    """
    original = spec_dir / "resolution.csv"
    withdrawn = MANUAL_ROW | {"source": "ensembl"}
    write_csv(original, [ENSEMBL_ROW, withdrawn])
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is True
    assert data.reapplied == []
    assert [row.source for row in data.withheld] == ["ensembl"]
    assert data.withheld[0].source_proves_authored is False
    assert len(read_csv(original)) == 1
    assert data.capture is not None and Path(data.capture).parent.is_dir()


async def test_a_row_for_a_subject_the_author_removed_is_named_as_removed(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """F138: the author dropped rs1801133 from every table; the source withdrew nothing.

    The tester's case was rs1801394 left in `resolution.csv` after the variant was
    removed. Read as "the source changed its answer", an author who just dropped a row
    is told the source moved.
    """
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW | {"source": "ensembl"}])
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))

    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
            )
        ).data

    assert [row.cells["rsid"] for row in data.withheld] == ["rs1801133"]
    assert data.no_longer_authored == 1
    assert "you removed it, and the source withdrew nothing" in data.next_step
    assert "at least partly for those removed subjects" in data.next_step
    assert any("no authored table names any more" in w for w in data.warnings)
    assert not any("nothing proves a human wrote" in w for w in data.warnings)


async def test_a_row_whose_subject_is_still_authored_is_not_called_removed(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """The same row with rs1801133 still in variants.csv: the source may have withdrawn it."""
    with (spec_dir / "variants.csv").open("a") as handle:
        handle.write("rs1801133,A/A,0.5,risk,Reduced MTHFR activity,MTHFR\n")
    original = spec_dir / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW | {"source": "ensembl"}])
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))

    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
            )
        ).data

    assert [row.cells["rsid"] for row in data.withheld] == ["rs1801133"]
    assert data.no_longer_authored == 0
    assert "you removed it" not in data.next_step
    assert any("nothing proves a human wrote" in w for w in data.warnings)


async def test_a_derived_layout_is_not_migrated_by_a_refresh(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """Write to the file you read: a module keeping sidecars under `derived/` keeps it.

    With the original deleted, `sidecar_write_path` creates the file at the spec
    root — right for a fresh file and wrong here, so it is moved back.
    """
    original = spec_dir / DERIVED_SUBDIR / "resolution.csv"
    write_csv(original, [ENSEMBL_ROW, MANUAL_ROW])
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is True
    assert data.read_from == str(original)
    assert original.is_file(), "the sidecar must stay where the module kept it"
    # Two copies of one sidecar is the collision `resolve_sidecar` refuses outright.
    assert not (spec_dir / "resolution.csv").exists()
    keys = {row["variant_key"] for row in read_csv(original)}
    assert keys == {ENSEMBL_ROW["variant_key"], MANUAL_ROW["variant_key"]}


async def test_a_module_with_no_sidecar_yet_is_a_plain_derivation(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """Nothing to capture means nothing at risk, and it must not read as a refresh."""
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW]))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is True
    assert data.capture is None and data.rows_before is None
    assert data.signature_moved is None, "no before means no comparison, never a 'no'"
    assert "nothing was at risk" in data.next_step


async def test_a_first_fill_lists_no_row_as_added_by_the_source(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """F202: with no copy there is nothing the source could have added to.

    The tester's HFE first fills answered `capture: null` and, in the same answer, "156
    row(s) are on subjects your copy did not have. The source added these." Read as
    drift, that is the one signal the tool teaches to look for.
    """
    patch_resolution_pass(monkeypatch, fake_pass([ENSEMBL_ROW, MANUAL_ROW]))

    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is True and data.capture is None
    assert data.rows_rederived == 2, "the fill wrote rows, so an empty listing means something"
    assert data.only_in_rederived == []
    assert not any("source added" in w.lower() for w in data.warnings), data.warnings


# --------------------------------------------------------------------------- #
# Tiering, stamping, and the structural guard
# --------------------------------------------------------------------------- #
async def test_every_sidecar_in_the_roster_resolves(make_client) -> None:
    """Cost, not usefulness — and since 0.21.0 the cost is said rather than enforced.

    `refresh_sidecar` was extended-only because it can run the pass measured at 382
    requests. That was true of two of the seven entries; the other five are bounded
    by the rows you wrote, and gating the tool gated those too. Two unattended runs
    then each reported that nothing re-derives a stale sidecar and that
    `rm resolution.csv` is the sanctioned interface — the run's own highest-value
    action, spelled as a delete because the tool that does it with a verified
    capture was invisible to them. The gate moved to the argument, then went.
    """

    async with make_client(offline_settings()) as client:
        assert "refresh_sidecar" in {t.name for t in await client.list_tools()}
    for name, sidecar in ROSTER.items():
        assert check_sidecar(name) is sidecar


async def test_the_corpus_sized_sidecars_are_the_ones_the_tool_warns_about(make_client) -> None:
    """The marker and the warning are two producers, so neither can drift alone.

    `Sidecar.corpus_sized` is hand-set beside each entry; the sentence a caller
    reads is in `refresh_sidecar`'s docstring. A sidecar marked expensive that the
    docstring does not name is a cost nobody is told about — which is how the tier
    came to exist — and a name in the docstring that is not marked is friction with
    nothing behind it.
    """

    marked = {csv for csv, sidecar in ROSTER.items() if sidecar.corpus_sized}
    # F203: `literature.csv`'s pass checks the PMIDs the module cites; it is bounded by
    # the author's rows, not by how much has been published.
    assert marked == {"gwas_effects.csv"}

    async with make_client(offline_settings()) as client:
        described = {t.name: t.description or "" for t in await client.list_tools()}
    text = described["refresh_sidecar"]
    for name in marked:
        assert name in text, f"{name} is corpus-sized and the docstring does not warn about it"
    for name in set(ROSTER) - marked:
        assert f"{name} run" not in text


async def test_the_answer_names_the_toolchain_that_derived_the_row_identity(
    make_client, spec_dir
) -> None:
    """`fact_fields` and `subject_fields` are generated, so RM13's stamp travels.

    A stale process would classify rows against an old fact set and answer with
    the same confidence as a current one; nothing else in the payload says which
    release produced the identity.
    """

    async with make_client(offline_settings(workspace=str(spec_dir.parent))) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.produced_by.format_version == metadata.version("just-dna-format")
    assert data.produced_by.compiler_version == metadata.version("just-dna-compiler")
    # Reported even on a refusal: the identity it *would* have used is the thing
    # a caller checks when the answer surprises them.
    assert data.fact_fields == list(RESOLUTION_FACT_FIELDS)
    assert data.subject_fields == list(subject_fields(ROSTER["resolution.csv"]))


def test_no_except_arm_in_this_module_is_shadowed_by_an_earlier_one() -> None:
    """The 0.6.2 failure, checked here too: an outage arm dead behind its parent.

    A copy rather than a shared helper on purpose — `test_passes.py` owns the
    version that walks `passes.py`, and importing across test modules would couple
    two files that are edited independently. The check is twelve lines.
    """
    path = Path(module.__file__)
    tree = ast.parse(path.read_text(encoding="utf-8"))
    shadowed: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Try):
            continue
        seen: list[str] = []
        for handler in node.handlers:
            names = (
                [ast.unparse(e) for e in handler.type.elts]
                if isinstance(handler.type, ast.Tuple)
                else [ast.unparse(handler.type)]
                if handler.type is not None
                else ["BaseException"]
            )
            for caught in names:
                for earlier in seen:
                    if _catches(earlier, caught):
                        shadowed.append(
                            f"line {handler.lineno}: `except {caught}` is already caught by "
                            f"the earlier `except {earlier}`"
                        )
            seen.extend(names)
    assert not shadowed, shadowed


def _catches(earlier: str, caught: str) -> bool:
    """Whether an earlier arm's class already catches a later arm's, by real classes.

    `step.unavailable` / `step.error` are attribute expressions, so they resolve to
    the set of classes any roster entry can put there — any of which may be raised.
    """
    table = {
        "step.unavailable": tuple(
            exc for s in ROSTER.values() for p in s.passes for exc in p.unavailable
        ),
        "step.error": tuple(exc for s in ROSTER.values() for p in s.passes for exc in p.error),
    }

    def resolve(expr: str) -> tuple[type, ...]:
        if expr in table:
            return table[expr]
        found = getattr(module, expr, None)
        return (found,) if isinstance(found, type) else ()

    kids, parents = resolve(caught), resolve(earlier)
    return (
        bool(kids) and bool(parents) and all(any(issubclass(k, p) for p in parents) for k in kids)
    )


def test_the_shadow_guard_can_actually_report_one() -> None:
    """A guard reporting zero proves nothing until it is shown able to report one."""

    assert _catches("FrequencyEnrichmentError", "FrequencyUnavailable")
    assert not _catches("FrequencyUnavailable", "FrequencyEnrichmentError")
    assert issubclass(FrequencyUnavailable, FrequencyEnrichmentError)


async def test_a_refusal_never_claims_a_restoration_that_did_not_happen(
    make_client, online, spec_dir, tmp_path, monkeypatch
) -> None:
    """No prior sidecar plus a failed pass: there is nothing to put back, and it says so.

    The restoration sentence is appended after `_restore` returns rather than
    written into the refusal, because the message is built before the restore runs
    and would be plainly false here — a refusal that overstates what happened is
    worse than a terse one.
    """

    def outage(spec_dir_, mode, offline, use, services):
        raise EnrichmentError("Ensembl returned 503")

    patch_resolution_pass(monkeypatch, outage)
    async with make_client(online) as client:
        result = await client.call_tool(
            "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
        )
    data = result.data

    assert data.success is False
    assert data.restored is False
    assert data.refused is not None
    assert "no prior file to restore" in data.refused
    assert "restored exactly as it was" not in data.refused


async def test_a_refusal_naming_a_cli_step_says_the_tool_and_points_at_no_missing_copy(
    make_client, online, spec_dir, monkeypatch
) -> None:
    """F199 (tester e20e622): a pass refused with upstream's "run `just-dna-enricher enrich`
    first" on a spec with no prior sidecar. Nothing said the step is `enrich_module` here, and
    `next_step` said "your copy is at `capture`" while `capture` was null."""

    def needs_enrich(spec_dir_, mode, offline, use, services):
        raise EnrichmentError("no resolution.csv: run `just-dna-enricher enrich` first")

    patch_resolution_pass(monkeypatch, needs_enrich)
    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
            )
        ).data

    assert data.success is False and data.capture is None
    assert data.refused is not None and "just-dna-enricher enrich" in data.refused
    assert data.on_this_surface == [
        "`just-dna-enricher enrich` is `enrich_module` on this surface."
    ]
    assert "your copy is at `capture`" not in data.next_step
    assert "there is no copy" in data.next_step


async def test_a_refresh_says_which_answers_came_from_the_hosts_store(
    make_client, online, spec_dir, monkeypatch, answer_store_on
) -> None:
    """0.10 (RM468): a pass whose clients count into the caller's answer run (the literature
    pass's `esummary`) and a pass that opens its own and returns the count (`enrich`) both reach
    `answer_usage`. A refresh that ran passes outside a run returned neither, and a stored answer
    looked live."""

    def counting_pass(spec_dir, mode, offline, use, services):
        AnswerRun.current().count("https://eutils.ncbi.nlm.nih.gov/snp", "157", stored=2)
        write_csv(spec_dir / "resolution.csv", [ENSEMBL_ROW])

        class Result:
            skipped_offline = False
            answer_usage = [AnswerUsage("https://rest.ensembl.org", "ensembl_116", 1, 3)]

        return Result()

    patch_resolution_pass(monkeypatch, counting_pass)
    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar", {"spec_dir": str(spec_dir), "sidecar": "resolution.csv"}
            )
        ).data

    assert data.success is True
    assert data.answer_usage == [
        "Answer store https://eutils.ncbi.nlm.nih.gov/snp release=157 stored=2 live=0",
        "Answer store https://rest.ensembl.org release=ensembl_116 stored=1 live=3",
    ]


def test_use_is_asked_of_exactly_the_passes_whose_upstream_records_it() -> None:
    """F201: the flag was a hand-written fact about a source's terms, and the refusal said
    `unstated` skipped a source neither pass gates. It now means the upstream pass takes
    `declared_use`, held here to each upstream function's own signature."""
    flagged = {
        p.name
        for s in ROSTER.values()
        for p in s.passes
        if p.records_declared_use or p.declared_use_when is not None
    }
    assert "enrich_dosage_sensitivity" in flagged, "the anchor: ClinGen's pass records it"
    # 0.12: `enrich` records it only for a bound Catalog score, so its flag is conditional.
    assert ROSTER["resolution.csv"].passes[0].declared_use_when is not None
    for sidecar in ROSTER.values():
        for one in sidecar.passes:
            upstream = getattr(module, one.name)
            takes = "declared_use" in inspect.signature(upstream).parameters
            assert (one.name in flagged) is takes, one.name


def test_the_use_refusal_does_not_say_unstated_skips() -> None:
    with pytest.raises(ToolError) as excinfo:
        check_use(ROSTER["gene_metrics.csv"], None, Path("."), False)
    text = str(excinfo.value)
    assert "licence row" in text and "'unstated' records that you declare none" in text
    assert "skips" not in text


def test_an_allele_the_assertions_pass_never_asked_stops_the_classification() -> None:
    """0.12 C1 (RM518): an allele the pass did not ask gets no row, so after the delete a
    captured row for it would read as one ClinVar withdrew. The pass names it on its result."""
    from_pass = module.ROSTER["clinical_assertions.csv"].passes[0]
    assert from_pass.unanswered is module._assertions_not_asked
    assert module._assertions_not_asked(ClinicalAssertionResult()) is None
    said = module._assertions_not_asked(
        ClinicalAssertionResult(not_asked=["rs113993960", "rs113993960"])
    )
    assert said is not None and said.count("rs113993960") == 1
    assert said.startswith("never asked")


async def test_the_open_targets_tables_refresh_through_the_wrapped_pass_and_stop_on_no_snapshot(
    make_client, online, tmp_path, monkeypatch
) -> None:
    """The 0.8 ledger's gap 3: `opentargets enrich` was a parity gap, refused by name. It is
    wrapped now, and with no snapshot provisioned the real upstream pass skips: the refresh
    must stop before classifying and put the captured table back, never read it as withdrawn."""
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    header = ",".join(module.ROSTER["locus_to_gene.csv"].model.model_fields)
    table = spec / "locus_to_gene.csv"
    table.write_text(header + "\n", encoding="utf-8")
    before = table.read_bytes()
    monkeypatch.setenv("JUST_DNA_OPENTARGETS_CACHE", str(tmp_path / "no-such-lane"))
    # `online` neutralizes every pass; put the real one back. It reads a snapshot and asks
    # nothing live, and here none is provisioned.
    sidecar = module.ROSTER["locus_to_gene.csv"]
    real = tuple(replace(step, run=module._run_opentargets) for step in sidecar.passes)
    monkeypatch.setitem(module.ROSTER, "locus_to_gene.csv", replace(sidecar, passes=real))

    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar",
                {"spec_dir": str(spec), "sidecar": "locus_to_gene.csv", "use": "unstated"},
            )
        ).data

    assert "locus_to_gene.csv" not in UNREFRESHABLE
    assert data.success is False
    assert data.refused is not None and "enrich_opentargets" in data.refused, data.refused
    assert "skipped" in data.refused
    assert table.read_bytes() == before


def test_a_refreshed_resolution_spends_the_servers_clients(monkeypatch, tmp_path):
    """0.9 RM404: `refresh_sidecar("resolution.csv")` ran `enrich` with no clients at all.

    So its dbSNP witness opened an `EutilsClient` of its own, paced apart from the server's
    NCBI gate, and its wrong-build pass a GRCh37 client of its own. Both now come from the
    server, through the one helper `enrich_module` uses.
    """
    services = build_services(offline_settings())
    handed: dict[str, object] = {}

    def _spy(*_args, **kwargs):
        handed.update(kwargs)
        return None

    monkeypatch.setattr(module, "enrich", _spy)
    module._run_resolution(tmp_path, "best_effort", True, "unstated", services)

    assert handed["clients"] is services.lookup_clients
    assert handed["grch37_client"] is services.grch37
    assert "rsid_index" not in handed


def _hfe_with_a_manual_row(tmp_path: Path) -> tuple[Path, str]:
    """The HFE reference example, with `rs1800562`'s placement marked as a person's work."""
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    table = spec / "resolution.csv"
    with table.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0])
    assert any(r["variant_key"] == "rs1800562" for r in rows), "the fixture lost rs1800562"
    for row in rows:
        if row["variant_key"] == "rs1800562":
            row["source"] = "manual"
    with table.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return spec, "rs1800562"


def _source_revises(named_alt: str, *, reasked: list[str] | None = None):
    """Stand-in for the SOURCE: upstream's scoped re-derive, rewriting the named subjects only.

    What it does to the file is what upstream promises (the named subject's loci replaced with
    the source's answer, every other row carried byte for byte); what is under test is our
    capture, the partial-answer check and the classification around it.
    """
    seen: dict[str, object] = {}

    def _enrich(spec_dir, **kwargs):
        seen.update(kwargs)
        named = list(kwargs["rederive_subjects"])
        table = Path(spec_dir) / "resolution.csv"
        lines = table.read_text(encoding="utf-8").splitlines(keepends=True)
        out = [lines[0]]
        for line in lines[1:]:
            cells = next(csv.reader([line]))
            if cells[0] in named:
                cells[5] = named_alt
                cells[8] = ""  # no id minted for the source's new answer
                cells[11] = "cache"
                buffer = io.StringIO()
                csv.writer(buffer, lineterminator="\n").writerow(cells)
                line = buffer.getvalue()
            out.append(line)
        table.write_text("".join(out), encoding="utf-8")
        drift = [
            SubjectDrift(variant_key=k, before="A", after=named_alt, respelled=False) for k in named
        ]
        return SimpleNamespace(
            reasked=sorted(named) if reasked is None else reasked,
            rederived=drift,
            answer_usage=[],
        )

    return _enrich, seen


async def test_a_scoped_rederive_replaces_only_the_named_subject_and_says_a_manual_row_went(
    make_client, online, tmp_path, monkeypatch
) -> None:
    """0.9 RM467: `subjects` re-asks the named `variant_key`s in place, never deleting first.

    Deleting first, as the whole-table refresh does, would leave every unnamed subject
    unresolved. A named subject's `source=manual` row is replaced with its other loci, so the
    capture comes first and the loss is named, never silent.
    """
    spec, named = _hfe_with_a_manual_row(tmp_path)
    table = spec / "resolution.csv"
    before = table.read_text(encoding="utf-8").splitlines()
    fake, seen = _source_revises("T")
    monkeypatch.setattr(module, "enrich", fake)

    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar",
                {"spec_dir": str(spec), "sidecar": "resolution.csv", "subjects": [named]},
            )
        ).data

    assert data.success is True, data.refused
    assert seen["rederive_subjects"] == [named] and seen["offline"] is False
    assert seen["clients"] is not None
    assert data.scoped_to == [named] and data.reasked == [named]
    assert [d.variant_key for d in data.drift] == [named] and data.drift[0].case == "moved"
    assert data.signature_moved is True
    assert [c.subject for c in data.conflicts] == [named]
    assert any(r.cells.get("source") == "manual" for r in data.conflicts[0].captured)
    assert any("`source=manual`" in w for w in data.warnings)
    after = table.read_text(encoding="utf-8").splitlines()
    assert len(after) == len(before)
    unnamed = [(b, a) for b, a in zip(before, after, strict=True) if not b.startswith(named + ",")]
    assert unnamed and all(b == a for b, a in unnamed)
    assert (
        data.capture is not None
        and Path(data.capture).read_text(encoding="utf-8").splitlines() == before
    )


async def test_a_scoped_rederive_that_skips_a_named_subject_puts_the_file_back(
    make_client, online, tmp_path, monkeypatch
) -> None:
    """A recorded, named subject missing from upstream's `reasked` is a partial answer."""
    spec, named = _hfe_with_a_manual_row(tmp_path)
    table = spec / "resolution.csv"
    before = table.read_bytes()
    fake, _seen = _source_revises("T", reasked=[])
    monkeypatch.setattr(module, "enrich", fake)

    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar",
                {"spec_dir": str(spec), "sidecar": "resolution.csv", "subjects": [named]},
            )
        ).data

    assert data.success is False and data.restored is True
    assert data.refused is not None and named in data.refused
    assert table.read_bytes() == before


@pytest.mark.parametrize(
    ("sidecar", "subjects", "said"),
    [
        ("resolution.csv", ["rs4988235"], "No authored table names rs4988235"),
        ("frequencies.csv", ["rs1800562"], "resolution.csv only"),
    ],
)
async def test_a_scoped_rederive_refuses_what_it_cannot_scope(
    make_client, online, tmp_path, monkeypatch, sidecar, subjects, said
) -> None:
    spec, _named = _hfe_with_a_manual_row(tmp_path)
    before = (spec / "resolution.csv").read_bytes()
    monkeypatch.setattr(module, "enrich", lambda *_a, **_k: pytest.fail("enrich was called"))

    async with make_client(online) as client:
        data = (
            await client.call_tool(
                "refresh_sidecar",
                {
                    "spec_dir": str(spec),
                    "sidecar": sidecar,
                    "subjects": subjects,
                    "use": "unstated",
                },
            )
        ).data

    assert data.success is False and data.refused is not None and said in data.refused, data.refused
    assert (spec / "resolution.csv").read_bytes() == before
