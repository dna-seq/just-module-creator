"""The offline audit — `RM26`, the arithmetic two curation passes had to hand-write.

Every fixture below is a real row from a real module. The `effect_size` pairs are
verbatim from `big_five_personality_snps`, where a "beta" of 7.389 on a personality
trait is the Z-statistic of that row's own p-value to three decimals; the genuine
betas beside them are from the same table, order 0.02, and the rule must be silent
on those or it is worthless.

The property under test throughout is the three-state contract: a signal that could
not be computed is never folded into the ones that computed clean. That folding is
`F61`'s shape — a question that could not be put, presented as nothing to answer.
"""

from __future__ import annotations

import csv
import shutil
from pathlib import Path

import just_dna_format.verification as upstream_verification
import pytest
from conftest import REFERENCE_EXAMPLES
from fastmcp.exceptions import ToolError
from just_dna_compiler import draft
from just_dna_compiler.compiler import SpecError, authored_input_entries, load_spec
from just_dna_enricher.derivation_records import newest_rederive_release
from just_dna_format.manifest import VerificationRecord

from just_module_creator import audit

#: Verbatim from `big_five_personality_snps/studies.csv`. `1e-13` has a two-sided Z
#: of 7.441 and the row calls 7.389 a beta.
Z_ROWS = (
    ("rs1729951", "29255261", "1e-13", "-7.389"),
    ("rs10850137", "29942085", "1e-12", "-7.078"),
    ("rs2734837", "29500382", "1e-09", "-6.05"),
)
#: From the same table: per-allele betas of the order a personality GWAS reports.
REAL_BETAS = (
    ("rs10087341", "30643256", "7e-16", "0.020624"),
    ("rs10096511", "30643256", "9.999999999999999e-32", "0.021721"),
    ("rs10512249", "30643256", "4e-13", "0.01866"),
)

STUDIES_HEADER = "rsid,pmid,p_value,effect_size,effect_measure\n"


def _studies(spec: Path, rows, measure: str = "beta") -> None:
    (spec / "studies.csv").write_text(
        STUDIES_HEADER + "".join(f"{r},{p},{pv},{es},{measure}\n" for r, p, pv, es in rows)
    )


#: Lowered for the suite: `attest` mines a proof-of-work at this difficulty, and
#: `attestation_failure` reads the constant at call time, so the two agree.
_TEST_DIFFICULTY = 4


@pytest.fixture(autouse=True)
def _cheap_proof_of_work(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(upstream_verification, "VERIFICATION_DIFFICULTY_BITS", _TEST_DIFFICULTY)


def _verification(spec: Path, *records: dict) -> None:
    """A real attestation over the spec's bytes as they are now (F138).

    Before F138 this wrote a made-up `module_hash`, which the compiler reads as stale;
    the audit now reads it the same way, so every record here is bound for real.
    Write the authored files first: anything written after this makes it stale.
    """
    built = [
        VerificationRecord(
            check=r["check"],
            subjects=r.get("subjects", 0),
            findings=r.get("findings", 0),
            skipped=r.get("skipped"),
            detail=r.get("detail"),
            source=r.get("source", "clinvar"),
            release=None,
            checked_at="2026-08-21T18:05:15Z",
        )
        for r in records
    ]
    doc = upstream_verification.attest(
        built,
        upstream_verification.module_binding(authored_input_entries(spec)),
        producer="just-dna-enricher 0.6.6",
        produced_at="2026-08-21T18:08:39Z",
        difficulty=_TEST_DIFFICULTY,
    )
    upstream_verification.write_verification(doc, spec / "verification.json")


@pytest.fixture
def module(tmp_path: Path) -> Path:
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text(
        "schema_version: '0.6'\nmodule:\n  name: lactose_tolerance\n  version: 1.0.0\n"
    )
    return spec


# --------------------------------------------------------------------------- #
# The one thing here that is not generated, and its guard
# --------------------------------------------------------------------------- #
def test_every_column_the_audit_reads_is_a_live_field():
    """`RM10`'s lesson at a different address.

    The audit asks a question of specific cells, and no schema can say which cells a
    question is about — so these names are hardcoded and this is the guard that
    replaces a comment promising somebody checked once. `modifier_cn` sat in a
    hand-kept map naming a column upstream had deprecated for a whole release.
    """
    for column in audit.COLUMNS_READ:
        carriers = audit.tables_with(column)
        assert carriers, (
            f"{column!r} is read by name in audit.py and no authored model carries it any more; "
            "find where it went before changing this test"
        )


def test_which_tables_carry_a_column_is_generated_from_upstreams_roster():
    assert audit.tables_with("weight") == ("variants.csv",)
    assert set(audit.tables_with("clin_sig")) <= set(draft.DRAFTABLE)
    assert "variants.csv" in audit.tables_with("clin_sig")
    assert audit.tables_with("no_such_column_anywhere") == ()


# --------------------------------------------------------------------------- #
# `weighting:` — both directions, because both were measured
# --------------------------------------------------------------------------- #
def test_weights_with_no_declared_scale_is_a_decision(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion\n"
        "rs4988235,T/T,1.2,protective,Lactase persistent\n"
        "rs4988235,C/C,-0.4,risk,Lactase non-persistent\n"
    )
    signal = audit.weight_scale(module)
    assert signal.state == "decide"
    assert "2 of 2" in signal.headline


def test_an_empty_weight_column_with_no_declared_scale_is_the_SAME_decision(module: Path):
    """`weight` empty on every row of 190 and compiling green with `weights_rows: 190`.

    Nothing distinguishes "this author deliberately authors none" from "this author
    forgot", which is the whole reason the block exists.
    """
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion\n"
        "rs4988235,T/T,,protective,Lactase persistent\n"
        "rs4988235,C/C,,risk,Lactase non-persistent\n"
    )
    signal = audit.weight_scale(module)
    assert signal.state == "decide"
    assert "no weight is authored" in signal.headline


