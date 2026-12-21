"""The essentials tier: schema discovery, scaffolding, linting.

These assert *behaviour we promise*, not upstream's schema. Where a test does
name a column or a vocabulary member it is because our tool contract mentions it
(the "rsid or chrom+start" identity rule, the sorted-genotype error), never
because we are re-testing just-dna-format.
"""

from __future__ import annotations

import json
import shutil
from importlib import metadata
from pathlib import Path

import pytest
from conftest import KNOWN_REGISTRY_LAG, REFERENCE_EXAMPLES, registry_lag
from just_dna_enricher import concordance

from just_module_creator.tools import authoring as authoring_tools
from just_module_creator.tools import refresh as refresh_tools

# The versions the stamp must report, computed here rather than pasted. A literal
# would be the very defect these tests guard: a version written down once agrees
# with itself forever, including inside a process serving a stale toolchain.
FORMAT_VERSION = metadata.version("just-dna-format")
COMPILER_VERSION = metadata.version("just-dna-compiler")


async def test_list_tables_covers_every_draftable_kind(client):
    from just_dna_compiler import draft

    result = await client.call_tool("list_tables", {})
    listed = {t.csv for t in result.data.tables}
    assert listed == set(draft.DRAFTABLE)
    # Every kind gets a subject and a key, so "which table?" is answerable here.
    # Truthiness alone is not enough: `_SUBJECTS.get` falls back to a placeholder,
    # so a kind upstream adds would satisfy `all(t.subject)` while telling an author
    # nothing. sources.csv arrived exactly that way in 0.5.4 and this assertion did
    # not notice. Name the placeholders instead.
    unanswered = [
        t.csv
        for t in result.data.tables
        if "see describe_table" in t.subject or "see describe_table" in t.keyed_on
    ]
    assert not unanswered, f"no subject/key for: {unanswered}"


async def test_sources_csv_is_a_table_kind_not_a_sidecar(client):
    """0.5.4 made sources.csv draftable; it must not be described as both.

    It is the one fact sidecar a human writes and the only table the compile
    licence gate reads, so listing it under `sidecars` ("do not hand-author")
    while also listing it as a table told an author two opposite things.
    """
    result = await client.call_tool("list_tables", {})
    assert "sources.csv" in {t.csv for t in result.data.tables}
    assert "sources.csv" not in result.data.sidecars
    # And it is answerable through the same surface as any other kind.
    described = await client.call_tool("describe_table", {"csv_name": "sources.csv"})
    assert {c["name"] for c in described.data.columns} >= {"source", "layer"}
    req = await client.call_tool("table_requirements", {"csv_name": "sources.csv"})
    assert set(req.data.always) == {"source", "layer"}


async def test_list_tables_states_the_companion_rule(client):
    result = await client.call_tool("list_tables", {})
    by_name = {t.csv: t for t in result.data.tables}
    assert by_name["variants.csv"].companions == ["studies.csv"]
    assert by_name["studies.csv"].companions == ["variants.csv"]
    # A PGx module carries no variants.csv; nothing may imply otherwise.
    assert by_name["pharm_variants.csv"].companions == []


async def test_sidecars_are_listed_as_not_hand_authored(client):
    result = await client.call_tool("list_tables", {})
    assert "resolution.csv" in result.data.sidecars
    assert "resolution.csv" not in {t.csv for t in result.data.tables}


async def test_table_requirements_reports_all_three_shapes(client):
    result = await client.call_tool("table_requirements", {"csv_name": "variants.csv"})
    data = result.data
    assert set(data.always) == {"genotype", "state", "conclusion"}
    # The identity rule no per-field flag can express.
    assert data.any_of == [["rsid"], ["chrom", "start"]]
    assert isinstance(data.defaulted, dict)


async def test_kind_argument_accepts_a_bare_name(client):
    bare = await client.call_tool("table_requirements", {"csv_name": "variants"})
    full = await client.call_tool("table_requirements", {"csv_name": "variants.csv"})
    assert bare.data.always == full.data.always


async def test_unknown_kind_lists_the_valid_ones(client):
    from fastmcp.exceptions import ToolError

    with pytest.raises(ToolError, match="variants.csv"):
        await client.call_tool("describe_table", {"csv_name": "nonsense.csv"})


async def test_describe_table_flags_redundancy_bearing_columns(client):
    result = await client.call_tool("describe_table", {"csv_name": "variants.csv"})
    # These are the cells a later check compares against a source. If upstream
    # ever stops marking them, our "report, never repair" promise is hollow.
    assert result.data.redundancy_bearing
    assert "chrom" in result.data.redundancy_bearing
    # variants.csv holds no attestation cell, so the stronger list stays empty
    # rather than echoing the redundancy map.
    assert result.data.attestation_bearing == []


async def test_describe_table_separates_attestation_from_redundancy(client):
    """The provenance cells carry BOTH reasons, and the sharper one must survive.

    `provenance_quote` is redundancy-bearing (compared against the fulltext) and
    attestation-bearing (it asserts a curator read the passage). Reporting only the
    first would let a caller conclude that a fetched quote is merely an unverifiable
    cell rather than a false claim of provenance.
    """
    result = await client.call_tool("describe_table", {"csv_name": "studies.csv"})
    assert set(result.data.attestation_bearing) == {"provenance_quote", "provenance_regex"}
    # Subset, never an alternative to it.
    assert set(result.data.attestation_bearing) <= set(result.data.redundancy_bearing)


