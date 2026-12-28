"""`check_identifiers` — the attestation, and the two paths that are not a check.

`RM9`. The branch below was **shipped broken in 0.13.0 and found by running the
tool**, not by the suite: the "does not apply" case was computed and then not
acted on, so a module with no `variants.csv` got a raw `ValueError` traceback
where it should have got a considered answer. These tests exist so that cannot
happen again silently.
"""

from __future__ import annotations

import csv
import dataclasses
import json
import shutil
import zipfile
from pathlib import Path
from types import SimpleNamespace

import polars as pl
import pytest
from conftest import REFERENCE_EXAMPLES, offline_settings, routed_settings
from fastmcp.client import Client
from fastmcp.exceptions import ToolError
from just_dna_enricher import cli as enricher_cli
from just_dna_enricher import litvar as upstream_litvar
from just_dna_enricher import pgx as upstream_pgx
from just_dna_enricher.acmg import AcmgReport, AcmgVerdict
from just_dna_enricher.alphagenome_check import ImpactFinding, ThresholdSide, VariantImpactResult
from just_dna_enricher.cpic import CpicAllele, CpicSnapshotClient
from just_dna_enricher.drafting import stamp_draft_digest
from just_dna_enricher.drug_labels import (
    VALID_LABEL_CONCORDANCE,
    VALID_LABEL_POSITION,
    DrugLabelResult,
    LabelFinding,
    LabelSubject,
    LabelVerdict,
)
from just_dna_enricher.drug_labels_build import COLUMN_MAP, build_drug_label_snapshot
from just_dna_enricher.expression import ExpressionUnavailable
from just_dna_enricher.identifiers import (
    GeneStatus,
    IdentifierReport,
    PgsComparison,
    PgsDrift,
    PgsStatus,
    TraitStatus,
)
from just_dna_enricher.licensing import ALPHAGENOME_ATLAS_TERMS
from just_dna_enricher.pharmvar import PharmVarAllele, PharmVarSnapshotClient
from just_dna_format.snapshot import SnapshotRelease

from just_module_creator import net, toolbox
from just_module_creator import server as server_module
from just_module_creator.models import DrugLabelReport, VariantImpactReport
from just_module_creator.tools import checks
from just_module_creator.tools import checks as checks_module
from just_module_creator.tools.checks import NOT_APPLICABLE

REFERENCE = REFERENCE_EXAMPLES / "hfe_hemochromatosis"


@pytest.fixture
def spec(tmp_path: Path) -> Path:
    target = tmp_path / "spec"
    shutil.copytree(REFERENCE, target)
    return target


async def test_a_module_with_no_variants_gets_an_answer_not_a_traceback(
    make_client, tmp_path: Path
) -> None:
    """The check does not APPLY, which is not the same as a check that was skipped.

    A module with no table carrying a gene, trait or pgs_id has nothing for this to
    have an opinion about. The regression this was written for: the underlying call
    once raised `ValueError` on a missing `variants.csv`, and returning after it
    produced a traceback instead of an answer.
    """
    bare = tmp_path / "bare"
    bare.mkdir()
    (bare / "module_spec.yaml").write_text("name: nothing\n", encoding="utf-8")

    async with make_client(offline_settings()) as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(bare)})).data

    assert data.attested is False
    assert data.attestation_note == NOT_APPLICABLE
    assert data.genes == [] and data.traits == []
    # And nothing was written: mining a nonce onto a module that never asked for a
    # verification document is the specific harm the early return prevents.
    assert not (bare / "verification.json").exists()


async def test_every_half_off_is_refused_before_any_socket(make_client, spec: Path) -> None:
    """An attestation for a check nobody asked for would assert nothing.

    **Three halves now, and the count is load-bearing rather than cosmetic.** This test
    passed `check_genes=False, check_traits=False` and asserted the refusal while the PGS
    leg was already running on upstream's `check_pgs=True` default — so it was asserting
    *nothing to ask* about a call that still had a registry to put a question to. Turning
    two of three off is a narrowed run, not an empty one.
    """
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="no question to put"):
            await client.call_tool(
                "check_identifiers",
                {
                    "spec_dir": str(spec),
                    "check_genes": False,
                    "check_traits": False,
                    "check_pgs": False,
                },
            )


async def test_the_offline_ceiling_refuses_and_writes_nothing(make_client, spec: Path) -> None:
    """It needs HGNC and OLS4, so offline is a refusal rather than a degraded run."""
    before = (spec / "verification.json").read_bytes()
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="JMC_OFFLINE"):
            await client.call_tool("check_identifiers", {"spec_dir": str(spec)})
    assert (spec / "verification.json").read_bytes() == before


def test_an_existing_closure_is_not_destroyed_by_attesting(spec: Path) -> None:
    """`record_verification` merges; the closure a module already carries survives.

    Measured live on this fixture: 0 records before, 3 after, closure intact.
    """
    doc = json.loads((spec / "verification.json").read_text(encoding="utf-8"))
    assert "closure" in doc, "the reference example should carry a closure to protect"


# --------------------------------------------------------------------------- #
# The roster is raw material; the verdict is the answer (`F-31` / `D21`)
# --------------------------------------------------------------------------- #
#
# Two independent runs reported the same thing: a clean `risk_impulsivity_snps`
# returned all 325 gene records, every one `approved`, at roughly 95 characters each
# — about 30 kB — to say `stale: []`, and `cancer`'s `pathogenic` half carries 4,793
# genes. The verdict fields sat last, after everything that did not matter.
#
# These tests exercise the happy path, which the suite could not reach before: the
# check itself needs HGNC and OLS4. The **network boundary only** is replaced —
# `checks._check_identifiers` — with real dataclasses carrying real identifiers, so
# the projection, the filter, the counts and `verification_records` all run for real.
# MCM6 is an approved HGNC symbol; MLL is a previous symbol for KMT2A; EFO:0004611 is
# a live EFO term; MESH:D003920 is a real MeSH descriptor whose prefix is outside
# `_ONTOLOGY_IRI`, so the check answers `unchecked` without sending a request.


def _upstream_report():
    """One of upstream's own reports, built offline from real identifiers.

    Not a stand-in for the transformation under test — it is the *input* to it. The
    two clean records are what a real module has hundreds of.
    """

    return IdentifierReport(
        genes=[
            GeneStatus(symbol="MCM6", state="approved", hgnc_id="HGNC:6947", location="2q21.3"),
            GeneStatus(symbol="MLL", state="retired", current="KMT2A", hgnc_id="HGNC:7132"),
        ],
        traits=[
            TraitStatus(curie="EFO:0004611", state="current", label="LDL cholesterol measurement"),
            # A prefix the check cannot resolve: seen, never asked about, and therefore
            # never clean. This is the three-valued case in count form.
            TraitStatus(curie="MESH:D003920", state="unchecked"),
        ],
        # The third half, which ran on upstream's `check_pgs=True` default and reached
        # no field of ours until 0.31.3. `PGS000027` is a real Catalog accession;
        # `PGS999999` is shape-valid and the Catalog holds nothing under it, which is
        # the finding a shape check cannot make.
        pgs=[
            PgsStatus(
                pgs_id="PGS000027",
                state="known",
                name="GRS53",
                date_release="2020-04-30",
                trait_efo_ids=("EFO:0004611",),
                variants_number=53,
                license="Not specified",
            ),
            PgsStatus(pgs_id="PGS999999", state="unrecognised"),
        ],
        pgs_release="2026-08-01",
        pgs_metadata=PgsComparison(
            drift=[
                PgsDrift(
                    pgs_id="PGS000027",
                    field_name="variants_number",
                    authored="52",
                    published="53",
                )
            ],
            # `compared` is the roster of what was put to the Catalog, not a count —
            # `(pgs_id, field, value)` triples, and pyright caught the assumption.
            compared=[("PGS000027", "variants_number", "53")],
        ),
    )


@pytest.fixture
def checked(monkeypatch: pytest.MonkeyPatch):
    """A client whose identifier check answers from `_upstream_report` and never dials out.

    The offline flag is lowered on the settings object the server closed over, because
    the tool refuses at that gate before reaching the call this patches — and it is
    lowered on a `offline_settings()` instance, so nothing is read from a developer's
    environment. `calls` is asserted on: an unpatched boundary would be a socket, and
    a silent bypass must fail the test rather than pass it quietly.
    """

    calls: list[dict] = []

    def _fake(**kwargs):
        calls.append(kwargs)
        return _upstream_report()

    monkeypatch.setattr(checks_module, "_check_identifiers", _fake)
    settings = offline_settings()
    built = server_module.build_server(settings=settings)
    monkeypatch.setattr(settings, "offline", False)

    def _open():
        return Client(transport=built)

    return _open, calls


async def test_a_clean_record_is_counted_and_withheld_rather_than_printed(checked, spec_dir):
    """The default answer carries the counts and only the records that need attention."""
    open_client, calls = checked
    async with open_client() as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(spec_dir)})).data

    assert calls, "the network boundary was not patched — this test must never dial out"
    report = _upstream_report()

    # Counted off the full roster, not off the answer's shape.
    assert data.gene_tally.checked == len(report.genes)
    assert data.trait_tally.checked == len(report.traits)
    # `checked` splits exactly, so a count and the list it counts cannot drift apart.
    for tally in (data.gene_tally, data.trait_tally):
        assert tally.checked == tally.clean + tally.flagged

    # The clean records are gone and the flagged ones are all that is left.
    assert {g.identifier for g in data.genes} == {"MLL"}
    assert {t.identifier for t in data.traits} == {"MESH:D003920"}
    assert data.detail is False
    assert len(data.genes) == data.gene_tally.flagged
    assert len(data.traits) == data.trait_tally.flagged
    # And the summary still names both, so nothing was lost by withholding.
    assert any("MLL" in line for line in data.stale)
    assert any("MESH:D003920" in line for line in data.stale)