def test_a_declared_weighting_block_settles_it(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion\nrs4988235,T/T,1.2,protective,Lactase persistent\n"
    )
    (module / "module_spec.yaml").write_text(
        "schema_version: '0.6'\nmodule:\n  name: lactose_tolerance\n"
        "weighting:\n  scale: arbitrary -2..2\n  method: hand-assigned by effect direction\n"
    )
    assert audit.weight_scale(module).state == "clear"


def test_the_audit_reads_a_spec_upstreams_loader_refuses(module: Path):
    """Why `read_spec` parses the YAML itself now that a public loader exists (F67).

    Format answered `S74` with `compiler.load_spec`, which validates and raises on anything
    wrong. The audit's subject is the half-written or older spec, and it asks what the file
    *declares*, so it keeps its own parse. Two producers, both sides asserted: if upstream's
    loader ever accepts this spec, the reason above has moved and this fails.
    """
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion\nrs4988235,T/T,1.2,protective,Lactase persistent\n"
    )
    with pytest.raises(SpecError):
        load_spec(module / "module_spec.yaml")
    assert audit.weight_scale(module).state == "decide"


def test_a_weighting_block_with_every_field_blank_does_not_count_as_declared(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion\nrs4988235,T/T,1.2,protective,Lactase persistent\n"
    )
    (module / "module_spec.yaml").write_text(
        "schema_version: '0.6'\nmodule:\n  name: x\nweighting:\n  scale:\n  method:\n  note:\n"
    )
    assert audit.weight_scale(module).state == "decide"


def test_no_spec_yaml_is_not_computed_rather_than_clear(tmp_path: Path):
    spec = tmp_path / "bare"
    spec.mkdir()
    signal = audit.weight_scale(spec)
    assert signal.state == "not_computed"
    assert signal.why_not and "module_spec.yaml" in signal.why_not


# --------------------------------------------------------------------------- #
# `verification.json` — a check that compared nothing is not a check that passed
# --------------------------------------------------------------------------- #
def test_no_verification_file_at_all_is_a_decision(module: Path):
    signal = audit.checks_that_never_ran(module)
    assert signal.state == "decide"
    assert "no check has ever been recorded" in signal.headline


def test_a_record_over_zero_subjects_with_no_reason_is_the_one_that_looks_clean(module: Path):
    """The measured case: `clinical_significance`, subjects 0, skipped null, on eight modules."""
    _verification(
        module,
        {"check": "clinical_significance", "subjects": 0, "findings": 0},
        {"check": "gene_symbol_currency", "subjects": 22, "findings": 0, "detail": "all current"},
    )
    signal = audit.checks_that_never_ran(module)
    assert signal.state == "decide"
    assert "1 of them silently" in signal.headline
    assert any(
        "clinical_significance" in line and "gives no reason" in line for line in signal.detail
    )


def test_a_skip_is_reported_with_upstreams_own_reason_verbatim(module: Path):
    _verification(
        module,
        {"check": "reference_allele", "skipped": "offline", "detail": "no sequence access"},
        {"check": "gene_symbol_currency", "subjects": 22, "findings": 0},
    )
    signal = audit.checks_that_never_ran(module)
    assert signal.state == "decide"
    assert "none of them silently, 1 saying why" in signal.headline
    assert any("offline" in line for line in signal.detail)


def test_a_skip_that_names_the_rederive_flag_names_the_tool_that_does_it_here(module: Path):
    """F223: the tester's HFE copy, `placement_agreement` 0 after an authored edit and a
    re-enrich. The audit quoted "only under --rederive" and left the route to guess; here it
    is `refresh_sidecar` on `resolution.csv`. Upstream's detail string, verbatim (0.11.0)."""
    _verification(
        module,
        {
            "check": "placement_agreement",
            "skipped": "nothing_to_check",
            "detail": "no placement this run made was also placed by a witness asked about it, "
            "so none was compared — recorded rows are compared only under --rederive",
        },
        {"check": "gene_symbol_currency", "subjects": 22, "findings": 0},
    )
    signal = audit.checks_that_never_ran(module)
    assert signal.state == "decide"
    assert any("placement_agreement: did not run" in line for line in signal.detail)
    assert any("refresh_sidecar(sidecar='resolution.csv')" in line for line in signal.detail), (
        signal.detail
    )


