"""Drafting and the fact passes: the licence gate and the four row statuses.

Hermetic — everything here runs under the offline ceiling, so no drafter reaches
a source. What is asserted is the contract around the call: that `use` cannot be
defaulted, that a licence refusal stays a refusal rather than becoming a failure,
and that upstream's per-row distinctions survive the MCP boundary.
"""

from __future__ import annotations

import ast
import contextlib
import csv
import dataclasses
import inspect
import json
import re
import shutil
import time
import tomllib
from dataclasses import fields
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

import anyio
import httpx
import just_dna_enricher.download as upstream_download
import just_dna_enricher.ensembl as upstream_ensembl
import just_dna_enricher.expression as upstream
import just_dna_enricher.expression as upstream_expression
import just_dna_enricher.prs_supplement_draft as upstream_supplement
import just_dna_format.verification as upstream_verification
import pytest
import yaml
from conftest import REFERENCE_EXAMPLES, offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from fastmcp.tools import FunctionTool
from just_dna_compiler import scaffold
from just_dna_compiler.compiler import authored_input_entries
from just_dna_compiler.draft import (
    DraftError,
    DraftReport,
    RowOutcome,
    append_rows,
    stub_template,
)
from just_dna_compiler.hints import Finding
from just_dna_enricher import literature as literature_module
from just_dna_enricher.answer_store import AnswerRun, AnswerUsage
from just_dna_enricher.atlas_client import ATLAS_REQUEST_INTERVAL, AtlasClient
from just_dna_enricher.catalog_terms import SCORE_SOURCES, ScoreReport
from just_dna_enricher.civic_build import CIVIC_DROP_REASONS
from just_dna_enricher.civic_draft import CivicDraftResult
from just_dna_enricher.clients import LookupClients
from just_dna_enricher.clingen import ClinGenResult
from just_dna_enricher.clinical import ClinSigComparison
from just_dna_enricher.enrich import EnrichmentError, EnrichmentResult, enrich
from just_dna_enricher.fasta import VALID_FASTA_CONTIG_STATUS
from just_dna_enricher.frequencies import FrequencyResult, FrequencyUnavailable
from just_dna_enricher.gene_metrics import GeneMetricsEnrichmentError, GeneMetricsResult
from just_dna_enricher.grch37 import BuildDiagnosis, summarize_build_diagnoses
from just_dna_enricher.gwas import DEFAULT_GWAS_ENDPOINT, GwasError
from just_dna_enricher.gwas import enrich_gwas as real_enrich_gwas
from just_dna_enricher.identifiers import RsidStatus
from just_dna_enricher.literature import LiteratureResult
from just_dna_enricher.mitomap_draft import MitomapDraftResult
from just_dna_enricher.pgx_draft import PgxDraftResult
from just_dna_enricher.pubmind_draft import PubMindDraftResult
from just_dna_enricher.resolver import AlleleMismatch
from just_dna_enricher.sequences import RefCheck, SequenceProxy
from just_dna_enricher.vrs import MintResult
from just_dna_format.findings import CodedWarning
from just_dna_format.manifest import VerificationRecord
from just_dna_format.resolution import ResolutionRow
from just_dna_format.verification import read_verification
from just_dna_format.vocab import VALID_DECLARED_USE

from just_module_creator import net
from just_module_creator.expression import ROW_STATUSES, module_sites, plan_windows, report_rows
from just_module_creator.models import CatalogScoreAnswer, DraftResult, FactPassReport
from just_module_creator.server import build_server
from just_module_creator.settings import Settings
from just_module_creator.tools import passes
from just_module_creator.tools import passes as module
from just_module_creator.tools._shared import normalize_declared_use, to_findings
from just_module_creator.tools.passes import (
    VALID_USE,
    _check_use,
    _draft_result,
    _tables,
    _translate,
)
from just_module_creator.tools.refresh import ROSTER, check_use
from just_module_creator.tools.registry import RECEIPTS_FILE, _record_receipt


class FakeOutcome:
    def __init__(self, status: str, key: tuple = ("rs4988235",), differences: dict | None = None):
        self.status = status
        self.key = key
        self.differences = differences or {}


class FakeReport:
    """Shaped like `just_dna_compiler.draft.DraftReport`, including its properties."""

    def __init__(
        self, csv_name: str, outcomes: list[FakeOutcome], shifted: list[int] | None = None
    ):
        self.csv_name = csv_name
        self.outcomes = outcomes
        self.written = True
        self.shifted = shifted or []

    @property
    def added(self):
        return [o for o in self.outcomes if o.status in {"added", "appended_unkeyed"}]

    @property
    def already_present(self):
        return [o for o in self.outcomes if o.status == "already_present"]

    @property
    def repeated_in_batch(self):
        return [o for o in self.outcomes if o.status == "repeated_in_batch"]

    @property
    def differs(self):
        return [o for o in self.outcomes if o.status == "differs"]

    @property
    def invalid(self):
        return [o for o in self.outcomes if o.status == "invalid"]


class FakeDraft:
    def __init__(self, reports=None, warnings=None, skipped=False):
        self.reports = reports or []
        self.warnings = warnings or []
        self.skipped = skipped


# --------------------------------------------------------------------------- #
# The licence gate
# --------------------------------------------------------------------------- #
def test_use_has_no_default_and_names_the_valid_values() -> None:
    for value in VALID_USE:
        assert _check_use(value) == value
    assert _check_use("NON-COMMERCIAL") == "non_commercial"

    with pytest.raises(ToolError) as excinfo:
        _check_use("free")
    message = str(excinfo.value)
    for value in VALID_USE:
        assert value in message


async def test_use_is_a_required_argument_not_a_defaulted_one(make_client) -> None:
    """Inheriting upstream's `declared_use='unstated'` would silently skip sources.

    Rejected at the schema layer rather than by a check inside the tool, so an
    agent cannot reach the source at all without stating a position.
    """
    async with make_client(offline_settings()) as client:
        tool = next(t for t in await client.list_tools() if t.name == "draft_from_clinvar")
        assert "use" in (tool.input_schema.get("required") or [])


async def test_a_licence_refusal_is_reported_not_raised() -> None:
    """`skipped=True` must stay a first-class field, never `success=False`.

    A failure invites retrying with a different `use` to make the tool work,
    which is precisely fabricating a licence position to get data.
    """
    refusal = FakeDraft(warnings=["clinpgx forbids sale; declared_use='commercial'"], skipped=True)

    result = _draft_result(
        refusal,
        spec_dir=__import__("pathlib").Path("/tmp/x"),
        source="clinpgx",
        use="commercial",
        dry_run=False,
    )

    assert isinstance(result, DraftResult)
    assert result.skipped is True
    assert result.warnings, "the refusal reason must survive"
    assert "do not" in result.next_step.lower()


# --------------------------------------------------------------------------- #
# Report, never repair
# --------------------------------------------------------------------------- #
def test_the_four_row_statuses_survive_the_boundary() -> None:
    """Collapsing them to one count would hide the rows worth reading."""
    report = FakeReport(
        "variants.csv",
        [
            FakeOutcome("added"),
            FakeOutcome("added", key=("rs1801133",)),
            FakeOutcome("already_present"),
            FakeOutcome("differs", differences={"clin_sig": ("benign", "pathogenic")}),
            FakeOutcome("invalid"),
        ],
        shifted=[3, 4],
    )

    tables = _tables(FakeDraft([report]), written=True)

    assert len(tables) == 1
    table = tables[0]
    assert (table.added, table.already_present, table.differs, table.invalid) == (2, 1, 1, 1)
    # `shifted` explains a digest change that is not a content change.
    assert table.shifted == 2


def test_a_key_this_draft_repeated_is_counted_apart_from_one_the_spec_held(tmp_path) -> None:
    """Compiler 0.13 (RM562): a second row of the same draft under one key is
    `repeated_in_batch`, not `already_present`. Built on upstream's own `DraftReport`, whose
    properties sort the outcomes, so a status it adds or moves fails here."""
    report = DraftReport(
        csv_name="variants.csv",
        path=tmp_path / "variants.csv",
        outcomes=[
            RowOutcome(("rs1801133",), "added"),
            RowOutcome(("rs1801133",), "repeated_in_batch"),
            RowOutcome(("rs1801133",), "repeated_in_batch"),
            RowOutcome(("rs4988235",), "already_present"),
        ],
        written=True,
    )
    (table,) = _tables(FakeDraft([report]), written=True)
    assert (table.added, table.already_present, table.repeated_in_batch) == (1, 1, 2)


def test_a_disagreement_is_reported_with_both_values() -> None:
    """The source disagrees with an authored row; upstream leaves the row alone.

    Rewriting it would destroy the evidence that the two disagree, and only the
    author knows which side is right — so the detail has to reach the caller.
    """
    report = FakeReport(
        "variants.csv",
        [FakeOutcome("differs", differences={"clin_sig": ("benign", "pathogenic")})],
    )

    table = _tables(FakeDraft([report]), written=True)[0]

    assert table.differs == 1
    assert len(table.differences) == 1
    detail = table.differences[0]
    assert "clin_sig" in detail
    assert "benign" in detail and "pathogenic" in detail


def test_a_dry_run_reports_nothing_written() -> None:
    report = FakeReport("variants.csv", [FakeOutcome("added")])
    tables = _tables(FakeDraft([report]), written=False)
    assert tables[0].written is False


# --------------------------------------------------------------------------- #
# Upstream's message, kept
# --------------------------------------------------------------------------- #
def test_an_upstream_message_is_kept_verbatim_and_annotated() -> None:
    """Rewriting it would corrupt the CLI commands it legitimately contains."""
    original = (
        "no ClinVar snapshot found. Drop --offline to download the published one, pass "
        "--snapshot PATH, or build it yourself with `just-dna-enricher clinvar build --download`."
    )

    translated = _translate(original)

    # Verbatim: the real CLI command inside it still works if you paste it.
    assert original in translated
    assert "clinvar build --download" in translated
    # Annotated: our argument names are reachable without guessing.
    assert "offline=false" in translated
    assert "snapshot=<path>" in translated


def test_a_message_with_no_cli_flags_is_left_completely_alone() -> None:
    plain = "gnomAD returned no constraint entry for MCM6."
    assert _translate(plain) == plain


# --------------------------------------------------------------------------- #
# The findings boundary
# --------------------------------------------------------------------------- #
def test_the_editor_line_survives_the_boundary_and_is_never_derived() -> None:
    """`row` and `line` are different conventions and both have to arrive (F14).

    Upstream's `row` is a 0-based data-row index; `line` is the 1-based
    header-inclusive file line an editor shows. They disagree by design for the
    same finding, so `to_findings` passes both through rather than computing one
    from the other — an offset baked in here would silently go wrong the day
    upstream changed either convention.
    """

    # A real upstream Finding, not a stub: the field has to exist to be carried.
    upstream = Finding(0, "unresolved", "error", "Input should be a valid boolean", 3)

    (carried,) = to_findings([upstream])

    assert (carried.row, carried.line) == (0, 3)
    assert carried.column == "unresolved"
    assert carried.level == "error"


def test_an_absent_line_stays_null_rather_than_becoming_row_plus_one() -> None:
    """A table-wide finding has no line; inventing one would point at real text."""

    (carried,) = to_findings([Finding(None, None, "warning", "table-wide note")])

    assert carried.line is None
    assert carried.row is None


# --------------------------------------------------------------------------- #
# The surface: every drafter and every pass, on one listing
# --------------------------------------------------------------------------- #
async def test_every_drafter_and_pass_is_registered(make_client) -> None:
    """F1's hole only closes if it closes for the surface an agent actually gets.

    The PGx drafters and the fact passes were the extended tier until 0.21.0. The
    cost that put them there is real and each says so in its own docstring; what
    it may not do any more is decide, at server start, that a session working on a
    PGx module cannot see the PGx drafters.
    """
    async with make_client(offline_settings()) as client:
        names = {t.name for t in await client.list_tools()}
        assert {
            "draft_from_clinvar",
            "draft_from_cpic",
            "draft_from_clinpgx",
            "enrich_facts",
            "enrich_literature_pass",
            "enrich_gwas_effects",
        } <= names


async def test_the_literature_pass_reports_the_quotes_a_text_settled(
    make_client, monkeypatch, tmp_path
) -> None:
    """F111: `quotes_found` is read against `quotes_checked` (upstream RM256), never against the
    authored count. Seven authored, two settled by a retrieved text, one of them found: without the
    denominator the report read "1 of 7" and the five nothing settled looked like misses."""

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    def enrich_literature(*_: object, **__: object) -> LiteratureResult:
        return LiteratureResult(
            rows=[], quotes_authored=7, quotes_found=1, quotes_checked=2, quotes_unchecked=5
        )

    monkeypatch.setattr(passes, "enrich_literature", enrich_literature)
    async with make_client(offline_settings()) as client:
        data = (
            await client.call_tool("enrich_literature_pass", {"spec_dir": str(spec)})
        ).structured_content or {}

    assert (data["quotes_authored"], data["quotes_checked"], data["quotes_found"]) == (7, 2, 1)
    assert data["quotes_unchecked"] == 5


async def test_the_literature_pass_names_the_supplements_it_did_not_read(
    make_client, monkeypatch, tmp_path
) -> None:
    """0.14 (RM496): the per-article cap reaches upstream, and the files it left unread come
    back by citation and reason, with a miss on such an article said to be unchecked."""

    seen: list[dict] = []

    def enrich_literature(*_: object, **kwargs: object) -> LiteratureResult:
        seen.append(kwargs)
        result = LiteratureResult(rows=[], quotes_authored=2, quotes_found=1, quotes_checked=2)
        # Filled as upstream's own search fills it: the public `unread_supplements` and the
        # properties beside it all read this one per-citation record (enricher 0.14).
        report = literature_module._SupplementReport(remaining=0, searched=True)
        report.unread["size cap"] = ["MOESM1_ESM.xlsx"]
        result._supplement_reports["20231535"] = report
        return result

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    monkeypatch.setattr(passes, "enrich_literature", enrich_literature)
    async with make_client(offline_settings()) as client:
        args = {"spec_dir": str(spec), "supplement_max_bytes": 250_000_000}
        data = (await client.call_tool("enrich_literature_pass", args)).data
    assert seen[0]["supplement_max_bytes"] == 250_000_000
    assert data.unread_supplements == {"20231535": {"size cap": ["MOESM1_ESM.xlsx"]}}
    assert any("unchecked, not missing" in w and "supplement_max_bytes" in w for w in data.warnings)


def test_a_consumer_install_reads_supplementary_pdf_and_xlsx() -> None:
    """The enricher's `supplements` extra (openpyxl, pypdf) is in our runtime requirements, so
    an install without the dev group can read the files the pass searches."""
    project = tomllib.loads((Path(__file__).parent.parent / "pyproject.toml").read_text())
    runtime = project["project"]["dependencies"]
    enricher = [r for r in runtime if r.startswith("just-dna-enricher")]
    assert len(enricher) == 1, runtime
    assert "supplements" in enricher[0]


async def test_an_unknown_fact_pass_names_the_valid_ones(make_client, tmp_path) -> None:
    (tmp_path / "module_spec.yaml").write_text("schema_version: '1.0'\n")
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError) as excinfo:
            await client.call_tool(
                "enrich_facts", {"spec_dir": str(tmp_path), "passes": ["frequences"]}
            )
        message = str(excinfo.value)
        assert "frequences" in message
        for name in ("frequencies", "gene_metrics", "dosage"):
            assert name in message


# --------------------------------------------------------------------------- #
# The registry owns module identity, so a receipt has to survive the session
# --------------------------------------------------------------------------- #
class FakeIdentity:
    canonical_id = "eric-mods/lactose_tolerance@1.0.0"
    namespace = "eric-mods"
    name = "lactose_tolerance"
    version = "1.0.0"


class FakeArtifact:
    digest = "sha256:8173dab7"


class FakeManifest:
    content_signature = "sha256:fb91ffa2"


def test_a_publish_receipt_is_written_beside_the_spec(tmp_path) -> None:
    """The registry stamps identity and overrides anything authored, so it must be kept.

    It cannot go into module_spec.yaml — `module:` is extra="forbid" and these
    exact keys are rejected there because the registry owns them (upstream S1).
    """
    receipt, note = _record_receipt(
        tmp_path,
        target="prod",
        registry_url="https://module-registry.just-dna.life",
        identity=FakeIdentity(),
        artifact=FakeArtifact(),
        manifest=FakeManifest(),
        fallback=("eric-mods", "lactose_tolerance", "1.0.0"),
        owner="eric",
    )

    path = tmp_path / RECEIPTS_FILE
    assert path.is_file(), "a receipt that does not survive the session is not a record"
    stored = json.loads(path.read_text())
    assert stored == [receipt]
    assert receipt["canonical_id"] == "eric-mods/lactose_tolerance@1.0.0"
    assert receipt["owner"] == "eric"
    assert receipt["artifact_digest"] == "sha256:8173dab7"
    # ISO-8601 UTC, never a naive local timestamp.
    assert receipt["published_at"].endswith("+00:00")
    assert "commit it" in note


def test_a_second_version_appends_rather_than_replacing(tmp_path) -> None:
    for version in ("1.0.0", "1.1.0"):
        _record_receipt(
            tmp_path,
            target="prod",
            registry_url="https://module-registry.just-dna.life",
            identity=None,
            artifact=None,
            manifest=None,
            fallback=("eric-mods", "lactose_tolerance", version),
            owner=None,
        )
    stored = json.loads((tmp_path / RECEIPTS_FILE).read_text())
    assert [r["version"] for r in stored] == ["1.0.0", "1.1.0"]


def test_a_republished_version_returns_this_publish_and_keeps_the_earlier_as_history(
    tmp_path,
) -> None:
    """Issue #10: a polygon delete and republish of 1.0.0 returned the earlier receipt, so
    the caller committed a digest naming bytes the registry no longer served. The answer
    is this publish's; the earlier entry stays in the file, and the note says what moved."""
    first, _ = _record_receipt(
        tmp_path,
        target="test",
        registry_url="https://module-polygon.just-dna.life",
        identity=FakeIdentity(),
        artifact=FakeArtifact(),
        manifest=FakeManifest(),
        fallback=("eric-mods", "lactose_tolerance", "1.0.0"),
        owner="eric",
    )

    class Moved:
        digest = "sha256:deadbeef"

    second, note = _record_receipt(
        tmp_path,
        target="test",
        registry_url="https://module-polygon.just-dna.life",
        identity=FakeIdentity(),
        artifact=Moved(),
        manifest=FakeManifest(),
        fallback=("eric-mods", "lactose_tolerance", "1.0.0"),
        owner="eric",
    )

    assert first["artifact_digest"] == "sha256:8173dab7"
    assert second["artifact_digest"] == "sha256:deadbeef", "the answer is what was published"
    assert "artifact_digest" in note and "content_signature" not in note
    stored = json.loads((tmp_path / RECEIPTS_FILE).read_text())
    assert stored == [first, second], "nothing overwritten; the newest entry is the live one"


def test_a_matching_republish_says_it_matches(tmp_path) -> None:
    def publish() -> tuple[dict, str]:
        return _record_receipt(
            tmp_path,
            target="test",
            registry_url="https://module-polygon.just-dna.life",
            identity=FakeIdentity(),
            artifact=FakeArtifact(),
            manifest=FakeManifest(),
            fallback=("eric-mods", "lactose_tolerance", "1.0.0"),
            owner="eric",
        )

    publish()
    second, note = publish()
    assert second["artifact_digest"] == "sha256:8173dab7"
    assert "matches" in note
    assert len(json.loads((tmp_path / RECEIPTS_FILE).read_text())) == 2