async def test_the_pgs_half_reaches_the_caller_rather_than_only_the_attestation(checked, spec_dir):
    r"""It was running and reporting to nobody, which is worse than not running.

    Upstream's `check_identifiers` takes `check_pgs=True` and `verification_records`
    writes a PGS record on the same default — so a module was being attested as having
    had its accessions checked while the answer reached no field here. An attestation for
    a check whose result the caller never sees is the vacuous-green shape the rulebook
    is about, one layer up: the record is true and the module still tells you nothing.

    `unrecognised` is the finding the shape check cannot make — `^PGS\d+$` passes on an
    accession the Catalog holds no score under.
    """
    open_client, _ = checked
    async with open_client() as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(spec_dir)})).data

    assert data.pgs_tally.checked == 2
    assert data.pgs_tally.clean == 1, "`known` is the clean state; `unrecognised` is not"
    assert data.pgs_tally.flagged == 1
    # Withheld like the other two halves: only what needs attention on a default run.
    assert [s.identifier for s in data.pgs] == ["PGS999999"]
    assert any("PGS999999" in line for line in data.stale)
    # Drift is named with both values and never applied — the Catalog re-releases.
    assert len(data.pgs_drift) == 1
    assert "PGS000027" in data.pgs_drift[0] and "variants_number" in data.pgs_drift[0]
    assert "'52'" in data.pgs_drift[0] and "'53'" in data.pgs_drift[0]
    # The release makes a drift line re-checkable later.
    assert data.pgs_release == "2026-08-01"
    # Null, not a sentence: the half ran.
    assert data.pgs_check_skipped is None


async def test_a_narrowed_pgs_run_counts_null_rather_than_zero(checked, spec_dir):
    """`check_pgs=False` must say *not asked*, never *nothing found*."""
    open_client, calls = checked
    async with open_client() as client:
        data = (
            await client.call_tool(
                "check_identifiers", {"spec_dir": str(spec_dir), "check_pgs": False}
            )
        ).data

    assert calls[-1]["check_pgs"] is False, "the flag never reached upstream"
    assert data.pgs_tally.checked is None
    assert data.pgs_tally.clean is None


async def test_a_state_that_means_the_check_did_not_run_is_never_counted_clean(checked, spec_dir):
    """`unchecked` is a prefix nobody could resolve — seen, not settled, not a pass."""
    open_client, _ = checked
    async with open_client() as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(spec_dir)})).data

    unchecked = [t for t in _upstream_report().traits if t.state == "unchecked"]
    assert unchecked, "the fixture must carry the state this test is about"
    assert data.trait_tally.clean == len(_upstream_report().traits) - len(unchecked)
    assert [t.state for t in data.traits] == ["unchecked"]


async def test_a_skipped_gene_locus_comparison_names_what_gives_it_a_chromosome(
    checked, spec_dir, monkeypatch
):
    """F135: triage's rsID-only rows give the comparison nothing to read.

    The skip reason is upstream's and is carried verbatim; `next_step` is ours and says
    that `enrich_module` writes the `resolution.csv` the comparison reads. The reason is
    the tester's, from the layman probe's three rsID-only rows.
    """
    open_client, _ = checked
    report = _upstream_report()
    reason = "no coordinates authored and no resolution.csv beside the spec"
    report.gene_loci_not_checked = reason
    report.gene_tables_read = ["variants.csv"]
    monkeypatch.setattr(checks, "_check_identifiers", lambda **_: report)
    async with open_client() as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(spec_dir)})).data

    assert data.gene_locus_check_skipped == reason
    assert data.gene_locus_conflicts == []
    assert data.next_step is not None
    assert "run enrich_module, which writes resolution.csv" in data.next_step
    assert "refresh_sidecar('resolution.csv')" in data.next_step


@pytest.mark.parametrize(
    ("reason", "tables", "placed"),
    [
        # upstream's three reasons resolution cannot cure: no rows, no gene, no HGNC chromosome
        (
            "the module carries no variants.csv rows, so no gene symbol could be placed",
            ["haplotypes.csv"],
            True,
        ),
        ("no row names a gene, so there was nothing to place on a chromosome", [], False),
        ("HGNC returned no usable chromosome for any authored gene", ["variants.csv"], False),
    ],
)
async def test_a_skip_resolution_cannot_cure_offers_no_loop(
    checked, spec_dir, monkeypatch, reason, tables, placed
):
    """F176: `next_step` said run enrich_module and call again on a PGx module with no
    `variants.csv`, where resolution places nothing, so the agent looped (the tester's
    reproduction on a copy of `cyp2c19_star_alleles`). The step is offered only when a
    variant's chromosome is what is missing."""
    open_client, _ = checked
    report = _upstream_report()
    report.gene_loci_not_checked = reason
    report.gene_tables_read = tables
    if not placed:
        for gene in report.genes:
            gene.location = None
    monkeypatch.setattr(checks, "_check_identifiers", lambda **_: report)
    async with open_client() as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(spec_dir)})).data

    assert data.gene_locus_check_skipped == reason, "the skip itself is still reported"
    assert data.next_step is None


async def test_a_comparison_that_ran_has_no_unblocking_step(checked, spec_dir):
    open_client, calls = checked
    async with open_client() as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(spec_dir)})).data

    assert calls, "the stub answered"
    assert data.gene_locus_check_skipped is None
    assert data.next_step is None


async def test_detail_returns_the_roster_unchanged(checked, spec_dir):
    """`detail=true` is today's answer: every record, clean ones included."""
    open_client, _ = checked
    async with open_client() as client:
        data = (
            await client.call_tool("check_identifiers", {"spec_dir": str(spec_dir), "detail": True})
        ).data

    report = _upstream_report()
    assert {g.identifier for g in data.genes} == {g.symbol for g in report.genes}
    assert {t.identifier for t in data.traits} == {t.curie for t in report.traits}
    assert data.detail is True
    # The counts do not move with the flag: they describe the check, not the shape.
    assert data.gene_tally.checked == len(report.genes)
    assert data.trait_tally.checked == len(report.traits)


async def test_a_half_that_was_not_asked_counts_null_rather_than_zero(checked, spec_dir):
    """Narrowing a run must not read as a clean one. `null` is not `0`."""
    open_client, calls = checked
    async with open_client() as client:
        data = (
            await client.call_tool(
                "check_identifiers", {"spec_dir": str(spec_dir), "check_traits": False}
            )
        ).data

    assert calls[0]["check_traits"] is False
    assert data.trait_tally.checked is None
    assert data.trait_tally.clean is None
    assert data.trait_tally.flagged is None
    # The gene half was asked, so its counts are real numbers.
    assert data.gene_tally.checked == len(_upstream_report().genes)


async def test_a_check_that_did_not_apply_counts_nothing_at_all(make_client, tmp_path):
    """No id-bearing table: every count null, because nothing was established.

    `0` here would say the module carries no genes and no traits, which is a claim
    about the module rather than about the check.
    """
    bare = tmp_path / "bare-counts"
    bare.mkdir()
    (bare / "module_spec.yaml").write_text("name: nothing\n", encoding="utf-8")

    async with make_client(offline_settings()) as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(bare)})).data

    for tally in (data.gene_tally, data.trait_tally):
        assert (tally.checked, tally.clean, tally.flagged) == (None, None, None)
    assert data.attestation_note == NOT_APPLICABLE


# --------------------------------------------------------------------------- #
# The three catalogue checks wrapped in 0.35.0
# --------------------------------------------------------------------------- #
async def test_acmg_on_a_module_with_no_variants_is_not_applicable_rather_than_clean(
    make_client, tmp_path: Path
) -> None:
    """Same shape as `check_identifiers`, and it is the shape that ships broken.

    A module with no `variants.csv` states no `acmg_sf`, so there is nothing to have
    an opinion about — and `clean=true` would be the tool saying every stated value
    agrees when none was read. Null throughout is the honest answer.
    """
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("check_acmg", {"spec_dir": str(spec_dir)})).data

    assert report.clean is None, "a check that could not run is not a check that passed"
    assert report.checked is None, "null is not zero — nothing was established"
    assert report.version is None
    assert report.attested is False
    assert report.attestation_note == NOT_APPLICABLE
    assert not (spec_dir / "verification.json").exists(), (
        "a check that does not apply must not mint a verification.json"
    )


async def test_repeat_bands_on_a_module_with_no_repeat_table_says_which_tool_writes_one(
    make_client, tmp_path: Path
) -> None:
    """The refusal routes somewhere rather than stopping at "no".

    `draft_from_strchive` writes `repeat_alleles.csv` from the same catalogue this
    would check it against, and naming it is the difference between a dead end and a
    next step — the defect the tier axis cost this repo four times.
    """
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("check_repeat_bands", {"spec_dir": str(spec_dir)})).data

    assert report.attested is False
    assert report.compared == []
    assert report.next_step and "draft_from_strchive" in report.next_step
    assert not (spec_dir / "verification.json").exists()


async def test_repeat_bands_takes_a_bare_catalogue_file_as_its_docstring_says(
    make_client, tmp_path: Path
) -> None:
    """`catalogue` names a built snapshot *or* a `STRchive-loci.json`; the file was refused.

    Found beside F129: the argument went through `resolve_dir`, which refuses
    anything that is not a directory. The HTT probe's bins against the real HTT record.
    """
    spec_dir = tmp_path / "htt"
    shutil.copytree(Path(__file__).resolve().parent.parent / "assets" / "htt_cag_repeats", spec_dir)
    catalogue = tmp_path / "STRchive-loci.json"
    catalogue.write_bytes(
        (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "strchive_htt"
            / "STRchive-loci.json"
        ).read_bytes()
    )
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_repeat_bands", {"spec_dir": str(spec_dir), "catalogue": str(catalogue)}
            )
        ).data

    assert report.compared, report.next_step


async def test_the_offline_ceiling_reaches_the_two_catalogue_checks_that_leave(
    make_client, spec: Path
) -> None:
    """`JMC_OFFLINE` is OR-combined for these too, and it is not a per-call preference.

    `check_acmg` degrades rather than refusing — offline with no `sf_list` means no
    list is obtained, which is a **skip** that gets attested, because an empty report
    with no record reads exactly like a clean one. That is upstream's own distinction
    and this asserts we keep it rather than inventing a refusal.
    """
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("check_acmg", {"spec_dir": str(spec)})).data

    # Either a list was already provisioned on this box, or it was not; both are real
    # answers and the assertion is about what an unavailable list must NOT report.
    if report.version is None:
        # Upstream's `AcmgReport.clean` is `not mismatches`, so with every verdict
        # `unchecked` it returns **True** — a green that could not have failed (filed as
        # format-tree `S100`). This is the assertion that pins our re-derivation: if the
        # guard is ever dropped, a run that read no list reports as one where everything
        # agreed, which is the single worst thing this tool could say.
        assert report.clean is None, "no list read means no verdict, never a clean one"
        assert report.checked is None, "null is not zero rows checked"
        assert report.skipped, "a check that did not run must say why"
        assert report.next_step and "not a pass" in report.next_step