def test_an_attestation_over_other_bytes_is_not_computed_rather_than_decided(module: Path):
    """F138: the compiler drops a stale attestation, so its records describe no module here.

    The tester's probe: validate and compile said stale while this signal reported "9 of
    13 recorded check(s) compared nothing" as a decision about the current rows.
    """
    _verification(module, {"check": "clinical_significance", "subjects": 0, "findings": 0})
    assert audit.checks_that_never_ran(module).state == "decide", "bound: the record is read"
    (module / "variants.csv").write_text("rsid,genotype,weight\nrs1801133,A/A,1\n")

    signal = audit.checks_that_never_ran(module)
    assert signal.state == "not_computed"
    assert signal.why_not is not None
    assert "does not describe these bytes" in signal.why_not
    assert "computed over different module bytes" in signal.why_not, "upstream's own reason"


def test_the_absent_roster_is_stated_rather_than_invented(module: Path):
    """We own no list of what should have run, and saying so beats guessing one."""
    _verification(module, {"check": "gene_symbol_currency", "subjects": 22, "findings": 0})
    signal = audit.checks_that_never_ran(module)
    assert signal.state == "clear"


def test_findings_counted_and_not_kept(module: Path):
    """52 across two modules, `detail: null`, no sidecar naming the rows. Upstream `S70`."""
    _verification(
        module,
        {"check": "clinical_significance", "subjects": 300, "findings": 20, "detail": None},
        {"check": "gene_symbol_currency", "subjects": 22, "findings": 0},
    )
    signal = audit.findings_without_detail(module)
    assert signal.state == "decide"
    assert "20 recorded finding(s)" in signal.headline


def test_a_finding_that_kept_its_detail_is_clear(module: Path):
    _verification(
        module,
        {"check": "clinical_significance", "subjects": 300, "findings": 2, "detail": "rs1, rs2"},
    )
    assert audit.findings_without_detail(module).state == "clear"


def test_no_verification_file_leaves_the_detail_signal_uncomputed(module: Path):
    signal = audit.findings_without_detail(module)
    assert signal.state == "not_computed"
    assert signal.why_not


# --------------------------------------------------------------------------- #
# `effect_size` against its own p-value
# --------------------------------------------------------------------------- #
def test_a_beta_that_is_the_z_of_its_own_p_value_is_reported(module: Path):
    _studies(module, Z_ROWS)
    signal = audit.effect_size_is_its_own_z(module)
    assert signal.state == "decide"
    assert "3 of 3" in signal.headline
    assert any("rs1729951" in line for line in signal.detail)


def test_real_per_allele_betas_are_left_alone(module: Path):
    """573 genuine betas in the corpus and none of them match. If this fires, the
    tolerance has been widened past usefulness."""
    _studies(module, REAL_BETAS)
    assert audit.effect_size_is_its_own_z(module).state == "clear"


def test_a_row_already_labelled_z_is_the_label_agreeing_with_the_number(module: Path):
    _studies(module, Z_ROWS, measure="Z")
    assert audit.effect_size_is_its_own_z(module).state == "clear"


def test_one_matching_row_is_a_coincidence_and_two_are_a_signal(module: Path):
    _studies(module, (Z_ROWS[0], *REAL_BETAS))
    assert audit.effect_size_is_its_own_z(module).state == "clear"
    _studies(module, (Z_ROWS[0], Z_ROWS[1], *REAL_BETAS))
    assert audit.effect_size_is_its_own_z(module).state == "decide"


def test_no_studies_table_leaves_the_arithmetic_uncomputed(module: Path):
    signal = audit.effect_size_is_its_own_z(module)
    assert signal.state == "not_computed"
    assert signal.why_not and "studies.csv" in signal.why_not


def test_a_p_value_outside_the_open_unit_interval_is_skipped_not_crashed(module: Path):
    _studies(module, (("rs1729951", "29255261", "0", "-7.389"), ("rs1", "1", "1.5", "2.0")))
    assert audit.effect_size_is_its_own_z(module).state == "not_computed"


# --------------------------------------------------------------------------- #
# Clinical claims, scoped by what the models say rather than by one table name
# --------------------------------------------------------------------------- #
def test_clinical_calls_with_no_studies_table_is_a_decision(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion,clin_sig\n"
        "rs1801133,T/T,-0.5,risk,Reduced MTHFR activity,risk_factor\n"
    )
    signal = audit.clinical_claims_without_studies(module)
    assert signal.state == "decide"
    assert "1 row(s)" in signal.headline


def test_clinical_calls_beside_a_studies_table_are_clear(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion,clin_sig\n"
        "rs1801133,T/T,-0.5,risk,Reduced MTHFR activity,risk_factor\n"
    )
    _studies(module, REAL_BETAS)
    assert audit.clinical_claims_without_studies(module).state == "clear"


def test_the_rule_is_not_scoped_to_variants_csv(module: Path):
    """A 1,482-row PGx module fell outside the old `variants.csv`-only wording.

    `diplotypes.csv` carries `clin_sig` too, per the models, so it is in scope
    without anybody adding it to a list.
    """
    assert "diplotypes.csv" in audit.tables_with("clin_sig")
    (module / "diplotypes.csv").write_text(
        "gene,diplotype,phenotype,clin_sig\nCYP2C19,*1/*2,Intermediate metabolizer,drug_response\n"
    )
    assert audit.clinical_claims_without_studies(module).state == "decide"