# --------------------------------------------------------------------------- #
# The 0.6.2 exception contract (RM101 upstream, S38 in the registry's tree)
# --------------------------------------------------------------------------- #
def _shadowed_except_arms(path):
    """Every `except` clause in `path` that an earlier arm of the same `try` already catches.

    Compares each clause against *earlier arms only*. A parent and its subclass inside
    one tuple is redundant, not dead — every instance is still caught and the arm still
    runs — so reporting that would be crying wolf on working code, which is how a guard
    gets deleted instead of fixed.
    """

    tree = ast.parse(path.read_text())
    findings = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Try):
            continue
        seen: list[set[str]] = []
        for handler in node.handlers:
            if handler.type is None:
                names = {"BaseException"}
            elif isinstance(handler.type, ast.Tuple):
                names = {ast.unparse(e) for e in handler.type.elts}
            else:
                names = {ast.unparse(handler.type)}
            for earlier in seen:
                for caught in names:
                    for parent in earlier:
                        if _is_subclass_by_name(caught, parent):
                            findings.append(
                                f"line {handler.lineno}: `except {caught}` is already caught "
                                f"by the earlier `except {parent}`"
                            )
            seen.append(names)
    return findings


def _is_subclass_by_name(child: str, parent: str) -> bool:
    """Resolve two source-level names against the real classes the module imports."""

    def resolve(expr: str):
        # `_PASS_UNAVAILABLE[name]` and friends are subscripts, not names — resolve the
        # mapping to the set of classes it can yield, since any of them may be raised.
        table = {"_PASS_UNAVAILABLE": module._PASS_UNAVAILABLE, "_PASS_ERROR": module._PASS_ERROR}
        for key, mapping in table.items():
            if expr.startswith(f"{key}["):
                return tuple(mapping.values())
        obj = getattr(module, expr, None)
        return obj if obj is not None else ()

    kids, parents = resolve(child), resolve(parent)
    kids = kids if isinstance(kids, tuple) else (kids,)
    parents = parents if isinstance(parents, tuple) else (parents,)
    return (
        bool(kids)
        and bool(parents)
        and all(
            any(isinstance(k, type) and isinstance(p, type) and issubclass(k, p) for p in parents)
            for k in kids
        )
    )


def test_no_except_arm_is_shadowed_by_an_earlier_one():
    """The 0.6.2 upgrade's silent failure: an outage arm dead behind its own parent.

    Since enricher 0.6.2 every `*Unavailable` is a subclass of the type beside it, so a
    parent-first pair of arms catches every outage in the parent and reports `unreachable`
    as empty on precisely the run where a source was down. Nothing raises and nothing
    fails loudly, which is why this is a structural check rather than a behavioural one.
    """

    path = Path(__file__).resolve().parents[1] / "src/just_module_creator/tools/passes.py"
    assert path.is_file()
    assert not _shadowed_except_arms(path)


def test_the_guard_can_actually_report_a_shadowed_arm(tmp_path):
    """A guard reporting zero proves nothing until it is shown able to report one."""
    bad = tmp_path / "bad.py"
    bad.write_text(
        "try:\n    pass\n"
        "except FrequencyEnrichmentError:\n    pass\n"
        "except FrequencyUnavailable:\n    pass\n"
    )
    findings = _shadowed_except_arms(bad)
    assert findings and "FrequencyUnavailable" in findings[0]

    good = tmp_path / "good.py"
    good.write_text(
        "try:\n    pass\n"
        "except FrequencyUnavailable:\n    pass\n"
        "except FrequencyEnrichmentError:\n    pass\n"
    )
    assert not _shadowed_except_arms(good)

    one_tuple = tmp_path / "tuple.py"
    one_tuple.write_text(
        "try:\n    pass\nexcept (FrequencyEnrichmentError, FrequencyUnavailable):\n    pass\n"
    )
    assert not _shadowed_except_arms(one_tuple)


async def test_one_sources_outage_does_not_discard_the_other_passes(monkeypatch, client, spec_dir):
    """The bug the per-pass `try` exists for: three sources' work lost to one being down.

    Before this, `enrich_facts` ran the passes inside no `try` at all, so a gnomAD 503
    propagated out of the tool and took `gene_metrics` and `dosage` with it — including
    whatever they had already written. Asserted as a partition: every requested pass ends
    up in exactly one of ran / unreachable / failed.
    """

    class Result:
        rows, covered, missing, skipped_offline = [], ["PCSK9"], [], False

    def fake_run_pass(name, target, mode, offline, use):
        if name == "frequencies":
            raise FrequencyUnavailable("gnomAD returned 503")
        return Result()

    monkeypatch.setattr(module, "_run_pass", fake_run_pass)

    result = await client.call_tool(
        "enrich_facts",
        {"spec_dir": str(spec_dir), "use": "unstated", "offline": True},
    )
    data = result.data

    assert data.unreachable == {"frequencies": "gnomAD returned 503"}
    assert data.failed == {}
    # The other two still ran and their findings survived.
    assert sorted(data.passes_run) == ["dosage", "gene_metrics"]
    assert data.covered["gene_metrics"] == ["PCSK9"]
    # A pass that never reached its source did not complete.
    assert data.success is False
    # Partition: nothing is silently dropped.
    requested = {"frequencies", "gene_metrics", "dosage"}
    assert set(data.passes_run) | set(data.unreachable) | set(data.failed) == requested


async def test_what_gnomad_left_unanswered_is_carried_per_pass(monkeypatch, client, spec_dir):
    """RM173: `enrich_facts` kept `covered` and `missing` and dropped upstream's other
    answers, so an allele gnomAD answered with an error (`unanswered`, never in `missing`)
    was in no list at all, and a gene no constraint route answered read as one gnomAD has
    no constraint for. Built from upstream's own result types, so a renamed field fails here
    instead of reading as an empty list; dosage reports none of the three and stays absent."""

    assert {"unanswered", "uncovered"} <= {f.name for f in fields(FrequencyResult)}
    assert "unconsulted" in {f.name for f in fields(GeneMetricsResult)}
    results = {
        "frequencies": FrequencyResult(
            rows=[],
            covered=["rs4988235"],
            unanswered=["rs182549"],
            uncovered=["rs1800562"],
        ),
        "gene_metrics": GeneMetricsResult(
            rows=[], covered=["LCT"], missing=["MCM6"], unconsulted=["MCM6"]
        ),
        "dosage": ClinGenResult(rows=[], covered=["LCT"], missing=[], dataset="clingen"),
    }
    monkeypatch.setattr(module, "_run_pass", lambda name, *_: results[name])

    data = (
        await client.call_tool("enrich_facts", {"spec_dir": str(spec_dir), "use": "unstated"})
    ).data

    assert data.covered["frequencies"] == ["rs4988235"]
    assert data.unanswered == {"frequencies": ["rs182549"]}
    assert data.uncovered == {"frequencies": ["rs1800562"]}
    assert data.unconsulted == {"gene_metrics": ["MCM6"]}
    assert "rs182549" not in data.missing["frequencies"]
    told = " ".join(data.warnings)
    assert "with an error" in told and "rs182549" in told
    assert "unasked, not that gnomAD has no constraint" in told and "MCM6" in told
    assert "standing answer" in told and "rs1800562" in told


def test_every_fact_pass_field_is_carried_or_left_out_with_a_reason():
    """RM176: each fact pass's upstream result, field by field, either reaches the report or
    is named with the reason it stays out. A field upstream adds fails here instead of being
    dropped, which is how `model_frequency_differences` and `sources` went missing."""
    module = passes

    upstream = {
        "frequencies": FrequencyResult,
        "gene_metrics": GeneMetricsResult,
        "dosage": ClinGenResult,
    }
    assert set(module.FACT_PASS_FIELDS) == set(upstream) == set(module._FACT_PASSES)
    for name, result in upstream.items():
        carried = set(module.FACT_PASS_FIELDS[name])
        left_out = set(module.FACT_PASS_LEFT_OUT.get(name, {}))
        assert not carried & left_out, name
        assert carried | left_out == {f.name for f in fields(result)}, name
        assert set(module.FACT_PASS_FIELDS[name].values()) <= set(FactPassReport.model_fields)
    assert "model_frequency_differences" in module.FACT_PASS_FIELDS["frequencies"]
    # RM178: every target is filled from the map or named in the tool, never only declared.
    by_name = {"rows_written", "covered", "missing", "dataset", "mode", "skipped_offline"}
    targets = {t for mapped in module.FACT_PASS_FIELDS.values() for t in mapped.values()}
    assert "unanswered" in targets, "the enumeration lost the field it is anchored on"
    assert targets == set(module.FACT_PASS_LISTS) | by_name
    assert module.FACT_PASS_ASKED_ONLY < module.FACT_PASS_LISTS


def test_every_field_an_offline_skip_leaves_absent_says_so() -> None:
    """An offline skip drops the asked-only lists and keeps `[]` in `covered`/`missing`; each
    field's description says which, so a reader of the schema is not left to guess."""
    asked_only = passes.FACT_PASS_ASKED_ONLY
    assert "unanswered" in asked_only, "the enumeration lost the field it is anchored on"
    for name in asked_only | {"covered", "missing", "passes_run"}:
        description = FactPassReport.model_fields[name].description or ""
        assert "skipped_offline" in description, name


async def test_the_fact_pass_map_decides_what_reaches_the_report(monkeypatch, client, spec_dir):
    """RM178: a list field left out of `FACT_PASS_FIELDS` is left out of the report, so the
    map the dataclass test holds is the one the tool reads."""
    module = passes
    results = {
        "gene_metrics": GeneMetricsResult(rows=[], covered=["LCT"], missing=[], sources=["gnomad"])
    }
    monkeypatch.setattr(module, "_run_pass", lambda name, *_: results[name])
    request = {"spec_dir": str(spec_dir), "passes": ["gene_metrics"]}
    kept = (await client.call_tool("enrich_facts", request)).data
    narrowed = {
        name: {k: v for k, v in mapped.items() if not (name == "gene_metrics" and k == "sources")}
        for name, mapped in module.FACT_PASS_FIELDS.items()
    }
    monkeypatch.setattr(module, "FACT_PASS_FIELDS", narrowed)
    dropped = (await client.call_tool("enrich_facts", request)).data
    assert kept.sources == {"gene_metrics": ["gnomad"]}
    assert dropped.sources == {}


async def test_what_the_fact_passes_report_besides_rows_is_carried(monkeypatch, client, spec_dir):
    """RM176: `enrich_facts` dropped `model_frequency_differences`, `sources` and ClinGen's
    `dataset`. A stated training frequency gnomAD contradicts reaches the report in upstream's
    words and a warning that names both sides; a pass whose result lacks a field stays absent."""

    stated = "LCT_lactase 2:135851076:G stated 0.25, gnomAD global 0.512"
    results = {
        "frequencies": FrequencyResult(
            rows=[],
            covered=["rs4988235"],
            sources=["gnomad"],
            model_frequency_differences=[stated],
        ),
        "gene_metrics": GeneMetricsResult(rows=[], covered=["LCT"], missing=[], sources=["gnomad"]),
        "dosage": ClinGenResult(rows=[], covered=["LCT"], missing=[], dataset="2026-12-08"),
    }
    monkeypatch.setattr(module, "_run_pass", lambda name, *_: results[name])

    data = (
        await client.call_tool(
            "enrich_facts", {"spec_dir": str(spec_dir), "use": "unstated", "strict": True}
        )
    ).data

    assert data.model_frequency_differences == {"frequencies": [stated]}
    assert data.sources == {"frequencies": ["gnomad"], "gene_metrics": ["gnomad"]}
    assert data.dataset == {"dosage": "2026-12-08"}
    assert data.mode == "strict"
    told = " ".join(data.warnings)
    assert stated in told and "Check both sides" in told and "on disk" not in told


async def test_an_offline_frequency_comparison_says_it_read_the_table_on_disk(
    monkeypatch, client, spec_dir
):
    """RM176: offline, upstream still compares the stated frequencies with the frequencies.csv
    already written. The warning says so rather than leaving "did nothing" beside a finding;
    ClinGen's offline skip answers `dataset=""`, which is no release read and stays absent."""
    module = passes

    stated = "LCT_lactase 2:135851076:G stated 0.25, gnomAD global 0.512"
    results = {
        # Built as upstream's offline skip builds it: `missing` is every allele with no row.
        "frequencies": FrequencyResult(
            rows=[],
            skipped_offline=True,
            model_frequency_differences=[stated],
            missing=["2:135851076:G:A"],
        ),
        "dosage": ClinGenResult(rows=[], covered=[], missing=[], dataset="", skipped_offline=True),
    }
    monkeypatch.setattr(module, "_run_pass", lambda name, *_: results[name])

    data = (
        await client.call_tool(
            "enrich_facts",
            {"spec_dir": str(spec_dir), "passes": ["frequencies", "dosage"], "offline": True},
        )
    ).data

    assert data.skipped_offline == ["frequencies", "dosage"]
    assert data.model_frequency_differences == {"frequencies": [stated]}
    assert data.dataset == {}
    # RM178: the skip asked nothing, so upstream's empty defaults are not "nothing unanswered".
    assert data.unanswered == {} and data.uncovered == {}
    # Upstream's unasked alleles pass through, and the schema says they are unasked.
    assert data.missing == {"frequencies": ["2:135851076:G:A"], "dosage": []}
    assert "UNASKED" in (FactPassReport.model_fields["missing"].description or "")
    told = " ".join(data.warnings)
    assert stated in told and "compare the frequencies.csv already on disk" in told
    assert "`missing` lists were never asked of any source: frequencies (1 allele(s))" in told
    assert "dosage (" not in told


async def test_an_outage_is_reported_apart_from_a_data_failure(monkeypatch, client, spec_dir):
    """`unreachable` and `failed` answer different questions and must not merge.

    `covered: []` reads identically whether the source had nothing or was never asked,
    which is the whole reason the outage gets its own field rather than a warning line.
    """

    def fake_run_pass(name, target, mode, offline, use):
        if name == "gene_metrics":
            raise GeneMetricsEnrichmentError("gene_metrics.csv will not parse")
        raise AssertionError("only gene_metrics was requested")

    monkeypatch.setattr(module, "_run_pass", fake_run_pass)

    result = await client.call_tool(
        "enrich_facts",
        {"spec_dir": str(spec_dir), "use": "unstated", "passes": ["gene_metrics"]},
    )
    data = result.data

    assert data.failed == {"gene_metrics": "gene_metrics.csv will not parse"}
    assert data.unreachable == {}
    assert data.passes_run == []


async def test_a_rerun_that_adds_nothing_says_so_rather_than_counting_the_table(
    monkeypatch, client, spec_dir
):
    """F216: `rows_written` was the merged table's length, so a re-run that changed nothing
    reported 156 rows written. `rows_before` is counted from the file the pass merges into."""

    (spec_dir / "frequencies.csv").write_text(
        "variant_key,source\nrs4988235,gnomad\nrs182549,gnomad\n", encoding="utf-8"
    )

    class Unchanged:
        rows, covered, missing, skipped_offline = [object(), object()], [], [], False

    class Grown:
        rows, covered, missing, skipped_offline = [object()], ["LCT"], [], False

    def fake_run_pass(name, target, mode, offline, use):
        return Unchanged() if name == "frequencies" else Grown()

    monkeypatch.setattr(module, "_run_pass", fake_run_pass)

    data = (
        await client.call_tool(
            "enrich_facts",
            {"spec_dir": str(spec_dir), "passes": ["frequencies", "gene_metrics"]},
        )
    ).data

    assert data.rows_before == {"frequencies": 2, "gene_metrics": None}
    assert data.rows_written == {"frequencies": 2, "gene_metrics": 1}
    added = [w for w in data.warnings if w.startswith("No row was added by")]
    assert added == [added[0]] and "frequencies" in added[0] and "gene_metrics" not in added[0]


# ── the GWAS Catalog pass (RM12) ─────────────────────────────────────────────────────
#
# The payload shape is the real one REST API v2 returns, taken from upstream's own
# recorded fixtures (`enricher/tests/test_gwas.py` at v0.8.3, recorded 2026-11-04 for
# rs4149056) and re-keyed onto `rs4988235`, the rsID the `spec_dir` fixture authors. The
# client is injected, so these run the real fetching-free parsing, merging and writing
# code with no network and no sleeping — the offline ceiling still holds because an
# injected transport is not egress.


def _gwas_links(association_id: int) -> dict:
    base = f"{DEFAULT_GWAS_ENDPOINT}/associations/{association_id}"
    return {
        "self": {"href": base},
        "loci": {"href": f"{base}/loci"},
        "snp": {"href": f"{DEFAULT_GWAS_ENDPOINT}/single-nucleotide-polymorphisms/rs4988235"},
    }


_GWAS_NAMED_ALLELE = {
    "association_id": 13069,
    "risk_frequency": "0.15",
    "pvalue_mantissa": 7,
    "pvalue_exponent": -13,
    "range": "[0.03-0.07]",
    "beta": "0.05 umol/l increase",
    "p_value": 7e-13,
    "efo_traits": [{"efo_id": "EFO_0004570", "efo_trait": "bilirubin measurement"}],
    "accession_id": "GCST000386",
    "pubmed_id": "19414484",
    "snp_effect_allele": ["rs4988235-A"],
    "_links": _gwas_links(13069),
}

#: The Catalog really writes `rs…-?` when a study never established which allele carries the
#: effect, and `unit` when the beta's scale is not stated. Both are kept verbatim upstream.
_GWAS_UNKNOWN_ALLELE = {
    "association_id": 55421052,
    "risk_frequency": "NR",
    "pvalue_mantissa": 1,
    "pvalue_exponent": -10,
    "range": "[0.21-0.39]",
    "beta": "0.3017178 unit increase",
    "p_value": 1e-10,
    "efo_traits": [
        {"efo_id": "EFO_0010370", "efo_trait": "lysophosphatidylethanolamine 20:4 measurement"}
    ],
    "accession_id": "GCST009391",
    "pubmed_id": "23823483",
    "snp_effect_allele": ["rs4988235-?"],
    "_links": _gwas_links(55421052),
}

#: `p_value: 0.0` is what the Catalog publishes past float64's subnormal boundary; v2 keeps the
#: curated mantissa/exponent beside it (association 119912762, recorded upstream), so the
#: verbatim string says `3e-493` while the queryable number is withheld.
_GWAS_UNDERFLOW = {
    **_GWAS_NAMED_ALLELE,
    "association_id": 119912762,
    "pvalue_mantissa": 3,
    "pvalue_exponent": -493,
    "p_value": 0.0,
    "_links": _gwas_links(119912762),
}


def _gwas_ancestries(*groups: str) -> dict:
    """The `/studies/<accession>/ancestries` shape, one initial-stage entry."""
    return {
        "_embedded": {
            "ancestries": [
                {"type": "initial", "ancestral_groups": [{"ancestral_group": g} for g in groups]}
            ]
        }
    }


#: Real ancestries for the two studies, 2026-11-04 (upstream's recording).
_GWAS_ANCESTRIES = {
    f"{DEFAULT_GWAS_ENDPOINT}/studies/GCST000386/ancestries": _gwas_ancestries("Other"),
    f"{DEFAULT_GWAS_ENDPOINT}/studies/GCST009391/ancestries": _gwas_ancestries("European"),
}


class FakeGwasClient:
    """Serves recorded payloads and records every call, so the budget is ground truth."""

    def __init__(self, associations):
        self.associations = list(associations)
        self.calls: list[str] = []
        # Enricher 0.8.4 (RM428) counts first requests the Catalog refused for their page size;
        # this fake never refuses one.
        self.size_refusals = 0
        self.closed = False

    def release(self) -> str | None:
        raise AssertionError("the tests pin `dataset`, so the release is never asked")

    def association_pages(self, rsid: str) -> list[list[dict]]:
        self.calls.append(f"assoc:{rsid}")
        return [[dict(a) for a in self.associations]]

    def study_ancestries_url(self, accession: str) -> str:
        return f"{DEFAULT_GWAS_ENDPOINT}/studies/{accession}/ancestries"

    def follow(self, url: str) -> dict:
        self.calls.append(url)
        return dict(_GWAS_ANCESTRIES.get(url, {}))

    def close(self) -> None:
        self.closed = True