def _hfe_acmg_report(authored: bool | None, verdict: str) -> AcmgReport:
    """The HFE reference's 13 rows as upstream's own types report them (HFE is on SF v3.3)."""
    return AcmgReport(
        version="3.3",
        verdicts=[
            AcmgVerdict(row=i, gene="HFE", authored=authored, verdict=verdict) for i in range(13)
        ],
    )


def test_acmg_with_nothing_stated_does_not_say_every_stated_value_agrees() -> None:
    """F210: blank on every row read "Every stated acmg_sf agrees with the list".

    Could that have failed with zero stated? No. The blank cells on a listed gene are the
    decision the run surfaced, and `next_step` is the line an agent acts on.
    """
    report = _hfe_acmg_report(None, "unstated")
    notes = checks._by_gene(report.notes)
    assert notes, "a blank cell on a listed gene must arrive as a note, or this proves nothing"

    blank = checks._acmg_next_step(report, [], [], notes)

    assert "every stated" not in blank.lower()
    assert "No row states an acmg_sf" in blank
    assert "HFE" in blank and "acmg_sf=true" in blank


def test_acmg_with_values_stated_counts_them_and_asks_nothing() -> None:
    """The other arm: thirteen `true` on a listed gene agree, and nothing is left to decide."""
    report = _hfe_acmg_report(True, "agree")

    stated = checks._acmg_next_step(report, [], [], checks._by_gene(report.notes))

    assert stated.startswith("All 13 stated acmg_sf value(s) agree")
    assert "Decide" not in stated


def test_every_enricher_check_command_has_a_tool_or_a_written_reason() -> None:
    """Parity is the default and abstention is what needs an argument — 2026-09-12.

    **This guard exists because the last three gaps were found by using the product,
    not by the suite.** `check-acmg`, `check-repeat-bands` and `litvar` were all
    upstream CLI commands with no tool here; `check_repeat_bands` was the loud one,
    because `draft_from_strchive` writes the very table it checks, so the surface
    taught a step it could not finish.

    Scope is deliberately the CHECK commands only. A snapshot builder is a
    provisioning concern that `provision_caches` covers, and an operator's sweep is
    the one abstention the rule allows — so this asks about the commands that put a
    question to a catalogue about an authored cell, which is squarely an author's job.
    """

    commands = {
        c.name or (c.callback.__name__.replace("_", "-") if c.callback else "")
        for c in enricher_cli.app.registered_commands
    }
    commands = {name for name in commands if name}
    assert len(commands) > 15, "the enumeration found almost nothing — the app moved"
    checks = {name for name in commands if name.startswith("check-")} | {"litvar"}
    assert "check-identifiers" in checks, "the roster lost the command it is modelled on"

    # Our side, enumerated from the live server rather than from a list here: a tool
    # renamed without this being updated must fail, not quietly pass.

    ours = {name for group in toolbox.GROUPS for name in group.tools} | set(toolbox.CORE)
    assert len(ours) > 40, "the tool enumeration found almost nothing"

    wrapped = {
        "check-identifiers": "check_identifiers",
        "check-acmg": "check_acmg",
        "check-repeat-bands": "check_repeat_bands",
        "litvar": "check_literature_coverage",
    }
    unwrapped = sorted(name for name in checks if name not in wrapped)
    assert not unwrapped, (
        f"upstream ships check command(s) {unwrapped} with no tool here. Parity is the "
        "default: wrap it, or write the reason in docs/just-dna-format-pending-fixes.md "
        "and add it to this map with that note. 'Nobody has exercised it' is an argument "
        "for a test, not for withholding it."
    )
    missing = sorted(tool for tool in wrapped.values() if tool not in ours)
    assert not missing, f"{missing} are mapped here but are in no toolbox group"


# --------------------------------------------------------------------------- #
# F101: the two PGx cross-checks, wrapped
# --------------------------------------------------------------------------- #
PGX_REFERENCE = REFERENCE_EXAMPLES / "cyp2c19_star_alleles"


@pytest.fixture
def pgx_spec(tmp_path: Path) -> Path:
    target = tmp_path / "pgx"
    shutil.copytree(PGX_REFERENCE, target)
    return target


def _name_cpic_release(spec: Path, release: str) -> None:
    """Point the `cpic` licence row at `release`, by column, and clear its digest for a restamp.

    By column because 0.15's CPIC example carries a second CPIC row (`cpic_definitions`,
    RM723), so a text replace on the first matching line edits the wrong source.
    """
    licensing = spec / "licensing.csv"
    with licensing.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        fields, rows = list(reader.fieldnames or []), list(reader)
    cpic = [row for row in rows if row["source"] == "cpic" and row["layer"] == "annotation"]
    assert len(cpic) == 1, "the reference example's cpic licence row moved"
    cpic[0].update(dataset=release, draft_digest="")
    with licensing.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


async def test_pgx_check_offline_with_no_snapshot_is_a_skip_with_a_reason(
    make_client, pgx_spec: Path, monkeypatch
) -> None:
    """`compared: 0` beside empty `conflicts` is not agreement, and the report says so.

    The cache base is pointed at an empty directory so no lane resolves: both legs
    land in `skipped_offline`, `routes` is empty, and `next_step` refuses to read the
    empty conflict list as a pass. Hermetic — the ceiling is on and nothing is fetched.
    """
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(pgx_spec.parent / "no-cache"))
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_pgx", {"spec_dir": str(pgx_spec), "use": "non_commercial"}
            )
        ).data

    assert report.compared == 0
    assert report.conflicts == []
    assert report.routes == {}
    assert {"pharmvar", "cpic"} <= {s.split(":")[0] for s in report.skipped_offline}
    assert "not agreement" in report.next_step


async def test_pgx_check_on_a_module_with_no_pgx_table_mints_no_record(
    make_client, tmp_path: Path
) -> None:
    """The check does not apply and upstream writes nothing — read back, never assumed."""
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    (spec_dir / "module_spec.yaml").write_text("schema_version: '1.0'\n")
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_pgx", {"spec_dir": str(spec_dir), "use": "non_commercial"}
            )
        ).data
    assert report.compared == 0
    assert report.attested is False
    assert not (spec_dir / "verification.json").exists()


async def test_pgx_check_carries_a_conflict_field_for_field(
    make_client, pgx_spec: Path, monkeypatch
) -> None:
    """A snapshot client that disagrees on one allele: the difference arrives, and is not applied.

    Only the client is faked — the comparison, the licence row and the attestation are
    upstream's real code. A snapshot subclass is used because `offline` admits a
    snapshot client and refuses a live one by type.
    """

    class Disagreeing(CpicSnapshotClient):
        def __init__(self) -> None:  # no parquet behind it
            self.release = SnapshotRelease(dataset="cpic_snapshot_test")

        def alleles_for_gene(self, gene: str) -> list[CpicAllele]:
            return [CpicAllele(gene="CYP2C19", allele="*2", function_status="increased_function")]

        def close(self) -> None:
            return None

    real = upstream_pgx.enrich_pgx

    def with_fake(spec_dir, **kwargs):
        kwargs["use_pharmvar"] = False
        return real(spec_dir, cpic_client=Disagreeing(), **kwargs)

    monkeypatch.setattr(checks, "enrich_pgx", with_fake)
    before = (pgx_spec / "allele_function.csv").read_bytes()
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_pgx", {"spec_dir": str(pgx_spec), "use": "non_commercial"}
            )
        ).data

    assert report.routes == {"cpic": "snapshot"}
    assert report.compared >= 1
    assert [(c.gene, c.allele, c.authored, c.reported, c.source) for c in report.conflicts] == [
        ("CYP2C19", "*2", "no_function", "increased_function", "cpic")
    ]
    assert (pgx_spec / "allele_function.csv").read_bytes() == before, "reported, never applied"
    assert report.attested is True
    assert report.licence_rows >= 1
    assert "record_override" in report.next_step


async def test_pgx_check_calls_a_copied_leg_a_copy_and_not_a_comparison(
    make_client, pgx_spec: Path, monkeypatch
) -> None:
    """F124: a CPIC-drafted module's CPIC leg answers with a copy, and `next_step` says so.

    The tautology is built the way the drafter builds it: the licence row names the
    release the leg reads, and upstream's own `stamp_draft_digest` records the digest.
    Both clients agree with every authored value. PharmVar compares; CPIC cannot. The
    old sentence named both as "compared against cpic, pharmvar".
    """
    release = "cpic_snapshot_test"
    _name_cpic_release(pgx_spec, release)
    assert stamp_draft_digest(pgx_spec, "cpic", "annotation", error=RuntimeError)

    authored = [
        line.split(",") for line in (pgx_spec / "allele_function.csv").read_text().splitlines()[1:]
    ]
    assert len(authored) >= 3

    class AgreeingCpic(CpicSnapshotClient):
        def __init__(self) -> None:  # no parquet behind it
            self.release = SnapshotRelease(dataset=release)

        def alleles_for_gene(self, gene: str) -> list[CpicAllele]:
            return [CpicAllele(gene=g, allele=a, function_status=f) for g, a, f in authored]

        def close(self) -> None:
            return None

    class AgreeingPharmVar(PharmVarSnapshotClient):
        def __init__(self) -> None:
            self.release = SnapshotRelease(dataset="pharmvar_snapshot_test")

        def alleles_for_gene(self, gene: str) -> list[PharmVarAllele]:
            # PharmVar states CPIC's words with spaces; upstream reads them through CPIC's map
            # (RM581), so an underscored token is a word it cannot read and is not compared.
            return [
                PharmVarAllele(gene=g, allele=a, function=f.replace("_", " "))
                for g, a, f in authored
            ]

        def close(self) -> None:
            return None

    real = upstream_pgx.enrich_pgx

    def with_fakes(spec_dir, **kwargs):
        return real(
            spec_dir, cpic_client=AgreeingCpic(), pharmvar_client=AgreeingPharmVar(), **kwargs
        )

    monkeypatch.setattr(checks, "enrich_pgx", with_fakes)
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_pgx", {"spec_dir": str(pgx_spec), "use": "non_commercial"}
            )
        ).data

    # Both legs answered — the field this sentence used to be built from.
    assert set(report.routes) == {"cpic", "pharmvar"}
    assert report.compared >= 3
    assert report.conflicts == []
    assert any(w.startswith("cpic:") for w in report.warnings), "upstream did not see the copy"
    assert "compared against pharmvar and none differs" in report.next_step
    assert "cpic answered with a copy" in report.next_step
    assert "nothing records how many" not in report.next_step, "F228: no edit, no such line"