async def test_attestation_bearing_is_narrowed_to_the_table(client):
    """A table without the provenance columns must not be told to hand-author them."""
    result = await client.call_tool("describe_table", {"csv_name": "sources.csv"})
    columns = {c["name"] for c in result.data.columns}
    assert not set(result.data.attestation_bearing) - columns


@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("list_tables", {}),
        ("describe_table", {"csv_name": "variants.csv"}),
        ("describe_machine_table", {"csv_name": "resolution.csv"}),
        ("table_requirements", {"csv_name": "variants.csv"}),
        ("get_template", {"csv_name": "variants.csv"}),
    ],
)
async def test_every_generated_schema_answer_names_its_producing_versions(
    client, tool, args
):
    """A schema answer must say which toolchain generated it (RM13).

    Every skill tells an agent to ask the tool rather than trust its memory, and a
    stale serving process — a cached plugin build is the measured case — answers
    with an old schema and no signal at all: 11 columns where the installed format
    has 14. The stamp is the only thing in the payload that can be compared.
    """
    result = await client.call_tool(tool, args)
    assert result.data.produced_by.format_version == FORMAT_VERSION
    assert result.data.produced_by.compiler_version == COMPILER_VERSION


@pytest.mark.parametrize("schemas", [False, True])
async def test_authoring_reference_stamps_both_payload_forms(client, schemas):
    """The whole-DSL dump carries the stamp inside its JSON, in both forms.

    It returns a JSON string rather than a model because the dossiers document the
    access path ``authoring_reference()["models"][...]``; the stamp therefore goes
    in as a key, and the documented path has to keep working.
    """
    result = await client.call_tool("authoring_reference", {"schemas": schemas})
    payload = json.loads(result.data)
    assert payload["produced_by"] == {
        "format_version": FORMAT_VERSION,
        "compiler_version": COMPILER_VERSION,
    }
    documented_key = "VariantRow" if schemas else "models"
    assert documented_key in payload


async def test_the_tables_resource_names_its_producing_versions(client):
    """The resource is generated from the same models, so it carries the same stamp."""
    contents = await client.read_resource("resource://just-dna/tables")
    text = "\n".join(getattr(c, "text", "") for c in contents)
    assert f"just-dna-format {FORMAT_VERSION}" in text
    assert f"just-dna-compiler {COMPILER_VERSION}" in text


async def test_template_header_only_vs_stub(client):
    blank = await client.call_tool("get_template", {"csv_name": "variants.csv"})
    stub = await client.call_tool(
        "get_template", {"csv_name": "variants.csv", "stub": True, "rows": 2}
    )
    assert "<<REPLACE>>" not in blank.data.content
    assert "<<REPLACE>>" in stub.data.content
    assert stub.data.stub is True


async def test_scaffold_creates_then_refuses_to_overwrite(client, tmp_path):
    target = str(tmp_path / "spec")
    args = {"spec_dir": target, "name": "my_module", "kinds": ["variants.csv", "studies.csv"]}

    first = await client.call_tool("scaffold_module", args)
    assert first.data.written
    assert {p.rsplit("/", 1)[-1] for p in first.data.created} == {
        "module_spec.yaml",
        "variants.csv",
        "studies.csv",
    }

    second = await client.call_tool("scaffold_module", args)
    assert second.data.created == []
    assert len(second.data.refused) == 3  # never overwrites


async def test_scaffold_dry_run_writes_nothing(client, tmp_path):
    target = tmp_path / "spec"
    result = await client.call_tool(
        "scaffold_module",
        {"spec_dir": str(target), "name": "m", "kinds": ["variants.csv"], "dry_run": True},
    )
    assert result.data.written is False
    assert not (target / "module_spec.yaml").exists()


async def test_scaffold_warns_when_a_companion_is_missing(client, tmp_path):
    result = await client.call_tool(
        "scaffold_module",
        {"spec_dir": str(tmp_path / "spec"), "name": "m", "kinds": ["variants.csv"]},
    )
    assert any("studies.csv" in w for w in result.data.warnings)


async def test_scaffolding_a_binning_module_beside_studies_invites_no_empty_variants_csv(
    client, tmp_path
):
    """`studies.csv` pulls `variants.csv` in only when it is asked for alone (`S49`).

    RM47 made a study row legal with no variant identity precisely so a binning module
    can ground its thresholds through `pmid`, so the unconditional pull contradicted the
    composition rule this same surface teaches — never add an empty table to keep another
    company — and an empty `variants.csv` compiles strict-green while asserting nothing.
    `companions_for` applies the condition; asserted through the tool, on disk, because
    the warning and the file are two claims that can disagree.
    """
    spec = tmp_path / "bins"
    result = await client.call_tool(
        "scaffold_module",
        {"spec_dir": str(spec), "name": "m", "kinds": ["repeat_alleles.csv", "studies.csv"]},
    )
    assert result.data.written
    assert not (spec / "variants.csv").exists()
    assert not any("variants.csv" in w for w in result.data.warnings)
    # The unconditional direction is untouched: a variant claim still needs its evidence.
    alone = await client.call_tool(
        "scaffold_module",
        {"spec_dir": str(tmp_path / "vars"), "name": "m", "kinds": ["variants.csv"]},
    )
    assert (tmp_path / "vars" / "studies.csv").exists()
    assert any("studies.csv" in w for w in alone.data.warnings)