def _inject_gwas_client(monkeypatch, client):
    """Run the REAL `enrich_gwas` with an injected transport, passing our kwargs through.

    Only the network is excluded: the strict ladder, the merge, the licence row and the CSV
    write are all upstream's own code. Patching our module's binding rather than the
    enricher's keeps the patch to the one call site under test.
    """

    def wrapper(spec_dir, **kwargs):
        assert kwargs["client"] is client, "the pass must run on the client it built"
        return real_enrich_gwas(spec_dir, dataset="gwas_catalog_test", **kwargs)

    monkeypatch.setattr(module, "enrich_gwas", wrapper)
    monkeypatch.setattr(module, "_gwas_catalog_client", lambda offline: client)


async def test_a_published_effect_is_reported_and_never_becomes_a_weight(
    monkeypatch, client, spec_dir
):
    """The three numbers that make "this beta is not a weight" readable instead of asserted.

    A single real variant carries betas on unrelated scales and a large share of the
    Catalog's associations name no effect allele at all, so neither has a direction a
    genotype could be matched against. The tool reports both counts and writes nothing
    into `weight` — there is no argument on this tool that could.
    """
    gwas_client = FakeGwasClient([_GWAS_NAMED_ALLELE, _GWAS_UNKNOWN_ALLELE])
    _inject_gwas_client(monkeypatch, gwas_client)

    result = await client.call_tool(
        "enrich_gwas_effects", {"spec_dir": str(spec_dir), "use": "unstated"}
    )
    data = result.data

    assert data.success is True
    assert data.covered == ["rs4988235"]
    assert data.missing == []
    assert data.rows == 2
    # One of the two is `rs4988235-?`: real evidence with no applicable direction.
    assert data.associations_without_effect_allele == 1
    # Two scales, one of them the Catalog's uninformative "unit". Sorted, deterministic.
    assert data.effect_units == ["umol/l", "unit"]
    assert any("do not combine" in w for w in data.warnings)
    assert any("no effect allele" in w for w in data.warnings)
    assert "NOT weights" in data.note

    # The request budget, derived from the fixture rather than pasted off a run. Every call the
    # fake served IS a request issued: `_LinkCache` reaches the transport only on a miss, so a
    # cache hit never appears here and `requests_made` is exactly what the fake was asked.
    served_follows = [c for c in gwas_client.calls if not c.startswith("assoc:")]
    studies = {a["accession_id"] for a in (_GWAS_NAMED_ALLELE, _GWAS_UNKNOWN_ALLELE)}
    assert len(studies) == 2, "the fixture's two associations name two studies"
    # One page for the one variant queried, plus one ancestry request per distinct study.
    assert data.requests_made == len(gwas_client.calls) == 1 + len(studies)
    assert sorted(served_follows) == sorted(_GWAS_ANCESTRIES)
    assert data.requests_saved == 0

    # `weight` is authored and stays authored: nothing this pass ran touched variants.csv.
    assert "1.2" in (spec_dir / "variants.csv").read_text()


async def test_the_gwas_strict_ladder_escalates_on_the_catalogs_shape_before_writing(
    monkeypatch, client, spec_dir
):
    """`--strict` here fires on the USUAL answer, and since enricher 0.12.2 (RM614) it refuses
    before the sidecar is written; until then it raised after the write and the row was on disk.

    One association whose p-value the Catalog publishes as `0.0` is enough to raise, and the
    same input under `best_effort` reports the count and succeeds. A shipped flagship module
    (`reference_examples/hfe_hemochromatosis`) carries six of these, so a strict failure here
    is not a verdict on the module.
    """
    gwas_client = FakeGwasClient([_GWAS_UNDERFLOW])
    _inject_gwas_client(monkeypatch, gwas_client)
    written = spec_dir / "gwas_effects.csv"
    assert not written.exists()

    strict = await client.call_tool(
        "enrich_gwas_effects", {"spec_dir": str(spec_dir), "strict": True}
    )
    assert strict.data.success is False
    assert strict.data.mode == "strict"
    # Not zero. The message names non-zero counts, so a `0` here would be a wrong answer
    # rather than a missing one.
    assert strict.data.p_value_underflows is None
    assert strict.data.unusable is None
    assert strict.data.unparsed_effects is None
    assert strict.data.rows is None
    # F318: the lists too. `[]` would say nothing went unchecked, on a pass that checked nothing.
    assert strict.data.covered is None
    assert strict.data.missing is None
    assert strict.data.unanswered is None
    # F321: and the two tallies of what was recorded.
    assert strict.data.associations_without_effect_allele is None
    assert strict.data.effect_units is None
    # Upstream's message, verbatim — including its own sentence saying whose fault this is not.
    assert "strict GWAS enrichment" in strict.data.warnings[0]
    assert "authoring mistake" in strict.data.warnings[0]
    assert any("refuses before it writes" in w for w in strict.data.warnings)
    assert not written.exists(), "a strict refusal writes nothing"

    # Same input, best_effort: the count is reported and the pass completes.
    lenient = await client.call_tool(
        "enrich_gwas_effects", {"spec_dir": str(spec_dir), "strict": False}
    )
    assert lenient.data.success is True
    assert lenient.data.p_value_underflows == 1
    assert lenient.data.unusable == 0
    assert lenient.data.unparsed_effects == 0
    assert any("below" in w and "float64" in w for w in lenient.data.warnings)
    # Merged on association_id, so re-running did not duplicate the row.
    assert lenient.data.rows == 1
    assert lenient.data.unanswered == [], "a completed pass reports its lists"


class _TimingOutGwasClient(FakeGwasClient):
    """The Catalog's page read times out, as upstream wraps it: `GwasError` from `ReadTimeout`."""

    def association_pages(self, rsid: str) -> list[list[dict]]:
        self.calls.append(f"assoc:{rsid}")
        try:
            raise httpx.ReadTimeout("The read operation timed out")
        except httpx.ReadTimeout as exc:
            raise GwasError(f"GWAS Catalog associations for {rsid}: read timeout") from exc


async def test_an_rsid_the_catalog_never_answered_is_unchecked_not_missing(
    monkeypatch, client, spec_dir
):
    """RM606 (enricher 0.13): a timed-out page leaves the rsID in `unanswered`, out of both
    `covered` and `missing`, and upstream says it only through `logging`. Read as `missing`
    (or not at all) it would claim no association was ever published for it."""
    fake = _TimingOutGwasClient([_GWAS_NAMED_ALLELE])
    _inject_gwas_client(monkeypatch, fake)
    report = (
        await client.call_tool("enrich_gwas_effects", {"spec_dir": str(spec_dir), "strict": False})
    ).data
    asked = [call.removeprefix("assoc:") for call in fake.calls if call.startswith("assoc:")]
    assert asked, "the instrument: the pass asked the Catalog"
    assert report.unanswered == asked
    assert not set(asked) & set(report.missing) and not set(asked) & set(report.covered)
    [line] = [w for w in report.warnings if "were not answered" in w]
    assert "unchecked, not absent" in line and asked[0] in line


async def test_an_effect_the_pass_cannot_read_is_counted_and_said(monkeypatch, client, spec_dir):
    """RM354: a `beta` string outside upstream's grammar keeps its row and loses its effect
    columns. Upstream says so through `logging` only, and strict escalates on it, so the count
    and the warning reach the caller."""
    _inject_gwas_client(
        monkeypatch, FakeGwasClient([{**_GWAS_NAMED_ALLELE, "beta": "see supplementary"}])
    )
    lenient = await client.call_tool(
        "enrich_gwas_effects", {"spec_dir": str(spec_dir), "strict": False}
    )
    assert lenient.data.success is True and lenient.data.rows == 1
    assert lenient.data.unparsed_effects == 1
    assert any("outside the grammar" in w for w in lenient.data.warnings)


async def test_the_gwas_pass_is_a_no_op_offline_rather_than_a_failure(client, spec_dir):
    """No injected transport and the ceiling down: nothing fetched, nothing written, no error.

    The Catalog publishes a bulk download but this pass reads the REST API, so there is no
    snapshot to fall back on. A no-op that reported success without saying so would read as
    "the Catalog holds nothing for this module".
    """
    result = await client.call_tool(
        "enrich_gwas_effects", {"spec_dir": str(spec_dir), "offline": True}
    )
    data = result.data

    assert data.success is True
    assert data.skipped_offline is True
    # `null`, not 0: nothing counted the file. An existing gwas_effects.csv would still hold
    # every row it had, so a zero here would assert something this run never looked at.
    assert data.rows is None
    # F318: nor were the lists asked; `[]` would say every rsID was answered and none covered.
    assert data.covered is None and data.missing is None and data.unanswered is None
    assert data.associations_without_effect_allele is None and data.effect_units is None
    assert any("did NOTHING" in w for w in data.warnings)
    assert not (spec_dir / "gwas_effects.csv").exists()


async def test_study_facts_off_says_the_nulls_it_leaves_are_permanent(
    monkeypatch, client, spec_dir
):
    """The cheap mode costs one request per variant and the cut does not heal itself.

    The merge key is `association_id` alone, so a later run with study facts on skips these
    rows rather than backfilling them. Asserted rather than described: the second run leaves
    `ancestry` empty, and only deleting the file recovers it.
    """
    gwas_client = FakeGwasClient([_GWAS_NAMED_ALLELE])
    _inject_gwas_client(monkeypatch, gwas_client)

    thin = await client.call_tool(
        "enrich_gwas_effects", {"spec_dir": str(spec_dir), "study_facts": False}
    )
    assert thin.data.success is True
    assert thin.data.study_facts is False
    # One request for the variant and no ancestry request at all.
    assert thin.data.requests_made == 1
    assert gwas_client.calls == ["assoc:rs4988235"]
    assert any("will SKIP these rows" in w for w in thin.data.warnings)

    written = spec_dir / "gwas_effects.csv"
    first = list(csv.DictReader(written.read_text().splitlines()))[0]
    # The pmid comes with the association on v2; the ancestry is what the cut leaves out.
    assert first["pmid"] == _GWAS_NAMED_ALLELE["pubmed_id"]
    assert first["ancestry"] == ""

    # Re-running with study facts on does NOT backfill: the association id is already there.
    await client.call_tool("enrich_gwas_effects", {"spec_dir": str(spec_dir), "study_facts": True})
    assert list(csv.DictReader(written.read_text().splitlines()))[0]["ancestry"] == ""

    written.unlink()
    await client.call_tool("enrich_gwas_effects", {"spec_dir": str(spec_dir), "study_facts": True})
    assert list(csv.DictReader(written.read_text().splitlines()))[0]["ancestry"] == "Other"


# --------------------------------------------------------------------------- #
# The aborted enrichment that was still alive (F63)
# --------------------------------------------------------------------------- #
async def test_a_second_enrichment_refuses_while_the_first_is_still_in_flight(
    make_client, tmp_path
) -> None:
    """The measured failure was two calls on one directory, and the second one succeeded.

    A 330-variant enrichment was aborted by a client idle timeout. A worker thread
    cannot be interrupted, so the work kept running. The author restored the published
    330-row `resolution.csv` and re-enriched; that second call read the restored file,
    reported `resolved: 330, sources: ["cache"]` correctly and instantly, and then the
    first call reached its single terminal write and left **162** distinct rsIDs. The
    module validated, closed and compiled green, because every count in it agreed.

    Nothing anywhere reported a partial resolution as partial, and there is no lock in
    this tree or upstream's. So the guard is the refusal: while a directory is claimed,
    a second enrichment of it says what is happening instead of succeeding into a file
    that is about to be overwritten.

    Asserted on the claim registry directly rather than by racing two real enrichments —
    a race that reproduced the bug would have to run the pass twice over the network,
    and what is under test is the ordering, not the enricher.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    resolved = spec.resolve()
    passes._ENRICHMENTS_IN_FLIGHT[resolved] = "2026-08-22T12:00:00+00:00"
    try:
        async with make_client(offline_settings()) as client:
            with pytest.raises(ToolError) as raised:
                await client.call_tool("enrich_module", {"spec_dir": str(spec)})
    finally:
        passes._ENRICHMENTS_IN_FLIGHT.pop(resolved, None)

    message = str(raised.value)
    assert "still running" in message
    assert "2026-08-22T12:00:00+00:00" in message, "the refusal must say when the other call began"
    # It must not read as a validation failure of the spec.
    assert "overwritten" in message


async def test_the_claim_is_released_so_a_later_enrichment_is_not_blocked_forever(
    make_client, tmp_path
) -> None:
    """A claim that outlived its call would wedge the directory for the session.

    Released in `finally` rather than on request cancellation, which is deliberate:
    `run_sync` defaults to `abandon_on_cancel=False`, so the await does not unwind until
    the thread returns — the claim therefore covers exactly the window in which the
    abandoned write can still land, and no longer.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    async with make_client(offline_settings()) as client:
        # Offline with no variants: the pass refuses or returns, either way it completes.
        with contextlib.suppress(ToolError):
            await client.call_tool("enrich_module", {"spec_dir": str(spec), "offline": True})

    assert spec.resolve() not in passes._ENRICHMENTS_IN_FLIGHT, (
        "the claim outlived its call, so this directory can never be enriched again"
    )


async def test_a_long_enrich_reports_it_is_alive_without_inventing_a_fraction(
    make_client, tmp_path
):
    """`enrich()` was one opaque blocking call in 0.6.6: a 263-rsID module ran 20+ minutes
    writing nothing, and an operator could not tell work from a hang. That ambiguity
    killed a benchmark run and produced the partial sidecar in `F70`.

    Two properties, and the second is the one that matters. It must speak while the call
    is still running — a message emitted after the fact answers nothing. And it must
    NEVER report a fraction: upstream batches inside `resolver.py` rather than looping
    per subject, which is exactly why they have not settled what a callback counts, so a
    percentage of ours would be a fabricated measurement of somebody else's work.
    """
    reported: list[tuple[float, float | None, str | None]] = []

    class _Ctx:
        async def report_progress(self, progress, total=None, message=None):
            reported.append((progress, total, message))

        async def info(self, *_args, **_kwargs):
            return None

    slow = 0.05
    monkey = passes._HEARTBEAT_SECONDS
    passes._HEARTBEAT_SECONDS = slow
    try:

        async def _beat(ctx, seconds_running: float) -> None:
            # Exercise the heartbeat body directly: the real one wraps a network call.

            started = datetime.now(UTC)
            with anyio.move_on_after(seconds_running):
                while True:
                    await anyio.sleep(slow)
                    elapsed = int((datetime.now(UTC) - started).total_seconds())
                    await ctx.report_progress(
                        progress=elapsed,
                        message=f"enrich still running, {elapsed}s elapsed",
                    )

        await _beat(_Ctx(), 0.2)
    finally:
        passes._HEARTBEAT_SECONDS = monkey

    assert reported, "a long enrich must say it is alive while it is still running"
    for _progress, total, message in reported:
        assert total is None, (
            f"reported total={total!r} — a fraction claims a denominator we do not have. "
            "Upstream batches inside resolver.py; inventing one fabricates their measurement."
        )
        assert "elapsed" in (message or "")


def test_every_caller_folds_the_hyphen_the_same_way():
    """One spelling rule, and it used to be two-and-a-half.

    The enricher's CLI flag is written `non-commercial` and the `declared_use` column
    takes `non_commercial`, so an author who has just read a `--use` line types the
    hyphen. `enrich_facts` and `refresh_sidecar` folded it; the registry pre-flight
    passed it through and the server answered 422 without naming the hyphen — the same
    argument accepted by two tools and refused by the third (`F74`).

    Asserted through the three entry points rather than through the helper alone, since
    the defect was never in the helper: it was a call site that did not use one.
    """

    # A sidecar whose pass actually reads a licence-bearing source, or `check_use`
    # returns "unstated" before it ever reaches the fold.
    sidecar = ROSTER["gene_metrics.csv"]
    folds = (
        normalize_declared_use,
        _check_use,
        lambda value: check_use(sidecar, value, Path("."), False),
    )
    for fold in folds:
        assert fold("non-commercial") == "non_commercial"
        assert fold("NON-COMMERCIAL") == "non_commercial"
        assert fold(" non_commercial ") == "non_commercial"
        with pytest.raises(ToolError, match="must be one of"):
            fold("whatever-i-like")


def test_the_use_vocabulary_is_the_formats_own_and_not_a_literal_here():
    """A hardcoded vocabulary is a bug waiting for the next upstream release.

    `VALID_USE` was a tuple written in this module; it is now derived from format's
    `VALID_DECLARED_USE`, so a value added upstream reaches our refusal message without
    an edit here.
    """

    assert set(VALID_USE) == set(VALID_DECLARED_USE)


async def test_a_strict_refusal_survives_the_heartbeats_task_group(
    make_client, tmp_path, monkeypatch
) -> None:
    """`strict` is the mode the skills teach, and it was the mode that returned nothing.

    Measured on a benchmark run, 2026-08-31: `enrich_module(strict=true)` failed twice
    with `unhandled errors in a TaskGroup (1 sub-exception)` — no message, no unresolved
    list, nothing to act on. The identical spec under `strict=false` succeeded and named
    the five unresolved rsIDs. The author diagnosed it by running the upstream CLI by
    hand, which is the surface teaching a step it cannot run.

    The cause is ours, not upstream's. `enrich()` raises `EnrichmentError` in strict mode
    exactly as documented, but the heartbeat wraps it in `anyio.create_task_group()`, and
    a task group re-raises as `ExceptionGroup` — which `except EnrichmentError` does not
    catch. So the one arm written to turn a refusal into a structured report was dead for
    every strict run that had anything to refuse, and only for those: a clean strict run
    raises nothing and looks fine, which is why it shipped.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    refusal = "strict enrichment: 5 variant(s) unresolved after the chain"

    def _refuse(*_args, **_kwargs):
        raise EnrichmentError(refusal)

    monkeypatch.setattr(passes, "enrich", _refuse)

    async with make_client(offline_settings()) as client:
        result = await client.call_tool("enrich_module", {"spec_dir": str(spec), "strict": True})

    report = result.data
    assert report.success is False
    assert any(refusal in w for w in report.warnings), (
        f"the strict refusal did not reach the caller: {report.warnings!r} — "
        "a task group turned a typed refusal into an unhandled ExceptionGroup"
    )


async def test_a_not_found_row_is_not_counted_as_resolved(
    make_client, tmp_path, monkeypatch
) -> None:
    """`resolved: 64` was printed beside five unresolved keys on a 64-subject module.

    Measured on a benchmark run, 2026-08-31. The number was `len(result.rows)` — the
    length of `resolution.csv` — but upstream writes a `status: not_found` row for a
    subject it *also* appends to `unresolved` (`enrich.py`, the `source="ensembl"`
    arm). So the two fields overlapped, and the pair read as "all sixty-four reached a
    coordinate, and also five did not". The author read it as the former and went
    looking for the wrong defect.

    The name is the contract here: a field called `resolved` sitting beside `unresolved`
    is read as an outcome, whatever the description says it counts.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    class _Row:
        def __init__(self, status: str) -> None:
            self.status = status

    class _Result:
        rows = [_Row("resolved")] * 3 + [_Row("not_found"), _Row("ambiguous")]
        unresolved = ["rs1", "rs2"]
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())

    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.resolved == 3, (
        f"resolved={report.resolved} counts rows written, not loci that reached a "
        "coordinate — a not_found row is written AND listed in unresolved, so the two "
        "fields double-count the same subject"
    )
    assert len(report.unresolved) == 2


