"""`compare_to_published` — a spec directory against one published manifest (RM19).

The manifest each case compares against is **computed from the real spec by
upstream's own functions** — `compiler.content_signature` and
`compiler.authored_input_entries`, the same two a real publish uses — rather than
hand-written. A typed-out manifest would only prove the comparison agrees with
whatever was typed.

Nothing here opens a socket: `_compare_published` is the half with no network, which is
the whole reason the tool's network work is a separate two lines.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import platform
import shutil
import typing
from importlib.metadata import version
from pathlib import Path

import polars as pl
import pytest
from conftest import REFERENCE_EXAMPLES
from just_dna_compiler import compiler
from just_dna_compiler.hints import DERIVED_TABLE_MODELS
from just_dna_format.manifest import Compilation, ModuleManifest
from pydantic import BaseModel

from just_module_creator import compare as compare_mod
from just_module_creator.tools.comparison import _compare_published
from just_module_creator.tools.refresh import ROSTER

REFERENCE = REFERENCE_EXAMPLES / "hfe_hemochromatosis"



@pytest.fixture
def spec(tmp_path: Path) -> Path:
    target = tmp_path / "spec"
    shutil.copytree(REFERENCE, target)
    return target


def _authored_names(spec_dir: Path) -> set[str]:
    """The names a publish records, taken from upstream rather than listed here."""
    return {e.name for e in compiler.authored_input_entries(spec_dir)}


def manifest_of(spec_dir: Path) -> ModuleManifest:
    """A manifest that honestly describes `spec_dir`, built by the publisher's own code."""
    return ModuleManifest.model_validate(
        {
            # The three blocks a manifest cannot exist without. They are scaffolding
            # for the two fields under test and nothing here reads them.
            "identity": {"name": "hfe_hemochromatosis"},
            "display": {
                "title": "HFE",
                "description": "reference example",
                "report_title": "HFE",
            },
            "artifact": {"digest": "sha256:not-under-test"},
            "genome_build": "GRCh38",
            # These two are the point, and both are computed from the real spec by
            # the same functions a real publish uses.
            "content_signature": compiler.content_signature(spec_dir),
            # `file_entries` — the RAW hasher — because that is what fills
            # `manifest.inputs[]` on a real publish, local or server-side. This said
            # `authored_input_entries` (the newline-normalizing one) until 2026-08-22,
            # which is the whole reason the CRLF bug below survived: the fixture
            # manufactured a manifest using the tool's own wrong rule and then
            # confirmed the two agreed. A check whose expected value comes from the
            # thing under test measures nothing, which is a rule this repo holds
            # about module data and had broken in its own suite.
            "inputs": [
                e.model_dump()
                for e in compiler.file_entries(spec_dir, sorted(_authored_names(spec_dir)))
            ],
        }
    )


def compare(spec_dir: Path, manifest: ModuleManifest):
    scratch = spec_dir.parent / "scratch"
    result = _compare_published(spec_dir, "GRCh38", "ns/m@1.0.0", "prod", manifest, scratch)
    assert not list(scratch.iterdir()), "the scratch compile was left behind"
    return result


def _break_compile(spec_dir: Path) -> None:
    """An authored cell a compile refuses, outside every derived table: mid-revision's state."""
    path = spec_dir / "module_spec.yaml"
    text = path.read_text(encoding="utf-8")
    title = next(line for line in text.splitlines() if line.strip().startswith("title:"))
    path.write_text(text.replace(title, "  title: '<<REPLACE>>'", 1), encoding="utf-8")


def test_a_spec_against_its_own_manifest_is_same_everywhere(spec: Path) -> None:
    """The round trip. If this ever fails, every other verdict here is noise."""
    result = compare(spec, manifest_of(spec))

    assert result.content == "same"
    assert result.frame.verdict == "same"
    assert result.files, "the reference example should carry authored inputs"
    assert {f.verdict for f in result.files} == {"same"}
    assert "Nothing to chase" in result.next_step


