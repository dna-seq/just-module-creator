"""Validate → compile → verify → reverse, on a real (tiny) module.

The round-trip test is the important one: ``content_signature`` surviving
compile → reverse is the fixed point the format guarantees, and it is the only
cheap check that our compile wrapper is not quietly dropping authored content.
"""

from __future__ import annotations

import csv
import json
import shutil
from importlib.metadata import version

import pytest
from conftest import REFERENCE_EXAMPLES
from fastmcp.exceptions import ToolError

from just_module_creator import dryrun


async def test_validate_passes_on_a_complete_spec(client, spec_dir):
    """Lenient, because the fixture carries no `resolution.csv` and strict now says so.

    This asserted `strict=True` until upstream 0.7. It was encoding a defect: the same
    fixture has always been refused by `compile(strict=True)` two tests below, so a
    green strict validate immediately preceded a red strict compile. Upstream's RM141
    calls one predicate from both sides, and the pair agrees now — which is what
    `test_strict_validate_agrees_with_strict_compile` asserts directly.
    """
    result = await client.call_tool("validate_module", {"spec_dir": str(spec_dir), "strict": False})
    assert result.data.valid
    assert result.data.errors == []
    assert result.data.strict is False
    assert result.data.stats["module_name"] == "lactose_test"


async def test_strict_validate_agrees_with_strict_compile(client, spec_dir, tmp_path):
    """A pre-flight that blesses what the build refuses is worse than no pre-flight.

    The fixture has no `resolution.csv`, so no variant has a position and strict means
    the parquet bytes are not reproducible. Both sides must reach that verdict, and
    both must name it — an agent reading only "invalid" cannot tell which tool to run.
    """
    validated = await client.call_tool(
        "validate_module", {"spec_dir": str(spec_dir), "strict": True}
    )
    compiled = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out"), "strict": True},
    )
    assert validated.data.valid is False
    assert compiled.data.success is False
    assert any("unresolved" in e for e in validated.data.errors), validated.data.errors
    assert any("unresolved" in e for e in compiled.data.errors), compiled.data.errors


async def test_validate_reports_the_mode_it_answered_for(client, spec_dir):
    """A validation verdict is only meaningful paired with its mode."""
    lenient = await client.call_tool(
        "validate_module", {"spec_dir": str(spec_dir), "strict": False}
    )
    assert lenient.data.strict is False


async def test_validate_refuses_an_unreplaced_placeholder(client, tmp_path):
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text(
        "schema_version: '1.0'\n"
        "module:\n  title: <<REPLACE>>\n  description: d\n"
        "  report_title: r\n  name: m\n"
        "genome_build: GRCh38\n"
    )
    (spec / "variants.csv").write_text(
        "rsid,genotype,state,conclusion\nrs4988235,A/A,protective,x\n"
    )
    (spec / "studies.csv").write_text("rsid,pmid\nrs4988235,11788828\n")

    result = await client.call_tool("validate_module", {"spec_dir": str(spec), "strict": True})
    assert not result.data.valid
    assert any("REPLACE" in e for e in result.data.errors)


async def test_missing_spec_dir_is_a_tool_error(client, tmp_path):
    with pytest.raises(ToolError, match="not an existing directory"):
        await client.call_tool("validate_module", {"spec_dir": str(tmp_path / "nope")})


async def test_compile_writes_an_artifact(client, spec_dir, tmp_path):
    out = tmp_path / "out"
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(out), "strict": False},
    )
    assert result.data.success
    assert "weights.parquet" in result.data.files
    assert result.data.artifact_digest
    assert (out / "manifest.json").is_file()
    written = json.loads((out / "manifest.json").read_text())["compilation"]["toolchain"]
    assert "polars" in written, "upstream stamps polars, the library that writes the parquet"
    assert result.data.toolchain == written


async def test_a_compile_names_the_just_dna_releases_it_ran_on(client, spec_dir, tmp_path):
    """Issue #12: `toolchain` names polars and python only, so a consumer on a newer just-dna
    could not see that its artifact was written by the plugin's older one. Expected values are
    read from package metadata here, independently of the server's import-time reading."""
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out"), "strict": False},
    )
    assert result.data.success
    named = (
        "just-module-creator",
        "just-dna-format",
        "just-dna-compiler",
        "just-dna-enricher",
    )
    assert result.data.built_with == {name: version(name) for name in named}