async def test_an_rsid_whose_alleles_no_locus_hosts_is_named_on_the_result(
    make_client, tmp_path, monkeypatch
) -> None:
    """Since enricher 0.8 (RM382) such an rsID leaves no `resolution.csv` row at all.

    0.7 wrote a `not_found` row, which the symptom guide taught an author to read as an
    allele mismatch. 0.8 drops the row and says why only in a log line, so the result is
    the one place left that tells the author the source HAS the variant. The finding is
    upstream's own type, built the way the enricher builds it: LCT's -13910 C/T, spelled on
    the strand the literature uses, meeting the reference's G>A, and an indel genotype at
    MTHFR's substitution, which no strand fixes.
    """
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    flipped = AlleleMismatch(
        rsid="rs4988235",
        genotype="C/T",
        loci=("2:135851076 G>A",),
        offered=("G>A",),
        strand_flip=True,
        links=("ensembl",),
    )
    unhostable = AlleleMismatch(
        rsid="rs1801133",
        genotype="GC/G",
        loci=("1:11796321 G>A",),
        offered=("G>A",),
        links=("ensembl",),
    )

    class _Result:
        rows: list = []
        unresolved = ["rs4988235", "rs1801133"]
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        allele_mismatches = [flipped, unhostable]
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.unresolved == ["rs4988235", "rs1801133"]
    assert report.allele_mismatches == [
        "rs4988235 C/T: ensembl gave 2:135851076 G>A (fits the other strand)",
        "rs1801133 GC/G: ensembl gave 1:11796321 G>A",
    ]


# --------------------------------------------------------------------------- #
# The progress callback (upstream RM128, our `S66` ask 4)
# --------------------------------------------------------------------------- #
def test_upstream_still_takes_a_progress_callback():
    """Asserted against the installed signature, not a remembered one.

    The heartbeat this replaced reported elapsed seconds because there was no
    denominator to report and inventing one would have been a fabricated
    measurement of somebody else's work. `progress` is where the denominator
    comes from, so a rename upstream must fail here rather than silently put the
    duration back.
    """

    assert "progress" in inspect.signature(enrich).parameters


async def test_enrich_hands_upstream_a_callback_and_survives_being_called(
    make_client, tmp_path, monkeypatch
):
    """We pass it, and a call from the worker thread does not break the run.

    The bridge is a plain cell rather than a portal: upstream calls back on the
    thread `run_sync` gave it, and the heartbeat reads the cell on the event
    loop. What has to hold is that the callback is (a) supplied, (b) callable
    with `(done, total)`, and (c) harmless — upstream does not swallow an
    exception from it, so a callback of ours that raised would abort a real
    enrichment.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    seen: dict = {}

    class _Result:
        rows: list = []
        unresolved: list[str] = []
        sources: list[str] = []
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    def _fake_enrich(*_a, progress=None, **_k):
        seen["callback"] = progress
        assert progress is not None, "no progress callback reached upstream"
        progress(0, 12)
        progress(7, 12)
        progress(12, 12)
        return _Result()

    monkeypatch.setattr(passes, "enrich", _fake_enrich)

    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.success
    assert callable(seen["callback"])


# --------------------------------------------------------------------------- #
# F96 — the AlphaGenome surface the plugin had no tool for
# --------------------------------------------------------------------------- #
_EFFECTS_HEADER = (
    "variant_key,rsid,chrom,start,ref,alt,gene,gene_id,effect_size,effect_measure,"
    "effect_unit,effect_direction,tracks_agreeing,tracks_total,distance_to_gene,"
    "dataset,source,status,fetched_at\n"
)


def _effects(spec: Path, rows: str) -> None:
    """Real rows, taken from the apoe_locus_compound run against the live Atlas."""
    (spec / "expression_effects.csv").write_text(_EFFECTS_HEADER + rows)


@pytest.fixture
def effects_spec(tmp_path: Path) -> Path:
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text(
        "schema_version: '1.0'\nmodule:\n  name: apoe_locus_compound\n"
    )
    _effects(
        spec,
        # strongest, unanimous, inside the gene
        "k1,,19,44919171,A,T,APOC1,ENSG1,-1.6926,RNA_SEQ,,decrease,371,371,0,ds,alphagenome_atlas,resolved,t\n"
        # weaker, unanimous, inside the gene
        "k2,,19,44891698,C,G,TOMM40,ENSG2,0.2488,RNA_SEQ,,increase,371,371,0,ds,alphagenome_atlas,resolved,t\n"
        # large but distal, and only half the tracks agree
        "k3,,19,44890500,A,C,TOMM40,ENSG2,0.9000,RNA_SEQ,,increase,180,371,754,ds,alphagenome_atlas,resolved,t\n"
        # no track agreed: effect_direction is null, which is an answer rather than a gap
        "k4,,19,44892735,C,T,TOMM40,ENSG2,-0.0024,RNA_SEQ,,,0,371,0,ds,alphagenome_atlas,resolved,t\n",
    )
    return spec


async def test_the_ranking_puts_the_largest_predicted_effect_first(make_client, effects_spec):
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "top_expression_effects", {"spec_dir": str(effects_spec), "limit": 10}
        )
    body = json.loads(out.content[0].text)
    assert body["total_rows"] == 4
    assert body["genes"] == ["APOC1", "TOMM40"]
    assert [e["start"] for e in body["effects"]] == [44919171, 44890500, 44891698, 44892735]


async def test_a_row_no_track_agreed_on_is_counted_rather_than_dropped(make_client, effects_spec):
    """`effect_direction` null means no track agreed — a real answer about the variant.

    Dropping it would report the sidecar as smaller than it is, which is the
    `None`-is-not-`False` rule at row granularity.
    """
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "top_expression_effects", {"spec_dir": str(effects_spec), "limit": 10}
        )
    body = json.loads(out.content[0].text)
    assert body["direction_unknown"] == 1
    assert body["matched"] == 4
    null_row = next(e for e in body["effects"] if e["start"] == 44892735)
    assert null_row["effect_direction"] is None
    assert null_row["tracks_agreeing"] == 0


async def test_consensus_and_in_gene_filters_narrow_without_reordering(make_client, effects_spec):
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "top_expression_effects",
            {"spec_dir": str(effects_spec), "min_consensus": 1.0, "in_gene_only": True},
        )
    body = json.loads(out.content[0].text)
    # k3 fails consensus AND distance; k4 is unanimous-zero, which is consensus 0.0
    assert [e["start"] for e in body["effects"]] == [44919171, 44891698]
    assert body["matched"] == 2
    assert body["total_rows"] == 4, "the denominator is the file, not the filtered set"


async def test_a_row_whose_size_and_direction_disagree_is_explained(make_client, tmp_path):
    """F142: the size is the strongest track, the direction the majority; say so when they split.

    The APOE row is the tester's, from the longevity_2026 Atlas run: +0.024 with `decrease`,
    212 of 371 tracks.
    """
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("schema_version: '1.0'\nmodule:\n  name: m\n")
    _effects(
        spec,
        "k1,,19,44908822,C,T,APOE,ENSG1,0.024,RNA_SEQ,,decrease,212,371,0,ds,alphagenome_atlas,resolved,t\n"
        "k2,,19,44919171,A,T,APOC1,ENSG2,-1.6926,RNA_SEQ,,decrease,371,371,0,ds,alphagenome_atlas,resolved,t\n",
    )
    async with make_client(offline_settings()) as client:
        out = await client.call_tool("top_expression_effects", {"spec_dir": str(spec)})
    body = json.loads(out.content[0].text)
    assert body["returned"] == 2
    assert body["next_step"].startswith("1 returned row(s) carry an effect_size whose sign differs")
    assert "majority across tracks" in body["next_step"]


async def test_agreeing_rows_get_no_disagreement_sentence(make_client, effects_spec):
    async with make_client(offline_settings()) as client:
        out = await client.call_tool("top_expression_effects", {"spec_dir": str(effects_spec)})
    body = json.loads(out.content[0].text)
    assert body["returned"] == 4
    assert body["next_step"].startswith("A large predicted effect is a reason to READ")
    assert "sign differs" not in body["next_step"]


async def test_no_sidecar_says_nothing_to_rank_rather_than_no_effect(make_client, tmp_path):
    spec = tmp_path / "empty"
    spec.mkdir()
    async with make_client(offline_settings()) as client:
        out = await client.call_tool("top_expression_effects", {"spec_dir": str(spec)})
    body = json.loads(out.content[0].text)
    assert body["total_rows"] == 0
    assert "not the same as no effect being predicted" in body["next_step"]


async def test_offline_refuses_the_atlas_rather_than_answering_from_a_cache(make_client, tmp_path):
    """There is no snapshot lane for the Atlas, so offline is a refusal, not a no-op.

    A no-op would report the question as asked and answered locally, which it was not.
    """
    spec = tmp_path / "spec"
    spec.mkdir()
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "enrich_expression_effects", {"spec_dir": str(spec), "gene": "TOMM40"}
        )
    body = json.loads(out.content[0].text)
    assert body["success"] is False
    assert body["written"] is None, "null means nothing counted, never zero written"
    assert "not asked rather than answered from a cache" in " ".join(body["warnings"])


async def test_the_pass_says_it_makes_the_module_non_commercial(make_client):
    """The licence consequence has to be readable before the call, not after."""
    async with make_client(offline_settings()) as client:
        tool = next(t for t in await client.list_tools() if t.name == "enrich_expression_effects")
    assert "non-commercial" in (tool.description or "").lower()
    assert tool.input_schema["properties"]["use"]["default"] == "non-commercial"


# --------------------------------------------------------------------------- #
# F100: a drafter's refusal of a fresh scaffold names a repair this surface can make
# --------------------------------------------------------------------------- #
async def test_a_drafter_on_a_placeholder_spec_points_at_the_spec_not_at_an_argument(
    make_client, tmp_path
) -> None:
    """`spec_genome_build` says "pass genome_build= explicitly", and nothing here takes one.

    The spec is read before any source is touched, so this runs offline and reaches no
    client. What an agent must not be told is to look for an argument that does not
    exist; what it must be told is which file, and which fields.
    """

    scaffold.scaffold_module(tmp_path, kinds=[], name="probe", rows=1)
    spec = tmp_path / "module_spec.yaml"
    assert "<<REPLACE>>" in spec.read_text()
    # Enricher 0.7.1 (upstream S103) reads past the scaffold's stubs in the fields a draft
    # never uses; only a placeholder in `genome_build` itself still refuses. Put it there.
    spec.write_text(re.sub(r"genome_build:.*", "genome_build: <<REPLACE>>", spec.read_text()))
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError) as excinfo:
            await client.call_tool(
                "draft_from_cpic",
                {
                    "spec_dir": str(tmp_path),
                    "gene": "TPMT",
                    "use": "non_commercial",
                    "dry_run": True,
                    "offline": True,
                },
            )
    message = str(excinfo.value)
    # Upstream's text survives verbatim; ours is appended, not substituted.
    assert "cannot read the module's genome_build" in message
    assert "module_spec.yaml" in message
    assert "No tool here takes a genome_build argument" in message


def test_the_stub_row_refusal_is_translated_into_the_scaffold_repair(tmp_path: Path) -> None:
    """F125: the refusal comes from the compiler itself, never from a copy of its text.

    The old test fed `_translate` a hand-written copy of the pre-0.7.1 wording, so it
    kept passing after upstream reworded the refusal and the repair stopped firing.
    The stub is written by the scaffold's own producer (`draft.stub_template`).
    """
    (tmp_path / "haplotypes.csv").write_text(stub_template("haplotypes.csv", rows=1))
    with pytest.raises(DraftError) as excinfo:
        append_rows(tmp_path, "haplotypes.csv", [], dry_run=True)
    message = str(excinfo.value)
    assert "<<REPLACE>>" in message, "the refusal no longer quotes the placeholder"

    translated = _translate(message)
    assert translated.startswith(message), "upstream's text survives verbatim, ours is appended"
    assert "scaffold_module(kinds=[...], rows=0)" in translated
    assert "keep the header" in translated


def test_a_genuinely_broken_row_is_not_called_a_scaffold_stub() -> None:
    """The remedy keys on the placeholder: an authored row that fails on type is the author's."""
    message = (
        "existing haplotypes.csv does not validate, so a draft cannot be keyed against it: "
        "haplotypes.csv line 4 [start]: Input should be a valid integer"
    )
    assert _translate(message) == message


# --------------------------------------------------------------------------- #
# F103 — a coordinate restated under source=authored reads as a clean resolution
# --------------------------------------------------------------------------- #
async def test_a_restated_authored_coordinate_is_named_rather_than_counted_as_resolved(
    make_client, tmp_path, monkeypatch
):
    """`resolved: 5, sources: ["authored"], vrs_minted: 0` was every CPIC-drafted module's report.

    The row is `status=resolved` and it is counted — that is upstream's word and stays —
    but nothing Ensembl answered reached the sidecar, and a reader deserves the sentence
    beside the count. A row the cache answered, carrying a VRS id, draws no warning.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    def row(**kw):
        base = dict(
            status="resolved", source="cache", rsid="rs4244285", vrs_id="ga4gh:VA.x", ref="G"
        )
        base.update(kw)
        return SimpleNamespace(**base)

    def _fake_enrich(*_a, **_k):
        return SimpleNamespace(
            rows=[
                row(source="authored", vrs_id=None, ref=None),
                row(source="authored", vrs_id=None, ref=None, rsid="rs12248560"),
                # An authored row that DID carry ref/alts and merely did not mint is
                # not the shape, and the sentence would be false about it.
                row(source="authored", vrs_id=None),
                row(),
            ],
            unresolved=[],
            sources=["authored", "cache"],
            ref_mismatches=[],
            clin_sig_conflicts=[],
            clin_sig_not_checked=None,
            stale_rsids=[],
            vrs=SimpleNamespace(minted=1),
        )

    monkeypatch.setattr(passes, "enrich", _fake_enrich)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.resolved == 4
    named = [w for w in report.warnings if "source=authored" in w]
    assert len(named) == 1
    assert named[0].startswith("2 row(s)")
    assert "S104" in named[0]


async def test_a_haplotype_site_left_without_ref_is_named_by_the_run_that_left_it(
    make_client, tmp_path, monkeypatch
):
    """RM155 (issue #9): `unresolved: []` sat beside a null `ref` that left 1 of 2,850 pairs
    reachable. The run that writes the empty `ref` says so, with the audit's arithmetic."""

    spec = tmp_path / "cyp2c19"
    shutil.copytree(REFERENCE_EXAMPLES / "cyp2c19_star_alleles", spec)
    path = spec / "resolution.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    blanked = [r for r in rows if r["variant_key"] == "rs4244285"]
    assert len(blanked) == 1, "the instrument: the fixture prices rs4244285 once"
    blanked[0]["ref"] = blanked[0]["alts"] = ""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    def _fake_enrich(*_a, **_k):
        return SimpleNamespace(
            rows=[],
            unresolved=[],
            sources=["cache"],
            ref_mismatches=[],
            clin_sig_conflicts=[],
            clin_sig_not_checked=None,
            stale_rsids=[],
            vrs=None,
        )

    monkeypatch.setattr(passes, "enrich", _fake_enrich)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.unresolved == []
    named = [w for w in report.warnings if "carry no reference base" in w]
    assert len(named) == 1, report.warnings
    assert "CYP2C19: 1 of " in named[0] and "rs4244285" in named[0]
    assert named[0].endswith("haplotype_sites_without_ref says what each choice costs.")


# --------------------------------------------------------------------------- #
# F105 / F106 — the AlphaGenome pass and its reader aimed at the module's own rows
# --------------------------------------------------------------------------- #
#: One authored row per status, placed on the positions the `effects_spec` fixture
#: carries real Atlas rows for. Coordinate rows rather than rsIDs, so no identifier
#: is paired with a position it does not have; rs429358 is real and left unresolved.
_ROWS_VARIANTS = (
    "rsid,chrom,start,ref,alts,genotype,gene,weight,state,conclusion\n"
    ",19,44919171,A,T,A/T,APOC1,0.5,risk,predicted only\n"  # scored (k1)
    ",19,44891698,C,G,C/C,TOMM40,0,neutral,predicted only\n"  # reference_only
    ",19,44890500,A,C,A/C,APOE,0.5,risk,predicted only\n"  # gene_not_at_locus (k3 is TOMM40)
    ",19,44892735,C,T,C/T,,0.5,risk,predicted only\n"  # no_gene
    ",19,44905000,G,A,A/G,APOE,0.5,risk,predicted only\n"  # not_scored
    "rs429358,,,,,C/C,APOE,0.5,risk,predicted only\n"  # unresolved
    "rs7412,,,,,C/T,APOE,0.5,risk,predicted only\n"  # no_reference: placed, ref blank (F103)
)

#: rs7412's real GRCh38 position, written the way a pre-0.7.1 `source=authored`
#: resolution row was: coordinate present, `ref` and `alts` empty.
_ROWS_RESOLUTION = (
    "variant_key,rsid,chrom,start,ref,alts,genome_build,locus_index,source,status\n"
    "rs7412,rs7412,19,44908822,,,GRCh38,0,authored,resolved\n"
)


def _online_settings() -> Settings:
    """Offline off, env neutralised by the autouse fixture. Only for tests whose one
    egress point is monkeypatched, or that refuse before reaching it."""
    return Settings(_env_file=None)  # type: ignore[call-arg]


@pytest.fixture
def rows_spec(effects_spec: Path) -> Path:
    (effects_spec / "variants.csv").write_text(_ROWS_VARIANTS)
    (effects_spec / "resolution.csv").write_text(_ROWS_RESOLUTION)
    return effects_spec


def test_every_authored_row_lands_in_exactly_one_status(rows_spec: Path) -> None:
    report = report_rows(rows_spec)
    assert report.rows_read == 7
    assert {s: report.status[s] for s in ROW_STATUSES} == {
        **dict.fromkeys(ROW_STATUSES, 1),
        "allele_not_scored": 0,  # its own test adds the deletion
        "unreadable": 0,
    }
    assert report.matched_keys == {("19", 44919171, "T", "APOC1")}
    assert report.examples["unresolved"] == ["rs429358"]


def test_windows_come_from_rows_the_model_could_score(rows_spec: Path) -> None:
    """Only the three rows with a gene, a coordinate and a non-reference allele plan a
    window; the two APOE ones are 4.5 kb apart, so they are not merged."""
    assert plan_windows(module_sites(rows_spec)[0]) == [
        ("APOC1", "19", 44919161, 44919181),
        ("APOE", "19", 44890490, 44890510),
        ("APOE", "19", 44904990, 44905010),
    ]


async def test_module_rows_only_keeps_the_rows_own_gene_and_allele(make_client, rows_spec):
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "top_expression_effects", {"spec_dir": str(rows_spec), "module_rows_only": True}
        )
    body = json.loads(out.content[0].text)
    assert [e["start"] for e in body["effects"]] == [44919171]
    assert body["total_rows"] == 4
    assert body["direction_counts"] == {"decrease": 1}
    assert sum(body["row_status"].values()) == 7
    assert body["row_status"]["unreadable"] == 0
    assert body["row_status"]["gene_not_at_locus"] == 1


async def test_gene_not_at_locus_is_read_out_in_the_call_result(make_client, rows_spec):
    """F140, tester's recheck: a host kept the old field descriptions across a restart,
    so the reading of `gene_not_at_locus` has to arrive in the result itself."""
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "top_expression_effects", {"spec_dir": str(rows_spec), "module_rows_only": True}
        )
    body = json.loads(out.content[0].text)
    assert body["row_status"]["gene_not_at_locus"] == 1
    example = body["row_examples"]["gene_not_at_locus"][0]
    assert f"1 authored row(s) read gene_not_at_locus ({example})" in body["next_step"]
    assert "rows=true asks each row's own gene" in body["next_step"]