def test_an_edited_row_moves_content_and_names_the_file(spec: Path) -> None:
    """Both layers move together when the change is real, and the handover appears."""
    published = manifest_of(spec)
    variants = spec / "variants.csv"
    rows = variants.read_text(encoding="utf-8").splitlines()
    # A real authored cell, changed to a different real value: the first row's
    # `genotype`. Chosen off the fixture rather than by find-and-replace, so the
    # edit cannot silently be a no-op the way a missing search string would be.
    assert rows[1].startswith("rs776994377,,,,,C/C,"), rows[1][:40]
    rows[1] = rows[1].replace("rs776994377,,,,,C/C,", "rs776994377,,,,,C/T,", 1)
    variants.write_text("\n".join(rows) + "\n", encoding="utf-8")

    result = compare(spec, published)

    assert result.content == "moved"
    assert [f.name for f in result.files if f.verdict == "moved"] == ["variants.csv"]
    assert "registry_download" in result.next_step and "compare_modules" in result.next_step


def test_a_formatting_only_edit_moves_the_bytes_and_not_the_content(spec: Path) -> None:
    """The distinction the whole report is ordered around.

    A reordered row changes the file digest and leaves `content_signature` where
    it was. A tool that read the per-file layer first would report this as a
    content change, which is the false alarm the design refuses to raise.
    """
    published = manifest_of(spec)
    variants = spec / "variants.csv"
    lines = variants.read_text(encoding="utf-8").splitlines()
    header, body = lines[0], lines[1:]
    assert len(body) > 1, "need at least two rows to reorder"
    variants.write_text("\n".join([header, *reversed(body)]) + "\n", encoding="utf-8")

    result = compare(spec, published)

    assert result.content == "same"
    assert any(f.verdict == "moved" and f.name == "variants.csv" for f in result.files)
    # And the report must say so in its own words, not leave it to the reader.
    assert "byte inequality" in result.note.lower()


def test_a_different_build_is_the_whole_answer(spec: Path) -> None:
    """Coordinates in two assemblies are not comparable, whatever the counts say."""
    published = manifest_of(spec)
    result = _compare_published(
        spec, "GRCh37", "ns/m@1.0.0", "prod", published, spec.parent / "scratch"
    )

    assert result.frame.verdict == "moved"
    assert "not comparable" in result.frame.note


def test_a_manifest_with_no_content_signature_is_unknown_never_moved(spec: Path) -> None:
    """A field the published version predates says nothing, and must not say 'changed'."""
    published = manifest_of(spec)
    published.content_signature = None

    result = compare(spec, published)

    assert result.content == "unknown"
    assert any(u.subject == "content_signature (published)" for u in result.unknown)
    assert any("never 'moved'" in u.reason for u in result.unknown)


def test_a_missing_local_file_is_reported_rather_than_dropped(spec: Path) -> None:
    """A file the publish recorded and this directory no longer has."""
    published = manifest_of(spec)
    (spec / "studies.csv").unlink()

    result = compare(spec, published)

    studies = next(f for f in result.files if f.name == "studies.csv")
    # Its absence is a known fact, not a comparison that could not run (F155).
    assert studies.verdict == "only_published"
    assert studies.local_sha256 is None
    assert studies.published_sha256 is not None


def test_a_file_authored_since_the_publish_is_listed(spec: Path) -> None:
    """F155: a file the published inputs lack, present here, is named rather than skipped.

    The published side is the honest manifest minus `studies.csv`, which is what a version
    published before that file was authored records. The walk once covered the published
    names alone, so the file appeared nowhere while every listed file read `same`.
    """
    full = manifest_of(spec)
    assert "studies.csv" in {e.name for e in full.inputs}  # the anchor: it is an input
    published = full.model_copy(
        update={"inputs": [e for e in full.inputs if e.name != "studies.csv"]}
    )

    result = compare(spec, published)

    by_name = {f.name: f for f in result.files}
    assert set(by_name) == _authored_names(spec)
    added = by_name["studies.csv"]
    assert added.verdict == "only_local"
    assert added.local_sha256 is not None and added.published_sha256 is None
    assert {f.verdict for n, f in by_name.items() if n != "studies.csv"} == {"same"}