async def test_a_redundancy_reason_says_when_its_checker_cannot_see_this_table(
    client,
):
    """`REDUNDANCY_BEARING` is keyed on a bare column, so the reason outran the checker.

    `clin_sig` is a column on `variants.csv`, on `diplotypes.csv` and on all four binning
    kinds; `verify_clin_sig` takes `list[VariantRow]` and never sees the others. Naming
    the ClinVar cross-examination on a binning row is right advice with a false reason,
    and a false reason implies a green run was an agreement. Upstream scoped the
    explanation in 0.6.6 (`S59`); this asserts we carry the scope rather than the bare
    reason, on both sides of it.
    """
    scoped = await client.call_tool(
        "describe_table", {"csv_name": "copynumbers.csv"}
    )
    assert "clin_sig" in scoped.data.redundancy_bearing
    assert "does not read copynumbers.csv" in scoped.data.redundancy_bearing["clin_sig"]

    unscoped = await client.call_tool("describe_table", {"csv_name": "variants.csv"})
    assert "does not read" not in unscoped.data.redundancy_bearing["clin_sig"]


#: Each column whose named check never opens the table, typed from the tester's asset
#: (`assets/describe_table_two_answers_clin_sig`) rather than derived from the map under test.
_UNREAD_PAIRS = [
    *(
        (table, "clin_sig")
        for table in (
            "activity_phenotype", "copynumbers", "diplotypes", "heteroplasmy", "repeat_alleles"
        )
    ),
    *(
        (table, "doi")
        for table in (
            "activity_phenotype", "copynumbers", "heteroplasmy", "meta", "model_organisms",
            "pharm_variants", "repeat_alleles",
        )
    ),
    ("diplotypes", "evidence_level"),
]


@pytest.mark.parametrize(("table", "column"), _UNREAD_PAIRS)
async def test_a_columns_own_entry_says_when_its_checker_cannot_see_this_table(
    client, table: str, column: str
) -> None:
    """F262: the top-level map was scoped while the column's entry kept the bare reason.

    An agent filling a row reads the entry beside the column, so the false half was the one
    delivered where it mattered.
    """
    csv_name = f"{table}.csv"
    described = (await client.call_tool("describe_table", {"csv_name": csv_name})).data
    entry = next(c for c in described.columns if c["name"] == column)
    assert f"does not read {csv_name}" in entry["redundancy_bearing"]
    assert entry["redundancy_bearing"] == described.redundancy_bearing[column]


@pytest.mark.parametrize(
    ("csv_name", "column"), [("variants.csv", "clin_sig"), ("heteroplasmy.csv", "pmid")]
)
async def test_a_columns_own_entry_keeps_a_reason_whose_checker_does_read_it(
    client, csv_name: str, column: str
) -> None:
    described = (await client.call_tool("describe_table", {"csv_name": csv_name})).data
    entries = {c["name"]: c["redundancy_bearing"] for c in described.columns}
    assert entries[column] and "does not read" not in entries[column]
    # And a column no check reads stays null rather than gaining a reason.
    assert entries["conclusion"] is None


async def test_describe_table_answers_what_an_append_collides_on(client):
    """The `key` block upstream's `describe_table` has promised since 0.5, passed through.

    A second pass appends, so "what will this collide with" is the question before
    re-running anything — and the three rules are not interchangeable: two `overlap` rows
    with identical keys are legal, two `equality` ones are a duplicate.
    """
    from just_dna_compiler import hints

    for csv_name in ("variants.csv", "repeat_alleles.csv"):
        described = await client.call_tool("describe_table", {"csv_name": csv_name})
        key = hints.key_fields(csv_name)
        assert key is not None
        assert described.data.key["columns"] == list(key.columns)
        assert described.data.key["rule"] == key.rule
    listed = await client.call_tool("list_tables", {})
    rules = {t.csv: t.key_rule for t in listed.data.tables}
    assert rules["repeat_alleles.csv"] == "overlap"
    assert rules["variants.csv"] == "equality"


async def test_lint_catches_unsorted_genotype(client):
    result = await client.call_tool(
        "lint_rows",
        {
            "csv_name": "variants.csv",
            "csv_text": "rsid,genotype,state,conclusion\nrs4988235,G/A,protective,x\n",
        },
    )
    assert result.data.errors == 1
    assert any(f.level == "error" and f.column == "genotype" for f in result.data.findings)