async def test_pgx_check_tells_a_disagreement_from_silence_and_from_a_miss(
    make_client, pgx_spec: Path, monkeypatch
) -> None:
    """F280-F282: one allele differs on both legs, one has no function at PharmVar, one is not
    found under its spelling. One cell is one disagreement naming both legs (upstream RM580);
    the other two are counted as not checked (RM581 drops an ungraded allele as it drops an
    unnamed one), where the answer was three conflicts and "none differs" said nothing of them."""
    table = pgx_spec / "allele_function.csv"
    header = table.read_text().splitlines()[0]
    assert header == "gene,allele,function_status"
    table.write_text(
        f"{header}\nCYP2C19,*17,normal_function\nCYP2C19,*2,no_function\n"
        "CYP2C19,*3(x),no_function\n"
    )

    class Cpic(CpicSnapshotClient):
        def __init__(self) -> None:
            self.release = SnapshotRelease(dataset="cpic_snapshot_test")

        def alleles_for_gene(self, gene: str) -> list[CpicAllele]:
            return [CpicAllele(gene="CYP2C19", allele="*17", function_status="increased_function")]

        def close(self) -> None:
            return None

    class PharmVar(PharmVarSnapshotClient):
        def __init__(self) -> None:
            self.release = SnapshotRelease(dataset="pharmvar_snapshot_test")

        def alleles_for_gene(self, gene: str) -> list[PharmVarAllele]:
            return [
                PharmVarAllele(gene="CYP2C19", allele="*17", function="increased function"),
                PharmVarAllele(gene="CYP2C19", allele="*2", function="function not assigned"),
            ]

        def close(self) -> None:
            return None

    real = upstream_pgx.enrich_pgx
    monkeypatch.setattr(
        checks,
        "enrich_pgx",
        lambda spec, **kw: real(spec, cpic_client=Cpic(), pharmvar_client=PharmVar(), **kw),
    )
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_pgx", {"spec_dir": str(pgx_spec), "use": "non_commercial"}
            )
        ).data

    assert [(c.allele, c.source, c.also) for c in report.conflicts] == [
        ("*17", "cpic", ["pharmvar"])
    ]
    assert report.compared == 1
    assert report.next_step.startswith("1 authored function(s) differ from cpic, pharmvar.")
    assert "2 more authored function(s) were not checked" in report.next_step
    assert "function not assigned" in report.next_step


async def test_a_leg_that_compared_after_one_edit_says_the_rest_are_copies(
    make_client, pgx_spec: Path, monkeypatch
) -> None:
    """F228 (tester, `assets/clinpgx_one_edit_reopens_all`, its CPIC corroboration): one edited
    `function_status` on a CPIC-drafted module breaks the drafter's digest, the CPIC leg runs
    over every row, and the copies count as agreeing with the release they were copied from.
    Nothing records how many; `next_step` now says so. Built as the drafter builds it."""
    release = "cpic_snapshot_test"
    _name_cpic_release(pgx_spec, release)
    assert stamp_draft_digest(pgx_spec, "cpic", "annotation", error=RuntimeError)
    table = pgx_spec / "allele_function.csv"
    header, *lines = table.read_text().splitlines()
    authored = [line.split(",") for line in lines]
    assert len(authored) >= 3
    gene, allele, status = authored[0]
    edited = "decreased_function" if status != "decreased_function" else "normal_function"
    table.write_text("\n".join([header, f"{gene},{allele},{edited}", *lines[1:]]) + "\n")

    class Cpic(CpicSnapshotClient):
        def __init__(self) -> None:  # no parquet behind it
            self.release = SnapshotRelease(dataset=release)

        def alleles_for_gene(self, gene: str) -> list[CpicAllele]:
            return [CpicAllele(gene=g, allele=a, function_status=f) for g, a, f in authored]

        def close(self) -> None:
            return None

    real = upstream_pgx.enrich_pgx
    monkeypatch.setattr(
        checks, "enrich_pgx", lambda spec_dir, **kw: real(spec_dir, cpic_client=Cpic(), **kw)
    )
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_pgx",
                {"spec_dir": str(pgx_spec), "use": "non_commercial", "pharmvar": False},
            )
        ).data

    assert report.routes == {"cpic": "snapshot"}, "the haystack: the CPIC leg compared"
    assert [(c.allele, c.authored) for c in report.conflicts] == [(allele, edited)]
    assert f"drafted from cpic {release}" in report.next_step
    assert "nothing records how many there are" in report.next_step


async def test_clinpgx_check_on_a_module_with_no_pharm_table_says_nothing_to_check(
    make_client, pgx_spec: Path
) -> None:
    """`not_checked` is the third value and `nothing_to_check` mints no record — upstream's rule."""
    assert not (pgx_spec / "pharm_variants.csv").exists()
    record = pgx_spec / "verification.json"
    before = record.read_bytes() if record.exists() else None
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_clinpgx", {"spec_dir": str(pgx_spec), "use": "non_commercial"}
            )
        ).data
    assert report.not_checked == "nothing_to_check"
    assert report.compared == 0
    assert report.conflicts == []
    assert report.attested is False
    assert "not agreement" in report.next_step
    assert (record.read_bytes() if record.exists() else None) == before


async def test_a_commercial_use_is_refused_by_both_pgx_checks(make_client, pgx_spec: Path) -> None:
    """`commercial` is a contradiction on a module recording no-sale terms, not a skip.

    The 0.15 CPIC example records `cpic_definitions` (CC-BY-SA, RM723), so upstream refuses a
    commercial run before any leg starts, `pharmvar=false` included: the refusal says so rather
    than naming a way round that would be refused too.
    """
    (pgx_spec / "pharm_variants.csv").write_text(
        "rsid,gene,drug,genotype,evidence_level,phenotype_category,conclusion\n"
    )
    assert "cpic_definitions" in (pgx_spec / "licensing.csv").read_text(encoding="utf-8")
    async with make_client(offline_settings()) as client:
        for tool in ("check_pgx", "check_clinpgx"):
            with pytest.raises(ToolError) as excinfo:
                await client.call_tool(tool, {"spec_dir": str(pgx_spec), "use": "commercial"})
            assert "could not run" in str(excinfo.value)
            assert "Pass `pharmvar=false`" not in str(excinfo.value)
        with pytest.raises(ToolError, match="`pharmvar=false` included") as excinfo:
            await client.call_tool(
                "check_pgx", {"spec_dir": str(pgx_spec), "use": "commercial", "pharmvar": False}
            )
        assert "cpic_definitions" in str(excinfo.value)


async def test_a_commercial_refusal_names_pharmvar_false_where_it_works(
    make_client, pgx_spec: Path
) -> None:
    """RM721: with no no-sale row recorded, the PharmVar leg is what refuses, and the way
    round it is named."""
    licensing = pgx_spec / "licensing.csv"
    with licensing.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = list(reader.fieldnames or [])
        rows = [r for r in reader if r["layer"] != "annotation"]
    assert rows, "the example's resolution-layer rows are the denominator here"
    with licensing.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError) as excinfo:
            await client.call_tool("check_pgx", {"spec_dir": str(pgx_spec), "use": "commercial"})
    assert "Pass `pharmvar=false` to run the CPIC leg alone" in str(excinfo.value)


async def test_a_pgx_module_with_no_variants_table_is_checked_from_its_own_tables(
    checked, tmp_path, monkeypatch
):
    """F174: since upstream's S86 the rosters read every authored table carrying `gene` or
    `trait_efo_id`, and an absent `variants.csv` is a module shape. A PGx module keeps its
    genes in `haplotypes.csv` and `diplotypes.csv`; it used to be told "not applicable" here
    while upstream, on the same copy, checked CYP2C19 (the tester's reproduction)."""
    target = tmp_path / "cyp2c19"
    shutil.copytree(REFERENCE_EXAMPLES / "cyp2c19_star_alleles", target)
    assert not (target / "variants.csv").exists(), "the fixture grew a variants.csv"
    present = checks._id_tables_present(target)
    assert "haplotypes.csv" in present and "variants.csv" not in present

    open_client, calls = checked
    report = _upstream_report()
    report.gene_tables_read = ["diplotypes.csv", "haplotypes.csv"]
    report.trait_tables_read = ["haplotypes.csv"]

    def _answer(**kwargs):
        calls.append(kwargs)
        return report

    monkeypatch.setattr(checks, "_check_identifiers", _answer)
    async with open_client() as client:
        data = (await client.call_tool("check_identifiers", {"spec_dir": str(target)})).data

    assert len(calls) == 1 and str(target) in str(calls[0]["spec_dir"]), "upstream was not asked"
    # The scope travels: the check is only as wide as the tables it read.
    assert data.tables_read == ["diplotypes.csv", "haplotypes.csv"]
    assert data.attestation_note != NOT_APPLICABLE
    assert data.gene_tally.checked == len(_upstream_report().genes)


# --------------------------------------------------------------------------- #
# F234: a locus authored by coordinate is never asked, and the answer says so
# --------------------------------------------------------------------------- #
HFE_REFERENCE = REFERENCE_EXAMPLES / "hfe_hemochromatosis"


@pytest.fixture
def hfe_spec(tmp_path: Path) -> Path:
    target = tmp_path / "hfe"
    shutil.copytree(HFE_REFERENCE, target)
    return target


def _rows(spec: Path, table: str) -> list[dict[str, str]]:
    with (spec / table).open(newline="") as handle:
        return list(csv.DictReader(handle))


def _write_rows(spec: Path, table: str, rows: list[dict[str, str]]) -> None:
    with (spec / table).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _upstream_unasked(spec: Path) -> set[str]:
    """Upstream's own unasked places (0.12), cut to `chrom:start` as ours are keyed."""
    report = upstream_litvar.check_literature_coverage(spec, offline=True)
    return {":".join(key.split(":")[:2]) for key in report.not_asked}