def test_a_crlf_file_that_did_not_change_is_reported_as_same(spec: Path) -> None:
    """The comparator must hash the local side the way the publisher hashed it.

    It did not. It used `newline_normalized_file_entries`, whose normalization
    exists for the closure attestation so that rewriting line endings cannot
    un-close a module — and `manifest.inputs[]` is deliberately raw, which upstream's
    RM82 docstring states outright. Borrowing the normalizer here inverted its
    purpose: it fired on exactly the CRLF files it was meant to protect.

    Measured on the eight modules published to the production registry: 31 of the 34
    authored CSVs carry CRLF, because Python's `csv` module writes `\r\n`, so the
    per-file verdict was wrong for effectively every file of every module. The digest
    printed as "local" matched no bytes anyone had ever recorded.

    This asserts the property rather than a digest: unchanged bytes are `same`, and
    the digest reported for the local side is the digest of the bytes on disk.
    """
    crlf = spec / "variants.csv"
    body = crlf.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    crlf.write_bytes(body)
    assert b"\r\n" in crlf.read_bytes(), "the fixture did not end up with CRLF"

    result = compare(spec, manifest_of(spec))

    entry = next(f for f in result.files if f.name == "variants.csv")
    assert entry.verdict == "same", (
        f"a byte-identical CRLF file was reported {entry.verdict!r}; "
        f"local={entry.local_sha256} published={entry.published_sha256}"
    )
    assert entry.local_sha256 is not None
    assert entry.local_sha256.endswith(hashlib.sha256(crlf.read_bytes()).hexdigest())
    assert result.content == "same"


def test_the_published_toolchain_is_named_so_a_moved_digest_has_a_reason(spec: Path) -> None:
    """Item 10 of the 0.8 map: a different polars moves `artifact.digest` with nothing authored
    changed, so the libraries that wrote the published bytes are named beside the compiler."""
    toolchain = {"polars": pl.__version__, "python": platform.python_version()}
    published = manifest_of(spec).model_copy(
        update={
            "compilation": Compilation(
                compiler_version=version("just-dna-compiler"), toolchain=toolchain
            )
        }
    )
    result = compare(spec, published)

    assert result.content == "same"
    line = next(m for m in result.metadata if m.what == "toolchain")
    assert line.right == f"polars {pl.__version__}, python {platform.python_version()}"
    assert line.in_hash is False


def test_a_pre_0_8_compile_says_its_toolchain_was_not_recorded(spec: Path) -> None:
    """Unrecorded is unknown, never an empty toolchain and never a missing line."""
    published = manifest_of(spec).model_copy(
        update={"compilation": Compilation(compiler_version=version("just-dna-compiler"))}
    )
    result = compare(spec, published)

    line = next(m for m in result.metadata if m.what == "toolchain")
    assert line.right is not None and "not recorded" in line.right


# --------------------------------------------------------------------------- #
# Fact signatures and check records against a manifest a real compile wrote (F230)
# --------------------------------------------------------------------------- #
#: The two `*signature` fields that hash no derived table: the attestation's own and the
#: cryptographic signature block.
_NOT_A_FACT = {"verification.signature", "signature.signature"}


def _manifest_signature_fields() -> set[str]:
    """Every `block.field` ending in `signature`, one level into `ModuleManifest`."""
    out: set[str] = set()
    for name, f in ModuleManifest.model_fields.items():
        for t in typing.get_args(f.annotation) or (f.annotation,):
            if isinstance(t, type) and issubclass(t, BaseModel):
                out |= {f"{name}.{k}" for k in t.model_fields if k.endswith("signature")}
    return out


def test_every_manifest_fact_signature_is_paired_with_a_table() -> None:
    """Two independent producers: the manifest model's fields and the hand-kept pairing."""
    fields = _manifest_signature_fields()
    # The instrument first: if the walk found nothing, the subject was never measured.
    assert "gwas_effects.signature" in fields and "compilation.resolution_signature" in fields
    assert len(fields) >= 12, sorted(fields)
    assert fields >= _NOT_A_FACT, "an exclusion names a field that no longer exists"

    paired = {f"{b.block}.{b.field}" for b in compare_mod.FACT_BLOCKS}
    assert paired == fields - _NOT_A_FACT

    # And the other way: every derived table upstream names is hashed by one of them, under
    # one of its spellings, and each paired table has a signature function here.
    tables = {b.csv for b in compare_mod.FACT_BLOCKS}
    assert tables <= set(DERIVED_TABLE_MODELS)
    assert set(DERIVED_TABLE_MODELS) - tables == {"sources.csv"}, "only the licence twin"
    assert tables <= set(ROSTER) | set(compare_mod.SIGNED_ONLY) | {"licensing.csv"}