# --------------------------------------------------------------------------- #
# F98 — a directional claim is a clinical claim, whatever column it arrived in
# --------------------------------------------------------------------------- #
def test_a_directional_row_with_no_study_is_a_decision(module: Path):
    """The shape that fooled the `clin_sig` signal: a lean with no paper anywhere.

    Real rows from `apoe_locus_compound`, whose clinical role is assumed from an
    AlphaGenome expression prediction. No `clin_sig`, so the sibling signal clears.
    """
    (module / "variants.csv").write_text(
        "rsid,chrom,start,ref,alts,genotype,weight,state,conclusion,direction\n"
        ",19,44919171,A,T,A/T,0.15,protective,Predicted to lower APOC1,protective\n"
    )
    signal = audit.directional_claims_without_studies(module)
    assert signal.state == "decide"
    assert "1 of 1" in signal.headline
    # and the sibling really does stay quiet on the same bytes, which is the finding
    assert audit.clinical_claims_without_studies(module).state == "clear"


def test_a_directional_row_its_own_study_names_is_clear(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion,direction\n"
        "rs2075650,A/G,-0.4,risk,Modifies the e4 background,risk\n"
    )
    (module / "studies.csv").write_text(
        "rsid,pmid,conclusion\nrs2075650,36330582,Lowers the odds of surviving to 85+\n"
    )
    assert audit.directional_claims_without_studies(module).state == "clear"


def test_grounding_is_per_variant_rather_than_per_module(module: Path):
    """The sibling clears as soon as `studies.csv` has any row at all.

    A thousand-row module carrying one citation passes that. This asks whether THIS
    row's variant is the one cited, which is the question an author has to answer.
    """
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion,direction\n"
        "rs2075650,A/G,-0.4,risk,Cited,risk\n"
        "rs12721046,A/G,-0.4,risk,Not cited,risk\n"
    )
    (module / "studies.csv").write_text("rsid,pmid,conclusion\nrs2075650,36330582,Cited\n")
    signal = audit.directional_claims_without_studies(module)
    assert signal.state == "decide"
    assert "1 of 2" in signal.headline
    assert any("rs12721046" in line for line in signal.detail)


def test_a_contig_spelled_two_ways_is_one_variant(module: Path):
    """`mt_common_deletion` reported all three of its cited rows as uncited.

    Its variants say `chrM` and its studies say `MT`, and a hand-rolled
    `lstrip("chrCHR")` folds those to `M` and `MT`. Measured against the reference
    corpus before shipping, which is the only reason it was caught.
    """
    (module / "variants.csv").write_text(
        "chrom,start,ref,alts,genotype,weight,state,conclusion,direction\n"
        "chrM,8993,T,G,G,-0.8,risk,Real row from mt_common_deletion,risk\n"
    )
    (module / "studies.csv").write_text("chrom,start,pmid,conclusion\nMT,8993,10930357,Cited\n")
    assert audit.directional_claims_without_studies(module).state == "clear"


def test_a_symbolic_allele_is_set_aside_and_counted_not_cleared(module: Path):
    """A CNV spans an interval; a study cites a point beside it.

    `cyp2d6_structural`'s CNV sits 99 bp from the coordinate its study names, so a
    point join calls a cited row uncited. Setting those aside is right; dropping them
    silently would be a row the signal could not assess presented as one it cleared.
    """
    (module / "variants.csv").write_text(
        "chrom,start,alts,genotype,weight,state,conclusion,direction\n"
        "22,42126499,<CNV:TR:30>,<CNV:TR:30>,-0.5,risk,Real row from cyp2d6_structural,risk\n"
    )
    signal = audit.directional_claims_without_studies(module)
    assert signal.state == "not_computed"
    assert "symbolic allele" in (signal.why_not or "")


def test_unknown_and_contested_are_not_leans_that_need_a_paper(module: Path):
    """Both are honest non-claims — an absence and a recorded disagreement."""
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion,direction\n"
        "rs429358,T/C,,neutral,No direction asserted,unknown\n"
        "rs7412,C/T,,neutral,Sources disagree,contested\n"
    )
    assert audit.directional_claims_without_studies(module).state == "clear"


_DIPLOTYPES = (
    "gene,haplotype_a,haplotype_b,phenotype,direction,conclusion\n"
    "CYP2C19,*2,*2,Poor Metabolizer,risk,Reduced clopidogrel activation\n"
    "CYP2C19,*1,*2,Intermediate Metabolizer,risk,Reduced clopidogrel activation\n"
    "CYP2C19,*1,*1,Normal Metabolizer,neutral,Typical activation\n"
)


def test_leaning_diplotypes_with_no_study_are_a_decision_not_a_skip(module: Path):
    """F138: a diplotype module was always `not_computed`, read only through variants.csv."""
    (module / "diplotypes.csv").write_text(_DIPLOTYPES)
    signal = audit.directional_claims_without_studies(module)
    assert signal.state == "decide"
    assert signal.headline.startswith("2 leaning diplotypes.csv row(s) read module-level only")
    assert "with no studies.csv row behind them" in signal.headline
    assert any("variants.csv is not here" in line for line in signal.detail)


def test_leaning_diplotypes_beside_studies_clear_module_level(module: Path):
    (module / "diplotypes.csv").write_text(_DIPLOTYPES)
    _studies(module, REAL_BETAS)
    signal = audit.directional_claims_without_studies(module)
    assert signal.state == "clear"
    assert "module-level only" in signal.headline
    assert "beside a studies.csv with rows" in signal.headline