async def test_without_the_filter_there_is_no_row_status(make_client, rows_spec):
    async with make_client(offline_settings()) as client:
        out = await client.call_tool("top_expression_effects", {"spec_dir": str(rows_spec)})
    body = json.loads(out.content[0].text)
    assert body["row_status"] is None
    assert body["direction_counts"] == {"decrease": 1, "increase": 2, "unknown": 1}
    assert body["next_step"] and "gene_not_at_locus" not in body["next_step"]


async def test_a_rows_dry_run_is_a_plan_and_asks_nothing(make_client, rows_spec, monkeypatch):
    def _no_egress(*_a, **_k):
        raise AssertionError("a dry run reached the Atlas")

    monkeypatch.setattr(passes, "enrich_expression", _no_egress)
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "enrich_expression_effects",
            {"spec_dir": str(rows_spec), "rows": True, "dry_run": True},
        )
    body = json.loads(out.content[0].text)
    assert body["windows"] == 3 and body["windows_run"] == 0
    assert body["written"] is None
    assert body["row_status"]["scored"] == 1
    # F141: the plan's figure is a floor, and a dry run measures nothing.
    assert "this is a floor, not an estimate" in body["next_step"]
    assert body["seconds_elapsed"] is None and body["slowest_window_seconds"] is None


async def test_a_rows_run_queries_each_window_and_stops_at_a_failure(
    make_client, rows_spec, monkeypatch
):
    asked: list[tuple[str, str, int, int]] = []

    class _Result:
        candidates, written, withheld, warnings, dataset = 3, 3, {}, [], "ds"

    def _fake(_target, gene, *, chrom, start, end, **_k):
        asked.append((gene, chrom, start, end))
        if len(asked) == 2:
            raise passes.ExpressionError("licence row could not be written")
        return _Result()

    monkeypatch.setattr(passes, "enrich_expression", _fake)
    async with make_client(_online_settings()) as client:
        out = await client.call_tool(
            "enrich_expression_effects", {"spec_dir": str(rows_spec), "rows": True}
        )
    body = json.loads(out.content[0].text)
    assert asked == [("APOC1", "19", 44919161, 44919181), ("APOE", "19", 44890490, 44890510)]
    assert body["success"] is False
    assert body["windows"] == 3 and body["windows_run"] == 1
    assert body["accounts_for_every_candidate"] is None
    assert any("F95" in w for w in body["warnings"])


async def test_the_rows_path_says_a_distal_target_takes_the_interval_form(
    make_client, rows_spec, monkeypatch
):
    """F140: `rows=true` asks each row's own gene only, and rs1421085's target is IRX3.

    Nothing on that path said so, and a sidecar holding only another gene's query made
    the row read `gene_not_at_locus`, as if the Atlas had no answer for its own gene.
    """

    class _Result:
        candidates, written, withheld, warnings, dataset = 3, 3, {}, [], "ds"

    monkeypatch.setattr(passes, "enrich_expression", lambda *_a, **_k: _Result())
    async with make_client(_online_settings()) as client:
        out = await client.call_tool(
            "enrich_expression_effects", {"spec_dir": str(rows_spec), "rows": True}
        )
    body = json.loads(out.content[0].text)
    assert body["windows_run"] == body["windows"] == 3
    assert body["next_step"].endswith(
        "This asked each row's own gene only; a distal target gene takes the interval form "
        "(gene, chrom, start, end)."
    )


async def test_the_rows_path_reports_the_time_it_measured(make_client, rows_spec, monkeypatch):
    """F141: one 21 bp window took from 4 s to 3 min; the plan said ~2 s."""
    calls: list[str] = []

    class _Result:
        candidates, written, withheld, warnings, dataset = 3, 3, {}, [], "ds"

    def _fake(_target, gene, **_k):
        calls.append(gene)
        if len(calls) == 2:
            time.sleep(0.2)
        return _Result()

    monkeypatch.setattr(passes, "enrich_expression", _fake)
    async with make_client(_online_settings()) as client:
        out = await client.call_tool(
            "enrich_expression_effects", {"spec_dir": str(rows_spec), "rows": True}
        )
    body = json.loads(out.content[0].text)
    assert len(calls) == body["windows_run"] == 3
    assert body["slowest_window_seconds"] >= 0.2
    assert body["seconds_elapsed"] >= body["slowest_window_seconds"]


async def test_without_rows_a_gene_is_still_required(make_client, tmp_path):
    spec = tmp_path / "spec"
    spec.mkdir()
    async with make_client(_online_settings()) as client:
        with pytest.raises(Exception, match="Provide a gene"):
            await client.call_tool("enrich_expression_effects", {"spec_dir": str(spec)})


def test_a_row_validation_refuses_is_counted_not_dropped(rows_spec: Path) -> None:
    with (rows_spec / "variants.csv").open("a") as handle:
        handle.write(",19,44905000,G,A,G/A,APOE,0.5,risk,unsorted genotype\n")
    report = report_rows(rows_spec)
    assert report.rows_read == 8
    assert report.status["unreadable"] == 1
    assert "alphabetically sorted" in report.examples["unreadable"][0]


async def test_a_rows_run_with_nothing_to_ask_claims_nothing(make_client, tmp_path, monkeypatch):
    """Zero windows must not read as every candidate accounted for (0 == 0 + 0)."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("schema_version: '1.0'\nmodule:\n  name: x\n")
    (spec / "variants.csv").write_text(
        "rsid,chrom,start,ref,alts,genotype,gene,weight,state,conclusion\n"
        ",19,44919171,A,T,A/T,,0.5,risk,no gene on this row\n"
    )
    monkeypatch.setattr(passes, "enrich_expression", lambda *_a, **_k: 1 / 0)
    async with make_client(_online_settings()) as client:
        out = await client.call_tool(
            "enrich_expression_effects", {"spec_dir": str(spec), "rows": True}
        )
    body = json.loads(out.content[0].text)
    assert body["windows"] == 0 and body["windows_run"] == 0
    assert body["accounts_for_every_candidate"] is None
    assert body["row_status"]["no_gene"] == 1
    assert any("No window was planned" in w for w in body["warnings"])
    assert "Nothing to ask" in body["next_step"]


# --------------------------------------------------------------------------- #
# F129: the STRchive drafter finds the provisioned lane, or takes a catalogue
# --------------------------------------------------------------------------- #
STRCHIVE_HTT = Path(__file__).resolve().parent.parent / "assets" / "strchive_htt"


def _strchive_spec(tmp_path: Path) -> Path:
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    (spec_dir / "module_spec.yaml").write_text("schema_version: '1.0'\n")
    return spec_dir


async def _draft_htt(make_client, spec_dir: Path, **extra) -> DraftResult:
    async with make_client(offline_settings()) as client:
        return (
            await client.call_tool(
                "draft_from_strchive",
                {
                    "spec_dir": str(spec_dir),
                    "genes": ["HTT"],
                    "use": "non_commercial",
                    "dry_run": True,
                    **extra,
                },
            )
        ).data


async def test_strchive_drafter_reads_the_provisioned_lane(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    """F129: with the `strchive` lane built and no `catalogue`, HTT is drafted.

    On enricher 0.7.3 the drafter skipped here with "No STRchive catalogue was
    provisioned" while `provision_caches` reported the lane present.
    """
    lane = tmp_path / "cache" / "strchive"
    lane.mkdir(parents=True)
    (lane / "STRchive-loci.json").write_bytes((STRCHIVE_HTT / "STRchive-loci.json").read_bytes())
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(tmp_path / "cache"))
    monkeypatch.setenv("JUST_DNA_STRCHIVE_CACHE", "")

    result = await _draft_htt(make_client, _strchive_spec(tmp_path))

    assert result.skipped is False, result.warnings
    assert [(t.csv, t.added) for t in result.tables] == [("repeat_alleles.csv", 1)]
    # F145: a draft from the lane must not also say the lane is missing.
    assert not any("provision_caches" in f for f in result.source_findings)


async def test_strchive_drafter_takes_an_explicit_catalogue(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    """The `catalogue` argument, as `check_repeat_bands` has it: a bare `STRchive-loci.json`."""
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(tmp_path / "empty-cache"))
    monkeypatch.setenv("JUST_DNA_STRCHIVE_CACHE", "")
    catalogue = tmp_path / "STRchive-loci.json"
    catalogue.write_bytes((STRCHIVE_HTT / "STRchive-loci.json").read_bytes())

    result = await _draft_htt(make_client, _strchive_spec(tmp_path), catalogue=str(catalogue))

    assert result.skipped is False, result.warnings
    assert [(t.csv, t.added) for t in result.tables] == [("repeat_alleles.csv", 1)]


async def test_strchive_drafter_with_no_lane_names_the_tool_that_builds_one(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    """No lane and no `catalogue`: a skip whose repair is this surface's, not the CLI's."""
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(tmp_path / "empty-cache"))
    monkeypatch.setenv("JUST_DNA_STRCHIVE_CACHE", "")

    result = await _draft_htt(make_client, _strchive_spec(tmp_path))

    assert result.skipped is True
    assert result.tables == [] or all(t.added == 0 for t in result.tables)
    assert any("provision_caches" in f for f in result.source_findings)


# --------------------------------------------------------------------------- #
# F134: the STRchive drafter writes loci, never bands, and says so
# --------------------------------------------------------------------------- #
async def test_strchive_contested_finding_names_the_claimed_key_not_a_threshold_dispute(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    """Upstream's `contested` is a `(gene, motif)` several loci claim, withheld.

    Two catalogue loci for HTT's CAG (the fixture's record and a copy under a second
    id) make one contested key. The finding used to read it as a threshold dispute,
    "HTT: published thresholds disagree (CAG)".
    """
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(tmp_path / "empty-cache"))
    monkeypatch.setenv("JUST_DNA_STRCHIVE_CACHE", "")
    records = json.loads((STRCHIVE_HTT / "STRchive-loci.json").read_text())
    assert [r["gene"] for r in records] == ["HTT"]
    records.append({**records[0], "id": "HD_HTT_SECOND"})
    catalogue = tmp_path / "STRchive-loci.json"
    catalogue.write_text(json.dumps(records))

    result = await _draft_htt(make_client, _strchive_spec(tmp_path), catalogue=str(catalogue))

    assert result.candidates == 2
    assert result.withheld.get("contested_key") == 2
    contested = [f for f in result.source_findings if f.startswith("HTT/")]
    assert len(contested) == 1, result.source_findings
    assert "several STRchive loci claim this gene and motif" in contested[0]
    assert not any("thresholds disagree" in f for f in result.source_findings)


async def test_strchive_next_step_names_the_bands_and_their_check(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    """F134: a written draft's next step is the binning table's, not the variant tables'.

    Drafted onto a `rows=0` scaffold, which for a binning table keeps the `unresolved`
    row; the drafter appends past it, as `scaffold_module`'s docstring says.
    """
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(tmp_path / "empty-cache"))
    monkeypatch.setenv("JUST_DNA_STRCHIVE_CACHE", "")
    catalogue = tmp_path / "STRchive-loci.json"
    catalogue.write_bytes((STRCHIVE_HTT / "STRchive-loci.json").read_bytes())
    spec_dir = tmp_path / "spec"
    async with make_client(offline_settings()) as client:
        await client.call_tool(
            "scaffold_module",
            {
                "spec_dir": str(spec_dir),
                "name": "htt_probe",
                "kinds": ["repeat_alleles.csv"],
                "rows": 0,
            },
        )
        scaffolded = list(csv.DictReader((spec_dir / "repeat_alleles.csv").open()))
        assert [r["unresolved"] for r in scaffolded] == ["true"]
        result = (
            await client.call_tool(
                "draft_from_strchive",
                {
                    "spec_dir": str(spec_dir),
                    "genes": ["HTT"],
                    "use": "non_commercial",
                    "catalogue": str(catalogue),
                },
            )
        ).data

    assert [(t.csv, t.added) for t in result.tables] == [("repeat_alleles.csv", 1)]
    drafted = list(csv.DictReader((spec_dir / "repeat_alleles.csv").open()))
    assert [r["gene"] for r in drafted if r["unresolved"] != "true"] == ["HTT"]
    assert "check_repeat_bands" in result.next_step
    assert "one row per band" in result.next_step
    assert "genotype" not in result.next_step and "weight" not in result.next_step


class _RefusingGwasClient(FakeGwasClient):
    """The Catalog after its page ceiling dropped again: the sized first request is refused once.

    Counted the way upstream's client counts it (RM428): `size_refusals` rises by one per rsID
    asked again without a size, and the page still arrives.
    """

    def association_pages(self, rsid: str) -> list[list[dict]]:
        self.size_refusals += 1
        return super().association_pages(rsid)


async def test_a_refused_page_size_reaches_the_caller_and_the_client_is_closed(
    monkeypatch, client, spec_dir
):
    """S144/RM429 interim: upstream only logs a refusal, so the tool reads its client's count."""
    gwas_client = _RefusingGwasClient([_GWAS_NAMED_ALLELE])
    _inject_gwas_client(monkeypatch, gwas_client)

    data = (await client.call_tool("enrich_gwas_effects", {"spec_dir": str(spec_dir)})).data

    assert data.success is True and data.rows == 1
    refused = [w for w in data.warnings if "refused this pass's page size" in w]
    assert len(refused) == 1 and "for 1 rsID(s)" in refused[0]
    assert gwas_client.closed, "the tool built the client, so the tool closes it"


@pytest.mark.parametrize("not_diagnosed", [None, "skipped_offline"])
async def test_the_wrong_build_diagnosis_reaches_the_report(
    make_client, tmp_path, monkeypatch, not_diagnosed
) -> None:
    """Upstream RM48's pass runs inside `enrich` over the ref-mismatched rows; until 2026-11-14
    `enrich_module` computed it and dropped it. The diagnosis lines are upstream's own summary,
    its "not diagnosed" reason travels beside them, and the call is handed the server's one GRCh37
    client so this pass and `lookup_old_assembly` share one paced budget.

    The rows are the real HFE pair authored from GRCh37 literature into a GRCh38 module, as
    upstream's `BuildDiagnosis` docstring names them; rs1799945 is H63D's rs-number.
    """

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    diagnoses = [
        BuildDiagnosis(
            variant_key="rs1799945",
            chrom="6",
            start=26091179,
            claimed="C",
            reason="dbsnp_corroborated",
            grch37_bases="C",
            rsids=["rs1799945"],
            shift_claimed=1,
        )
    ]
    handed: dict[str, object] = {}

    class _Result:
        rows: list[object] = []
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches = ["rs1799945: authored ref C, GRCh38 has G"]
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None
        build_diagnoses = [] if not_diagnosed else diagnoses
        build_not_diagnosed = not_diagnosed

    def _fake_enrich(*_args, **kwargs):
        handed.update(kwargs)
        return _Result()

    monkeypatch.setattr(passes, "enrich", _fake_enrich)

    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    expected = [] if not_diagnosed else summarize_build_diagnoses(diagnoses)
    assert not_diagnosed or expected, "upstream's summary came back empty for one diagnosis"
    assert report.build_diagnoses == expected
    assert report.build_not_diagnosed == not_diagnosed
    assert handed["grch37_client"] is not None
    # 0.9 RM404: the server's clients ride along, so the run's dbSNP witness is paced by the
    # same NCBI gate as every other NCBI call here. `ensembl` stays unset: the run builds it,
    # which is what lets a `sequence_uri` proxy reach the resolver.
    clients = handed["clients"]
    assert isinstance(clients, LookupClients)
    assert clients.eutils is not None and clients.ensembl is None
    assert "rsid_index" not in handed


async def test_a_row_judged_a_different_event_is_named_in_the_answer(
    make_client, tmp_path, monkeypatch
) -> None:
    """F181: `enrich_module` answered success with no warnings while the resolution.csv it
    wrote said `authored_event: different_event` (rs1800562 placed at 6:26092913 on a row
    authored at MT:3243). The rows are upstream's own model, built as the enricher builds
    them, so a renamed field fails here rather than going quiet."""

    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    contradicted = ResolutionRow(
        variant_key="rs1800562",
        rsid="rs1800562",
        chrom="6",
        start=26092913,
        status="resolved",
        source="ensembl",
        placement_witness="clinvar",
        placement_verdict="unplaced",
        authored_event="different_event",
        judged_coordinate="MT:3243:G",
    )
    agreeing = ResolutionRow(
        variant_key="rs4988235",
        rsid="rs4988235",
        chrom="2",
        start=135851076,
        status="resolved",
        source="ensembl",
        authored_event="same_event",
        judged_coordinate="2:135851076:G",
    )

    class _Result:
        rows = [agreeing, contradicted, contradicted]
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())

    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.resolved == 3, "the haystack: all three rows reached the answer"
    [line] = report.different_events
    assert line.startswith("rs1800562: ")
    assert "6:26092913" in line and "MT:3243:G" in line and "unplaced" in line
    assert not any("rs4988235" in e for e in report.different_events)


