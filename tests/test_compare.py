"""Comparing two spec directories — the grains, and the four things it refuses.

`RM19`. Every case here is built from a **real reference example** rather than from
a synthetic table, because the design's decisions were measured on that corpus and a
test against invented rows would not reproduce them. `hfe_hemochromatosis` is 13
variant rows, 33 studies, a `sources.csv` under the deprecated spelling, and two
derived sidecars.

The cases that matter are the ones where the naive answer is wrong: a row reorder is
not a content change, a licence edit moves no `content_signature`, and a retyped
rsID is one row removed and one added rather than one changed.
"""

from __future__ import annotations

import csv
import io
import json
import shutil
from pathlib import Path

import just_dna_format.verification as upstream_verification
import pytest
from conftest import REFERENCE_EXAMPLES
from just_dna_compiler.compiler import authored_input_entries
from just_dna_compiler.hints import DERIVED_TABLE_MODELS
from just_dna_format.verification import read_verification

from just_module_creator import compare
from just_module_creator.compare import _window
from just_module_creator.tools.comparison import _compare
from just_module_creator.tools.refresh import ROSTER

REFERENCE = REFERENCE_EXAMPLES / "hfe_hemochromatosis"



@pytest.fixture
def pair(tmp_path: Path) -> tuple[Path, Path]:
    left, right = tmp_path / "a", tmp_path / "b"
    shutil.copytree(REFERENCE, left)
    shutil.copytree(REFERENCE, right)
    return left, right