def test_a_variant_verdict_carries_the_diplotype_clause(module: Path):
    (module / "diplotypes.csv").write_text(_DIPLOTYPES)
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion\nrs4244285,A/A,-1,risk,Poor metabolizer\n"
    )
    signal = audit.directional_claims_without_studies(module)
    assert signal.state == "decide", "the variant row is uncited, which is the verdict"
    assert "1 of 1 joinable variants.csv row(s)" in signal.headline
    assert "2 leaning diplotypes.csv row(s)" in signal.headline


_RESOLUTION = (
    "variant_key,rsid,chrom,start,ref,alts,genome_build,locus_index,source,status\n"
    "rs1801133,rs1801133,1,11796321,G,A,GRCh38,0,ensembl,resolved\n"
    "rs1801131,rs1801131,1,11794419,T,G,GRCh38,0,ensembl,resolved\n"
    "rs1801394,rs1801394,5,7870860,A,G,GRCh38,0,ensembl,resolved\n"
)


def test_a_resolution_row_for_a_dropped_variant_is_a_decision(module: Path):
    """F137, the tester's probe: rs1801394 (MTRR) dropped from the tables, kept in resolution."""
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion\n"
        "rs1801133,A/A,1,risk,Reduced MTHFR activity\n"
        "rs1801131,G/G,0.5,risk,Mildly reduced MTHFR activity\n"
    )
    (module / "resolution.csv").write_text(_RESOLUTION)
    signal = audit.sidecar_rows_nothing_authors(module)
    assert signal.state == "decide"
    assert signal.headline == "1 derived row(s) name a variant no authored table names"
    assert signal.detail[0] == "resolution.csv: rs1801394"


def test_every_resolved_variant_authored_is_clear(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight\nrs1801133,A/A,1\nrs1801131,G/G,0.5\nrs1801394,G/G,0.2\n"
    )
    (module / "resolution.csv").write_text(_RESOLUTION)
    assert audit.sidecar_rows_nothing_authors(module).state == "clear"


def test_the_atlas_window_is_not_read_as_leftovers(module: Path):
    """`expression_effects.csv` answers for every variant in the window, by design."""
    (module / "variants.csv").write_text("rsid,genotype,weight\nrs1421085,C/C,1\n")
    (module / "expression_effects.csv").write_text(
        "variant_key,rsid,chrom,start,ref,alt,gene\nk1,,16,53767042,T,C,IRX3\n"
    )
    signal = audit.sidecar_rows_nothing_authors(module)
    assert signal.state == "clear"
    assert "no variant-keyed derived sidecar" in signal.headline


def test_no_variants_table_is_not_computed_rather_than_clear(module: Path):
    signal = audit.directional_claims_without_studies(module)
    assert signal.state == "not_computed"
    assert "variants.csv" in (signal.why_not or "")


# --------------------------------------------------------------------------- #
# Fill counts, and the shape of the whole report
# --------------------------------------------------------------------------- #
def test_fill_counts_every_column_of_every_authored_table_present(module: Path):
    (module / "variants.csv").write_text(
        "rsid,genotype,weight,category\nrs4988235,T/T,1.2,\nrs4988235,C/C,,\n"
    )
    fills = {(f.csv, f.column): f for f in audit.column_fill(module)}
    assert fills[("variants.csv", "rsid")].filled == 2
    assert fills[("variants.csv", "weight")].filled == 1
    assert fills[("variants.csv", "category")].filled == 0, (
        "five of six curated modules had this empty on every row and nothing said so"
    )
    assert all(f.rows == 2 for f in fills.values())


def test_a_signal_that_could_not_be_computed_is_never_folded_into_the_clear_ones(tmp_path: Path):
    """`F61`'s shape, asserted directly: silence and a question nobody could put."""
    spec = tmp_path / "empty"
    spec.mkdir()
    decisions, clear, blocked = audit.run(spec)
    assert blocked, "an empty directory computes almost nothing and must say so"
    assert all(s.why_not for s in blocked)
    assert all(not s.why_not for s in clear + decisions)
    # `derivations_changed_since` takes the release argument, so it is not in SIGNALS.
    assert len(decisions) + len(clear) + len(blocked) == len(audit.SIGNALS) + 1


# --------------------------------------------------------------------------- #
# Through the tool
# --------------------------------------------------------------------------- #
async def test_audit_module_is_in_the_default_tier_and_reports_the_three_states(
    client, spec_dir: Path
):
    (spec_dir / "variants.csv").write_text(
        "rsid,genotype,weight,state,conclusion,clin_sig\n"
        "rs1801133,T/T,-0.5,risk,Reduced MTHFR activity,risk_factor\n"
    )
    out = await client.call_tool("audit_module", {"spec_dir": str(spec_dir)})
    assert out.data.spec_dir == str(spec_dir)
    assert "weight_scale" in {s.name for s in out.data.decisions}
    # The fixture ships a `studies.csv`, so the clinical-claim signal computes and
    # finds nothing — it belongs in `clear`, and asserting that is the point: the
    # three lists must be a partition, not three ways of saying "look at this".
    assert "clinical_claims_without_studies" in {s.name for s in out.data.clear}
    assert all(s.state == "decide" for s in out.data.decisions)
    assert all(s.why_not for s in out.data.not_computed)
    assert any(f.csv == "variants.csv" for f in out.data.fill)