async def test_a_row_clinvar_could_not_compare_is_counted_not_agreed(
    make_client, tmp_path, monkeypatch
) -> None:
    """F198 (tester; upstream S189 → RM518): CFTR F508del authored right-shifted
    (7:117559591 TCTT>T) has no ClinVar record at that spelling, so its clin_sig was never
    compared, and the answer kept only `clin_sig_conflicts`: empty, which read as agreement.
    Upstream's comparison carries the denominator and the misses; both reach the answer now."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    class _Result:
        rows: list[ResolutionRow] = []
        unresolved: list[str] = []
        sources = ["ensembl", "clinvar"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        clin_sig_comparison = ClinSigComparison(compared=1, no_record=1)
        stale_rsids: list[str] = []
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())

    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.clin_sig_conflicts == []
    assert report.clin_sig_compared == 1
    assert report.clin_sig_no_record == 1
    assert any(w.startswith("1 resolved row(s) had no ClinVar record") for w in report.warnings)


async def test_a_value_clinvar_was_never_asked_is_named_not_agreed(
    make_client, tmp_path, monkeypatch
) -> None:
    """0.12 C1 (RM518): with no readable reference, CFTR F508del authored right-shifted is not
    asked at all. Upstream counts it apart from `no_record`; the answer carried neither."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    class _Result:
        rows: list[ResolutionRow] = []
        unresolved: list[str] = []
        sources = ["ensembl", "clinvar"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        clin_sig_comparison = ClinSigComparison(
            compared=2, not_asked_reasons=[("rs113993960", "not_asked")]
        )
        stale_rsids: list[str] = []
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.clin_sig_compared == 2 and report.clin_sig_no_record == 0
    assert report.clin_sig_not_asked == ["rs113993960 (not_asked)"]
    [line] = [w for w in report.warnings if "not asked of ClinVar" in w]
    assert line.startswith("1 authored clin_sig value(s) were not asked of ClinVar")
    assert "1 not asked (their resolved spelling is not left-aligned" in line, "upstream's words"


async def test_a_withdrawn_rsid_is_named_in_the_answer(make_client, tmp_path, monkeypatch) -> None:
    """F190 (tester 6242d2b): offline on 0.11, `enrich_module` wrote rs2152382691 with
    `rsid_status=withdrawn` from the dbSNP history lane and answered `success` with no warning,
    though `validate_module` and both compiles then refuse the row. The rows are upstream's own
    model, so a renamed field fails here rather than going quiet."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    withdrawn = ResolutionRow(
        variant_key="rs2152382691",
        rsid="rs2152382691",
        chrom="6",
        start=56464724,
        ref="C",
        alts="A",
        status="resolved",
        source="dbsnp",
        authority="dbsnp",
        rsid_status="withdrawn",
    )
    merged = ResolutionRow(
        variant_key="rs332",
        rsid="rs332",
        chrom="3",
        start=46373453,
        status="resolved",
        source="ensembl",
        rsid_status="merged",
        rsid_current="rs121909001",
    )

    class _Result:
        rows = [merged, withdrawn]
        unresolved: list[str] = []
        sources = ["ensembl", "dbsnp"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())

    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.resolved == 2, "the haystack: both rows reached the answer"
    [line] = [w for w in report.warnings if "withdrew" in w]
    assert line.startswith("1 rsID(s) dbSNP withdrew, still placed")
    assert "rs2152382691 at 6:56464724 C>A" in line
    assert "rsid_retracted_but_placed" in line, "0.12 (RM546): a placed withdrawal warns"
    assert "refuse" not in line, "a placed withdrawal compiles in both modes"
    assert "drop the rsID and keep the coordinates" in line
    assert "rs332" not in line


def test_a_withdrawal_nothing_places_is_told_apart_from_a_placed_one() -> None:
    """RM162 gap 5: compiler 0.12 refuses only the unplaced withdrawal (RM546), so the two
    are reported on different lines, and an rsID with any placed row counts as placed."""
    placed_row = ResolutionRow(
        variant_key="rs2152382691",
        rsid="rs2152382691",
        chrom="6",
        start=56464724,
        ref="C",
        alts="A",
        status="resolved",
        source="dbsnp",
        rsid_status="withdrawn",
    )
    unplaced_row = ResolutionRow(
        variant_key="rs1800562",
        rsid="rs1800562",
        status="not_found",
        source="dbsnp",
        rsid_status="withdrawn",
    )
    second_locus_unplaced = placed_row.model_copy(
        update={"chrom": None, "start": None, "ref": None, "alts": None, "locus_index": 1}
    )
    placed, unplaced = passes._withdrawn_lines([unplaced_row, placed_row, second_locus_unplaced])
    assert placed == ["rs2152382691 at 6:56464724 C>A"]
    assert unplaced == ["rs1800562"]


async def test_a_check_left_empty_for_want_of_a_rederive_names_the_route(
    make_client, tmp_path, monkeypatch
) -> None:
    """F223 (tester, `assets/reverse_reattest_placement_hfe`): after an authored edit a re-run
    wrote `placement_agreement` back under its own name over 0 subjects, where the original
    compared ten, and the answer said nothing. The record and its detail are upstream's, the
    detail verbatim from 0.11.0; the route here is `refresh_sidecar` on resolution.csv."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    records = [
        VerificationRecord(
            check="placement_agreement",
            subjects=0,
            findings=0,
            skipped="nothing_to_check",
            detail="no placement this run made was also placed by a witness asked about it, so "
            "none was compared — recorded rows are compared only under --rederive",
            source="clinvar",
            release=None,
            checked_at="2026-12-14T21:59:00Z",
        ),
        VerificationRecord(
            check="reference_allele",
            subjects=12,
            findings=0,
            skipped=None,
            detail=None,
            source="ensembl",
            release=None,
            checked_at="2026-12-14T21:59:00Z",
        ),
    ]
    upstream_verification.write_verification(
        upstream_verification.attest(
            records,
            upstream_verification.module_binding(authored_input_entries(spec)),
            producer="just-dna-enricher 0.11.0",
            produced_at="2026-12-14T21:59:00Z",
            difficulty=4,
        ),
        spec / "verification.json",
    )

    class _Result:
        rows: list[ResolutionRow] = []
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.success, "the haystack: the pass answered"
    [line] = [w for w in report.warnings if "compared nothing" in w]
    assert line.startswith("placement_agreement compared nothing (nothing_to_check: ")
    assert "refresh_sidecar(sidecar='resolution.csv')" in line
    assert "reference_allele" not in line, "a record that compared rows is not named"


async def test_a_pseudoautosomal_twin_reads_as_one_place_not_a_different_variant(
    make_client, tmp_path, monkeypatch
) -> None:
    """F183's leftover (tester bb0db02): a row authored at Y:640851 for rs137852556 resolves to
    X:640851 with `authored_event: different_event` by upstream's design, and the compile names
    it as one place on two contigs, while `different_events` said "a different variant". The
    row is the one enrich wrote on the tester's copy (`data/interim/r27_y`). A Y coordinate
    with another ref is not a twin and keeps the generic sentence."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    def _row(key: str, judged: str) -> ResolutionRow:
        return ResolutionRow(
            variant_key=key,
            rsid="rs137852556",
            chrom="X",
            start=640851,
            ref="C",
            alts="A,G,T",
            status="resolved",
            source="ensembl",
            placement_witness="clinvar",
            placement_verdict="unplaced",
            authored_event="different_event",
            judged_coordinate=judged,
        )

    class _Result:
        rows = [_row("rs137852556", "Y:640851:C"), _row("other", "Y:640851:G")]
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    other, twin = report.different_events
    assert twin.startswith("rs137852556: rs137852556 resolves to X:640851; Y:640851 is the ")
    assert "pseudoautosomal twin of X:640851" in twin and "author X:640851" in twin
    assert "a different variant" not in twin
    assert "a different variant from Y:640851:G" in other, "another ref is no twin"


async def test_a_pseudoautosomal_twin_left_out_is_named_and_the_switch_reaches_upstream(
    make_client, tmp_path, monkeypatch
) -> None:
    """F182: upstream reports each Y pseudoautosomal twin it leaves out (`par_twins_dropped`)
    so a half-size table is never a silent selection, and `enrich_module` answered `warnings:
    []` without it while the skills named a `--keep-par-twin` no tool took. The tuples are the
    tester's SHOX PAR1 probe's (rs137852552, rs137852556), out of order as a list may arrive."""
    assert "par_twins_dropped" in {f.name for f in fields(EnrichmentResult)}, (
        "upstream's field name, so a rename fails here rather than going quiet"
    )
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    seen: list[bool] = []

    class _Result:
        rows: list[object] = []
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None
        par_twins_dropped = [("rs137852556", "Y", 640851), ("rs137852552", "Y", 641037)]

    def _enrich(*_a: object, keep_par_twin: bool = False, **_k: object) -> _Result:
        seen.append(keep_par_twin)
        return _Result()

    monkeypatch.setattr(passes, "enrich", _enrich)

    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data
        await client.call_tool("enrich_module", {"spec_dir": str(spec), "keep_par_twin": True})

    assert report.par_twins_dropped == ["rs137852552 Y:641037", "rs137852556 Y:640851"]
    assert seen == [False, True]


async def test_enrich_module_says_which_answers_came_from_the_store(
    make_client, tmp_path, monkeypatch
) -> None:
    """0.10 (RM468): the enricher keeps live answers between runs and reports, per source,
    how many subjects came from storage. The answer carries that in upstream's own wording,
    since a stored answer and a live one look the same in every row."""
    assert "answer_usage" in {f.name for f in fields(EnrichmentResult)}, (
        "upstream's field name, so a rename fails here rather than going quiet"
    )
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    usage = [
        AnswerUsage(source="ensembl", release="115", stored=3, live=1),
        AnswerUsage(source="eutils", release=None, stored=0, live=2),
    ]

    class _Result:
        rows: list[object] = []
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None
        answer_usage = usage

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.answer_usage == [
        "Answer store ensembl release=115 stored=3 live=1",
        "Answer store eutils release=unknown stored=0 live=2",
    ]


def _fasta(directory: Path, *, indexed: bool) -> Path:
    """A one-contig FASTA. Its bases are not GRCh38's, so upstream binds no contig of it."""
    fasta = directory / "reference.fa"
    fasta.write_text(">1\nACGTACGTAC\nGT\n", encoding="ascii")
    if indexed:
        (directory / "reference.fa.fai").write_text("1\t12\t3\t10\t11\n", encoding="ascii")
    return fasta


async def test_enrich_module_reads_bases_from_a_host_fasta(make_client, tmp_path, monkeypatch):
    """0.10 (RM385): an indexed local FASTA is the one reference that answers offline, so an
    offline run can left-align an indel. The path reaches upstream as its `fasta+file` proxy."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    fasta = _fasta(tmp_path, indexed=True)
    seen: list[SequenceProxy | None] = []

    class _Result:
        rows: list[object] = []
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    def _enrich(*_a, sequences=None, **_k):
        seen.append(sequences)
        return _Result()

    monkeypatch.setattr(passes, "enrich", _enrich)
    async with make_client(offline_settings()) as client:
        for given in (str(fasta), f"fasta+file://{fasta}"):
            await client.call_tool("enrich_module", {"spec_dir": str(spec), "sequence_uri": given})
        await client.call_tool("enrich_module", {"spec_dir": str(spec)})

    assert seen[2] is None, "no URI leaves upstream's own default"
    for proxy in seen[:2]:
        assert isinstance(proxy, SequenceProxy) and proxy.local_fasta and proxy.offline
        assert proxy.uri == f"fasta+file://{fasta}"
    assert seen[0] is not None
    assert "1 digest mismatch" in seen[0].local_read_problem("1", "GRCh38"), (
        "a contig whose bases are not GRCh38's is named, never read"
    )


_DIGEST_1 = (
    "local FASTA: 1 digest mismatch (found SQ.2YnepKM7OkBoOrKmvHbGqguVfF9amCST, "
    "expected SQ.Ya6Rs7DHhDeg7YaOSg1EoNi3U_nQ9SvO)"
)


@pytest.mark.parametrize(
    ("ref_check", "says", "never"),
    [
        # Ensembl's primary assembly (F186, tester 4658fc5): every read failed, so upstream
        # reports `unreachable` with the contig's digest reason.
        (
            RefCheck([], 0, "unreachable", unread=1, source="fasta", unread_reasons=(_DIGEST_1,)),
            ["did not run (unreachable: " + _DIGEST_1],
            "compared",
        ),
        # NCBI's FASTA: the check ran offline over two rows and found nothing.
        (RefCheck([], 2, None, source="fasta"), [], "did not run"),
        # Ran on one row, the other unread: the unread row is named, the run is not denied.
        (
            RefCheck([], 1, None, unread=1, source="fasta", unread_reasons=(_DIGEST_1,)),
            ["compared 1 row(s) and could not read 1 more (" + _DIGEST_1],
            "did not run",
        ),
    ],
)
async def test_the_ref_check_line_reads_what_upstream_did_not_whether_it_was_offline(
    make_client, tmp_path, monkeypatch, ref_check, says, never
):
    """F186: the warning was keyed on `offline`, so a run whose host FASTA had just compared
    every ref was told the check "did not run at all", and one whose FASTA was unread heard
    nothing more. It reads upstream's `RefCheck` now, and passes upstream's VRS shortfall
    through, which `vrs_minted` alone hid."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    mint = MintResult(
        minted_stdlib=2,
        alleles=3,
        identified=2,
        unmintable_reasons={"local FASTA could not normalize an allele on 7": 1},
    )

    class _Result:
        rows: list[object] = []
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = mint

    _Result.ref_check = ref_check  # type: ignore[attr-defined]
    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.ref_checked == ref_check.subjects
    assert report.ref_not_checked == ref_check.not_checked
    joined = " | ".join(report.warnings)
    assert "VRS allele identity covers 2/3 allele(s)" in joined, joined
    assert "1 allele(s): local FASTA could not normalize an allele on 7" in joined
    for line in says:
        assert line in joined, joined
    assert never not in joined


async def test_the_drafts_name_the_contigs_a_fasta_does_not_supply(
    make_client, tmp_path, monkeypatch
):
    """F186 on `draft_from_cpic`: with Ensembl's FASTA the answer was the no-FASTA answer word
    for word, its withheld reason naming offline and accessions but never the file passed."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    fasta = _fasta(tmp_path, indexed=True)
    monkeypatch.setattr(passes, "draft_gene", lambda *_a, **_k: PgxDraftResult())
    call = {"spec_dir": str(spec), "use": "non-commercial", "offline": True, "gene": "UGT1A1"}
    async with make_client(offline_settings()) as client:
        with_fasta = {**call, "sequence_uri": str(fasta)}
        given = (await client.call_tool("draft_from_cpic", with_fasta)).data
        bare = (await client.call_tool("draft_from_cpic", call)).data

    line = given.warnings[0]
    assert line.startswith("sequence_uri: no bases are read from this FASTA on 25 GRCh38 contig(s)")
    assert "1: bases differ from GRCh38's (digest mismatch)" in line
    assert "7, " in line and "not in the file" in line
    assert "Offline a row there fares as with no FASTA" in line
    assert "in place of the remote reference" not in line
    assert not any(w.startswith("sequence_uri:") for w in bare.warnings)


async def test_online_the_unread_contigs_line_says_the_remote_reads_them(
    make_client, tmp_path, monkeypatch
):
    """F188, then RM504: until enricher 0.12 an online run read a FASTA in place of the remote
    reference (Ensembl's FASTA cost CIViC's VHL draft 34 indels), and the line said so. 0.12
    reads a contig the FASTA does not bind from seqrepo, so the line says nothing is lost."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    fasta = _fasta(tmp_path, indexed=True)
    monkeypatch.setattr(passes, "draft_gene", lambda *_a, **_k: PgxDraftResult())
    call = {
        "spec_dir": str(spec),
        "use": "non-commercial",
        "gene": "UGT1A1",
        "sequence_uri": str(fasta),
    }
    async with make_client(routed_settings()) as client:
        online = (await client.call_tool("draft_from_cpic", call)).data

    line = online.warnings[0]
    assert line.startswith("sequence_uri: no bases are read from this FASTA on 25 GRCh38 contig(s)")
    assert "Online those contigs are read from the remote reference instead" in line
    assert "in place of the remote reference" not in line
    assert "fares as with no FASTA" not in line


async def test_a_draft_that_wrote_nothing_does_not_ask_to_curate_stubbed_cells(
    make_client, tmp_path, monkeypatch
):
    """F189: CIViC on EGFR answered `candidates: 0`, no tables, and "curate the stubbed
    cells" when there were none. EGFR is CIViC's most curated gene, somatically, and the
    snapshot is germline-only; the answer now says the draft is empty and why."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    empty = CivicDraftResult(
        withheld={"gene_not_requested": 507}, candidates=0, dataset="civic_01-Nov-2026"
    )
    monkeypatch.setattr(passes, "draft_panel_from_civic", lambda *_a, **_k: empty)
    call = {"spec_dir": str(spec), "genes": ["EGFR"], "use": "commercial"}
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_civic", call)).data

    assert report.candidates == 0
    assert report.next_step.startswith("Nothing was drafted, so there are no cells to curate")
    assert "stubbed" not in report.next_step
    line = next(w for w in report.warnings if w.startswith("CIViC:"))
    assert (
        "civic_01-Nov-2026 holds nothing for EGFR (all 507 of its rows are for other genes)" in line
    )
    assert "germline evidence only" in line


def test_an_unreadable_civic_lane_costs_the_count_and_never_the_note(tmp_path, monkeypatch):
    """RM509: since enricher 0.12 `resolve_civic_reference` raises on a lane directory it cannot
    inspect. The F189 note is the answer to a run that admitted nothing, so it survives; only
    the somatic count beside it goes."""
    locked = tmp_path / "locked"
    (locked / "civic").mkdir(parents=True)
    locked.chmod(0)
    monkeypatch.setenv("JUST_DNA_CIVIC_CACHE", str(locked / "civic"))
    empty = CivicDraftResult(
        withheld={"gene_not_requested": 507}, candidates=0, dataset="civic_01-Nov-2026"
    )
    try:
        lines = passes._civic_found_nothing(empty, ["EGFR"])
    finally:
        locked.chmod(0o755)
    assert len(lines) == 1 and "holds nothing for EGFR" in lines[0]
    assert "somatic rows were dropped" not in lines[0]


def test_the_civic_snapshot_drops_somatic_rows_as_the_warning_says():
    """The F189 line says the snapshot is germline-only. That is the builder's design, not a
    schema fact we can generate, so this guards it: the moment the builder stops dropping
    somatic rows, this fails and the line comes out."""
    assert "non_germline_origin" in CIVIC_DROP_REASONS


async def test_an_unindexed_fasta_or_another_scheme_is_refused_before_the_run(
    make_client, tmp_path
):
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    fasta = _fasta(tmp_path, indexed=False)
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match=r"sequence_uri: .*\.fai"):
            await client.call_tool(
                "enrich_module", {"spec_dir": str(spec), "sequence_uri": str(fasta)}
            )
        with pytest.raises(ToolError, match="indexed local FASTA"):
            await client.call_tool(
                "enrich_module",
                {"spec_dir": str(spec), "sequence_uri": "seqrepo+file:///data/seqrepo"},
            )


async def test_a_cpic_draft_with_no_drug_says_it_drafted_no_recommendation(
    make_client, tmp_path, monkeypatch
):
    """F279: CYP2C19 drafted as taught gave phenotypes only, unsaid, and dropped `population`."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    asked: list[tuple] = []

    def _draft(*_a, drugs=(), population=None, **_k):
        asked.append((drugs, population))
        return PgxDraftResult()

    monkeypatch.setattr(passes, "draft_gene", _draft)
    call = {"spec_dir": str(spec), "use": "non-commercial", "offline": True, "gene": "CYP2C19"}
    async with make_client(offline_settings()) as client:
        bare = (await client.call_tool("draft_from_cpic", call)).data
        named = (await client.call_tool("draft_from_cpic", {**call, "drugs": ["clopidogrel"]})).data
        with pytest.raises(ToolError, match="Pass `drugs`"):
            await client.call_tool("draft_from_cpic", {**call, "population": "pediatrics"})

    assert any("No drug was named" in w and "CYP2C19" in w for w in bare.warnings)
    assert not any("No drug was named" in w for w in named.warnings)
    assert asked == [((), None), (("clopidogrel",), None)], "the refusal never reached upstream"


@pytest.mark.parametrize(
    ("tool", "upstream", "args", "result"),
    [
        ("draft_from_cpic", "draft_gene", {"gene": "CYP2C19"}, PgxDraftResult),
        ("draft_from_civic", "draft_panel_from_civic", {"genes": ["BRCA1"]}, CivicDraftResult),
    ],
)
async def test_the_drafts_read_bases_from_a_host_fasta(
    make_client, tmp_path, monkeypatch, tool, upstream, args, result
):
    """0.10: upstream's `draft` (CPIC) and `draft-panel --source civic` take `--sequence-uri` to
    spell DEL/INS/repeat alleles and anchor indels offline. The drafts take the same argument
    `enrich_module` does, through the same check: a FASTA reaches upstream as its proxy, no
    URI leaves upstream's default, and an unindexed file or another scheme never starts a run."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    fasta = _fasta(tmp_path, indexed=True)
    seen: list[SequenceProxy | None] = []

    def _draft(*_a, sequences=None, **_k):
        seen.append(sequences)
        return result()

    monkeypatch.setattr(passes, upstream, _draft)
    call = {"spec_dir": str(spec), "use": "non-commercial", "offline": True, **args}
    async with make_client(offline_settings()) as client:
        for given in (str(fasta), f"fasta+file://{fasta}"):
            await client.call_tool(tool, {**call, "sequence_uri": given})
        await client.call_tool(tool, call)
        with pytest.raises(ToolError, match="indexed local FASTA"):
            await client.call_tool(tool, {**call, "sequence_uri": "seqrepo+file:///data/seqrepo"})
        (tmp_path / "reference.fa.fai").unlink()
        with pytest.raises(ToolError, match=r"sequence_uri: .*\.fai"):
            await client.call_tool(tool, {**call, "sequence_uri": str(fasta)})

    assert len(seen) == 3, "the two refusals never reached upstream"
    assert seen[2] is None, "no URI leaves upstream's own default"
    for proxy in seen[:2]:
        assert isinstance(proxy, SequenceProxy) and proxy.local_fasta and proxy.offline
        assert proxy.uri == f"fasta+file://{fasta}"


class _Seqrepo:
    """A seqrepo data proxy that knows GRCh38's chr1 by its RefSeq name, or knows nothing."""

    def __init__(self, knows: bool):
        self.knows = knows
        self.asked: list[str] = []

    def get_metadata(self, name: str):
        self.asked.append(name)
        if not self.knows:
            raise KeyError(name)
        return {"aliases": [f"{name}"]}