async def test_the_artifact_names_the_plugin_that_compiled_it(client, spec_dir, tmp_path):
    """F298: `built_with` reached the caller and not the artifact, whose `compiled_by` was null,
    so a consumer reading only the manifest could not tell which plugin release wrote it. The
    value can never be the registry's trusted one, so a local artifact still verifies as local
    and fails a registry-only verify, as before."""
    out = tmp_path / "out"
    result = await client.call_tool(
        "compile_module", {"spec_dir": str(spec_dir), "output_dir": str(out), "strict": False}
    )
    assert result.data.success
    compilation = json.loads((out / "manifest.json").read_text())["compilation"]
    assert compilation["compiled_by"] == f"just-module-creator {version('just-module-creator')}"
    assert compilation["compiler_version"] == f"just-dna-compiler {version('just-dna-compiler')}"


async def test_an_output_dir_inside_the_spec_is_warned_about_and_still_compiles(
    client, spec_dir, tmp_path
):
    """`<spec>/build` is the obvious default and it poisons a later registry call.

    The compile copies `README.md` into `output_dir`; the registry uploader then walks
    the spec tree, finds two, and 422s with `ambiguous_spec_layout`. The cost lands two
    steps away from the argument that caused it, so the warning is here — and it is a
    warning rather than a refusal because real modules in this repo use that layout and
    their artifacts are fine.
    """
    inside = spec_dir / "build"
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(inside), "strict": False},
    )
    assert result.data.success, "the layout is legal — this must not become a refusal"
    assert result.data.warnings, "an output dir inside the spec must be said out loud"
    assert "ambiguous_spec_layout" in result.data.warnings[0]
    assert "inside the spec directory" in result.data.warnings[0]

    beside = tmp_path / "beside"
    quiet = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(beside), "strict": False},
    )
    assert quiet.data.success
    assert not any("ambiguous_spec_layout" in w for w in quiet.data.warnings)


async def test_strict_compile_refuses_unresolved_rows(client, spec_dir, tmp_path):
    """Strict means *reproducible*: without resolution.csv there is nothing to reproduce.

    The failure must arrive as a structured refusal with the reason, not as an
    exception — an agent has to be able to read why and go run enrich.
    """
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out"), "strict": True},
    )
    assert result.data.success is False
    assert any("unresolved" in e for e in result.data.errors)


async def test_a_strict_unplaced_refusal_names_the_repair_this_surface_has(
    client, spec_dir, tmp_path
):
    """F171: upstream's refusal says `ensembl_cache=`, which `compile_module` pins off.

    The real compiler produces the refusal, so a reworded one fails here rather than
    silently dropping our line. The repair named must be a tool that exists, and the
    remedy we do not take must be said to be one we do not take.
    """
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out"), "strict": True},
    )
    assert any(dryrun.UNPLACED_REFUSAL in e for e in result.data.errors)
    step = result.data.next_step
    assert step is not None
    assert "takes no Ensembl cache (`ensembl_cache=`)" in step
    listed = {t.name for t in await client.list_tools()}
    assert {"enrich_module", "refresh_sidecar"} <= listed
    assert "`enrich_module`" in step and "`refresh_sidecar(" in step

    plain = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "plain"), "strict": False},
    )
    assert plain.data.success
    assert plain.data.next_step is None


async def test_compile_surfaces_warnings_on_success(client, spec_dir, tmp_path):
    """A green compile is not a correct module — the warnings must survive."""
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out"), "strict": False},
    )
    assert result.data.success
    assert any("resolution.csv" in w for w in result.data.warnings)


async def test_recompiling_an_untouched_spec_reproduces_the_digest(client, spec_dir, tmp_path):
    first = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "a"), "strict": False},
    )
    second = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "b"), "strict": False},
    )
    assert first.data.artifact_digest == second.data.artifact_digest


async def test_verify_reports_an_unchecked_signature_as_unchecked(client, spec_dir, tmp_path):
    out = tmp_path / "out"
    await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(out), "strict": False},
    )
    result = await client.call_tool("verify_artifact", {"module_dir": str(out)})
    assert result.data.verified
    # Digests verified is NOT the same claim as signature verified.
    assert result.data.signature_checked is False
    assert "SIGNATURE was not checked" in result.data.message