async def test_fill_false_drops_the_counts_and_nothing_else(client, spec_dir: Path):
    (spec_dir / "variants.csv").write_text("rsid,genotype,weight\nrs1801133,T/T,-0.5\n")
    with_fill = await client.call_tool("audit_module", {"spec_dir": str(spec_dir)})
    without = await client.call_tool("audit_module", {"spec_dir": str(spec_dir), "fill": False})
    assert with_fill.data.fill and without.data.fill == []
    assert [s.name for s in with_fill.data.decisions] == [s.name for s in without.data.decisions]


# --------------------------------------------------------------------------- #
# Which derived tables a later enricher derives differently (upstream RM399/RM441)
# --------------------------------------------------------------------------- #
# The 0.9.0 -> 0.10.0 answers are upstream's documented ones (just-dna-format CONSUMING.md):
# sources.csv and literature.csv True, gene_validity.csv and resolution.csv False. The installed
# release is pinned so a later enricher patch does not move these spans.
def _derived(spec: Path, *tables: str) -> Path:
    spec.mkdir()
    for table in tables:
        (spec / table).write_text("source\n", encoding="utf-8")
    return spec


@pytest.fixture
def on_0_10(monkeypatch) -> None:
    monkeypatch.setattr(audit, "version", lambda _name: "0.10.0")


def test_a_table_a_later_enricher_derives_differently_is_a_decision(tmp_path: Path, on_0_10):
    spec = _derived(tmp_path / "m", "literature.csv", "resolution.csv", "gene_validity.csv")
    signal = audit.derivations_changed_since(spec, "0.9.0")
    assert signal.state == "decide"
    assert "literature.csv: 0.10.0 derivation_corrected, RM471" in signal.detail
    named = {line.split(":", 1)[0] for line in signal.detail if ": " in line}
    assert "resolution.csv" not in named and "gene_validity.csv" not in named


def test_the_licence_table_says_refresh_sidecar_cannot_rederive_it(tmp_path: Path, on_0_10):
    spec = _derived(tmp_path / "m", "sources.csv")
    signal = audit.derivations_changed_since(spec, "just-dna-enricher 0.9.0")
    assert signal.state == "decide"
    assert "sources.csv: 0.10.0 derivation_corrected, RM350" in signal.detail
    assert any("refresh_sidecar cannot re-derive it" in line for line in signal.detail)


def test_the_licence_table_is_named_as_the_file_on_disk(tmp_path: Path, on_0_10):
    """F187 (tester 4658fc5): on `assets/shox_par`'s sidecars the audit named `sources.csv`, the
    canonical key upstream's records use, in a module whose file is `licensing.csv`."""
    spec = _derived(tmp_path / "m", "licensing.csv")
    signal = audit.derivations_changed_since(spec, "0.9.0")
    assert signal.state == "decide"
    assert "licensing.csv: 0.10.0 derivation_corrected, RM350" in signal.detail
    assert any(
        line.startswith("licensing.csv is written a row at a time") for line in signal.detail
    )
    assert not any("sources.csv" in line for line in signal.detail)
    bare = audit.derivations_changed_since(spec, None)
    # The newest change comes from upstream's records as installed (their key is `sources.csv`), so
    # a release that re-derives the table again moves it without moving this test.
    newest = newest_rederive_release("sources.csv")
    assert newest is not None
    assert (
        bare.why_not
        and (
            f"licensing.csv: newest enricher release that changed it or has no record to say "
            f"otherwise, {newest}"
        )
        in bare.why_not
    )
    assert "sources.csv" not in bare.why_not


def test_nothing_declared_since_is_clear(tmp_path: Path, on_0_10):
    spec = _derived(tmp_path / "m", "resolution.csv", "gene_validity.csv")
    assert audit.derivations_changed_since(spec, "0.9.0").state == "clear"


def test_a_span_over_an_unrecorded_release_cannot_say(tmp_path: Path, on_0_10):
    """0.8.8 has no record (RM445 depended on each host's cache), so a table nothing declared
    changed since stays unknown across it rather than reading as unchanged."""
    spec = _derived(tmp_path / "m", "gene_validity.csv")
    signal = audit.derivations_changed_since(spec, "0.8.7")
    assert signal.state == "not_computed"
    assert signal.why_not and "0.8.8" in signal.why_not


def test_an_unrecorded_release_stays_beside_a_known_change(tmp_path: Path, on_0_10):
    """F208: from 0.8.3, gwas_effects.csv changed in 0.8.4 and 0.8.8 has no record.

    The verdict is `decide` either way; what was lost is that 0.8.8 may also have moved it.
    """
    spec = _derived(tmp_path / "m", "gwas_effects.csv")
    signal = audit.derivations_changed_since(spec, "0.8.3")
    assert signal.state == "decide"
    assert "gwas_effects.csv: 0.8.4 derivation_corrected, RM428" in signal.detail
    assert any(
        line.startswith("gwas_effects.csv: also enricher 0.8.8 has no derivation record")
        for line in signal.detail
    ), signal.detail