async def _compiled(client, spec_dir: Path, out: Path) -> ModuleManifest:
    result = await client.call_tool(
        "compile_module", {"spec_dir": str(spec_dir), "output_dir": str(out), "strict": False}
    )
    assert result.data.success, result.data
    return ModuleManifest.model_validate_json((out / "manifest.json").read_text())


def _facts(result) -> dict[str, str]:
    return {f.csv: f.verdict for f in result.facts}


async def test_a_spec_against_its_own_compile_is_same_on_every_fact_and_check(
    client, spec: Path, tmp_path: Path
) -> None:
    """The round trip, on the producer's own manifest: nothing typed here could agree by luck."""
    published = await _compiled(client, spec, tmp_path / "out")
    result = compare(spec, published)

    assert result.content == "same"
    # hfe carries these five; the published manifest names each, so each is compared.
    assert _facts(result) == {
        "clin_sig_authority_calls.csv": "same",
        "clin_sig_concordance.csv": "same",
        "gwas_effects.csv": "same",
        "licensing.csv": "same",
        "resolution.csv": "same",
    }
    assert result.checks and {c.verdict for c in result.checks} == {"same"}
    assert not [u for u in result.unknown if u.subject.endswith(".csv")], result.unknown


#: One hashed cell corrected in each table compile overlays by a different path: the fact
#: tables' loop, `read_resolution`, and the vindicating `clin_sig_concordance`.
_CORRECTIONS = {
    "gwas_effects.csv": "gwas_effects.csv,163386233,,effect_size,update,0.2",
    "resolution.csv": (
        "resolution.csv,ga4gh:VA.__fXj0w0NCSkOLYF79GvSLtpDji99L42,0,rsid,update,rs1800562"
    ),
    "clin_sig_concordance.csv": "clin_sig_concordance.csv,rs1800562,A/A,opposed,update,true",
}


@pytest.mark.parametrize("table", sorted(_CORRECTIONS))
async def test_a_correction_in_overrides_is_not_a_source_revising_its_answer(
    client, spec: Path, tmp_path: Path, table: str
) -> None:
    """F230: a compile hashes the table after `overrides.csv`; hashing the file read `moved`.

    Run against 0.48.34's raw-file hash, the gwas case read `gwas_effects.csv: moved` with
    `content: same`, the canary's exact words for an upstream source changing its answer.
    """
    (spec / "overrides.csv").write_text(
        "table,subject,member,field,operation,value,reason,decided_by,decided_at\n"
        f"{_CORRECTIONS[table]},Test: an author's correction.,test,2026-12-15\n",
        encoding="utf-8",
    )
    published = await _compiled(client, spec, tmp_path / "out")
    # The overlay must have reached the published hash, or this test measures nothing.
    block = next(b for b in compare_mod.FACT_BLOCKS if b.csv == table)
    roster = {**ROSTER, **compare_mod.SIGNED_ONLY}
    raw = compare_mod._read_sidecar(spec / table, roster[table], table)[0]
    assert getattr(getattr(published, block.block), block.field) != raw

    assert _facts(compare(spec, published))[table] == "same"
    # The replay, where the spec does not compile, lays the same overlay.
    _break_compile(spec)
    replayed = compare(spec, published)
    assert _facts(replayed)[table] == "same"
    assert {f.signature_source for f in replayed.facts if f.csv == table} == {"replayed"}


async def test_an_overrides_file_that_does_not_load_is_unknown_never_moved(
    client, spec: Path, tmp_path: Path
) -> None:
    """Every row refused leaves no overlay to apply; the raw hash must not stand in for it."""
    published = await _compiled(client, spec, tmp_path / "out")
    (spec / "overrides.csv").write_text(
        "table,subject,member,field,operation,value,reason,decided_by,decided_at\n"
        "gwas_effects.csv,163386233,,effect_size,rewrite,0.2,Test.,test,2026-12-15\n",
        encoding="utf-8",
    )
    result = compare(spec, published)
    assert _facts(result)["gwas_effects.csv"] == "unknown"
    assert "moved" not in _facts(result).values()
    notes = [u.reason for u in result.unknown if u.subject == "gwas_effects.csv (local)"]
    assert notes and "overrides.csv" in notes[0]