async def test_lint_writes_nothing_and_keeps_info_findings(client, tmp_path):
    text = "rsid,genotype,state,conclusion\nrs4988235,A/A,protective,x\n"
    result = await client.call_tool(
        "lint_rows", {"csv_name": "variants.csv", "csv_text": text}
    )
    assert result.data.errors == 0
    # The info tier names the columns deliberately left to the author. Losing it
    # would turn a documented abstention into a silent omission.
    assert any(f.level == "info" for f in result.data.findings)
    assert list(tmp_path.iterdir()) == []


async def test_lint_normalized_csv_never_invents_a_value(client):
    text = "rsid,genotype,state,conclusion\nrs4988235,A/A,protective,x\n"
    result = await client.call_tool(
        "lint_rows", {"csv_name": "variants.csv", "csv_text": text}
    )
    assert "<<REPLACE>>" not in (result.data.normalized_csv or "")
    for alteration in result.data.alterations:
        # Anything not applied must say why. A bare refusal is unactionable.
        if not alteration.applied:
            assert alteration.refusal


# F66: the echo doubled a large response; it is withheld only when it carries nothing
# the caller lacks, read cell by cell, so an unreported repair still comes back whole.
async def test_lint_withholds_the_echo_when_every_cell_reads_the_same(client):
    # Needless quoting is the one byte difference the loader makes on its own.
    text = 'rsid,genotype,state,conclusion\n"rs4988235",A/A,protective,x\n'
    result = await client.call_tool(
        "lint_rows", {"csv_name": "variants.csv", "csv_text": text}
    )
    assert result.data.rows_in == 1
    assert result.data.alterations == []
    assert result.data.normalized_csv is None


async def test_lint_returns_the_echo_for_a_repair_it_does_not_report(client):
    # A short row comes back padded and no alteration says so: the echo is the only
    # place the repair is visible.
    text = "rsid,genotype,state,conclusion\nrs4988235,A/A,protective\n"
    result = await client.call_tool(
        "lint_rows", {"csv_name": "variants.csv", "csv_text": text}
    )
    assert result.data.alterations == []
    assert result.data.normalized_csv.splitlines()[1] == "rs4988235,A/A,protective,"


async def test_lint_returns_the_echo_beside_an_alteration(client):
    text = "rsid,genotype,weight,state,conclusion\nrs4988235,A/A,-2.0,protective,x\n"
    result = await client.call_tool(
        "lint_rows", {"csv_name": "variants.csv", "csv_text": text}
    )
    assert [(a.column, a.before, a.after) for a in result.data.alterations] == [
        ("weight", "-2.0", "-2")
    ]
    assert result.data.normalized_csv.splitlines()[1] == "rs4988235,A/A,-2,protective,x"


# --------------------------------------------------------------------------- #
# RM10 — three answers restated a schema fact instead of generating it
# --------------------------------------------------------------------------- #
#: The files the installed compiler reads from a spec directory that the installed
#: registry does not recognise — **computed in `conftest`, never listed**, because the
#: two packages move on their own cadence and a literal pair is wrong on one of them:
#: empty against a released 0.6.6, the two concordance tables against 0.7.
#:
#: This is a **lag**, not a disagreement: both sides are right about their own release,
#: and a re-publish through a registry that does not recognise a file drops it. Excusing
#: the computed set keeps the two-producer comparison doing its job over everything
#: else, and `KNOWN_REGISTRY_LAG` is what keeps it a guard rather than a tautology — a
#: third name appearing is a file nobody has reported yet. Filed as registry-tree `S19`
#: on 2026-09-03 and open there; `overrides.csv` is missing from their list too, but it
#: is draftable, so it never reaches this roster and has its own test below.


def _key_columns(keyed_on: str) -> list[str]:
    """The column tokens out of a `keyed_on` string like `(gene, repeat_unit)`."""
    return [token.strip() for token in keyed_on.strip("()").split(",") if token.strip()]


async def test_the_sidecar_roster_is_derived_from_the_installed_toolchain(client):
    """`sidecars` was a four-item literal and the installed toolchain has seven.

    It named `resolution.csv` and the three 0.5 fact tables, so the three format-0.6
    ones (`gene_validity.csv`, `clinical_assertions.csv`, `gwas_effects.csv`) were
    absent from the one answer that claims to list what a machine writes — while
    `authoring_reference` in the same module described all of them. Computed here from
    the same public roster the tool derives from, so a fact table added upstream
    changes both sides at once instead of dating this assertion.
    """
    from just_dna_compiler import draft
    from just_dna_registry import specfiles

    expected = (
        {specfiles.RESOLUTION_CSV, *specfiles.FACT_CSVS} | registry_lag()
    ) - set(draft.DRAFTABLE)
    result = await client.call_tool("list_tables", {})
    assert set(result.data.sidecars) == expected
    assert result.data.sidecars == sorted(result.data.sidecars)  # deterministic order
    # The licensing carve-out, derived rather than special-cased: a fact sidecar that
    # is also draftable belongs under `tables`, where it has a template and a linter.
    assert not set(result.data.sidecars) & set(draft.DRAFTABLE)