def test_without_the_release_it_is_not_computed_and_names_each_tables_newest_change(
    tmp_path: Path, on_0_10
):
    spec = _derived(tmp_path / "m", "literature.csv")
    signal = audit.derivations_changed_since(spec, None)
    assert signal.state == "not_computed"
    newest = newest_rederive_release("literature.csv")
    assert newest is not None
    assert (
        signal.why_not
        and (
            f"literature.csv: newest enricher release that changed it or has no record to say "
            f"otherwise, {newest}"
        )
        in signal.why_not
    )
    assert "last changed by" not in signal.why_not, "F208: a release with no record is no change"
    assert "enriched_with" in signal.why_not


async def test_a_malformed_release_is_refused_by_the_tool(client, spec_dir: Path):
    with pytest.raises(ToolError, match="enriched_with"):
        await client.call_tool(
            "audit_module", {"spec_dir": str(spec_dir), "enriched_with": "last tuesday"}
        )


# --------------------------------------------------------------------------- #
# RM155 (issue #9): a haplotype site with no reference base
# --------------------------------------------------------------------------- #
def _cyp2c19(tmp_path: Path) -> Path:
    spec = tmp_path / "cyp2c19"
    shutil.copytree(REFERENCE_EXAMPLES / "cyp2c19_star_alleles", spec)
    return spec


def _rewrite(path: Path, change) -> None:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = [change(row) or row for row in reader]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _blank_ref(rsid: str):
    def change(row):
        if row["variant_key"] == rsid:
            row["ref"] = row["alts"] = ""

    return change


def _haplotypes_not_listing(spec: Path, rsid: str) -> set[str]:
    """Independent of the audit: every defined haplotype, less those with a row at the rsID."""
    with (spec / "haplotypes.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return {r["haplotype_name"] for r in rows} - {
        r["haplotype_name"] for r in rows if r["rsid"] == rsid
    }


def test_a_module_whose_every_haplotype_site_has_a_ref_is_clear(tmp_path: Path):
    signal = audit.haplotype_sites_without_ref(_cyp2c19(tmp_path))
    assert signal.state == "clear", signal
    assert "resolution.csv" in signal.headline, "a clear says what it read"
    assert "compiler's join" in signal.headline, "and the road it did not read"


def test_a_site_with_an_empty_ref_names_the_haplotypes_it_leaves_unplaceable(tmp_path: Path):
    spec = _cyp2c19(tmp_path)
    _rewrite(spec / "resolution.csv", _blank_ref("rs4244285"))
    stuck = _haplotypes_not_listing(spec, "rs4244285")
    assert "*1" in stuck and "*2" not in stuck, "the instrument: *2 defines rs4244285"
    signal = audit.haplotype_sites_without_ref(spec)
    assert signal.state == "decide"
    assert signal.headline.startswith(
        f"1 haplotype site(s) carry no reference base, so {len(stuck)}"
    )
    gene = signal.detail[0]
    assert gene.startswith("CYP2C19: 1 of ")
    assert "recorded in resolution.csv with an empty ref: rs4244285" in gene
    assert f"{len(stuck)} of {len(stuck) + 2} defined haplotype(s)" in gene, "*2 and *38 list it"
    assert signal.detail[-len(audit.NO_REF_GUIDANCE) :] == list(audit.NO_REF_GUIDANCE)