async def test_both_licence_spellings_and_an_empty_table_compare_nothing(
    client, spec: Path, tmp_path: Path
) -> None:
    published = await _compiled(client, spec, tmp_path / "out")
    shutil.copy(spec / "sources.csv", spec / "licensing.csv")
    header = (spec / "gwas_effects.csv").read_text(encoding="utf-8").splitlines()[0]
    (spec / "gwas_effects.csv").write_text(header + "\n", encoding="utf-8")

    result = compare(spec, published)
    facts = _facts(result)
    assert facts["licensing.csv"] == "unknown" and facts["gwas_effects.csv"] == "unknown"
    reasons = {u.subject: u.reason for u in result.unknown}
    assert "both licensing.csv and sources.csv" in reasons["licensing.csv"]
    assert "header only" in reasons["gwas_effects.csv (local)"]
    # The pair is also what a compile refuses, so every other fact here was replayed.
    assert "same table in two places" in reasons["compile (local)"]

    # With one spelling left the compile answers, and the empty table is its answer to give.
    (spec / "licensing.csv").unlink()
    result = compare(spec, published)
    assert _facts(result)["licensing.csv"] == "same"
    assert _facts(result)["gwas_effects.csv"] == "unknown"
    reasons = {u.subject: u.reason for u in result.unknown}
    assert "compile (local)" not in reasons
    assert "publishes no signature for it" in reasons["gwas_effects.csv (local)"]


async def test_a_moved_fact_cell_moves_its_signature_and_a_fetched_at_does_not(
    client, spec: Path, tmp_path: Path
) -> None:
    published = await _compiled(client, spec, tmp_path / "out")
    path = spec / "gwas_effects.csv"
    text = path.read_text(encoding="utf-8")

    # `fetched_at` is outside every fact signature: a re-run on the same answer.
    assert "2026-08-17T19:02:51Z" in text
    path.write_text(text.replace("2026-08-17T19:02:51Z", "2026-12-15T00:00:00Z"), encoding="utf-8")
    assert _facts(compare(spec, published))["gwas_effects.csv"] == "same"

    # An effect size is inside it.
    assert ",0.1253,beta," in text
    path.write_text(text.replace(",0.1253,beta,", ",0.2,beta,", 1), encoding="utf-8")
    result = compare(spec, published)
    assert result.content == "same"
    assert _facts(result)["gwas_effects.csv"] == "moved"
    # F236: the next step names the moved fact, never "Nothing to chase" beside it.
    assert "Nothing to chase" not in result.next_step
    assert "gwas_effects.csv" in result.next_step and "registry_download" in result.next_step


async def test_a_stale_local_record_still_lists_the_published_records(
    client, spec: Path, tmp_path: Path
) -> None:
    """F237: the spec's own records went stale (an authored edit after they were taken), so
    none is compared; the published version's records are still listed, each `unknown`."""
    published = await _compiled(client, spec, tmp_path / "out")
    assert published.verification is not None and published.verification.checks
    path = spec / "variants.csv"
    text = path.read_text(encoding="utf-8")
    assert ",risk" in text
    path.write_text(text.replace(",risk", ",neutral", 1), encoding="utf-8")

    result = compare(spec, published)
    assert any("describe other bytes" in u.reason for u in result.unknown)
    assert {c.check: c.right_subjects for c in result.checks} == {
        r.check: r.subjects for r in published.verification.checks
    }
    assert {c.verdict for c in result.checks} == {"unknown"}


async def test_a_licence_edit_moves_its_signature_and_says_an_author_can_move_it(
    client, spec: Path, tmp_path: Path
) -> None:
    published = await _compiled(client, spec, tmp_path / "out")
    path = spec / "sources.csv"
    rows = path.read_text(encoding="utf-8").splitlines()
    assert len(rows) > 2, "need a row to drop and one to keep"
    path.write_text("\n".join(rows[:-1]) + "\n", encoding="utf-8")

    result = compare(spec, published)
    licence = next(f for f in result.facts if f.csv == "licensing.csv")
    assert result.content == "same" and licence.verdict == "moved"
    assert licence.reading and "authored licence edit" in licence.reading