async def test_every_documented_key_column_is_a_live_undeprecated_field(client):
    """`keyed_on` is generated now, and this asks whether the generated answer is usable.

    It was written when the strings were hand-kept (`S48`), and that is exactly how
    `copynumbers.csv` went on naming `modifier_cn` across all of 0.6, after upstream
    deprecated it in favour of `modifier_copy_number`: an author was being told to key on
    a column that is removed at format 1.0. `hints.key_fields` answers it since 0.6.5, so
    the drift this caught cannot recur from our side — it can still arrive from theirs,
    and an author reading a deprecated key column is misled either way. So the assertion
    stays and its subject moves: every column we surface must resolve on the live model
    and must not be retired.
    """
    from just_dna_compiler import draft

    result = await client.call_tool("list_tables", {})
    missing: list[str] = []
    deprecated: list[str] = []
    for table in result.data.tables:
        model = draft.DRAFTABLE[table.csv]
        for column in _key_columns(table.keyed_on):
            field = model.model_fields.get(column)
            if field is None:
                # A key column is not always an authored field: on `studies.csv`,
                # `variant_key` is a **property** derived from rsid / chrom:start:ref
                # (and null since RM47 for a row that grounds a threshold rather than a
                # variant), while on `variants.csv` and `haplotypes.csv` the same name is
                # a real column. A property counts; anything that resolves to neither is
                # prose masquerading as a column name, which is what three of these were.
                if not isinstance(getattr(model, column, None), property):
                    missing.append(f"{table.csv}:{column}")
                continue
            # Upstream's convention is to OPEN a retired column's description with the
            # marker — `modifier_cn` reads "DEPRECATED since 0.6, removed at 1.0 — use
            # modifier_copy_number". Anchored at the start rather than searched for,
            # because its replacement's description mentions the word too ("Replaces the
            # deprecated integer modifier_cn"), and a substring test flagged the live
            # column instead of the retired one when this was first written.
            if (field.description or "").lstrip().upper().startswith("DEPRECATED"):
                deprecated.append(f"{table.csv}:{column}")
    assert not missing, f"keyed_on names tokens that are not columns: {missing}"
    assert not deprecated, f"keyed_on names deprecated columns: {deprecated}"


async def test_the_studies_subject_no_longer_says_a_row_must_name_a_variant(client):
    """RM47 relaxed `StudyRow`'s identifier rule, and our answer said otherwise.

    `REQUIRED_ANY_OF` went from `({rsid}, {chrom})` to `()`: a paper grounding a bin
    threshold, a method or a population is a legal `studies.csv` row with no variant
    identity at all. The subject text still read "the evidence for a variant", which
    would have an author drop exactly the row RM47 was added to allow. The upstream
    state is asserted first, so if it is ever tightened again this test says which half
    moved.
    """
    from just_dna_format.spec import StudyRow

    assert StudyRow.REQUIRED_ANY_OF == ()
    # Ground truth, not prose: the model itself accepts a row with only a pmid.
    assert StudyRow(pmid="11788828", conclusion="x").variant_key is None

    result = await client.call_tool("list_tables", {})
    subject = {t.csv: t.subject for t in result.data.tables}["studies.csv"]
    assert "no variant" in subject.lower(), subject


async def test_a_binning_module_may_carry_studies_without_variants(client, tmp_path):
    """The composition note now says this, so the note is checked against a compile.

    Post-RM47 the honest advice to a binning author is *cite your thresholds*, and a
    study row can now carry that citation without naming a variant. If upstream ever
    required `variants.csv` beside `studies.csv`, this fails and the note is wrong.
    """
    spec = tmp_path / "bins"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text(
        "schema_version: '1.0'\n"
        "module:\n"
        "  title: SMN1 copy number (test)\n"
        "  description: SMN1 dosage bins\n"
        "  report_title: SMN1\n"
        "  name: smn1_test\n"
        "genome_build: GRCh38\n"
    )
    (spec / "copynumbers.csv").write_text(
        "measure_kind,measure_min,measure_max,measure_tiling,direction,conclusion,"
        "unresolved,gene,pmid\n"
        "copy_number,0,0,continuous,risk,No SMN1 copies,false,SMN1,9382095\n"
        "copy_number,1,1,continuous,risk,One SMN1 copy,false,SMN1,9382095\n"
    )
    (spec / "studies.csv").write_text(
        "pmid,conclusion\n9382095,SMN1 deletion and SMA severity\n"
    )

    result = await client.call_tool(
        "validate_module", {"spec_dir": str(spec), "strict": True}
    )
    assert result.data.valid, result.data.errors
    assert not any("variants.csv" in e for e in result.data.errors)