def test_an_authored_ref_in_haplotypes_csv_covers_the_site(tmp_path: Path):
    spec = _cyp2c19(tmp_path)
    _rewrite(spec / "resolution.csv", _blank_ref("rs4244285"))
    with (spec / "haplotypes.csv").open(encoding="utf-8", newline="") as handle:
        fields = list(csv.DictReader(handle).fieldnames or [])
    assert "ref" not in fields, "the fixture authors no ref, so this test adds the column"

    def add_ref(row):
        row["ref"] = "G" if row["rsid"] == "rs4244285" else ""

    with (spec / "haplotypes.csv").open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    with (spec / "haplotypes.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[*fields, "ref"])
        writer.writeheader()
        for row in rows:
            add_ref(row)
            writer.writerow(row)
    assert audit.haplotype_sites_without_ref(spec).state == "clear"


def test_a_coordinate_site_resolution_found_an_rsid_for_is_matched_by_its_key(tmp_path: Path):
    """Issue #9's shape: the site is authored by coordinate, and resolution.csv keeps the
    coordinate as `variant_key` while filling an rsID beside an empty ref."""
    spec = _cyp2c19(tmp_path)

    def to_coordinate(row):
        if row["rsid"] == "rs4244285":
            row["rsid"] = ""
            row["chrom"] = "10"

    def add_chrom(row):
        row.setdefault("chrom", "")

    with (spec / "haplotypes.csv").open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = list(reader.fieldnames or [])
        rows = list(reader)
    with (spec / "haplotypes.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=[*fields, "chrom"])
        writer.writeheader()
        for row in rows:
            add_chrom(row)
            to_coordinate(row)
            writer.writerow(row)

    def as_coordinate_key(row):
        if row["variant_key"] == "rs4244285":
            row["variant_key"] = "10:94781859"
            row["ref"] = row["alts"] = ""

    _rewrite(spec / "resolution.csv", as_coordinate_key)
    signal = audit.haplotype_sites_without_ref(spec)
    assert signal.state == "decide"
    assert "recorded in resolution.csv with an empty ref: 10:94781859" in signal.detail[0]
    assert "no resolution.csv row at all" not in signal.detail[0]


def test_a_site_resolution_has_no_row_for_is_named_as_unpriced(tmp_path: Path):
    spec = _cyp2c19(tmp_path)
    with (spec / "resolution.csv").open(encoding="utf-8", newline="") as handle:
        rows = [r for r in csv.DictReader(handle) if r["variant_key"] != "rs4244285"]
        assert len(rows) >= 30, "the instrument: the fixture's other rows are still there"
    with (spec / "resolution.csv").open(encoding="utf-8", newline="") as handle:
        fields = list(csv.DictReader(handle).fieldnames or [])
    with (spec / "resolution.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    signal = audit.haplotype_sites_without_ref(spec)
    assert signal.state == "decide"
    assert "1 with no resolution.csv row at all: rs4244285" in signal.detail[0]


def test_without_resolution_csv_it_is_not_computed(tmp_path: Path):
    spec = _cyp2c19(tmp_path)
    (spec / "resolution.csv").unlink()
    signal = audit.haplotype_sites_without_ref(spec)
    assert signal.state == "not_computed"
    assert signal.why_not and "enrich_module" in signal.why_not


def test_issue_9s_cyp2c9_sites_are_each_named(tmp_path: Path):
    """The committed case (`assets/cyp2c9_null_ref_sites`), as the enricher left it: the
    expected keys are read off `resolution.csv` here, not from the audit."""
    spec = tmp_path / "cyp2c9"
    shutil.copytree(REFERENCE_EXAMPLES.parent / "cyp2c9_null_ref_sites", spec)
    with (spec / "resolution.csv").open(encoding="utf-8", newline="") as handle:
        empty = {r["variant_key"] for r in csv.DictReader(handle) if not r["ref"]}
    assert len(empty) == 10, "the instrument: the run left ten rows with no base"
    signal = audit.haplotype_sites_without_ref(spec)
    assert signal.state == "decide"
    assert signal.headline.startswith("10 haplotype site(s) carry no reference base")
    gene = signal.detail[0]
    assert gene.startswith("CYP2C9: 10 of 88 site(s) carry no ref")
    assert "of 2850 distinct diplotype pair(s) name one" in gene
    assert "no resolution.csv row at all" not in gene


SHIFTED_INDEL = REFERENCE_EXAMPLES.parent / "clinvar_shifted_indel_miss"


def _indel_probe(tmp_path: Path, which: str) -> Path:
    """The CFTR F508del probe (F198): the spec and the resolution.csv its enrich wrote."""
    spec = tmp_path / which
    shutil.copytree(SHIFTED_INDEL / which, spec, ignore=shutil.ignore_patterns("observed"))
    shutil.copy(SHIFTED_INDEL / which / "observed" / "resolution.csv", spec / "resolution.csv")
    return spec


def test_an_indel_spelled_right_of_its_leftmost_position_is_a_decision(tmp_path: Path):
    signal = audit.indels_not_left_aligned(_indel_probe(tmp_path, "shifted"))
    assert signal.state == "decide", signal
    assert signal.headline.startswith("1 of 1 indel(s)"), signal.headline
    assert "7:117559591:TCTT:T" in signal.detail[0]


def test_the_same_allele_written_left_aligned_is_clear(tmp_path: Path):
    signal = audit.indels_not_left_aligned(_indel_probe(tmp_path, "left_aligned"))
    assert signal.state == "clear", signal
    assert "1 indel(s)" in signal.headline


def test_an_indel_with_no_verdict_is_unknown_never_aligned(tmp_path: Path):
    spec = _indel_probe(tmp_path, "left_aligned")
    _rewrite(spec / "resolution.csv", lambda row: {**row, "left_aligned": ""})
    signal = audit.indels_not_left_aligned(spec)
    assert signal.state == "not_computed", signal
    assert "unknown" in (signal.why_not or "")


def test_a_table_from_before_the_verdict_is_out_of_date_not_unread(tmp_path: Path):
    """F331: a resolution.csv with no left_aligned column predates format RM270. It was told
    "the enricher read no reference", sending the author to a cache that was never the cause."""
    spec = _indel_probe(tmp_path, "left_aligned")
    path = spec / "resolution.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = [f for f in reader.fieldnames or [] if f != "left_aligned"]
        rows = list(reader)
    assert len(fields) < len(reader.fieldnames or []), "the instrument: the column was there"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    signal = audit.indels_not_left_aligned(spec)
    assert signal.state == "not_computed", signal
    why = signal.why_not or ""
    assert "written before" in why and "RM270" in why and "enrich_module" in why
    assert "read no reference" not in why


def test_no_resolution_yet_is_not_computed_for_the_indel_signal(tmp_path: Path):
    spec = _indel_probe(tmp_path, "shifted")
    (spec / "resolution.csv").unlink()
    assert audit.indels_not_left_aligned(spec).state == "not_computed"


async def test_the_description_names_every_signal_the_audit_runs(client):
    """F286: the description counted five questions while the audit ran nine. Two producers:
    the tool listing a host reads, and the signals `run` computes."""
    tools = {t.name: t for t in await client.list_tools()}
    description = tools["audit_module"].description or ""
    assert "`weight_scale`" in description, "the instrument: the oldest signal is named"
    names = [s.__name__ for s in audit.SIGNALS] + [audit.derivations_changed_since.__name__]
    assert len(names) >= 8, "a floor under the roster"
    missing = [n for n in names if f"`{n}`" not in description]
    assert not missing, f"audit_module's description does not name {missing}"