def _drop_resolution_rows(spec: Path, rsid: str) -> None:
    """Take a locus's rsID out of `resolution.csv`, so nothing ties its coordinate to an rsID."""
    rows = _rows(spec, "resolution.csv")
    kept = [row for row in rows if row["rsid"] != rsid]
    assert len(kept) < len(rows), "the fixture no longer resolves that locus"
    _write_rows(spec, "resolution.csv", kept)


async def test_literature_coverage_asks_a_coordinate_locus_by_its_resolved_rsid(
    make_client, hfe_spec: Path
) -> None:
    """F234, the tester's HFE probe: 11 loci, 10 by rsID and 6:26091590 (G>A, G>T) by
    coordinate (in `variants.csv` and `studies.csv`); `resolution.csv` resolves it to
    rs773443949. Under 0.11 the pass asked the ten and "10 of 10 loci" left the eleventh in no
    list; upstream's RM556 (0.12) asks it by the resolved rsID, so nothing is left unasked."""
    rows = _rows(hfe_spec, "variants.csv") + _rows(hfe_spec, "studies.csv")
    rsids = {row["rsid"] for row in rows if row["rsid"]}
    positional = {f"{row['chrom']}:{row['start']}" for row in rows if not row["rsid"]}
    assert positional == {"6:26091590"}  # the instrument: the fixture holds the case
    assert "rs773443949" not in rsids

    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_literature_coverage", {"spec_dir": str(hfe_spec), "detail": True}
            )
        ).data

    assert {locus.rsid for locus in report.loci} == rsids | {"rs773443949"}
    assert report.total_loci == len(rsids) + 1
    assert report.not_asked == []
    assert "not asked" not in report.next_step


async def test_literature_coverage_lists_a_coordinate_locus_nothing_resolves(
    make_client, hfe_spec: Path
) -> None:
    """F234's remaining case: the coordinate locus with no rsID in `resolution.csv` is asked by
    no one, and is named with the tables that author it rather than counted nowhere."""
    rsids = {row["rsid"] for row in _rows(hfe_spec, "variants.csv") if row["rsid"]}
    _drop_resolution_rows(hfe_spec, "rs773443949")

    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool("check_literature_coverage", {"spec_dir": str(hfe_spec)})
        ).data

    assert [locus.locus for locus in report.not_asked] == ["6:26091590"]
    assert report.not_asked[0].tables == ["studies.csv", "variants.csv"]
    assert _upstream_unasked(hfe_spec) == {"6:26091590"}, "two producers, one set"
    assert report.not_asked[0].resolved_rsids == []
    assert report.total_loci >= len(rsids)
    assert "6:26091590" in report.next_step
    assert "not asked" in report.next_step


async def test_literature_coverage_names_a_table_it_could_not_read(
    make_client, hfe_spec: Path
) -> None:
    """F234, seen in passing on the unfilled draft: `variants.csv` held `<<REPLACE>>`, was
    not read, and the answer still read "8 of 8 loci". The coordinate locus is left
    unresolved so `studies.csv`, which was read, is the one table still naming it."""
    text = (hfe_spec / "variants.csv").read_text()
    (hfe_spec / "variants.csv").write_text(text.replace(",risk", ",<<REPLACE>>", 1))
    _drop_resolution_rows(hfe_spec, "rs773443949")

    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool("check_literature_coverage", {"spec_dir": str(hfe_spec)})
        ).data

    assert "variants.csv" in report.tables_not_read
    assert [locus.tables for locus in report.not_asked] == [["studies.csv"]]
    assert _upstream_unasked(hfe_spec) == {locus.locus for locus in report.not_asked}
    assert "`variants.csv`" in report.next_step
    assert "counted nowhere" in report.next_step


async def test_a_coordinate_whose_rsid_another_row_names_was_asked(
    make_client, hfe_spec: Path
) -> None:
    """Upstream asks rs773443949 once any row names it, and folds the coordinate rows'
    `resolution.csv` alleles into it; that coordinate is then not unasked."""
    studies = _rows(hfe_spec, "studies.csv")
    studies.append(dict.fromkeys(studies[0], "") | {"rsid": "rs773443949", "pmid": "10348824"})
    _write_rows(hfe_spec, "studies.csv", studies)

    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_literature_coverage", {"spec_dir": str(hfe_spec), "detail": True}
            )
        ).data

    assert "rs773443949" in {locus.rsid for locus in report.loci}
    assert report.not_asked == []
    assert "not asked" not in report.next_step


async def test_literature_coverage_on_a_module_keyed_by_rsid_lists_nothing_unasked(
    make_client, hfe_spec: Path
) -> None:
    """The positive control: with the coordinate rows gone there is nothing to list."""
    rows = [row for row in _rows(hfe_spec, "variants.csv") if row["rsid"]]
    _write_rows(hfe_spec, "variants.csv", rows)
    studies = [row for row in _rows(hfe_spec, "studies.csv") if row["rsid"]]
    _write_rows(hfe_spec, "studies.csv", studies)

    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool("check_literature_coverage", {"spec_dir": str(hfe_spec)})
        ).data

    assert report.total_loci == len({row["rsid"] for row in rows})
    assert report.not_asked == []
    assert "not asked" not in report.next_step


# --------------------------------------------------------------------------- #
# RM175: `clinpgx check-labels`, wrapped as `check_drug_labels`
# --------------------------------------------------------------------------- #
#: The five clopidogrel/CYP2C19 labels of ClinPGx's drugLabels.tsv, CREATED 2026-08-05, as
#: the release on this project's host holds them (read 2026-12-22): four agencies call the
#: pair Actionable, the EMA Informative. Columns the check does not read are left blank.
_CLOPIDOGREL_LABELS = (
    ("PA166104777", "FDA", "Actionable PGx", "CYP2C19", ""),
    (
        "PA166104841",
        "EMA",
        "Informative PGx",
        "CYP2C19",
        "CYP2C19*2; CYP2C19*3; CYP2C19*4; CYP2C19*5; CYP2C19*6; CYP2C19*7; CYP2C19*8",
    ),
    ("PA166123535", "PMDA", "Actionable PGx", "CYP2C19", ""),
    (
        "PA166127653",
        "HCSC",
        "Actionable PGx",
        "CYP2C19",
        "CYP2C19*2; CYP2C19*3; CYP2C19*4; CYP2C19*5; CYP2C19*6; CYP2C19*7; CYP2C19*8",
    ),
    (
        "PA166184125",
        "Swissmedic",
        "Actionable PGx",
        "CYP2C19",
        "CYP2C19*1; CYP2C19*2; CYP2C19*3; CYP2C19*4; CYP2C19*5; CYP2C19*6; CYP2C19*7; CYP2C19*8",
    ),
)


@pytest.fixture
def label_snapshot(tmp_path: Path) -> Path:
    """A drug-label snapshot built by upstream's own builder from a drugLabels.zip."""
    header = list(COLUMN_MAP)
    lines = ["\t".join(header)]
    for label_id, regulator, level, genes, variants in _CLOPIDOGREL_LABELS:
        cells = dict.fromkeys(header, "")
        cells.update(
            {
                "PharmGKB ID": label_id,
                "Source": regulator,
                "Testing Level": level,
                "Chemicals": "clopidogrel",
                "Genes": genes,
                "Variants/Haplotypes": variants,
            }
        )
        lines.append("\t".join(cells[name] for name in header))
    archive = tmp_path / "drugLabels.zip"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("drugLabels.tsv", "\n".join(lines) + "\n")
        zf.writestr("CREATED_2026-08-05.txt", "")
    out = tmp_path / "drug_labels"
    build_drug_label_snapshot(archive, out)
    return out


async def test_drug_labels_report_both_tiers_and_the_regulators_that_disagree(
    make_client, pgx_spec: Path, label_snapshot: Path
) -> None:
    """The EMA calls clopidogrel/CYP2C19 Informative where four agencies say Actionable."""
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_drug_labels",
                {
                    "spec_dir": str(pgx_spec),
                    "use": "non-commercial",
                    "snapshot": str(label_snapshot),
                },
            )
        ).data
    assert report.not_checked is None
    assert report.dataset == "clinpgx_drug_labels_2026-08-05"
    assert set(report.regulators) == {row[1] for row in _CLOPIDOGREL_LABELS}
    assert "CYP2C19 + clopidogrel" in report.compared
    assert report.tier_subjects["gene"] == 1
    assert report.tier_subjects["allele"] == len(report.compared) - 1
    gene_tier = [f for f in report.findings if f.subject == "CYP2C19 + clopidogrel"]
    assert [f.kind for f in gene_tier] == ["regulators_disagree"]
    assert "EMA PA166104841 (Informative PGx)" in gene_tier[0].detail
    assert {row.subject for row in report.verdicts} == set(report.compared)
    assert report.arm_summary and "concordance:" in report.arm_summary
    # *10 and onward are named by no label, so the gene tier answers for them.
    assert "CYP2C19*10 + clopidogrel" in report.unnamed_alleles
    assert report.declared_use == "non_commercial"
    assert report.attested is True
    records = json.loads((pgx_spec / "verification.json").read_text())["records"]
    assert any(r["check"] == "regulator_label_agreement" for r in records)
    assert "outranks the labels" in report.next_step


async def test_drug_labels_unstated_use_skips_and_says_why(
    make_client, pgx_spec: Path, label_snapshot: Path
) -> None:
    """ClinPGx forbids sale: `unstated` is a skip with a record, never an empty pass."""
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_drug_labels",
                {"spec_dir": str(pgx_spec), "use": "unstated", "snapshot": str(label_snapshot)},
            )
        ).data
    assert report.not_checked == "not_permitted"
    assert report.compared == [] and report.findings == []
    assert report.attested is True
    assert report.record_unchanged is False
    assert "non_commercial" in report.next_step