# --------------------------------------------------------------------------- #
# RM11 — the machine-produced tables are answerable, and marked unauthorable
# --------------------------------------------------------------------------- #
def test_the_produced_roster_agrees_with_the_registry_that_recognises_the_same_files():
    """Two packages enumerate the machine-produced tables, and they must not disagree.

    The roster and its models both come from `hints.DERIVED_TABLE_MODELS` since 0.6.5
    (`S47`), which is the compiler's own loader tuple published rather than restated —
    so asserting the map against itself would measure nothing. The registry publishes the
    same roster independently, because it has to recognise every file the compiler reads,
    and it is a *different* package on a *different* release cadence. That is the
    comparison worth making: a fact table that reaches one and not the other is a file an
    author can be handed and cannot be told about.
    """
    from just_dna_compiler import draft, hints
    from just_dna_registry import specfiles

    from just_module_creator.tools.authoring import _PRODUCED_CSVS, _PRODUCED_MODELS

    assert set(_PRODUCED_MODELS) == set(_PRODUCED_CSVS)
    assert set(_PRODUCED_CSVS) == (
        {specfiles.RESOLUTION_CSV, *specfiles.FACT_CSVS} | registry_lag()
    ) - set(draft.DRAFTABLE)
    # Computing the lag makes this work on either toolchain; this is what keeps it a
    # guard. A name we have measured and reported may be excused; a third one appearing
    # is a file nobody has told the registry about yet, and it must stop the suite.
    assert registry_lag() <= KNOWN_REGISTRY_LAG, (
        "a spec file the compiler reads and the registry does not recognise, beyond the "
        "ones filed as registry-tree S19 and S22: "
        f"{sorted(registry_lag() - KNOWN_REGISTRY_LAG)}"
    )
    for csv_name, model in _PRODUCED_MODELS.items():
        assert hints.derived_model_for(csv_name) is model


def test_the_overlay_survives_a_republish_and_hashes_by_its_value_cells():
    """`S19` landed, so this test turned over: it pinned an absence and now pins a promise.

    It used to assert `not is_spec_file("overrides.csv")` and to fail the day the
    registry caught up, with the failure meaning *go teach the overlay*. That is what
    happened — registry 0.25.0 recognises the name — so the trigger fired and `F88`
    closed. What it guards now is the two properties that make teaching the overlay
    safe, because a regression in either one puts an author back where `F88` started.

    **Recognised** is the half that stops the silent drop: a name absent from
    `RECOGNIZED_SPEC_FILES` is reconstructed away by a server-side rebuild, the module
    recompiles green, and the parquet quietly carries the derived value the author
    rejected.

    **In `SIGNATURE_INPUTS`** is the half that makes it authored input rather than
    decoration: the overlay's `value` changes what the module asserts, so it has to move
    `content_signature`. The three prose columns do **not**, which is format `S87`/RM180
    and is asserted from the producer's own side rather than restated here.
    """
    from just_dna_format.base import content_identity_exclusions
    from just_dna_format.overrides import OverrideRow
    from just_dna_registry import specfiles

    assert specfiles.is_spec_file("overrides.csv"), (
        "the registry stopped recognising overrides.csv: a re-publish now drops the "
        "overlay silently again — see F88 and registry-tree S19"
    )
    assert "overrides.csv" in specfiles.SIGNATURE_INPUTS, (
        "the overlay left SIGNATURE_INPUTS: its `value` changes what the module asserts, "
        "so a registry keyed on content_signature would dedup two different modules"
    )
    # The prose an author improves on a second pass is outside the content identity,
    # which is what makes fixing a typo in `reason` a patch rather than a new module.
    assert content_identity_exclusions(OverrideRow) == {"reason", "decided_by", "decided_at"}


async def test_every_machine_produced_sidecar_answers_its_columns(client):
    """The hole RM11 closed: an author reads these files and could not ask what is in them.

    Expected columns come from `reference.authored_field_names`, not from the assembly
    the tool passes through, so this is a comparison rather than an echo.
    """
    from just_dna_compiler import hints
    from just_dna_format.reference import authored_field_names

    from just_module_creator.tools.authoring import _PRODUCED_MODELS

    listed = (await client.call_tool("list_tables", {})).data.sidecars
    assert set(listed) == set(_PRODUCED_MODELS)
    for csv_name, model in sorted(_PRODUCED_MODELS.items()):
        result = await client.call_tool(
            "describe_machine_table", {"csv_name": csv_name}
        )
        assert result.data.csv == csv_name
        assert result.data.model == model.__name__
        assert [c["name"] for c in result.data.columns] == list(authored_field_names(model))
        # Every column carries the model's own description, which is the whole point of
        # asking rather than remembering.
        assert all("description" in c for c in result.data.columns)
        # And the key the pass merges on: these files are merge-not-clobber, so an
        # author asking what is in one is one question away from asking what a re-run
        # will do to a row they wrote.
        key = hints.key_fields(csv_name)
        assert key is not None
        assert result.data.key["columns"] == list(key.columns)
        assert result.data.key["rule"] == key.rule
        assert result.data.hand_authored is False
        assert result.data.refusal
    # `resolution.csv` is the one whose rule is neither equality nor overlap: one rsID
    # legitimately resolves to several loci, so a repeated subject is not a duplicate.
    resolution = await client.call_tool(
        "describe_machine_table", {"csv_name": "resolution.csv"}
    )
    assert resolution.data.key["rule"] == "subject"