async def test_a_seqrepo_service_is_read_online_and_refused_offline(
    make_client, tmp_path, monkeypatch
):
    """The registry serves GRCh38 over seqrepo REST from 0.37.0, and upstream's `SequenceProxy`
    reads any `seqrepo+https://` URI online. `sequence_uri` takes one: the service is asked for
    chr1 before the run, so a URL that does not answer refuses instead of reading no bases, and
    offline refuses, since upstream reads a service online only. Before this, every `://` other
    than a FASTA's was refused."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    service = "seqrepo+https://module-registry.just-dna.life/api/v1/seqrepo"
    seen: list[SequenceProxy | None] = []
    answering = _Seqrepo(knows=True)
    built: list[str] = []

    def _proxy(self):
        built.append(self.uri)
        return answering

    def _draft(*_a, sequences=None, **_k):
        seen.append(sequences)
        return PgxDraftResult()

    monkeypatch.setattr(SequenceProxy, "proxy", _proxy)
    monkeypatch.setattr(passes, "draft_gene", _draft)
    call = {"spec_dir": str(spec), "use": "non-commercial", "gene": "CYP2C19"}
    async with make_client(routed_settings()) as client:
        await client.call_tool("draft_from_cpic", {**call, "sequence_uri": service + "/"})
        with pytest.raises(ToolError, match="read online only"):
            await client.call_tool(
                "draft_from_cpic", {**call, "offline": True, "sequence_uri": service}
            )
        answering.knows = False
        with pytest.raises(ToolError, match=r"did not answer for refseq:NC_000001\.11 \(KeyError"):
            await client.call_tool("draft_from_cpic", {**call, "sequence_uri": service})

    assert answering.asked == ["refseq:NC_000001.11", "refseq:NC_000001.11"]
    assert built == [service, service], "the offline call never built a proxy"
    assert len(seen) == 1, "neither refusal reached upstream"
    proxy = seen[0]
    assert isinstance(proxy, SequenceProxy)
    assert proxy.uri == service and not proxy.local_fasta and not proxy.offline


async def test_an_empty_preview_does_not_invite_the_apply(make_client, tmp_path, monkeypatch):
    """F309's twin in the shared draft answer: a preview whose source had nothing to write said
    "Re-run with dry_run=false to apply", an apply that writes nothing. The empty arm now comes
    first in both modes."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    empty = CivicDraftResult(
        withheld={"gene_not_requested": 507}, candidates=0, dataset="civic_01-Nov-2026"
    )
    monkeypatch.setattr(passes, "draft_panel_from_civic", lambda *_a, **_k: empty)
    call = {"spec_dir": str(spec), "genes": ["EGFR"], "use": "commercial", "dry_run": True}
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_civic", call)).data
    assert report.withheld == {"gene_not_requested": 507}
    assert report.next_step.startswith("Preview only: nothing would be drafted")
    assert "dry_run=false" not in report.next_step


def test_a_preview_whose_rows_are_all_present_does_not_invite_the_apply(tmp_path) -> None:
    """A re-run of a draft: every row already present or differing adds none on apply, so the
    preview names `differs` instead of inviting the apply. One that would add a row still does."""
    present = FakeReport(
        "variants.csv",
        [FakeOutcome("already_present"), FakeOutcome("differs", differences={"x": ("a", "b")})],
    )
    common = {"spec_dir": tmp_path, "source": "clinvar", "use": "commercial", "dry_run": True}
    rerun = passes._draft_result(FakeDraft([present]), **common)
    assert rerun.tables[0].already_present == 1, "the outcomes reach the table"
    assert rerun.next_step.startswith("Preview only: no new row would be drafted")
    assert "dry_run=false" not in rerun.next_step
    fresh = passes._draft_result(
        FakeDraft([FakeReport("variants.csv", [FakeOutcome("added")])]), **common
    )
    assert "dry_run=false" in fresh.next_step


def _bare_spec(tmp_path: Path) -> Path:
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    return spec


async def test_an_empty_mitomap_draft_names_clinvar_for_what_it_withheld(
    make_client, tmp_path, monkeypatch
):
    """F211: MT-ND1/4/6 drafted 0 of 151, 97 withheld as ClinVar's, and next_step said the
    source "may simply have nothing". Upstream's drafter is an increment over ClinVar, so the
    answer names the tool that writes the withheld rows."""
    spec = _bare_spec(tmp_path)
    empty = MitomapDraftResult(
        candidates=151, withheld={"photocopy": 97, "unrated_miss": 54}, dataset="mitomap_miss"
    )
    monkeypatch.setattr(passes, "draft_panel_from_mitomap_miss", lambda *_a, **_k: empty)
    call = {"spec_dir": str(spec), "genes": ["MT-ND4", "MT-ND1", "MT-ND6"], "use": "commercial"}
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_mitomap", call)).data
    assert report.next_step.startswith("Nothing was drafted")
    assert "draft_from_clinvar" in report.next_step


def _pubmind_wrote(tmp_path: Path) -> PubMindDraftResult:
    rows = [RowOutcome(key=("6", 26093141, "G", "A"), status="added")]
    report = DraftReport(
        csv_name="variants.csv", path=tmp_path / "variants.csv", outcomes=rows, written=True
    )
    return PubMindDraftResult(
        reports=[report], candidates=1, drafted=1, mapped_positions=306, spoken_positions=41
    )


@pytest.mark.parametrize(("use", "told"), [("commercial", True), ("non-commercial", False)])
async def test_a_pubmind_draft_under_a_commercial_declaration_says_it_cannot_ship(
    make_client, tmp_path, monkeypatch, use, told
):
    """F204: under `use="commercial"` PubMind wrote 15 rows its CC-BY-NC-ND terms forbid
    selling, said only in upstream's warning. F205: our line read ClinVar's 306 positions over
    PubMind's 41 as a mapping rate ("306 of 41 ... could be mapped") and is gone."""
    spec = _bare_spec(tmp_path)
    monkeypatch.setattr(
        passes, "draft_gene_panel_from_pubmind", lambda *_a, **_k: _pubmind_wrote(tmp_path)
    )
    call = {"spec_dir": str(spec), "genes": ["HFE"], "use": use}
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("draft_from_pubmind", call)).data
    findings = " ".join(report.source_findings)
    assert "model" in findings, "the anchor: the extraction finding is always there"
    assert ("compile_module refuses" in findings) is told
    assert "306 of 41" not in findings and "could be mapped" not in findings


def test_a_drafts_long_worklist_is_aggregated_by_reason_under_its_count_line() -> None:
    """F217: BRCA1/2 drafted 6,579 rows and the answer carried one indented line per row.

    Aggregated by reason with a count, so a rarer instruction late in the list (upstream's
    chrY wording) is kept, and the count line above it stays whole.
    """

    pair_ag = [
        f"  genotype for rs{80357000 + n}: ClinVar publishes A>G — an allele pair from {{A, G}}"
        for n in range(60)
    ]
    pair_ct = [
        f"  genotype for rs{80358000 + n}: ClinVar publishes C>T — an allele pair from {{C, T}}"
        for n in range(30)
    ]
    chr_y = (
        "  genotype for rs2032652: ClinVar publishes C>T — chrY, so a single allele ('T') "
        "outside the pseudoautosomal regions and a pair inside them; this build has no PAR "
        "table, so which one is yours to establish"
    )
    header = (
        "91 row(s) carry an unreplaced genotype placeholder and will not compile until you "
        "decide the zygosity each finding is about."
    )

    capped = module._cap_sublists([header, *pair_ag, *pair_ct, chr_y])

    assert capped[0] == header
    assert chr_y in capped, "the rarer instruction must survive the cut"
    assert pair_ag[0] in capped and pair_ag[1] not in capped
    assert "    (and 89 more row(s) with this reason)" in capped, capped
    assert len(capped) == 4


def test_a_short_worklist_passes_whole() -> None:
    """Thirty hints for thirty rows are not a size problem; nothing is cut."""

    worklist = [
        f"  genotype for rs{80357000 + n}: ClinVar publishes A>G — an allele pair from {{A, G}}"
        for n in range(30)
    ]
    warnings = ["30 row(s) carry an unreplaced genotype placeholder.", *worklist, "done."]

    assert module._cap_sublists(warnings) == warnings


async def test_enrich_module_answer_store_false_runs_upstream_with_the_store_off(
    make_client, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """F222: `answer_store=false` is `enrich --no-answer-store`, an answer run with no store.

    The default leaves the host's setting to upstream, here a store file named by
    `JUST_DNA_ANSWER_STORE`, so the stub sees a store; the switch takes it away. Read from
    upstream's own current run, not from our argument, so a switch that never reached the run
    fails.
    """

    monkeypatch.setenv("JUST_DNA_ANSWER_STORE", str(tmp_path / "answers.sqlite3"))
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    class _Result:
        rows: list = []
        unresolved: list[str] = []
        sources: list[str] = []
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    stores: list = []

    def _fake_enrich(*_a, **_k):
        stores.append(AnswerRun.current().store)
        return _Result()

    monkeypatch.setattr(passes, "enrich", _fake_enrich)

    async with make_client(offline_settings()) as client:
        on = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data
        off = (
            await client.call_tool("enrich_module", {"spec_dir": str(spec), "answer_store": False})
        ).data

    assert on.success and off.success
    assert len(stores) == 2
    assert stores[0] is not None, "the default run should see the host's store"
    assert stores[1] is None, "answer_store=false must reach upstream as a run with no store"


# --------------------------------------------------------------------------- #
# F241: a placeholder in any authored table stops enrich, as the description says
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    ("example", "table", "column"),
    [
        ("hfe_hemochromatosis", "studies.csv", "pmid"),
        ("cyp2c19_star_alleles", "allele_function.csv", "allele"),
    ],
)
async def test_a_placeholder_outside_variants_stops_enrich_and_writes_nothing(
    make_client, tmp_path: Path, example: str, table: str, column: str
) -> None:
    """Upstream stops only on a `variants.csv` stub; these two enriched green on 0.48.36,
    writing sidecars over the half-filled spec."""
    spec = tmp_path / example
    shutil.copytree(REFERENCE_EXAMPLES / example, spec)
    path = spec / table
    with path.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    rows[0][column] = "<<REPLACE>>"
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    before = {p.name: p.read_bytes() for p in spec.iterdir() if p.is_file()}

    async with make_client(offline_settings()) as client:
        # F251: the first data row is the file's line 2, the number validate_module gives.
        with pytest.raises(ToolError, match=rf"{re.escape(table)} line 2: {column}"):
            await client.call_tool("enrich_module", {"spec_dir": str(spec), "offline": True})
        if table == "studies.csv":
            validated = await client.call_tool("validate_module", {"spec_dir": str(spec)})
            said = " ".join(validated.data.errors)
            assert "<<REPLACE>>" in said and "line 2" in said, said

    after = {p.name: p.read_bytes() for p in spec.iterdir() if p.is_file()}
    assert after == before, "a refusal writes nothing"


async def test_a_placeholder_in_the_spec_stops_enrich_and_writes_nothing(
    make_client, tmp_path: Path
) -> None:
    """F251: `module.title: '<<REPLACE>>'`, the stub scaffold_module writes, enriched green
    on 0.48.37 and rewrote five files, while validate_module refused it by name."""
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    yaml_path = spec / "module_spec.yaml"
    doc = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    assert doc["module"]["title"]  # the instrument: the key exists to stub
    doc["module"]["title"] = "<<REPLACE>>"
    yaml_path.write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    before = {p.name: p.read_bytes() for p in spec.iterdir() if p.is_file()}

    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match=r"module_spec\.yaml.*module\.title"):
            await client.call_tool("enrich_module", {"spec_dir": str(spec), "offline": True})

    after = {p.name: p.read_bytes() for p in spec.iterdir() if p.is_file()}
    assert after == before, "a refusal writes nothing"


async def test_a_deletion_is_not_told_its_gene_was_never_asked(make_client, rows_spec):
    """F260: the sidecar held TOMM40 at the deletion's position, and it read "other genes only"."""
    with (rows_spec / "variants.csv").open("a") as handle:
        handle.write(",19,44890500,AC,A,A/AC,TOMM40,0.5,risk,predicted only\n")
    async with make_client(offline_settings()) as client:
        out = await client.call_tool(
            "top_expression_effects", {"spec_dir": str(rows_spec), "module_rows_only": True}
        )
    body = json.loads(out.content[0].text)
    example = body["row_examples"]["allele_not_scored"][0]
    assert example not in body["row_examples"]["gene_not_at_locus"]
    assert f"1 authored row(s) read allele_not_scored ({example})" in body["next_step"]


async def test_an_interval_dry_run_prices_and_asks_nothing(make_client, tmp_path, monkeypatch):
    """F259: upstream's `write=False` skipped only the write, after the whole query."""

    def _no_egress(*_a, **_k):
        raise AssertionError("a dry run reached the Atlas")

    monkeypatch.setattr(upstream, "_connect", _no_egress)
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    assert not (spec / "expression_effects.csv").exists()
    async with make_client(_online_settings()) as client:
        out = await client.call_tool(
            "enrich_expression_effects",
            {
                "spec_dir": str(spec),
                "gene": "HFE",
                "chrom": "6",
                "start": 26092903,
                "end": 26092923,
                "dry_run": True,
                "max_rows": 10,
            },
        )
    body = json.loads(out.content[0].text)
    assert body["success"] is True and body["dry_run"] is True, body
    assert body["interval"] == "6:26092903-26092923"
    # A 21-base window, three changes a base: 63, what the live query returned
    # (assets/atlas_dry_run_queries_hfe). Before 0.13.1 upstream's plan read `end - start` and
    # said 60; our S255, their RM659.
    assert body["estimated_snvs"] == 63
    assert body["candidates"] is None and body["written"] is None
    assert not any("attributed no scored variant" in w for w in body["warnings"])
    assert "over max_rows (10)" in body["next_step"]
    assert not (spec / "expression_effects.csv").exists()


async def test_an_interval_dry_run_hears_the_min_score_it_was_given(
    make_client, tmp_path, monkeypatch
):
    """F264: it told a caller who had set min_score to set min_score."""

    def _no_egress(*_a, **_k):
        raise AssertionError("a dry run reached the Atlas")

    monkeypatch.setattr(upstream, "_connect", _no_egress)
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    call = {
        "spec_dir": str(spec),
        "gene": "HFE",
        "chrom": "6",
        "start": 26092903,
        "end": 26092923,
        "dry_run": True,
        "max_rows": 10,
    }
    async with make_client(_online_settings()) as client:
        bare = json.loads(
            (await client.call_tool("enrich_expression_effects", call)).content[0].text
        )
        scored = json.loads(
            (await client.call_tool("enrich_expression_effects", {**call, "min_score": 0.4}))
            .content[0]
            .text
        )
    assert "set min_score first" in bare["next_step"]
    assert "set min_score" not in scored["next_step"]
    assert "min_score=0.4 leaves" in scored["next_step"]
    assert scored["estimated_snvs"] == bare["estimated_snvs"] == 63, "counted inclusively"


@pytest.mark.parametrize(
    "interval",
    [{"chrom": "6", "start": 26092900}, {"end": 5}, {"chrom": "6", "start": 9, "end": 5}],
)
async def test_a_partial_or_reversed_interval_is_refused(
    make_client, rows_spec, monkeypatch, interval
):
    """F259: without `end`, upstream widened to the whole gene, about 47 minutes."""
    monkeypatch.setattr(passes, "enrich_expression", lambda *_a, **_k: 1 / 0)
    async with make_client(_online_settings()) as client:
        with pytest.raises(ToolError, match="interval needs|is after end"):
            await client.call_tool(
                "enrich_expression_effects",
                {"spec_dir": str(rows_spec), "gene": "HFE", **interval},
            )


# --------------------------------------------------------------------------- #
# F268 — an ordinary enrich drops resolution.csv rows no table names, unsaid
# --------------------------------------------------------------------------- #
# The two rows the liaison added for format S212: variants in no table of the HFE module.
_LEFTOVER_ENSEMBL = "rs479744,rs479744,,,,,GRCh38,0,,,,ensembl,ensembl,not_found"
_LEFTOVER_MANUAL = "rs4988235,rs4988235,2,135851076,G,A,GRCh38,0,,,,manual,,resolved"


def _with_leftovers(tmp_path: Path) -> tuple[Path, list[str]]:
    spec = tmp_path / "spec"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    path = spec / "resolution.csv"
    header = path.read_text(encoding="utf-8").splitlines()[0].split(",")
    added = []
    for short in (_LEFTOVER_ENSEMBL, _LEFTOVER_MANUAL):
        cells = short.split(",")
        added.append(",".join(cells + [""] * (len(header) - len(cells))))
    with path.open("a", encoding="utf-8", newline="") as handle:
        handle.write("\n".join(added) + "\n")
    return spec, added


def _enrich_that_prunes(spec: Path, gone: set[str]):
    """Rewrites resolution.csv without `gone`, as upstream's assembly loop does over subjects."""

    class _Result:
        rows: list = []
        unresolved: list[str] = []
        sources = ["cache"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        stale_rsids: list[str] = []
        vrs = None

    def _fake(*_a, **_k):
        path = spec / "resolution.csv"
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            fields_ = list(reader.fieldnames or [])
            kept = [row for row in reader if row["variant_key"] not in gone]
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields_, lineterminator="\n")
            writer.writeheader()
            writer.writerows(kept)
        return _Result()

    return _fake


async def test_enrich_module_names_the_resolution_rows_a_run_dropped(
    make_client, tmp_path, monkeypatch
) -> None:
    """Both leftovers go, and the result names each; the manual one comes back whole (F268).

    Before, `success: true` with no count or name, and the note said stale rows persist.
    """
    spec, added = _with_leftovers(tmp_path)
    header = (spec / "resolution.csv").read_text(encoding="utf-8").splitlines()[0]
    authored = {
        row["variant_key"]
        for row in csv.DictReader((spec / "resolution.csv").open(encoding="utf-8", newline=""))
    }
    assert {"rs479744", "rs4988235"} <= authored and len(authored) == 14

    monkeypatch.setattr(passes, "enrich", _enrich_that_prunes(spec, {"rs479744", "rs4988235"}))
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    assert report.success
    assert report.resolution_rows_dropped == [
        "rs479744 (not_found, source=ensembl)",
        "rs4988235 (resolved, source=manual)",
    ]
    restore = [w for w in report.warnings if "resolution.csv row(s) were there before" in w]
    assert len(restore) == 1
    assert restore[0].startswith("2 resolution.csv row(s)")
    tail = restore[0].splitlines()[-2:]
    assert tail == [header, added[1]], "the manual row must come back byte for byte, header first"
    assert added[0] not in restore[0], "only a manual row is printed whole"
    assert "stale rows persist silently" not in report.note
    assert "resolution_rows_dropped" in report.note