async def test_a_check_that_compared_nothing_on_one_side_has_moved(
    client, spec: Path, tmp_path: Path
) -> None:
    """F223's shape across the wire: the published record compared rows, this one none."""
    published = await _compiled(client, spec, tmp_path / "out")
    assert published.verification is not None
    first = published.verification.checks[0]
    assert first.subjects > 0, "the fixture's first check should compare something"
    emptied = first.model_copy(update={"subjects": 0})
    doctored = published.model_copy(
        update={
            "verification": published.verification.model_copy(
                update={"checks": [emptied, *published.verification.checks[1:]]}
            )
        }
    )
    verdicts = {c.check: c.verdict for c in compare(spec, doctored).checks}
    assert verdicts[first.check] == "moved"
    assert {v for c, v in verdicts.items() if c != first.check} == {"same"}


async def test_uncited_literature_is_unknown_in_the_replay_never_moved(
    client, spec: Path, tmp_path: Path
) -> None:
    """A compile hashes only the cited rows; the replay does not rebuild the subset, and says so.

    One row for a PMID hfe's studies cite (every other cell unchecked), and one real row
    from the sirt6 reference that nothing in hfe cites.
    """
    sirt6 = (REFERENCE.parents[1] / "benchmarks/sirt6/reference/literature.csv").read_text(
        encoding="utf-8"
    ).splitlines()
    header, uncited = sirt6[0], sirt6[1]
    cited = "10348824" + "," * header.count(",")
    assert "10348824" in (spec / "studies.csv").read_text(encoding="utf-8")
    (spec / "literature.csv").write_text("\n".join([header, cited, uncited]) + "\n")
    published = await _compiled(client, spec, tmp_path / "out")
    assert published.literature is not None and published.literature.row_count == 1

    # The compile keeps the same subset the published one did.
    assert _facts(compare(spec, published))["literature.csv"] == "same"

    _break_compile(spec)
    result = compare(spec, published)
    assert _facts(result)["literature.csv"] == "unknown"
    notes = [u.reason for u in result.unknown if u.subject == "literature.csv (local)"]
    assert notes and "cited" in notes[0]

    # And with the uncited row gone, the comparison is made.
    (spec / "literature.csv").write_text("\n".join([header, cited]) + "\n")
    assert _facts(compare(spec, published))["literature.csv"] == "same"


async def test_literature_a_bin_table_alone_cites_gets_its_signature(
    client, tmp_path: Path
) -> None:
    """RM150's case: the replay reads `studies.csv` citations only, the compile every table's.

    The reference's own bins cite PMID 29735722; its study row is pointed at another real paper
    so the bins are the only thing citing that one.
    """
    spec = tmp_path / "spec"
    shutil.copytree(REFERENCE_EXAMPLES.parent / "mt3243_heteroplasmy", spec)
    studies = spec / "studies.csv"
    text = studies.read_text(encoding="utf-8")
    assert text.count("29735722") == 1
    studies.write_text(text.replace("29735722", "11788828"), encoding="utf-8")
    assert "29735722" in (spec / "heteroplasmy.csv").read_text(encoding="utf-8")
    header = (REFERENCE.parents[1] / "benchmarks/sirt6/reference/literature.csv").read_text(
        encoding="utf-8"
    ).splitlines()[0]
    (spec / "literature.csv").write_text(f"{header}\n29735722{',' * header.count(',')}\n")
    published = await _compiled(client, spec, tmp_path / "out")
    assert published.literature is not None and published.literature.row_count == 1

    result = compare(spec, published)
    fact = next(f for f in result.facts if f.csv == "literature.csv")
    assert (fact.verdict, fact.signature_source) == ("same", "compiled")