async def test_a_machine_table_refusal_fits_the_table_it_is_given_for(client):
    """F253: one refusal for every sidecar told an author to mark a hand row with `source`.

    The concordance pair has no `source` column (strict validate refuses one as an extra
    input) and is rewritten whole by every `enrich_module`, so a row typed there, marked or
    not, is gone after the next run. Two producers are compared: the model's own fields
    say whether the marker exists, and `REWRITTEN_WHOLE` says which tables drop a hand row;
    the next test holds that set against upstream's writer.
    """
    produced = authoring_tools._PRODUCED_MODELS
    # Floor the inputs: the pair must be in the roster, or the loop below proves nothing.
    assert set(produced) >= refresh_tools.REWRITTEN_WHOLE
    assert len(set(produced) - refresh_tools.REWRITTEN_WHOLE) >= 8
    for csv_name, model in sorted(produced.items()):
        refusal = (
            await client.call_tool("describe_machine_table", {"csv_name": csv_name})
        ).data.refusal
        if csv_name in refresh_tools.REWRITTEN_WHOLE:
            assert "rewritten whole" in refusal
            assert "overrides.csv" in refusal
            assert "MERGE" not in refusal and "`source` is that marker" not in refusal
        else:
            # Every merged table carries the marker the text names; a new one without it
            # must fail here rather than be told to add a column validate refuses.
            assert "source" in model.model_fields, csv_name
            assert "`source` is that marker" in refusal


def test_the_rewritten_whole_set_is_what_upstreams_writer_does(tmp_path: Path) -> None:
    """A hand row in the authority-call table is erased by the next concordance write.

    Run on a copy of the HFE reference example, whose record is real: a `manual` row is
    appended (the vocabulary documents it), and upstream's writer is called as a run that
    found nothing contested calls it. The row must be gone; were it kept, the pair would be
    merged and `REWRITTEN_WHOLE` would be the wrong set.
    """
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    calls = spec / concordance.AUTHORITY_CALLS_CSV
    with calls.open("a", encoding="utf-8", newline="") as handle:
        handle.write("rs1800562,A/A,manual,recorded,pathogenic,,,,,2026-12-15T00:00:00Z\n")
    assert "manual" in calls.read_text(encoding="utf-8")
    concordance.write_concordance_tables(spec, [], [])
    assert "manual" not in calls.read_text(encoding="utf-8")
    assert {
        concordance.CONCORDANCE_CSV,
        concordance.AUTHORITY_CALLS_CSV,
    } == refresh_tools.REWRITTEN_WHOLE


async def test_a_machine_table_answer_carries_no_authoring_fields(client):
    """`hand_authored: false` plus the absence of the three author-only fields.

    Extending `describe_table` would have had to answer `requirements`,
    `redundancy_bearing` and `attestation_bearing` with empty values, and an empty
    `requirements` reads as *no requirements* rather than as *the question does not
    apply*. The separate model is how that stays unsayable.
    """
    result = await client.call_tool(
        "describe_machine_table", {"csv_name": "frequencies.csv"}
    )
    for author_only in ("requirements", "redundancy_bearing", "attestation_bearing"):
        assert not hasattr(result.data, author_only)
    assert result.data.hand_authored is False
    # And the other side of the pair says the opposite, in the same key.
    authored = await client.call_tool("describe_table", {"csv_name": "variants.csv"})
    assert authored.data.hand_authored is True


@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("describe_table", {"csv_name": "resolution.csv"}),
        ("table_requirements", {"csv_name": "resolution.csv"}),
        ("get_template", {"csv_name": "resolution.csv"}),
        ("lint_rows", {"csv_name": "resolution.csv", "csv_text": "variant_key\nrs4988235\n"}),
        ("scaffold_module", {"spec_dir": "/nonexistent", "kinds": ["resolution.csv"]}),
    ],
)
async def test_an_authoring_route_redirects_a_sidecar_instead_of_calling_it_unknown(
    client, tool, args
):
    """"Unknown table kind 'resolution.csv'" was false and sent the reader hunting a typo.

    The file is real, it is in every enriched module, and it is simply not authored.
    Each authoring route now says that and names the route that answers.
    """
    from fastmcp.exceptions import ToolError

    with pytest.raises(ToolError) as raised:
        await client.call_tool(tool, args)
    message = str(raised.value)
    assert "describe_machine_table" in message
    assert "Unknown" not in message


@pytest.mark.parametrize("spelling", ["licensing.csv", "sources.csv"])
async def test_the_licence_table_is_refused_by_the_machine_route(client, spelling):
    """`licensing.csv` must NOT get the do-not-author treatment, under either spelling.

    It is a fact sidecar and it is the one a human writes — the only table the compile
    licence gate reads. The carve-out is derived from `draft.DRAFTABLE`, so it needs no
    entry of its own here and cannot fall out of step with the roster.
    """
    from fastmcp.exceptions import ToolError

    with pytest.raises(ToolError, match="describe_table"):
        await client.call_tool("describe_machine_table", {"csv_name": spelling})
    answered = await client.call_tool("describe_table", {"csv_name": spelling})
    assert {c["name"] for c in answered.data.columns} >= {"source", "layer"}
    assert answered.data.hand_authored is True


async def test_an_unknown_name_is_still_reported_as_unknown(client):
    """The redirect must not swallow a genuine typo into a reassuring answer."""
    from fastmcp.exceptions import ToolError

    with pytest.raises(ToolError, match="Unknown table"):
        await client.call_tool("describe_machine_table", {"csv_name": "nonsense.csv"})