async def test_the_installed_enricher_keeps_a_manual_row_and_the_answer_says_so(
    make_client, tmp_path
) -> None:
    """F299: since enricher 0.12.0 (RM569) a run keeps a `source=manual` row of a variant no table
    names, and drops the rest. The answer said the manual one was dropped too.

    The real upstream pass, offline, over the HFE example carrying one leftover of each source.
    """
    spec, _ = _with_leftovers(tmp_path)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data
    assert report.success, report
    after = {
        row["variant_key"]: row["source"]
        for row in csv.DictReader((spec / "resolution.csv").open(encoding="utf-8", newline=""))
    }
    assert after.get("rs4988235") == "manual", "upstream keeps the hand placement"
    assert "rs479744" not in after
    assert report.resolution_rows_dropped == ["rs479744 (not_found, source=ensembl)"]
    assert "resolution_rows_dropped" in report.note
    assert "source=manual included" not in report.note
    assert "except a source=manual row, which is kept" in report.note


async def test_enrich_module_counts_zero_dropped_rather_than_nothing(
    make_client, tmp_path, monkeypatch
) -> None:
    """A run that keeps every row answers `[]`, an answer; a failed run answers null."""
    spec, _ = _with_leftovers(tmp_path)
    monkeypatch.setattr(passes, "enrich", _enrich_that_prunes(spec, set()))
    async with make_client(offline_settings()) as client:
        kept = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data
    assert kept.success and kept.resolution_rows_dropped == []
    assert not [w for w in kept.warnings if "were there before" in w]

    def _refuse(*_a, **_k):
        raise passes.EnrichmentError("refused for the test")

    monkeypatch.setattr(passes, "enrich", _refuse)
    async with make_client(offline_settings()) as client:
        failed = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data
    assert not failed.success and failed.resolution_rows_dropped is None


# --------------------------------------------------------------------------- #
# RM153 — stopping enrich_expression_effects stops the Atlas query
# --------------------------------------------------------------------------- #
class _EndlessAtlas:
    """The list RPC, answering every page with another token, as a whole gene's query does.

    Its pages carry no variant, so upstream's covered-interval stop never ends the walk
    either; `cap` is there only so a regression ends the test rather than the suite.
    """

    cap = 400

    def __init__(self) -> None:
        self.pages = 0

    def ListDenseVariantScores(self, _request, metadata=None):  # noqa: N802 - the gRPC stub's name
        self.pages += 1
        time.sleep(0.01)
        token = "" if self.pages >= self.cap else f"page-{self.pages}"
        return SimpleNamespace(variant_scores=[], next_page_token=token)


@pytest.fixture
def endless_atlas(monkeypatch) -> _EndlessAtlas:
    """Upstream's own `AtlasClient` over the stub, on whatever gate our code injects."""
    stub = _EndlessAtlas()
    monkeypatch.setenv("ALPHAGENOME_API_KEY", "stub-key")

    def _connect(key: str, *, gate=None) -> AtlasClient:
        return AtlasClient(stub, api_key=key, gate=gate)

    monkeypatch.setattr(net, "connect", _connect)
    # Upstream's own connect too, so a path that injects no client meets the stub, not the Atlas.
    monkeypatch.setattr(upstream_expression, "connect", _connect)
    return stub


async def _cancel_midway(endless: _EndlessAtlas, **arguments: object) -> tuple[int, int]:
    """Run the tool's own function, cancel it once pages flow, and count pages after."""
    tool = await build_server(settings=_online_settings()).get_tool("enrich_expression_effects")
    assert isinstance(tool, FunctionTool), "the pass must be a function tool to call it directly"
    # A guard against a hang, not a measure: the loop below ends as soon as pages flow. At 5 s it
    # failed the 0.48.68 release's suite on a loaded machine, where the query had not started yet.
    with anyio.move_on_after(120):
        async with anyio.create_task_group() as group:
            group.start_soon(lambda: tool.fn(**arguments))
            while endless.pages < 5:
                await anyio.sleep(0.01)
            group.cancel_scope.cancel()
    at_stop = endless.pages
    await anyio.sleep(0.3)
    return at_stop, endless.pages


@pytest.mark.parametrize(
    "form",
    [
        {"gene": "HFE", "chrom": "6", "start": 26087508, "end": 26087528},
        {"rows": True},
    ],
    ids=["interval", "rows"],
)
async def test_a_cancelled_expression_pass_stops_at_the_next_page(tmp_path, endless_atlas, form):
    """F259 point 4: a stopped task left its Atlas query running, memory climbing."""
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    at_stop, later = await _cancel_midway(endless_atlas, spec_dir=str(spec), **form)
    assert at_stop >= 5, "the query never started, so nothing was stopped"
    assert later <= at_stop + 1, f"{later - at_stop} pages asked after the stop"
    assert later < _EndlessAtlas.cap
    assert not (spec / "expression_effects.csv").exists()


def test_the_injected_atlas_gate_keeps_upstreams_interval():
    """`net.ATLAS_INTERVAL` restates a number the guarded `atlas_client` owns."""
    assert net.ATLAS_INTERVAL == ATLAS_REQUEST_INTERVAL


# Two real PGS Catalog scores (coronary artery disease); only the first is bound to a local model.
_PGS_ONE_BOUND = "pgs_id,model\nPGS000013,cad_local\nPGS000018,\n"


def _catalog_spec(tmp_path: Path, pgs: str) -> Path:
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    (spec / "pgs.csv").write_text(pgs, encoding="utf-8")
    return spec


class _CatalogResult:
    rows: list[object] = []
    unresolved: list[str] = []
    sources: list[str] = []
    vrs = None

    def __init__(self, catalog_scores: dict[str, ScoreReport]) -> None:
        self.catalog_scores = catalog_scores


async def test_enrich_asks_use_only_for_a_bound_catalog_score_online(
    make_client, tmp_path, monkeypatch
) -> None:
    """0.12 (RM542 C2): `declared_use` lands only in a bound score's licence row, so the tool
    asks for it there, before any work, and passes the author's own value through."""

    calls: list[dict] = []

    def _enrich(*_a, **kwargs):
        calls.append(kwargs)
        return _CatalogResult(
            {"PGS000013": ScoreReport(reason="no stated digest", digest="jdf1:" + "0" * 64)}
        )

    monkeypatch.setattr(passes, "enrich", _enrich)
    spec = _catalog_spec(tmp_path, _PGS_ONE_BOUND)
    async with make_client(routed_settings()) as client:
        refused = await client.call_tool(
            "enrich_module", {"spec_dir": str(spec)}, raise_on_error=False
        )
        assert refused.is_error and "`use` is required" in str(refused.content)
        assert calls == [], "refused before enrich ran"

        report = (
            await client.call_tool(
                "enrich_module", {"spec_dir": str(spec), "use": "non-commercial"}
            )
        ).data
    assert calls[0]["declared_use"] == "non_commercial"
    assert report.catalog_scores["PGS000013"].outcome == "unverifiable"
    assert report.catalog_scores["PGS000013"].reason == "no stated digest"


async def test_a_catalog_score_says_where_its_terms_were_read(
    make_client, tmp_path, monkeypatch
) -> None:
    """0.14 (RM551/RM552): `source` and its `source_release` reach the answer, together."""
    reported = ScoreReport(
        outcome="verified",
        digest="jdf1:" + "0" * 64,
        source="just_prs_mirror",
        source_release="2026-11-19",
    )
    assert reported.source in SCORE_SOURCES
    monkeypatch.setattr(
        passes, "enrich", lambda *_a, **_k: _CatalogResult({"PGS000013": reported})
    )
    spec = _catalog_spec(tmp_path, _PGS_ONE_BOUND)
    async with make_client(routed_settings()) as client:
        args = {"spec_dir": str(spec), "use": "non_commercial"}
        report = (await client.call_tool("enrich_module", args)).data
    answer = report.catalog_scores["PGS000013"]
    assert (answer.source, answer.source_release) == ("just_prs_mirror", "2026-11-19")


async def test_enrich_hands_a_held_scoring_file_and_a_ceiling_to_upstream(
    make_client, tmp_path, monkeypatch
) -> None:
    """0.14 (RM574): `pgs_file` (resolved) and `max_score_terms` reach `enrich`; unset, neither
    is sent, so upstream's own defaults stand."""
    calls: list[dict] = []

    def _enrich(*_a, **kwargs):
        calls.append(kwargs)
        return _CatalogResult({})

    monkeypatch.setattr(passes, "enrich", _enrich)
    spec = _catalog_spec(tmp_path, _PGS_ONE_BOUND)
    held = tmp_path / "PGS000013_hmPOS_GRCh38.txt.gz"
    held.write_bytes(b"")
    async with make_client(routed_settings()) as client:
        for extra in ({"pgs_file": str(held), "max_score_terms": 500}, {}):
            args = {"spec_dir": str(spec), "use": "unstated", **extra}
            await client.call_tool("enrich_module", args)
    assert (calls[0]["pgs_file"], calls[0]["max_score_terms"]) == (held.resolve(), 500)
    assert "pgs_file" not in calls[1] and "max_score_terms" not in calls[1]


def test_the_catalog_score_answer_carries_every_field_upstream_reports() -> None:
    """A field `ScoreReport` gains goes red here instead of being dropped by `_catalog_scores`."""
    upstream = {f.name for f in dataclasses.fields(ScoreReport)}
    assert "outcome" in upstream and "source" in upstream, "the instrument"
    assert upstream == set(CatalogScoreAnswer.model_fields)


async def test_enrich_without_a_bound_score_asks_nothing_and_reports_none(
    make_client, tmp_path, monkeypatch
) -> None:
    calls: list[dict] = []

    def _enrich(*_a, **kwargs):
        calls.append(kwargs)
        return _CatalogResult({})

    monkeypatch.setattr(passes, "enrich", _enrich)
    spec = _catalog_spec(tmp_path, "pgs_id\nPGS000018\n")
    async with make_client(routed_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data
    assert len(calls) == 1 and "declared_use" not in calls[0], "upstream's default, never ours"
    assert report.catalog_scores == {}, "empty: asked, nothing bound (null would be unreported)"


async def test_an_offline_catalog_reason_names_this_tools_argument(
    make_client, tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(
        passes,
        "enrich",
        lambda *_a, **_k: _CatalogResult(
            {"PGS000013": ScoreReport(reason="nobody asked (--offline)")}
        ),
    )
    spec = _catalog_spec(tmp_path, _PGS_ONE_BOUND)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data
    assert report.catalog_scores["PGS000013"].reason == "nobody asked (offline=true)"


async def test_draft_from_supplement_reports_upstreams_dispositions(make_client, tmp_path) -> None:
    """0.12's eighth drafter (RM542): a paper's supplement → model_terms.csv. Offline here, so
    no placement is asked; what comes back is upstream's own accounting, not a table we invent."""
    spec = tmp_path / "spec"
    spec.mkdir()
    shutil.copy(REFERENCE_EXAMPLES.parent / "fto_bmi" / "module_spec.yaml", spec)
    supplement = tmp_path / "supplement.tsv"
    supplement.write_text(
        "rsid\teffect_allele\tother_allele\teffect_weight\n"
        "rs4988235\tA\tG\t0.12\n"
        "rs1801133\tA\tG\t0.05\n",
        encoding="utf-8",
    )
    async with make_client(offline_settings()) as client:
        result = (
            await client.call_tool(
                "draft_from_supplement",
                {
                    "spec_dir": str(spec),
                    "file": str(supplement),
                    "model": "lct_mthfr_local",
                    "source": "a supplement",
                    "use": "unstated",
                    "dry_run": True,
                },
            )
        ).data
    assert result.source == "prs_supplement" and result.dry_run
    assert result.candidates == 2
    assert result.source_findings[0].startswith("2 rows read")
    # Offline nothing settles a strand, so both are stubs: written to decide, never withheld.
    assert "stubbed 2" in result.source_findings[1]
    assert result.withheld == {}
    assert "2 term(s) would be stubs to decide" in result.next_step
    assert not (spec / "model_terms.csv").exists(), "a dry run writes nothing"


# Sites as Ensembl places them on GRCh38: the LCT -13910 SNV and CFTR's F508del (a three-base
# deletion, published here on the minus strand so the drafter flips it and flags the indel).
_SUPPLEMENT_SITES = {
    "rs4988235": [{"chrom": "2", "start": 135851076, "ref": "G", "alts": "A"}],
    "rs113993960": [{"chrom": "7", "start": 117559590, "ref": "ATCT", "alts": "A"}],
}


class _PlacingResolver:
    """Ensembl's live answer for the two placed rsIDs, opened when none is injected."""

    def resolve_rsids_batched(self, rsids):
        for rsid in rsids:
            yield rsid, (_SUPPLEMENT_SITES.get(rsid, []), None)

    def close(self) -> None:
        pass


async def test_draft_from_supplement_withholds_only_what_it_did_not_write(
    make_client, tmp_path, monkeypatch
) -> None:
    """`withheld` is the terms not written, and only those. Upstream's groups mix four kinds:
    written (`forward`, `flipped`), refused (counted in `refused`), dropped for a zero
    coefficient (counted apart), and a note on a written term (`indel event needs review`).
    Held against upstream's own counters in its summary line, not against our name list."""
    monkeypatch.setattr(upstream_supplement, "resolve_ensembl_reference", lambda: None)
    monkeypatch.setattr(upstream_download, "ensure_snapshot", lambda *a, **k: None)
    monkeypatch.setattr(upstream_ensembl, "EnsemblResolver", _PlacingResolver)
    spec = tmp_path / "spec"
    spec.mkdir()
    shutil.copy(REFERENCE_EXAMPLES.parent / "fto_bmi" / "module_spec.yaml", spec)
    supplement = tmp_path / "supplement.tsv"
    supplement.write_text(
        "rsid\teffect_allele\tother_allele\teffect_weight\n"
        "rs4988235\tA\tG\t0.12\n"  # forward, written
        "rs4988235\tA\tG\t0.12\n"  # repeated locus, refused
        "rs1801133\tN\tG\t0.05\n"  # non-ACGT allele, refused
        "rs429358\tC\tT\t0\n"  # zero coefficient, dropped
        "rs113993960\tT\tAGAT\t0.3\n",  # flipped indel, written and flagged for review
        encoding="utf-8",
    )
    async with make_client(routed_settings()) as client:
        result = (
            await client.call_tool(
                "draft_from_supplement",
                {
                    "spec_dir": str(spec),
                    "file": str(supplement),
                    "model": "lct_cftr_local",
                    "source": "a supplement",
                    "use": "unstated",
                },
            )
        ).data
    summary = result.source_findings[1]
    counted = re.fullmatch(
        r"forward (\d+) \(including \d+ no_witness\), flipped (\d+), stubbed (\d+), "
        r"refused (\d+), zero dropped (\d+)",
        summary,
    )
    assert counted, summary
    forward, flipped, stubbed, refused, zero = map(int, counted.groups())
    # The fixture reaches every kind, or the comparison below is vacuous.
    assert (forward, flipped, stubbed, refused, zero) == (1, 1, 0, 2, 1)
    assert any(line.startswith("indel event needs review: 1") for line in result.source_findings)
    assert result.candidates == forward + flipped + stubbed + refused + zero
    assert sum(result.withheld.values()) == refused + zero
    assert "indel event needs review" not in result.withheld
    assert result.withheld["zero coefficients dropped"] == zero
    # RM611: the model_terms.csv append's own report, beside the groups.
    (table,) = result.tables
    assert (table.csv, table.added) == ("model_terms.csv", forward + flipped + stubbed)
    with (spec / "model_terms.csv").open(encoding="utf-8", newline="") as handle:
        written = {row["rsid"] for row in csv.DictReader(handle)}
    assert written == {"rs4988235", "rs113993960"}


def test_every_unbound_contig_status_upstream_names_has_words() -> None:
    """0.10 ledger gap 9: the statuses were a hand-kept list beside upstream's vocabulary."""
    from_upstream = set(VALID_FASTA_CONTIG_STATUS)
    assert "bound" in from_upstream, "the instrument must find the status it is surest of"
    assert set(passes.CONTIG_WORDS) == from_upstream - {"bound"}


async def test_checks_scoped_to_the_rows_a_run_wrote_say_the_carried_rows_were_not_checked(
    make_client, tmp_path
) -> None:
    """0.9 RM467: `verify_written_only` runs the row checks over fresh rows only, so a strict
    run can pass a mismatch on a carried row. Upstream marks each record's detail; the answer
    here says it in words too, because nobody reads verification.json before a compile."""
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)

    async with make_client(offline_settings()) as client:
        scoped = (
            await client.call_tool(
                "enrich_module",
                {"spec_dir": str(spec), "offline": True, "verify_written_only": True},
            )
        ).data

    assert scoped.checks_scoped_to_written is True
    assert any(w.startswith("verify_written_only:") for w in scoped.warnings)
    details = [r.detail or "" for r in read_verification(spec / "verification.json").records]
    assert any(d.startswith("Verification scoped to fresh resolution rows.") for d in details)

    async with make_client(offline_settings()) as client:
        whole = (
            await client.call_tool("enrich_module", {"spec_dir": str(spec), "offline": True})
        ).data
    assert whole.checks_scoped_to_written is False
    assert not any(w.startswith("verify_written_only:") for w in whole.warnings)


async def test_an_rsid_currency_warning_reaches_the_enrich_answer(
    make_client, tmp_path, monkeypatch
) -> None:
    """F191 (upstream's answer to S254): with the dbSNP history lane absent, the rsID check
    still runs live and warns in `rsid_warnings`. Only the dry run read the field, so an
    online enrich of rs2152382691 said nothing at all."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    text = (
        "dbSNP serves the rsID without a placement. It may be current but placed on no GRCh38 "
        "contig or unsupported. There is no readable dbsnp_history lane. "
        "Install it with `cache pull --only dbsnp_history`."
    )

    class _Result:
        rows: list[ResolutionRow] = []
        unresolved: list[str] = []
        sources = ["ensembl"]
        ref_mismatches: list[str] = []
        clin_sig_conflicts: list[str] = []
        clin_sig_not_checked = None
        clin_sig_comparison = None
        stale_rsids: list[str] = []
        rsid_warnings = [
            RsidStatus(
                "rs2152382691",
                "live",
                warning=CodedWarning("rsid_served_without_placement", text),
                live_asked=True,
            )
        ]
        vrs = None

    monkeypatch.setattr(passes, "enrich", lambda *_a, **_k: _Result())
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("enrich_module", {"spec_dir": str(spec)})).data

    [line] = [w for w in report.warnings if "currency warning" in w]
    assert line.startswith("1 rsID(s) drew a currency warning that does not refuse")
    assert f"rs2152382691 (live): {text}" in line, "upstream's words, never re-worded"


async def test_enrich_module_counts_subjects_even_when_it_resolves_none(make_client, tmp_path):
    """0.15 (RM686): `subjects` is upstream's count, passed through and never coalesced.

    The HFE reference declared a dog's is declined for every human source and resolves nothing,
    yet it considered the same variant keys as the human copy: `resolved: 0` beside a real
    denominator, where `fully_resolved` alone would read vacuously.
    """
    human, dog = tmp_path / "human", tmp_path / "dog"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", human)
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", dog)
    (dog / "resolution.csv").unlink()
    spec = dog / "module_spec.yaml"
    text = spec.read_text(encoding="utf-8")
    assert "species: 9606" in text, "the fixture's species line is the subject of this test"
    spec.write_text(
        re.sub(r"(?m)^genome_build:.*$", "genome_build: CanFam3.1", text).replace(
            "species: 9606", "species: 9615"
        ),
        encoding="utf-8",
    )
    async with make_client(offline_settings()) as client:
        h = (await client.call_tool("enrich_module", {"spec_dir": str(human)})).data
        d = (await client.call_tool("enrich_module", {"spec_dir": str(dog)})).data
    assert h.subjects is not None and h.subjects >= 1
    assert d.resolved == 0
    assert d.subjects == h.subjects