@pytest.mark.parametrize(
    "reference",
    [
        "reference_examples/hfe_hemochromatosis",
        "reference_examples/cyp2c19_star_alleles",
        "reference_examples/metaprs_cad",
        "benchmarks/sirt6/reference",
    ],
)
async def test_the_replay_and_the_compile_give_one_signature(
    client, tmp_path: Path, reference: str
) -> None:
    """Two producers: upstream's manifest builder, and the replay of its steps made here."""
    spec = tmp_path / "spec"
    shutil.copytree(REFERENCE_EXAMPLES.parent / reference, spec)
    published = await _compiled(client, spec, tmp_path / "out")
    compiled = compare(spec, published)
    assert compiled.facts, "nothing was compared"
    assert {f.signature_source for f in compiled.facts} == {"compiled"}

    _break_compile(spec)
    replayed = compare(spec, published)
    assert {f.signature_source for f in replayed.facts} == {"replayed"}
    assert {f.csv: f.left_signature for f in replayed.facts} == {
        f.csv: f.left_signature for f in compiled.facts
    }
    named = [u.reason for u in replayed.unknown if u.subject == "compile (local)"]
    assert named and "<<REPLACE>>" in named[0], "the refusal is quoted, not summarised"


async def test_a_catalog_term_fetched_again_and_changed_moves_the_scoring_fact(
    client, tmp_path: Path
) -> None:
    """RM542: the one reference example binding a PGS Catalog score (PGS002262), from format's
    v0.12.0 tag. Its `catalog_terms_signature` comes from upstream's manifest builder, ours from
    the replay; one changed weight in the stored terms has to move it, and only it."""
    spec = tmp_path / "spec"
    shutil.copytree(REFERENCE_EXAMPLES / "metaprs_cad", spec)
    published = await _compiled(client, spec, tmp_path / "out")
    assert published.scoring is not None and published.scoring.catalog_terms_signature
    same = _facts(compare(spec, published))
    assert same["catalog_score_terms.csv"] == "same" and set(same.values()) == {"same"}

    terms = spec / "catalog_score_terms.csv"
    with terms.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) > 500, "the whole score, or the edit below proves little"
    rows[0]["coefficient"] = str(float(rows[0]["coefficient"]) * 2)
    with terms.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    moved = {name: v for name, v in _facts(compare(spec, published)).items() if v != "same"}
    assert moved == {"catalog_score_terms.csv": "moved"}


async def test_a_sidecar_the_registry_made_is_not_called_removed(
    client, spec: Path, tmp_path: Path
) -> None:
    """F261: published from a spec with no sidecars, the registry wrote them while publishing."""
    published = await _compiled(client, spec, tmp_path / "out")
    assert published.verification is not None and published.verification.checks
    for name in ("resolution.csv", "sources.csv", "verification.json"):
        (spec / name).unlink()

    result = compare(spec, published)
    assert result.content == "same"
    reasons = {u.subject: u.reason for u in result.unknown}
    for csv_name in ("resolution.csv", "licensing.csv"):
        assert "it was never here" in reasons[csv_name], reasons
    assert {c.verdict for c in result.checks} == {"right_only"}
    count = len(published.verification.checks)
    assert f"{count} check record(s) are in the published version only" in result.next_step
    assert "differ" not in result.next_step and "Nothing to chase" not in result.next_step


async def test_a_compile_that_cannot_write_falls_back_and_says_so(
    client, spec: Path, tmp_path: Path
) -> None:
    """An unwritable scratch folder costs the compile, never the comparison."""
    published = await _compiled(client, spec, tmp_path / "out")
    blocked = tmp_path / "a-file"
    blocked.write_text("not a directory")
    result = _compare_published(
        spec, "GRCh38", "ns/m@1.0.0", "prod", published, blocked / "scratch"
    )
    assert {f.signature_source for f in result.facts} == {"replayed"}
    assert set(_facts(result).values()) == {"same"}
    assert any(u.subject == "compile (local)" for u in result.unknown)


def test_one_function_holds_the_resolution_pin() -> None:
    """A second call to upstream's compile is a second place to lose `resolve_with_ensembl=True`,
    and losing it compiles every row with no position, successfully. Read off the syntax tree, so
    neither an import alias of the function nor the call's layout hides one."""
    src = Path(compare_mod.__file__).parent
    calls: dict[str, list[ast.Call]] = {}
    for path in src.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("just_dna"):
                assert "compile_module" not in {a.name for a in node.names}, path.name
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
            if name == "compile_module":
                calls.setdefault(path.name, []).append(node)
    assert set(calls) == {"_shared.py"} and len(calls["_shared.py"]) == 1
    keywords = {k.arg: k.value for k in calls["_shared.py"][0].keywords}
    pin = keywords["resolve_with_ensembl"]
    assert isinstance(pin, ast.Constant) and pin.value is True