def _rewrite(path: Path, mutate) -> None:
    rows = list(csv.DictReader(io.StringIO(path.read_text())))
    mutate(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
    path.write_text(buf.getvalue())


def _table(report, csv_name: str):
    return next(t for t in report.tables if t.csv == csv_name)


def test_moving_a_column_into_the_defaults_block_is_not_a_content_change(pair):
    """The `defaults:` fold, and the answer that contradicted itself without it.

    A `curator` written on every variant row and the same value declared once under
    `defaults:` are the same content: the compiler folds the block in before hashing, so
    `content_signature` agrees across the pair. Reading each CSV directly does not fold,
    and this report used to carry both answers at once — `content: same` beside thirteen
    rows changed on `curator` and `method`. A finding that contradicts the payload
    carrying it teaches a reader to discount findings, which is the cost worth a test.

    `compiler.spec_tables` (upstream 0.6.5) returns the folded rows, which is why this
    passes: nothing here reimplements the fold, and the private pieces it needs are not
    ours to reach for.
    """
    left, right = pair
    spec = right / "module_spec.yaml"
    text = spec.read_text()
    assert "defaults:" in text, "the fixture's defaults block is the subject of this test"
    _rewrite(
        right / "variants.csv",
        lambda rows: [
            row.update(curator="ai-module-creator", method="literature-review") for row in rows
        ],
    )
    spec.write_text(
        text.replace("defaults:\n  curator: ai-module-creator\n  method: literature-review\n", "")
    )

    report = _compare(left, right, 12, 2)
    assert report.content == "same"
    variants = _table(report, "variants.csv")
    assert not variants.changed, f"changed on: {[g.columns for g in variants.changed]}"
    assert variants.unchanged == variants.rows_left


def test_a_module_against_an_identical_copy_moves_nothing(pair):
    left, right = pair
    report = _compare(left, right, 12, 2)
    assert report.content == "same"
    assert report.frame.verdict == "same"
    variants = _table(report, "variants.csv")
    assert (variants.unchanged, variants.added, variants.removed) == (13, 0, 0)
    assert variants.changed == []
    assert all(d.verdict == "same" for d in report.derived)
    assert {"clin_sig_authority_calls.csv", "clin_sig_concordance.csv"} <= {
        d.csv for d in report.derived
    }, "F224: the two clin_sig tables are read, not skipped"
    assert len(report.checks) == 9, "every record of the reference's verification.json"
    assert all(c.verdict == "same" for c in report.checks)
    assert report.unknown == []


def test_the_deprecated_spelling_is_the_same_table(pair):
    """`sources.csv` and `licensing.csv` are one table with one model.

    Reporting them as two would say a file was removed and another added when nothing
    about the data moved.
    """
    left, right = pair
    with (left / "sources.csv").open(newline="") as handle:
        authored = len(list(csv.DictReader(handle)))
    assert authored > 1, "the fixture's licence table is empty: the copy moved"
    (right / "sources.csv").rename(right / "licensing.csv")
    report = _compare(left, right, 12, 2)
    licensing = _table(report, "licensing.csv")
    assert licensing.presence == "both"
    assert (licensing.spelling_left, licensing.spelling_right) == ("sources.csv", "licensing.csv")
    assert licensing.unchanged == authored


def test_a_licence_edit_moves_no_content_signature_and_says_so(pair):
    """The measured case behind `identity_scope`: an author watching the wrong hash
    concludes their edit was invisible."""
    left, right = pair
    _rewrite(right / "sources.csv", lambda rows: rows[0].update(notice="edited notice"))
    report = _compare(left, right, 12, 2)
    assert report.content == "same", "licensing is authored and outside content_signature"
    licensing = _table(report, "licensing.csv")
    assert licensing.identity_scope == "sources.signature"
    assert [(g.columns, g.rows) for g in licensing.changed] == [(["notice"], 1)]


def test_reordering_rows_is_not_a_content_change(pair):
    left, right = pair
    path = right / "variants.csv"
    lines = path.read_text().splitlines()
    path.write_text("\n".join([lines[0], *reversed(lines[1:])]) + "\n")
    report = _compare(left, right, 12, 2)
    assert report.content == "same"
    variants = _table(report, "variants.csv")
    assert (variants.unchanged, variants.added, variants.removed) == (13, 0, 0)


def test_rows_changing_in_one_column_are_one_group_not_many_lines(pair):
    left, right = pair
    _rewrite(
        right / "variants.csv",
        lambda rows: [r.update(conclusion=r["conclusion"] + " (reworded)") for r in rows[:5]],
    )
    report = _compare(left, right, 12, 2)
    variants = _table(report, "variants.csv")
    assert [(g.columns, g.rows) for g in variants.changed] == [(["conclusion"], 5)]
    assert variants.unchanged == 8
    assert report.content == "moved"


def test_a_second_changed_column_makes_a_second_group(pair):
    """Grouping is by the *set* of columns, so 'these five also moved X' stays legible."""
    left, right = pair

    def mutate(rows):
        for row in rows[:5]:
            row["conclusion"] += " (reworded)"
        for row in rows[:2]:
            row["gene"] = "HFE2"

    _rewrite(right / "variants.csv", mutate)
    variants = _table(_compare(left, right, 12, 2), "variants.csv")
    assert [(g.columns, g.rows) for g in variants.changed] == [
        (["conclusion"], 3),
        (["conclusion", "gene"], 2),
    ]


def test_a_retyped_key_is_one_removed_and_one_added_never_one_changed(pair):
    """Refusal 3. Pairing them would assert that two rows are the same row."""
    left, right = pair
    path = right / "variants.csv"
    path.write_text(path.read_text().replace("rs1800562", "rs1799945", 1))
    variants = _table(_compare(left, right, 12, 2), "variants.csv")
    assert (variants.added, variants.removed) == (1, 1)
    assert variants.changed == []


def test_a_different_declared_build_is_the_whole_answer(pair):
    """The row counts stay clean and mean nothing — the natural key is build-independent."""
    left, right = pair
    spec = right / "module_spec.yaml"
    spec.write_text(spec.read_text().replace("GRCh38", "GRCh37"))
    report = _compare(left, right, 12, 2)
    assert report.frame.verdict == "moved"
    assert "not comparable" in report.frame.note
    assert report.content == "moved", "the declared build is part of the content"
    assert _table(report, "variants.csv").unchanged == 13


def test_a_table_on_one_side_only_is_known_absent_rather_than_unknown(pair):
    left, right = pair
    (right / "gwas_effects.csv").unlink()
    report = _compare(left, right, 12, 2)
    gwas = next(d for d in report.derived if d.csv == "gwas_effects.csv")
    assert gwas.verdict == "unknown"
    assert any("left only" in u.reason for u in report.unknown)


def test_a_derived_sidecar_is_compared_on_facts_not_bytes(pair):
    """`fetched_at` is not a fact field, so re-stamping it moves the bytes and no signature."""
    left, right = pair
    path = right / "resolution.csv"
    rows = list(csv.DictReader(io.StringIO(path.read_text())))
    if "fetched_at" not in rows[0]:
        pytest.skip("this reference example records no fetched_at to re-stamp")
    _rewrite(path, lambda rs: [r.update(fetched_at="2026-08-20T00:00:00Z") for r in rs])
    resolution = next(d for d in _compare(left, right, 12, 2).derived if d.csv == "resolution.csv")
    assert resolution.verdict == "same"


def test_an_unreadable_table_is_unknown_and_never_a_diff(pair):
    left, right = pair
    (right / "variants.csv").write_text("rsid,genotype\nnot-an-rsid,??\n")
    report = _compare(left, right, 12, 2)
    variants = _table(report, "variants.csv")
    assert variants.presence == "unknown"
    assert (variants.unchanged, variants.added, variants.removed) == (None, None, None)
    assert any("could not be read" in u.reason for u in report.unknown)


def test_the_group_cap_says_what_it_left_out(pair):
    """A silent truncation reads as 'covered everything'."""
    left, right = pair

    extra = ["gene", "phenotype", "category"]

    def mutate(rows):
        # Grouping is by the *set* of columns, so a distinct set per row needs a
        # distinct second column — varying the value alone would make one group.
        for index, row in enumerate(rows):
            row["conclusion"] = f"{row['conclusion']} #{index}"
            row[extra[index % len(extra)]] = f"changed-{index}"

    _rewrite(right / "variants.csv", mutate)
    uncapped = _compare(left, right, 12, 2)
    # Three groups, not four: every row also gets a second column, so there is no
    # bare `[conclusion]` set left over.
    assert len(_table(uncapped, "variants.csv").changed) == 3
    assert not any("further group(s)" in u.reason for u in uncapped.unknown)

    capped = _compare(left, right, 2, 2)
    assert len(_table(capped, "variants.csv").changed) == 2
    dropped = next(u for u in capped.unknown if "further group(s)" in u.reason)
    assert "raise `max_groups`" in dropped.reason
    assert _table(capped, "variants.csv").unchanged == _table(uncapped, "variants.csv").unchanged


def test_metadata_reports_what_no_hash_records(pair):
    left, right = pair
    (right / "README.md").unlink()
    report = _compare(left, right, 12, 2)
    readme = next(m for m in report.metadata if m.what == "README.md")
    assert (readme.left, readme.right) == ("present", "absent")
    assert readme.in_hash is False
    assert report.content == "same", "the readme is outside every identity"


def test_a_build_edit_is_not_filed_as_something_no_hash_records(pair):
    """F272: `genome_build` is in the content hash, so `metadata[]` was the wrong place for it."""
    left, right = pair
    spec = right / "module_spec.yaml"
    text = spec.read_text()
    assert "genome_build: GRCh38" in text
    spec.write_text(text.replace("genome_build: GRCh38", "genome_build: GRCh37"))
    report = _compare(left, right, 12, 2)
    assert report.content == "moved"
    assert report.frame.verdict == "moved"
    assert [m.what for m in report.metadata] == []


# --------------------------------------------------------------------------- #
# The example window
# --------------------------------------------------------------------------- #
def test_an_example_shows_the_difference_rather_than_the_head():
    """Truncating from the start renders two long values that differ late as two
    identical strings — worse than showing nothing, because the reader concludes the
    row did not really change. Found by dogfooding the tool on a real conclusion."""
    base = "Two pathogenic HFE alleles - the genotype HFE-related haemochromatosis is defined by"
    left, right = _window(base, base + " (reworded)")
    assert left != right
    assert "reworded" in right


def test_short_values_are_shown_whole():
    assert _window("risk", "neutral") == ["risk", "neutral"]


# --------------------------------------------------------------------------- #
# F224: every derived table is read or named, and the check records are compared
# --------------------------------------------------------------------------- #
def test_every_derived_table_is_read_by_one_section() -> None:
    """Upstream's roster against ours: the refresh roster, the signed-only tables and the
    licence table's two spellings (compared as an authored table) cover it exactly."""
    assert "resolution.csv" in DERIVED_TABLE_MODELS, "the anchor: upstream's roster is read"
    ours = set(ROSTER) | set(compare.SIGNED_ONLY) | {"licensing.csv", "sources.csv"}
    assert ours == set(DERIVED_TABLE_MODELS)
    assert not set(ROSTER) & set(compare.SIGNED_ONLY), "one table, one reader"


def test_a_moved_authority_call_is_reported(pair):
    """F224: `clin_sig_authority_calls.csv` moved its ClinVar label and the report said
    nothing. A fact cell edited on one side now moves its recomputed signature."""
    left, right = pair
    _rewrite(
        right / "clin_sig_authority_calls.csv",
        lambda rs: rs[0].update(clin_sig="likely_pathogenic"),
    )
    report = _compare(left, right, 12, 2)
    calls = next(d for d in report.derived if d.csv == "clin_sig_authority_calls.csv")
    assert calls.verdict == "moved"
    assert calls.rows_left == calls.rows_right


def test_a_derived_table_no_section_reads_is_named_in_unknown(pair, monkeypatch):
    """The net under the roster: a table upstream names and nothing here reads is a line in
    `unknown[]`, never a silent skip under a note that promises `unknown[]` is complete."""
    left, right = pair
    monkeypatch.setattr(
        compare,
        "SIGNED_ONLY",
        {k: v for k, v in compare.SIGNED_ONLY.items() if k != "clin_sig_concordance.csv"},
    )
    report = _compare(left, right, 12, 2)
    assert "clin_sig_concordance.csv" not in {d.csv for d in report.derived}
    [line] = [u for u in report.unknown if u.subject == "clin_sig_concordance.csv"]
    assert "read by no section" in line.reason


@pytest.fixture
def cheap_proof_of_work(monkeypatch: pytest.MonkeyPatch) -> None:
    """`attest` mines at this difficulty and `attestation_failure` reads the constant at call
    time, so the two agree; the reference's own 20-bit attestation still passes."""
    monkeypatch.setattr(upstream_verification, "VERIFICATION_DIFFICULTY_BITS", 4)


def _reattest(spec: Path, **changes: dict) -> None:
    """Rewrite `spec`'s verification.json with records changed, bound to its own bytes."""
    path = spec / "verification.json"
    doc = read_verification(path)
    records = [r.model_copy(update=changes.get(r.check, {})) for r in doc.records]
    upstream_verification.write_verification(
        upstream_verification.attest(
            records,
            upstream_verification.module_binding(authored_input_entries(spec)),
            producer="just-dna-enricher 0.11.0",
            produced_at="2026-12-14T21:59:00Z",
            difficulty=4,
        ),
        path,
    )


def test_a_check_that_compared_nothing_on_one_side_is_moved(pair, cheap_proof_of_work):
    """F224, the tester's HFE pair: `placement_agreement` compared 10 placements on the
    original and 0 (`nothing_to_check`) after a re-enrich, and the report said
    `unknown: []`. A release string moving alone is not a move."""
    left, right = pair
    _reattest(
        right,
        placement_agreement={"subjects": 0, "skipped": "nothing_to_check"},
        reference_allele={"release": "GRCh38.p14 2026-12"},
    )
    report = _compare(left, right, 12, 2)
    by_check = {c.check: c for c in report.checks}
    placement = by_check["placement_agreement"]
    assert placement.verdict == "moved"
    assert (placement.left_subjects, placement.right_subjects) == (10, 0)
    assert placement.right_skipped == "nothing_to_check"
    assert by_check["reference_allele"].verdict == "same", "a release string is not compared"
    assert [c.check for c in report.checks if c.verdict != "same"] == ["placement_agreement"]


def test_a_checks_drafted_copies_are_shown_beside_its_counts_and_never_move_it(
    pair, cheap_proof_of_work
):
    """Format 0.13 (RM560): a record counts the rows it left out as copies of the release it
    compared with, outside `subjects`. Shown on each side, `null` kept apart from `0`; the
    verdict reads subjects, findings and skipped only, so it stays `same`."""
    left, right = pair
    _reattest(right, placement_agreement={"drafted_copies": 3})
    report = _compare(left, right, 12, 2)
    placement = {c.check: c for c in report.checks}["placement_agreement"]
    assert (placement.left_drafted_copies, placement.right_drafted_copies) == (None, 3)
    assert placement.verdict == "same"


def test_records_over_other_bytes_are_named_and_not_compared(pair):
    """F138's rule: a side whose attestation no longer binds its bytes describes another
    module, so none of its records is set against the other side's. F237: the usable
    side's records are still listed, each `unknown`, so an empty list cannot read as
    "the other side carries no checks"."""
    left, right = pair
    _rewrite(right / "variants.csv", lambda rs: rs[0].update(weight="0.5"))
    report = _compare(left, right, 12, 2)
    records = json.loads((left / "verification.json").read_text())["records"]
    left_checks = {r["check"] for r in records}
    assert left_checks  # the instrument: the left side holds records
    assert {c.check for c in report.checks} == left_checks
    assert {c.verdict for c in report.checks} == {"unknown"}
    assert all(c.right_subjects is None and c.left_subjects is not None for c in report.checks)
    [line] = [u for u in report.unknown if u.subject == "verification.json (right)"]
    assert "describe other bytes" in line.reason


def test_a_spec_that_does_not_load_is_compared_unfolded_and_says_so(pair):
    """RM748: `load_spec` is asked first, and a refusal is named rather than folded around.

    0.15's `content_signature` raises on such a spec while `spec_tables` still reads it under
    GRCh38 with nothing folded, so the row diff would speak for rows the signature never hashed.
    """
    left, right = pair
    spec = right / "module_spec.yaml"
    spec.write_text("unrecognised_top_level_key: 1\n" + spec.read_text())
    assert compare.spec_error(left) is None, "the untouched side must load"
    why = compare.spec_error(right)
    assert why, "the edited spec must be one load_spec refuses"

    report = _compare(left, right, 12, 2)
    subjects = {u.subject: u.reason for u in report.unknown}
    assert "module_spec.yaml (right)" in subjects and "module_spec.yaml (left)" not in subjects
    assert "without `defaults:` folded" in subjects["module_spec.yaml (right)"]
    assert "content_signature (right)" in subjects
    assert report.content != "same"