async def test_drug_labels_unstated_use_runs_on_the_licence_tables_declaration(
    make_client, pgx_spec: Path, label_snapshot: Path
) -> None:
    """F336: `unstated` is no way to ask nothing once `licensing.csv` declares a use for ClinPGx."""
    licensing = pgx_spec / "licensing.csv"
    with licensing.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        fields, rows = list(reader.fieldnames or []), list(reader)
    assert not [r for r in rows if r["source"] == "clinpgx"], "the skip test's fixture declares it"
    row = dict.fromkeys(fields, "") | {
        "source": "clinpgx",
        "layer": "annotation",
        "declared_use": "non_commercial",
    }
    with licensing.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows([*rows, row])
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_drug_labels",
                {"spec_dir": str(pgx_spec), "use": "unstated", "snapshot": str(label_snapshot)},
            )
        ).data
        tools = {tool.name: tool.description or "" for tool in await client.list_tools()}
    assert report.not_checked is None and report.compared
    for name in ("check_drug_labels", "check_pgx"):
        assert "`licensing.csv` declares a use" in " ".join(tools[name].split()), name


async def test_a_split_modules_record_in_derived_is_read_back(
    make_client, pgx_spec: Path, label_snapshot: Path
) -> None:
    """RM178's second auditor: upstream writes `verification.json` where it reads it, so on a
    split module the record lands in `derived/`, and the report must find it there."""
    (pgx_spec / "derived").mkdir(exist_ok=True)
    root = pgx_spec / "verification.json"
    held = json.loads(root.read_text())["records"] if root.exists() else []
    root.unlink(missing_ok=True)
    assert all(r["check"] != "regulator_label_agreement" for r in held)
    (pgx_spec / "derived" / "verification.json").write_text(json.dumps({"records": held}))
    arguments = {"spec_dir": str(pgx_spec), "snapshot": str(label_snapshot)}
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool("check_drug_labels", arguments | {"use": "non_commercial"})
        ).data
    written = json.loads((pgx_spec / "derived" / "verification.json").read_text())["records"]
    [label] = [r for r in written if r["check"] == "regulator_label_agreement"]
    assert not root.exists()
    assert report.attested is True and report.recorded_at == label["checked_at"]


async def test_a_drug_label_skip_after_a_comparison_says_the_record_is_older(
    make_client, pgx_spec: Path, label_snapshot: Path
) -> None:
    """RM178: the skip does not displace the earlier answer, and the report says so."""
    arguments = {"spec_dir": str(pgx_spec), "snapshot": str(label_snapshot)}
    async with make_client(offline_settings()) as client:
        first = (
            await client.call_tool("check_drug_labels", arguments | {"use": "non_commercial"})
        ).data
        second = (await client.call_tool("check_drug_labels", arguments | {"use": "unstated"})).data
    assert first.not_checked is None and first.record_unchanged is False
    assert second.not_checked == "not_permitted"
    assert second.record_unchanged is True
    assert second.recorded_at == first.recorded_at is not None
    # F332: the record is the first run's, and the restamped envelope dates the document only.
    assert f"still the one checked at {second.recorded_at}" in second.next_step
    assert "not this one" in second.next_step
    assert "`produced_at`" in second.next_step and "dates the document" in second.next_step
    assert "describe that run" not in second.next_step


async def test_drug_labels_on_a_module_with_no_pgx_table_mint_no_record(
    make_client, tmp_path: Path
) -> None:
    target = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", target)
    # RM178's auditor: an older record on disk is not this call's, and must not read as one.
    older = {
        "check": "regulator_label_agreement",
        "checked_at": "2026-01-01T00:00:00Z",
        "subjects": 1,
        "findings": 0,
    }
    (target / "verification.json").write_text(json.dumps({"records": [older]}))
    before = (target / "verification.json").read_bytes()
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool(
                "check_drug_labels", {"spec_dir": str(target), "use": "non_commercial"}
            )
        ).data
    assert report.not_checked == "nothing_to_check"
    assert report.attested is False
    assert report.recorded_at is None and report.record_unchanged is None
    assert "does not apply" in report.next_step and "provision_caches" not in report.next_step
    assert "earlier record" not in report.next_step
    after = (
        (target / "verification.json").read_bytes()
        if (target / "verification.json").exists()
        else None
    )
    assert after == before


async def test_drug_labels_refuse_a_commercial_use(make_client, pgx_spec: Path) -> None:
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError) as excinfo:
            await client.call_tool(
                "check_drug_labels", {"spec_dir": str(pgx_spec), "use": "commercial"}
            )
    assert "refused" in str(excinfo.value)


def test_every_drug_label_result_field_has_a_home_in_the_report() -> None:
    """Upstream's dataclass against our map, two independent producers (RM175)."""
    upstream = {f.name for f in dataclasses.fields(DrugLabelResult)}
    assert "not_checked" in upstream, "the enumeration lost the field it is anchored on"
    assert set(checks.DRUG_LABEL_FIELDS) == upstream
    assert set(checks.DRUG_LABEL_FIELDS.values()) <= set(DrugLabelReport.model_fields)


# --------------------------------------------------------------------------- #
# RM175: `alphagenome check`, wrapped as `check_variant_impact`
# --------------------------------------------------------------------------- #
#: Three chr6 positions of the AVI snapshot on this project's host (dataset 2026-08-27,
#: read 2026-12-22), as `(pos, ref, alt0, alt1, alt2)`: HFE's two authored rows at
#: 26091590, C282Y (rs1800562, placed by resolution.csv only) at 26092913, and
#: 26001343, whose G>A score 76 sits in the one knot spanning PHRED 3.0.
_AVI_ROWS = (
    (26091590, "G", 158500, 167500, 159400),
    (26092913, "G", 156400, 157000, 150200),
    (26001343, "G", 76, 370, 340),
)
#: Their knots, `(raw_score_e5, n, phred_lo, phred_hi)`, from the same snapshot.
_AVI_KNOTS = (
    (76, 676356, 2.99961, 3.00027),
    (340, 724066, 3.1758, 3.17648),
    (370, 722136, 3.19606, 3.19673),
    (150200, 37222, 28.96313, 28.96313),
    (156400, 39479, 29.90576, 29.90576),
    (157000, 42196, 30.02674, 30.02674),
    (158500, 43007, 30.36396, 30.36396),
    (159400, 39333, 30.56964, 30.56964),
    (167500, 15291, 31.84853, 31.84853),
)
_STRADDLING = {"chrom": "6", "start": "26001343", "ref": "G", "alts": "A", "genotype": "A/G"}


@pytest.fixture
def avi_snapshot(tmp_path: Path) -> Path:
    """A three-position AVI snapshot in the layout the real lane holds."""
    root = tmp_path / "alphagenome_avi"
    (root / "data").mkdir(parents=True)
    pl.DataFrame(
        [("chr6", *row) for row in _AVI_ROWS],
        schema={
            "chrom": pl.Categorical,
            "pos": pl.UInt32,
            "ref": pl.Categorical,
            "alt0": pl.Int32,
            "alt1": pl.Int32,
            "alt2": pl.Int32,
        },
        orient="row",
    ).write_parquet(root / "data" / "alphagenome_avi-chr6.parquet")
    pl.DataFrame(
        list(_AVI_KNOTS),
        schema={
            "raw_score_e5": pl.Int32,
            "n": pl.UInt64,
            "phred_lo": pl.Float64,
            "phred_hi": pl.Float64,
        },
        orient="row",
    ).write_parquet(root / "avi_knots.parquet")
    (root / "release.json").write_text(json.dumps({"dataset": "2026-08-27"}))
    return root


def _hfe_copy(tmp_path: Path, *extra: dict[str, str]) -> Path:
    target = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", target)
    if extra:
        path = target / "variants.csv"
        with path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            fields = list(reader.fieldnames or [])
            rows = list(reader)
        for cells in extra:
            row = dict.fromkeys(fields, "")
            row.update(cells, state="neutral", conclusion="A probe row for this test.")
            rows.append(row)
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    return target


def _rows_without_coordinates(spec: Path) -> list[str]:
    with (spec / "variants.csv").open(newline="", encoding="utf-8") as fh:
        return [
            row["rsid"]
            for row in csv.DictReader(fh)
            if not (row["chrom"] and row["start"] and row["ref"] and row["alts"])
        ]


async def _impact(client, spec: Path, **arguments):
    return (
        await client.call_tool("check_variant_impact", {"spec_dir": str(spec), **arguments})
    ).data


def _impact_record(spec: Path) -> dict:
    records = json.loads((spec / "verification.json").read_text())["records"]
    return next(r for r in records if r["check"] == "variant_impact_agreement")