async def test_reverse_round_trip_preserves_the_content_signature(client, spec_dir, tmp_path):
    out, rev = tmp_path / "out", tmp_path / "rev"
    await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(out), "strict": False},
    )
    reversed_ = await client.call_tool(
        "reverse_module", {"parquet_dir": str(out), "output_dir": str(rev)}
    )
    assert reversed_.data.success

    original = await client.call_tool("module_signature", {"spec_dir": str(spec_dir)})
    recovered = await client.call_tool(
        "module_signature", {"spec_dir": reversed_.data.data["spec_dir"]}
    )
    assert original.data.content_signature == recovered.data.content_signature


async def test_reverse_says_the_attestation_it_cannot_carry(client, tmp_path):
    """F212: a closed, attested module reverses into a spec with neither.

    Upstream says so only as a log line, which an MCP caller never reads, and the
    signature comparison the tool points at passes. Measured on the HFE reference,
    whose `verification.json` holds a closure and real check records.
    """
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    records = json.loads((spec / "verification.json").read_text(encoding="utf-8"))
    assert records["records"] and records["closure"], "the fixture must be attested and closed"

    out, rev = tmp_path / "out", tmp_path / "rev"
    compiled = await client.call_tool(
        "compile_module", {"spec_dir": str(spec), "output_dir": str(out), "strict": False}
    )
    assert compiled.data.success, compiled.data
    reversed_ = await client.call_tool(
        "reverse_module", {"parquet_dir": str(out), "output_dir": str(rev)}
    )

    data = reversed_.data
    assert data.data["lost"] == [f"{len(records['records'])} check record(s)", "the closure"]
    assert "does not carry them" in data.message
    named = {line.split(" (", 1)[0] for line in data.data["lost_checks"]}
    assert named == {r["check"] for r in records["records"]}
    assert "close_module" in data.data["next"]
    # RM531: upstream's own remedy, public since 0.12, reaches the caller verbatim and names
    # the destination it was asked about.
    notice = data.data["upstream_notice"]
    assert notice and "re-attest" in notice and str(rev) in notice


# --------------------------------------------------------------------------- #
# The coded-warning channel (upstream RM131)
# --------------------------------------------------------------------------- #
async def test_a_validate_reports_the_same_coded_channel_as_its_compile(client, spec_dir, tmp_path):
    """`validate_module` is the compile's pre-flight, so its warnings carry the same codes.

    The symptom table is looked up by warning code; a pre-flight that dropped the summary
    would leave that lookup to the compile alone.
    """
    validated = (
        await client.call_tool("validate_module", {"spec_dir": str(spec_dir), "strict": False})
    ).data
    assert validated.warnings, "the fixture must draw warnings or this asserts nothing"
    assert sum(validated.warnings_summary.values()) == len(validated.warnings)
    assert validated.carried is not None and set(validated.carried) <= set(validated.warnings)

    compiled = (
        await client.call_tool(
            "compile_module",
            {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out"), "strict": False},
        )
    ).data
    assert set(validated.warnings_summary) <= set(compiled.warnings_summary)


async def test_a_compile_says_which_warnings_the_author_can_actually_clear(
    client, spec_dir, tmp_path
):
    """`carried` is the discriminator that used to need substring-matching prose.

    The fixture compiles green with warnings, and at least one of them is carried:
    a module with no closure and no resolution table draws findings an author
    cannot edit away without doing the work the finding names. The assertion is
    the relationship rather than a count — a code list upstream tunes must not
    date this — and the two lists must partition the whole.
    """
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out"), "strict": False},
    )
    data = result.data
    assert data.success
    assert data.warnings, "the fixture must draw warnings or this asserts nothing"

    assert data.warnings_summary, "a 0.7 compiler classifies; an empty summary here is a lie"
    assert sum(data.warnings_summary.values()) == len(data.warnings), (
        "upstream's contract: the summary is complete or it is empty, never short"
    )

    assert data.carried is not None, "classified, so the carried question was answered"
    assert data.actionable is not None
    # The partition, which is the whole point: nothing may be in both, and together
    # they must be the warning list. An author reading `actionable` has to be able to
    # trust that nothing was dropped on the way.
    assert not set(data.carried) & set(data.actionable)
    assert set(data.carried) | set(data.actionable) == set(data.warnings)