# --------------------------------------------------------------------------- #
# module_spec.yaml: the file every module has, which no authoring route answered
# --------------------------------------------------------------------------- #
async def test_the_spec_file_is_redirected_rather_than_called_an_unknown_table(
    client,
):
    """`describe_table("module_spec.yaml")` was a dead end, and rule 1 sends you there.

    The server's first rule is "ask the tool, never memory", and the one file a module
    always has fell through the authoring route into *"Unknown table kind
    'module_spec.yaml'"* followed by a list of CSV kinds. An unattended run took the
    only remaining path and called `authoring_reference`, which returned 164,297
    characters, overflowed the result limit, spilled to a file and had to be grepped —
    three calls and a regex to learn three field names.

    The machine-sidecar refusal already had the right shape: name the route that
    answers instead of implying a typo. This asserts the spec file gets it too.
    """
    from fastmcp.exceptions import ToolError

    with pytest.raises(ToolError) as raised:
        await client.call_tool("describe_table", {"csv_name": "module_spec.yaml"})
    message = str(raised.value)
    assert "describe_spec_file" in message
    assert "Unknown" not in message


async def test_the_spec_file_answers_weighting_in_one_call(client):
    """`weighting:` is the block the docs recommend most and the file hid best.

    Both 2026-08-21 runs found it undeclared on every module they touched. Asserted as
    a property rather than a field list: the answer is generated from the live
    `ModuleSpecConfig`, so pinning names here would be the hardcoded-schema-fact this
    repo forbids — what must hold is that ONE call reaches the block and its fields.
    """
    result = await client.call_tool("describe_spec_file", {})
    described = result.structured_content

    blocks = {block["key"]: block for block in described["blocks"]}
    assert "weighting" in blocks, f"no weighting block; got {sorted(blocks)}"
    assert blocks["weighting"]["fields"], "the weighting block carries no fields"

    # Generated, not transcribed: every block must be reachable from a top-level key.
    keys = {key["name"] for key in described["keys"]}
    for key in blocks:
        assert key.split(".")[0] in keys, f"block {key} opens under no declared key"


async def test_the_spec_file_description_is_generated_from_the_live_model(
    client,
):
    """A hardcoded answer would drift the moment upstream adds a key. This catches that.

    Compared against `ModuleSpecConfig.model_fields` rather than against a list written
    here, so an upstream addition fails this test instead of silently going unmentioned.
    """
    from just_dna_format.spec import ModuleSpecConfig

    result = await client.call_tool("describe_spec_file", {})
    described = {key["name"] for key in result.structured_content["keys"]}

    assert described == set(ModuleSpecConfig.model_fields), (
        "describe_spec_file disagrees with the model that validates the file: "
        f"missing {set(ModuleSpecConfig.model_fields) - described}, "
        f"invented {described - set(ModuleSpecConfig.model_fields)}"
    )


async def test_scaffold_rows_zero_writes_the_header_only(client, tmp_path):
    """A drafter refuses a table whose stub row carries `<<REPLACE>>` (F100).

    `draft.merge_rows` keys new rows against the existing table and refuses one that does not
    validate, and a scaffold stub is a placeholder in every required cell — so scaffolding the
    three PGx kinds and then calling `draft_from_cpic` failed on the scaffold's own row. A
    header-only file drafts cleanly, upstream's `stub_template` already took `rows=0`, and
    this guard was the only thing refusing it.
    """
    spec = tmp_path / "pgx"
    result = await client.call_tool(
        "scaffold_module",
        {"spec_dir": str(spec), "name": "m", "kinds": ["haplotypes.csv"], "rows": 0},
    )
    assert result.data.written
    lines = (spec / "haplotypes.csv").read_text().splitlines()
    assert len(lines) == 1
    assert "haplotype_name" in lines[0]
    assert "<<REPLACE>>" not in lines[0]
    # The tool says why zero exists, at the point an author reads it.
    assert "rows=0" in result.data.next_step

    from fastmcp.exceptions import ToolError

    with pytest.raises(ToolError):
        await client.call_tool(
            "scaffold_module", {"spec_dir": str(spec), "name": "m", "kinds": [], "rows": -1}
        )


async def test_the_0_10_authored_fields_reach_the_describe_surface(client):
    """0.10 ledger gap 5: our own pin on the fields 0.10 added for authors, read the way an agent
    reads them: `studies.csv`'s `effect_direction`, the two optional conclusion registers on
    `variants.csv`, and the spec's `panel_provenance` block."""
    studies = await client.call_tool("describe_table", {"csv_name": "studies.csv"})
    assert {c["name"] for c in studies.data.columns} >= {"pmid", "effect_direction"}
    variants = await client.call_tool("describe_table", {"csv_name": "variants.csv"})
    assert {c["name"] for c in variants.data.columns} >= {
        "conclusion",
        "conclusion_lay",
        "conclusion_concise",
    }
    spec = (await client.call_tool("describe_spec_file", {})).structured_content
    names = {block["key"] for block in spec["blocks"]} | {key["name"] for key in spec["keys"]}
    assert "weighting" in names, "the instrument must find the block it is surest of"
    assert "panel_provenance" in names