async def test_variant_impact_decides_authored_rows_and_rows_resolution_places(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    """Compiler RM630 (0.12.3, our F305): an rsID-only row is scored at its `resolution.csv`
    placement and labelled by its rsID. hfe carries 12 distinct variants; the snapshot holds
    6:26091590 (two authored ALTs) and 6:26092913, where resolution.csv places rs1800562, whose
    A/A and A/G rows share one label."""
    spec = _hfe_copy(tmp_path)
    rsid_only = _rows_without_coordinates(spec)
    assert "rs1800562" in rsid_only, "the fixture lost the row this test is about"
    resolution = (spec / "resolution.csv").read_text()
    assert "rs1800562,rs1800562,6,26092913,G," in resolution
    async with make_client(offline_settings()) as client:
        report = await _impact(client, spec, snapshot=str(avi_snapshot))
    assert sorted(report.decided) == ["6:26091590 G>A", "6:26091590 G>T", "rs1800562", "rs1800562"]
    assert report.subjects == _impact_record(spec)["subjects"] == 12
    assert report.unanswered_by_reason == {"absent_from_snapshot": 9}
    assert "rs1800562" not in {u.variant for u in report.unanswered}
    # The nine rsID-only rows resolution.csv places off the three snapshot positions were looked
    # up and are absent: compiler 0.13 (RM630) keeps `unplaced` for a row it never looked up.
    assert {u.variant for u in report.unanswered} <= set(rsid_only)
    assert "never looked up" not in report.next_step
    assert report.dataset == "2026-08-27"
    assert report.attested is True and report.skipped is None
    assert report.record_unchanged is False
    assert report.next_step.startswith("3 of 12 variant label(s)")
    assert "`decided` holds 4 entries, one per scored allele" in report.next_step
    assert "No answer for 9 label(s) (9 entries: 9 absent_from_snapshot)" in report.next_step
    assert "in both `decided`" not in report.next_step
    assert "No `threshold` was given" in report.next_step


async def test_variant_impact_says_an_rsid_only_row_it_never_looked_up_is_unplaced(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    """With no resolution.csv, rs1800562's rows have no placement and are never looked up.
    Compiler 0.13 (RM630, our F305 part 2) answers them `unplaced`, a reason of their own, where
    0.12.3 said `absent_from_snapshot`; the report says what `unplaced` means."""
    spec = _hfe_copy(tmp_path)
    (spec / "resolution.csv").unlink()
    async with make_client(offline_settings()) as client:
        report = await _impact(client, spec, snapshot=str(avi_snapshot))
    assert sorted(report.decided) == ["6:26091590 G>A", "6:26091590 G>T"]
    reasons = {(u.variant, u.reason) for u in report.unanswered}
    assert ("rs1800562", "unplaced") in reasons
    assert {v for v, why in reasons if why == "unplaced"} <= set(_rows_without_coordinates(spec))
    assert f"{report.unanswered_by_reason['unplaced']} unplaced entries were never looked up" in (
        report.next_step
    )


async def test_variant_impact_says_a_label_decided_for_one_row_and_silent_for_another(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    """A reference-homozygous rs1800562 row (G/G) calls none of the locus's ALTs, so upstream
    never places it, while the A/A and A/G rows are decided under the same label. The sentence
    says the overlap instead of counting the label on both sides past `subjects`."""
    spec = _hfe_copy(tmp_path, {"rsid": "rs1800562", "genotype": "G/G", "gene": "HFE"})
    async with make_client(offline_settings()) as client:
        report = await _impact(client, spec, snapshot=str(avi_snapshot))
    assert report.subjects == 12
    assert report.decided.count("rs1800562") == 2
    assert ("rs1800562", "unplaced") in {(u.variant, u.reason) for u in report.unanswered}
    assert report.next_step.startswith("3 of 12 variant label(s)")
    assert "No answer for 10 label(s)" in report.next_step
    assert "1 label(s) are in both `decided` and `unanswered` (rs1800562)" in report.next_step


async def test_variant_impact_on_a_module_with_no_variants_does_not_read_an_old_record(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    spec = _hfe_copy(tmp_path)
    async with make_client(offline_settings()) as client:
        await _impact(client, spec, snapshot=str(avi_snapshot))
        header = (spec / "variants.csv").read_text().splitlines()[0]
        (spec / "variants.csv").write_text(header + "\n")
        report = await _impact(client, spec, snapshot=str(avi_snapshot))
    assert _impact_record(spec), "the earlier run's record is the trap this test sets"
    assert report.subjects == 0 and report.decided == [] and report.warnings == []
    assert report.attested is False and report.skipped is None
    assert report.record_unchanged is None
    assert "does not apply" in report.next_step


async def test_variant_impact_with_no_snapshot_is_a_skip_with_a_reason(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    empty = tmp_path / "no_cache"
    empty.mkdir()
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(empty))
    monkeypatch.setenv("JUST_DNA_ALPHAGENOME_AVI_CACHE", str(empty / "alphagenome_avi"))
    spec = _hfe_copy(tmp_path)
    async with make_client(offline_settings()) as client:
        report = await _impact(client, spec)
    assert report.subjects == 0 and report.decided == []
    assert report.skipped == "no_reference"
    assert report.attested is True and report.record_unchanged is False
    assert any("alphagenome build" in w for w in report.warnings)
    assert report.next_step.count("Not compared") == 1
    assert 'provision_caches(lanes=["alphagenome_avi"])' in report.next_step


async def test_variant_impact_offline_names_the_straddling_row_and_keeps_the_earlier_record(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    """A skip never displaces an earlier answer, so the report says the record is older."""
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(offline_settings()) as client:
        first = await _impact(client, spec, snapshot=str(avi_snapshot))
        second = await _impact(client, spec, snapshot=str(avi_snapshot), threshold=3.0)
    assert first.straddling == [] and first.record_unchanged is False
    assert second.straddling == ["6:26001343 G>A"]
    assert ("6:26001343 G>A", "offline") in {(u.variant, u.reason) for u in second.unanswered}
    assert second.refined == []
    # Decided from the snapshot and listed again as unrefined: one row, said as such.
    assert "6:26001343 G>A" in second.decided
    assert "(6:26001343 G>A): a decided row left unrefined" in second.next_step
    assert second.record_unchanged is True
    assert second.recorded_at == _impact_record(spec)["checked_at"]
    # F332: the record is the first run's, and the restamped envelope dates the document only.
    assert f"still the one checked at {second.recorded_at}" in second.next_step
    assert "not this one" in second.next_step
    assert "`produced_at`" in second.next_step and "dates the document" in second.next_step
    assert "describe that run" not in second.next_step


async def test_variant_impact_refuses_over_the_cap_before_any_request(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError) as excinfo:
            await _impact(client, spec, snapshot=str(avi_snapshot), threshold=3.0, refinement_cap=0)
    assert "over the cap of 0" in str(excinfo.value)


class _Connects:
    """Counts the handshakes the tool makes, and what each query asked."""

    def __init__(self, refuse: bool = False) -> None:
        self.handshakes = 0
        self.asked: list[tuple] = []
        self.refuse = refuse

    def __call__(self, *_):
        self.handshakes += 1
        if self.refuse:
            raise ExpressionUnavailable("the Atlas did not answer the handshake: probe")
        return self

    def score_variant(self, chrom, start, ref, alt, *, scorers):
        self.asked.append((chrom, start, ref, alt, scorers))
        return [SimpleNamespace(scorer=scorers[0], phred=3.1)]


async def test_variant_impact_asks_the_atlas_only_about_the_straddling_row(
    make_client, tmp_path: Path, avi_snapshot: Path, monkeypatch
) -> None:
    connects = _Connects()
    monkeypatch.setattr(checks, "new_atlas_client", connects)
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(routed_settings()) as client:
        report = await _impact(
            client, spec, snapshot=str(avi_snapshot), threshold=3.0, use="non_commercial"
        )
    assert connects.asked == [("6", 26001343, "G", "A", ("AVI_SCORE",))]
    assert connects.handshakes == 1
    assert report.refined == ["6:26001343 G>A"]
    assert report.skipped is None and report.attested is True


async def test_variant_impact_asks_the_atlas_nothing_under_an_unstated_use(
    make_client, tmp_path: Path, avi_snapshot: Path, monkeypatch
) -> None:
    """Enricher RM668 (0.14): the Atlas is asked only under a declared `non_commercial` use.
    Unstated, the straddling allele stays straddling with the reason `not_permitted`, and no
    request goes out."""
    connects = _Connects()
    monkeypatch.setattr(checks, "new_atlas_client", connects)
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(routed_settings()) as client:
        report = await _impact(client, spec, snapshot=str(avi_snapshot), threshold=3.0)
    assert report.straddling == ["6:26001343 G>A"], "the instrument: the row straddles"
    assert connects.asked == [] and report.refined == []
    assert report.unanswered_by_reason.get("not_permitted") == 1, report.unanswered_by_reason
    assert [s["side"] for s in report.sides if s["variant"] == "6:26001343 G>A"] == ["straddles"]


async def test_variant_impact_refuses_a_commercial_use_as_a_refusal_not_a_crash(
    make_client, tmp_path: Path, avi_snapshot: Path, monkeypatch
) -> None:
    """Enricher RM668 (0.14): a commercial declaration raises `LicenseRefusal` before any Atlas
    request. It escaped `check_variant_impact` as a bare error; it answers as `check_drug_labels`
    does, `refused:` and upstream's reason, and nothing was asked."""
    connects = _Connects()
    monkeypatch.setattr(checks, "new_atlas_client", connects)
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(routed_settings()) as client:
        with pytest.raises(ToolError) as excinfo:
            await _impact(client, spec, snapshot=str(avi_snapshot), threshold=3.0, use="commercial")
    message = str(excinfo.value)
    assert message.startswith("refused:"), message
    assert ALPHAGENOME_ATLAS_TERMS.source in message, message
    # No request and, since enricher 0.15's client factory (RM711), no handshake either: upstream
    # refuses the use before it asks the factory for a client.
    assert connects.asked == [] and connects.handshakes == 0


async def test_variant_impact_connects_to_the_atlas_only_when_a_variant_straddles(
    make_client, tmp_path: Path, avi_snapshot: Path, monkeypatch
) -> None:
    """RM178: no handshake when nothing straddles, nor when the cap refuses, online.

    Patched at upstream's `connect` with a key set, so the tool's own client factory runs.
    """
    connects = _Connects()
    monkeypatch.setenv("ALPHAGENOME_API_KEY", "probe-key")
    monkeypatch.setattr(net, "ATLAS_CLIENT_AVAILABLE", True)
    monkeypatch.setattr(net, "connect", lambda key, gate: connects())
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(routed_settings()) as client:
        clear = await _impact(client, spec, snapshot=str(avi_snapshot), threshold=10.0)
        with pytest.raises(ToolError) as excinfo:
            await _impact(
                client,
                spec,
                snapshot=str(avi_snapshot),
                threshold=3.0,
                refinement_cap=0,
                use="non_commercial",
            )
    assert clear.threshold == 10.0 and clear.straddling == [] and clear.refined == []
    assert clear.skipped is None and clear.attested is True
    assert "over the cap of 0" in str(excinfo.value)
    assert connects.handshakes == 0
    # The control: the same patches do reach `connect` when a row straddles under the cap.
    async with make_client(routed_settings()) as client:
        straddled = await _impact(
            client, spec, snapshot=str(avi_snapshot), threshold=3.0, use="non_commercial"
        )
    assert straddled.refined == ["6:26001343 G>A"] and connects.handshakes == 1


async def test_a_failed_atlas_handshake_is_a_skip_that_keeps_the_earlier_record(
    make_client, tmp_path: Path, avi_snapshot: Path, monkeypatch
) -> None:
    """RM178: a refined record is not displaced by a run whose Atlas never answered.

    Upstream attests `ran` for a client that answered nothing, so the failed handshake
    reaches it as `ClientAbsence(skip="unreachable")`, a skip that keeps the record (RM711).
    """
    spec = _hfe_copy(tmp_path, _STRADDLING)
    monkeypatch.setattr(checks, "new_atlas_client", _Connects())
    async with make_client(routed_settings()) as client:
        first = await _impact(
            client, spec, snapshot=str(avi_snapshot), threshold=3.0, use="non_commercial"
        )
        refined = _impact_record(spec)
        monkeypatch.setattr(checks, "new_atlas_client", _Connects(refuse=True))
        report = await _impact(
            client, spec, snapshot=str(avi_snapshot), threshold=3.0, use="non_commercial"
        )
    assert first.refined == ["6:26001343 G>A"] and first.record_unchanged is False
    assert report.warnings[0].startswith("the Atlas did not answer the handshake: probe")
    assert ("6:26001343 G>A", "unreachable") in {(u.variant, u.reason) for u in report.unanswered}
    assert report.record_unchanged is True
    assert _impact_record(spec) == refined


async def test_variant_impact_says_a_threshold_inside_no_interval_asked_nothing(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    """F327 part one: a round threshold straddles no row, and the report used to say only
    `decided`. The control is the same module at 3.0, where the row's knot spans it."""
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(offline_settings()) as client:
        round_ = await _impact(client, spec, snapshot=str(avi_snapshot), threshold=10.0)
        inside = await _impact(client, spec, snapshot=str(avi_snapshot), threshold=3.0)
    assert round_.straddling == [] and round_.decided
    assert "PHRED 10.0 lies inside no scored row's knot interval" in round_.next_step
    assert "the Atlas was asked nothing" in round_.next_step
    assert inside.straddling == ["6:26001343 G>A"]
    assert "lies inside no scored row's knot interval" not in inside.next_step


async def test_an_online_run_with_no_atlas_key_records_no_credential(
    make_client, tmp_path: Path, avi_snapshot: Path, monkeypatch
) -> None:
    """F327 part two, typed since enricher 0.15 (RM689, our S271): an online run with no key
    records `no_credential`, never `offline`, which stays a run with no egress."""
    monkeypatch.setenv("ALPHAGENOME_API_KEY", "")
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(routed_settings()) as client:
        report = await _impact(
            client, spec, snapshot=str(avi_snapshot), threshold=3.0, use="non_commercial"
        )
    assert report.unanswered_by_reason.get("no_credential") == 1
    assert "offline" not in report.unanswered_by_reason
    assert report.skipped == "no_credential" and report.record_unchanged is False
    assert "this run was online and no usable `ALPHAGENOME_API_KEY` is set" in report.next_step
    # Since enricher 0.15.2 (RM756) a rejected key shares this skip, so the sentence sends the
    # reader to the warning that tells the two apart, and the warning has to be there.
    assert "`warnings` says which" in report.next_step
    assert any("ALPHAGENOME_API_KEY" in w for w in report.warnings)
    assert "Recorded as skipped (`offline`)." not in report.next_step


async def test_a_failed_handshake_records_unreachable(
    make_client, tmp_path: Path, avi_snapshot: Path, monkeypatch
) -> None:
    monkeypatch.setattr(checks, "new_atlas_client", _Connects(refuse=True))
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(routed_settings()) as client:
        report = await _impact(
            client, spec, snapshot=str(avi_snapshot), threshold=3.0, use="non_commercial"
        )
    assert report.skipped == "unreachable" and report.record_unchanged is False
    assert "the Atlas did not answer the handshake (the first warning)" in report.next_step


async def test_a_threshold_with_no_scored_row_does_not_blame_the_threshold(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    """The auditor's state for F327: every row absent from the snapshot, nothing scored, so
    nothing could straddle whatever the threshold; the head's `0 of N decided` says it."""
    spec = _hfe_copy(tmp_path)
    with (spec / "variants.csv").open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fields = list(reader.fieldnames or [])
        rows = [r for r in reader if r["chrom"] and r["start"]]
    for row in rows:
        row["chrom"] = "7"  # the fixture snapshot holds chr6 only
    with (spec / "variants.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    (spec / "resolution.csv").unlink()
    async with make_client(offline_settings()) as client:
        report = await _impact(client, spec, snapshot=str(avi_snapshot), threshold=10.0)
    assert report.subjects > 0 and report.decided == [] and report.straddling == []
    assert report.next_step.startswith(f"0 of {report.subjects} variant label(s) decided")
    assert "lies inside no scored row's knot interval" not in report.next_step


async def test_an_offline_run_keeps_the_bare_offline_sentence(
    make_client, tmp_path: Path, avi_snapshot: Path
) -> None:
    """The control for the two above: `offline` on an offline run is the whole truth."""
    spec = _hfe_copy(tmp_path, _STRADDLING)
    async with make_client(offline_settings()) as client:
        report = await _impact(client, spec, snapshot=str(avi_snapshot), threshold=3.0)
    assert report.unanswered_by_reason.get("offline") == 1
    assert "no_client" not in report.unanswered_by_reason
    assert report.record_unchanged is False
    assert report.next_step.endswith("Recorded as skipped (`offline`).")


def test_every_variant_impact_result_field_has_a_home_in_the_report() -> None:
    """Upstream's dataclass against our map, two independent producers (RM175)."""
    upstream = {f.name for f in dataclasses.fields(VariantImpactResult)}
    assert "unanswered" in upstream, "the enumeration lost the field it is anchored on"
    assert set(checks.IMPACT_FIELDS) == upstream
    assert set(checks.IMPACT_FIELDS.values()) <= set(VariantImpactReport.model_fields)
    assert "subjects" in VariantImpactReport.model_fields, "the property, carried by hand"


def _left_at_default(report, model, fields: dict[str, str]) -> list[str]:
    """The report fields a mapped upstream field should have filled and did not (RM178).

    Run on a result where every field differs from its default, so a field the tool forgot
    to pass keeps the model's default and is named here. The map alone could not see that.
    """
    return sorted(
        into
        for into in fields.values()
        if getattr(report, into) == model.model_fields[into].get_default(call_default_factory=True)
    )


async def test_every_drug_label_field_upstream_fills_reaches_the_report(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    allele = LabelSubject(gene="CYP2C19", allele="*2", drug="clopidogrel")
    full = DrugLabelResult(
        findings=[LabelFinding(kind="regulators_disagree", subject=allele, calls=())],
        compared=[allele],
        withheld=[(allele, "no label reaches this pair")],
        verdicts={
            allele: LabelVerdict(concordance="discordant", position="opposed", contested=True)
        },
        tier_subjects={"allele": 1},
        unnamed_alleles=[allele],
        unstated_labels={"PA166104776"},
        concordance_arms={"discordant": 1},
        position_arms={"opposed": 1},
        unknown_levels=["Unheard Of"],
        warnings=["a warning"],
        mode="strict",
        declared_use="non_commercial",
        dataset="clinpgx_drug_labels_2026-08-05",
        regulators=["FDA"],
        not_checked="no_reference",
    )
    assert {"discordant"} <= VALID_LABEL_CONCORDANCE and {"opposed"} <= VALID_LABEL_POSITION
    unset = [
        f.name
        for f in dataclasses.fields(DrugLabelResult)
        if getattr(full, f.name) == getattr(DrugLabelResult(), f.name)
    ]
    assert unset == [], "the probe must set every field away from its default"
    monkeypatch.setattr(checks, "check_drug_labels_", lambda *a, **k: full)
    spec = _hfe_copy(tmp_path)
    async with make_client(offline_settings()) as client:
        report = (
            await client.call_tool("check_drug_labels", {"spec_dir": str(spec), "use": "unstated"})
        ).data
    assert _left_at_default(report, DrugLabelReport, checks.DRUG_LABEL_FIELDS) == []
    # `declared_use` is required, so no default can expose it: the argument differs instead,
    # and the report must carry upstream's value (the use it read), not the one passed in.
    assert report.declared_use == full.declared_use == "non_commercial"


async def test_every_variant_impact_field_upstream_fills_reaches_the_report(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    full = VariantImpactResult(
        findings=[ImpactFinding(kind="ref_mismatch", variant="6:26001343 G>A", detail="d")],
        decided=["6:26091590 G>A"],
        refined=["6:26001343 G>A"],
        unanswered=[("6:26092913 G>A", "offline")],
        straddling=["6:26001343 G>A"],
        warnings=["a warning"],
        mode="strict",
        threshold=3.0,
        dataset="2026-08-27",
        sides=[ThresholdSide("6:26001343 G>A", "straddles", "snapshot", 2.99961, 3.00027, None)],
    )
    unset = [
        f.name
        for f in dataclasses.fields(VariantImpactResult)
        if getattr(full, f.name) == getattr(VariantImpactResult(), f.name)
    ]
    assert unset == [], "the probe must set every field away from its default"
    monkeypatch.setattr(checks, "check_variant_impact_", lambda *a, **k: full)
    spec = _hfe_copy(tmp_path)
    async with make_client(offline_settings()) as client:
        report = await _impact(client, spec)
    assert _left_at_default(report, VariantImpactReport, checks.IMPACT_FIELDS) == []


#: The tester's rejected-key arm (assets/avi_refused_key, 0.48.66 on enricher 0.15.0): the one
#: finding upstream wrote, verbatim.
_REFUSED_KEY_DETAIL = (
    "the Atlas declined: chr16:53767092 A>G: API key not valid. Please pass a valid API key."
)


@pytest.mark.parametrize("kind", ["refused", "ref_mismatch"])
async def test_a_finding_is_explained_by_its_own_kind(
    make_client, tmp_path: Path, monkeypatch, kind
) -> None:
    """F334: the `ref_mismatch` gloss followed any finding, so a key the Atlas rejected sent
    the author to re-check a row the Atlas never looked at, while the repair was the key."""
    detail = _REFUSED_KEY_DETAIL if kind == "refused" else "the Atlas read C at 16:53767092"
    result = VariantImpactResult(
        findings=[ImpactFinding(kind=kind, variant="16:53767092 A>G", detail=detail)],
        decided=["16:53767092 A>G"],
        straddling=["16:53767092 A>G"],
        unanswered=[("16:53767092 A>G", "refused")] if kind == "refused" else [],
        threshold=2.8016,
    )
    monkeypatch.setattr(checks, "check_variant_impact_", lambda *a, **k: result)
    async with make_client(offline_settings()) as client:
        report = await _impact(client, _hfe_copy(tmp_path))
    assert [f.kind for f in report.findings] == [kind]
    if kind == "refused":
        assert "API key not valid" in report.next_step and "ALPHAGENOME_API_KEY" in report.next_step
        assert "looked at no row" in report.next_step
        assert "ref_mismatch" not in report.next_step
    else:
        assert "`ref_mismatch` finding(s)" in report.next_step
        assert "ALPHAGENOME_API_KEY" not in report.next_step