async def test_a_warning_of_ours_is_never_reported_as_upstreams_to_carry(
    client, spec_dir, tmp_path
):
    """Our own layout warning is about the arguments, so it is always actionable.

    This is why `actionable` is derived here rather than read off the manifest: no
    compiler can classify a warning about a call it did not receive, and folding
    ours into upstream's list would make it either uncounted or wrongly carried.
    """
    inside = spec_dir / "build"
    result = await client.call_tool(
        "compile_module",
        {"spec_dir": str(spec_dir), "output_dir": str(inside), "strict": False},
    )
    data = result.data
    ours = [w for w in data.warnings if "ambiguous_spec_layout" in w]
    assert ours, "the layout warning must still fire or this test moved"
    assert data.actionable is not None
    assert set(ours) <= set(data.actionable)
    assert not set(ours) & set(data.carried or [])
    # And it stays outside upstream's count, which is over upstream's own list.
    assert sum(data.warnings_summary.values()) == len(data.warnings) - len(ours)


async def test_the_signature_names_the_files_it_leaves_out(client, tmp_path):
    """F246: a licence, title or weighting edit leaves the signature unmoved, and the old
    note said it covered "the authored content". The scope is now named, and the claim
    is checked against an edit on each side of it."""
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    before = (await client.call_tool("module_signature", {"spec_dir": str(spec)})).data
    assert before.covers == ["studies.csv", "variants.csv"]
    assert {"sources.csv", "module_spec.yaml"} <= set(before.outside)

    sources = spec / "sources.csv"
    text = sources.read_text()
    assert "public-domain" in text
    sources.write_text(text.replace("public-domain", "CC-BY-4.0", 1))
    after = (await client.call_tool("module_signature", {"spec_dir": str(spec)})).data
    assert after.content_signature == before.content_signature  # outside: unmoved

    studies = spec / "studies.csv"
    rows = studies.read_text().splitlines()
    studies.write_text("\n".join(rows[:-1]) + "\n")
    moved = (await client.call_tool("module_signature", {"spec_dir": str(spec)})).data
    assert moved.content_signature != before.content_signature  # covered: moved


def _rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def _write_rows(path, rows) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


async def test_a_haplotype_site_with_no_reference_base_is_named_by_its_code(client, tmp_path):
    """Compiler 0.13 RM593 (our S221), §3 check 7 of its integration note: a site a definition
    omits, whose reference base the artifact lacks, is named once per gene under
    `haplotype_site_without_ref` by both the pre-flight and the compile, and does not refuse.

    Built as upstream's own test builds it: CYP2C19's rs12769205 given a second hosting locus,
    so no single reference base can be filled at it.
    """
    spec = shutil.copytree(REFERENCE_EXAMPLES / "cyp2c19_star_alleles", tmp_path / "spec")
    loci = _rows(spec / "resolution.csv")
    [locus] = [row for row in loci if row["rsid"] == "rs12769205"]
    rows = _rows(spec / "haplotypes.csv")
    for row in rows:
        row["chrom"] = locus["chrom"]
    _write_rows(spec / "haplotypes.csv", rows)
    second = dict(
        locus, start=str(int(locus["start"]) + 5), locus_index="1", vrs_id="", vrs_spec=""
    )
    _write_rows(spec / "resolution.csv", [*loci, second])
    site = f"{locus['chrom']}:{locus['start']} rs12769205"

    validated = (
        await client.call_tool("validate_module", {"spec_dir": str(spec), "strict": True})
    ).data
    compiled = (
        await client.call_tool(
            "compile_module",
            {"spec_dir": str(spec), "output_dir": str(tmp_path / "out"), "strict": True},
        )
    ).data
    assert compiled.success, "strict still compiles: the code warns, it never refuses"
    for answer in (validated, compiled):
        assert answer.warnings_summary.get("haplotype_site_without_ref") == 1
        [line] = [w for w in answer.warnings if "lack a reference base" in w]
        assert site in line and "several hosting loci" in line


async def test_a_spec_that_does_not_load_has_no_signature_and_says_why(client, tmp_path):
    """RM693 (B1-b): 0.15's `content_signature` raises `SpecError`; the tool answers in words."""
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    assert (await client.call_tool("module_signature", {"spec_dir": str(spec)})).data.covers
    (spec / "module_spec.yaml").write_text("module: [unclosed\n")
    with pytest.raises(ToolError, match="no content signature: its module_spec.yaml does not load"):
        await client.call_tool("module_signature", {"spec_dir": str(spec)})
