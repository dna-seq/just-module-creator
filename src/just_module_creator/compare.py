"""Compare two spec directories — what moved, at three grains, with no network.

`RM19`, built from `docs/DESIGN-version-compare.md`. A comparator answers *what
moved*, never *which side is right*: the source is not automatically newer than
what an author wrote, and a later version is not automatically more correct than
an earlier one — the published corpus contains a version that reverted its
predecessor's rewrite.

Three grains in one report, always, because the caller does not yet know which one
they need — that is why they called:

1. **signature** — `content_signature` both sides;
2. **table** — presence, row counts, added and removed;
3. **rows** — grouped by the **set of columns that changed**, which is what makes
   the row level readable on a large module. 1,190 rows changing in one column for
   one reason is one fact printed 1,190 times; grouped, it is one line.

Two rules the implementation turns on:

* **Compare the parsed models' `model_dump(mode="json")`, never the CSV text and
  never the parquet.** It is the same normalization `content_signature` applies, so
  the row level cannot contradict the signature level, and formatting differences —
  trailing zeros, a leading `+`, scientific notation — become invisible for free.
* **Never pair rows whose natural key changed.** One removed and one added, never
  one changed. Pairing asserts *this row became that row*, which is a claim about
  identity that two directory listings cannot support.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import yaml
from just_dna_compiler import compiler, draft
from just_dna_compiler.compiler import authored_input_entries
from just_dna_compiler.hints import DERIVED_TABLE_MODELS
from just_dna_format import integrity, layout
from just_dna_format.literature import LiteratureRow
from just_dna_format.manifest import VerificationRecord
from just_dna_format.overrides import (
    LOSSY_OVERLAY_TABLES,
    OVERRIDABLE_TABLES,
    VINDICATING_OVERLAY_TABLES,
    OverrideRow,
    apply_overrides,
)
from just_dna_format.spec import StudyRow
from just_dna_format.verification import attestation_failure, module_binding, read_verification
from pydantic import BaseModel

#: Authored tables whose edits move `sources.signature` rather than
#: `content_signature`. Hand-authored and outside the compiler's table roster, so
#: an author who edits a licence cell and watches `content_signature` concludes
#: nothing happened. Measured on `hfe_hemochromatosis`.
_SOURCE_SCOPED = {"licensing.csv", "sources.csv"}

_UNKEYED_NOTE = (
    "this kind has no equality key — upstream's `natural_key` returns None for the "
    "binning kinds on purpose, because two bins conflict by overlapping ranges "
    "within a group rather than by being equal. Rows are counted, never paired."
)


@dataclass
class LoadedTable:
    """One authored table, read as models. `errors` means it could not be read."""

    csv: str
    path: Path
    spelling: str
    rows: list[BaseModel] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def readable(self) -> bool:
        return not self.errors


def read_build(spec_dir: Path) -> tuple[str | None, dict[str, Any]]:
    """The declared genome build, and the `module:` block, from `module_spec.yaml`.

    Read as declared, not through `compiler.load_spec`, which raises on a spec it finds
    incomplete; a comparison must still read both sides (F67, as `audit.read_spec`).
    """
    path = spec_dir / "module_spec.yaml"
    if not path.is_file():
        return None, {}
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return None, {}
    if not isinstance(doc, dict):
        return None, {}
    module = doc.get("module") if isinstance(doc.get("module"), dict) else {}
    return doc.get("genome_build"), {**(module or {}), "genome_build": doc.get("genome_build")}


def spec_error(spec_dir: Path) -> str | None:
    """Why `module_spec.yaml` does not load through `compiler.load_spec`, or None when it does.

    0.15 (RM748): `content_signature` raises on such a spec while `spec_tables` still reads its
    tables under GRCh38 with no `defaults:` folded, so a row diff built on that reading would
    report a value moved into `defaults:` as a change the signature never saw.
    """
    try:
        compiler.load_spec(spec_dir / "module_spec.yaml")
    except (ValueError, OSError) as exc:
        return str(exc) or type(exc).__name__
    return None


def _load_one(spec_dir: Path, name: str, genome_build: str) -> LoadedTable:
    """One authored table read on its own, WITHOUT the `defaults:` fold.

    The fallback path and the licensing table, and nothing else — see `authored_tables`.
    """
    path = spec_dir / name
    table = LoadedTable(csv=layout.preferred_spelling(name), path=path, spelling=name)
    rows, errors, _ = compiler.load_csv_rows(path, draft.DRAFTABLE[name], name, genome_build)
    if errors:
        table.errors = list(errors)
    else:
        table.rows = list(rows)
    return table


def authored_tables(spec_dir: Path, genome_build: str = "GRCh38") -> dict[str, LoadedTable]:
    """Every authored table on disk, keyed by its **preferred** spelling.

    A module carrying the deprecated `sources.csv` spelling is compared against one
    carrying `licensing.csv` as the same table — they are one table with one model,
    and reporting them as two would say a file was removed and another added when
    nothing about the data moved. The spelling each side actually uses is reported
    instead.

    **The rows come from `compiler.spec_tables`, which folds `defaults:` in.** Reading
    each CSV directly is the obvious build and it silently produces a wrong answer:
    a `curator` written on every row in one version and moved into the spec's
    `defaults:` block in the next is the *same content*, and `content_signature` says so
    — measured across a pair built from `hfe_hemochromatosis`, identical digest, and this
    function reported all thirteen rows changed on `curator` and `method` before it read
    the folded rows. That put two answers in one payload disagreeing about whether
    anything moved, which teaches a reader to discount the one that is right.

    The licensing table is loaded separately because it is deliberately outside that
    roster: it is hashed by `source_signature`, not by `content_signature`, so an edit
    there moves a different hash — which is the distinction `_SOURCE_SCOPED` reports.
    """
    out: dict[str, LoadedTable] = {}
    folded: dict[str, list[Any]] = {}
    # RM748: a spec `load_spec` refuses is never folded, since `spec_tables` would read it
    # unfolded and pass that off as the folded rows; the per-table path below says what it is.
    fold_failed = spec_error(spec_dir) is not None
    try:
        if not fold_failed:
            folded, _ = compiler.spec_tables(spec_dir)
    except ValueError:
        # One data CSV will not validate, and `spec_tables` is all-or-nothing about
        # that. Fall back to reading each table alone so the comparison can still name
        # WHICH table is unreadable — an unreadable spec has no `content_signature`
        # either, so nothing is claiming agreement here that the fold would have moved.
        fold_failed = True

    for name in sorted(draft.DRAFTABLE):
        path = spec_dir / name
        if not path.is_file():
            continue
        preferred = layout.preferred_spelling(name)
        if not fold_failed and name in folded:
            table = LoadedTable(
                csv=preferred, path=path, spelling=name, rows=list(folded[name])
            )
        else:
            table = _load_one(spec_dir, name, genome_build)
        # A module carrying both spellings is upstream's error, not ours to merge:
        # keep the first seen and let the caller see the collision in `unknown`.
        out.setdefault(preferred, table)
    return out


def _dump(row: BaseModel) -> dict[str, Any]:
    return row.model_dump(mode="json")


def _key(row: BaseModel) -> tuple | None:
    return draft.natural_key(row)


def changed_columns(left: Mapping[str, Any], right: Mapping[str, Any]) -> list[str]:
    """Columns whose value differs, sorted. Compared as dumped JSON, never as text."""
    names = set(left) | set(right)
    return sorted(n for n in names if left.get(n) != right.get(n))


@dataclass
class ChangeGroup:
    columns: list[str]
    rows: int
    examples: list[dict[str, Any]]


@dataclass
class TableDiff:
    csv: str
    identity_scope: str
    presence: str
    spelling_left: str | None
    spelling_right: str | None
    rows_left: int | None
    rows_right: int | None
    row_key: str
    key_collisions: int
    unchanged: int | None
    added: int | None
    removed: int | None
    changed: list[ChangeGroup]


def _window(left: Any, right: Any, limit: int = 60) -> list[str]:
    """Render a before/after pair so the **difference** is visible, not the head.

    Truncating from the start renders two long values that differ late as two
    identical strings, which is worse than showing nothing: the reader concludes the
    tool is broken, or worse, that the row did not really change. So when both sides
    are longer than the window, the window is centred on the first character where
    they diverge.
    """
    a = "" if left is None else str(left)
    b = "" if right is None else str(right)
    if len(a) <= limit and len(b) <= limit:
        return [a, b]
    pairs = enumerate(zip(a, b, strict=False))
    cut = next((i for i, (x, y) in pairs if x != y), min(len(a), len(b)))
    start = max(0, cut - limit // 3)

    def clip(text: str) -> str:
        piece = text[start : start + limit]
        return ("…" if start else "") + piece + ("…" if start + limit < len(text) else "")

    return [clip(a), clip(b)]


def compare_table(
    csv: str,
    left: LoadedTable | None,
    right: LoadedTable | None,
    max_groups: int,
    examples_per_group: int,
) -> tuple[TableDiff, list[tuple[str, str]]]:
    """Compare one authored table. Returns the diff and any `unknown` it produced."""
    unknown: list[tuple[str, str]] = []
    scope = "sources.signature" if csv in _SOURCE_SCOPED else "content_signature"

    if left is None or right is None:
        present = right if left is None else left
        side = "right_only" if left is None else "left_only"
        rows = len(present.rows) if present and present.readable else None
        return (
            TableDiff(
                csv=csv,
                identity_scope=scope,
                presence=side,
                spelling_left=left.spelling if left else None,
                spelling_right=right.spelling if right else None,
                rows_left=rows if side == "left_only" else None,
                rows_right=rows if side == "right_only" else None,
                row_key="keyed",
                key_collisions=0,
                unchanged=None,
                added=rows if side == "right_only" else None,
                removed=rows if side == "left_only" else None,
                changed=[],
            ),
            unknown,
        )

    for side, table in (("left", left), ("right", right)):
        if not table.readable:
            unknown.append((f"{csv} ({side})", f"could not be read: {table.errors[0]}"))
    if not (left.readable and right.readable):
        return (
            TableDiff(
                csv=csv,
                identity_scope=scope,
                presence="unknown",
                spelling_left=left.spelling,
                spelling_right=right.spelling,
                rows_left=len(left.rows) if left.readable else None,
                rows_right=len(right.rows) if right.readable else None,
                row_key="keyed",
                key_collisions=0,
                unchanged=None,
                added=None,
                removed=None,
                changed=[],
            ),
            unknown,
        )

    sample = (left.rows or right.rows or [None])[0]
    keyed = sample is not None and _key(sample) is not None
    if not keyed:
        unknown.append((f"{csv} rows", _UNKEYED_NOTE))
        return (
            TableDiff(
                csv=csv,
                identity_scope=scope,
                presence="both",
                spelling_left=left.spelling,
                spelling_right=right.spelling,
                rows_left=len(left.rows),
                rows_right=len(right.rows),
                row_key="unkeyed",
                key_collisions=0,
                unchanged=None,
                added=None,
                removed=None,
                changed=[],
            ),
            unknown,
        )

    def index(rows: Sequence[BaseModel]) -> tuple[dict[tuple, dict[str, Any]], int]:
        by_key: dict[tuple, dict[str, Any]] = {}
        seen: Counter[tuple] = Counter()
        for row in rows:
            key = _key(row)
            if key is None:
                continue
            seen[key] += 1
            by_key.setdefault(key, _dump(row))
        return by_key, sum(count - 1 for count in seen.values() if count > 1)

    left_by, left_dupes = index(left.rows)
    right_by, right_dupes = index(right.rows)
    common = left_by.keys() & right_by.keys()

    grouped: dict[tuple[str, ...], list[tuple[tuple, dict[str, Any]]]] = defaultdict(list)
    unchanged = 0
    for key in common:
        columns = changed_columns(left_by[key], right_by[key])
        if not columns:
            unchanged += 1
            continue
        grouped[tuple(columns)].append((key, {}))

    groups: list[ChangeGroup] = []
    for columns, members in sorted(grouped.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        examples = []
        for key, _ in members[:examples_per_group]:
            cells = {
                name: _window(left_by[key].get(name), right_by[key].get(name))
                for name in columns
            }
            examples.append({"key": ":".join(str(part) for part in key), "cells": cells})
        groups.append(ChangeGroup(columns=list(columns), rows=len(members), examples=examples))
    if len(groups) > max_groups:
        dropped = len(groups) - max_groups
        rows_dropped = sum(g.rows for g in groups[max_groups:])
        groups = groups[:max_groups]
        unknown.append(
            (
                f"{csv} changed groups",
                f"{dropped} further group(s) covering {rows_dropped} row(s) are not listed — "
                f"raise `max_groups` above {max_groups} to see them. The counts above "
                "include them, so nothing is silently truncated.",
            )
        )

    return (
        TableDiff(
            csv=csv,
            identity_scope=scope,
            presence="both",
            spelling_left=left.spelling,
            spelling_right=right.spelling,
            rows_left=len(left.rows),
            rows_right=len(right.rows),
            row_key="keyed",
            key_collisions=left_dupes + right_dupes,
            unchanged=unchanged,
            added=len(right_by.keys() - left_by.keys()),
            removed=len(left_by.keys() - right_by.keys()),
            changed=groups,
        ),
        unknown,
    )


def content_signature_of(spec_dir: Path) -> str | None:
    """`content_signature`, or None when the spec cannot be read at all."""
    try:
        return compiler.content_signature(spec_dir)
    except Exception:  # noqa: BLE001 — any unreadable spec is `unknown`, not a crash
        return None


# --------------------------------------------------------------------------- #
# The derived side — a different question, with a different actor
# --------------------------------------------------------------------------- #
@dataclass
class DerivedDiff:
    """One machine-written sidecar. Hashed by its **facts**, never by its bytes."""

    csv: str
    verdict: str
    left_signature: str | None
    right_signature: str | None
    signature_source: str
    rows_left: int | None
    rows_right: int | None


def _read_sidecar(path: Path, sidecar: Any, name: str) -> tuple[str | None, int | None, str | None]:
    """A sidecar's fact signature and row count, or why neither could be had."""
    if not path.is_file():
        return None, None, "absent"
    rows, errors, _ = compiler.load_csv_rows(path, sidecar.model, name)
    if errors:
        return None, None, errors[0]
    return sidecar.signature(rows), len(rows), None


@dataclass(frozen=True)
class SignedTable:
    """A derived table read by its fact signature that no refresh pass re-derives."""

    model: type[BaseModel]
    signature: Callable[[Sequence[BaseModel]], str]


#: F224: the derived tables `refresh.ROSTER` does not carry, each with upstream's signature
#: function. Hand-kept because the compiler pairs table and function inside its manifest
#: builder and enumerates the pairing nowhere public; the model is upstream's own
#: (`hints.DERIVED_TABLE_MODELS`), and `test_every_derived_table_is_read_by_one_section`
#: holds these keys, `ROSTER` and the authored spellings to that roster.
_SIGNATURES: dict[str, Callable[[Sequence[BaseModel]], str]] = {
    "clin_sig_authority_calls.csv": integrity.clin_sig_authority_call_signature,
    "clin_sig_concordance.csv": integrity.clin_sig_concordance_signature,
    "expression_effects.csv": integrity.expression_effect_signature,
    # Typed over its own row model since compiler 0.15; it reads the rows `load_csv_rows`
    # gives it under that same model (`DERIVED_TABLE_MODELS`), so the cast loses nothing.
    "gwas_summary_stats.csv": cast(
        Callable[[Sequence[BaseModel]], str], integrity.gwas_summary_stat_signature
    ),
}
SIGNED_ONLY: dict[str, SignedTable] = {
    name: SignedTable(DERIVED_TABLE_MODELS[name], fn) for name, fn in _SIGNATURES.items()
}


def unread_derived(
    left_dir: Path, right_dir: Path, read: set[str]
) -> list[tuple[str, str]]:
    """Derived tables upstream names that sit on disk and no section of the report read.

    The net under the roster: a table upstream adds lands here, named, rather than being
    skipped without a line while the note promises `unknown[]` says what is not told.
    """
    return [
        (
            name,
            "a derived table upstream names, present here and read by no section of this "
            "report: nothing is said of whether it moved",
        )
        for name in sorted(DERIVED_TABLE_MODELS)
        if name not in read and ((left_dir / name).is_file() or (right_dir / name).is_file())
    ]


@dataclass
class CheckDiff:
    """One check record on each side: what it compared and what it found, not its source."""

    check: str
    verdict: str
    left: VerificationRecord | None
    right: VerificationRecord | None


def _records(spec_dir: Path) -> tuple[dict[str, VerificationRecord] | None, str | None]:
    """A side's check records by name; `{}` when it has no file; None with why when unusable."""
    path = spec_dir / layout.VERIFICATION_JSON
    if not path.is_file():
        return {}, None
    try:
        doc = read_verification(path)
    except (ValueError, OSError) as exc:
        return None, f"could not be read: {exc}"
    # F138's rule, as `audit.checks_that_never_ran` reads it: records attested over other
    # bytes describe another module, so comparing them would report on neither side.
    stale = attestation_failure(doc, module_binding(authored_input_entries(spec_dir)))
    if stale is not None:
        return None, f"its records describe other bytes, so none is compared: {stale}"
    return {r.check: r for r in doc.records}, None


def _outcome(record: VerificationRecord) -> tuple[int, int, str | None]:
    return record.subjects, record.findings, record.skipped


def compare_checks(
    left_dir: Path, right_dir: Path
) -> tuple[list[CheckDiff], list[tuple[str, str]]]:
    """Compare the two sides' `verification.json` records, check by check (F224).

    A third question beside the other two: not *did somebody edit this* nor *did a source
    answer differently*, but *what did each check compare, and what did it find*. So the
    verdict reads `subjects`, `findings` and `skipped` only. `release`, `checked_at`,
    `producer` and `detail` move on an innocent re-run and are not compared. A record over
    0 subjects where the other side compared ten is `moved`, which is the case F223 hid.
    """
    left, left_why = _records(left_dir)
    right, right_why = _records(right_dir)
    unknown = [
        (f"{layout.VERIFICATION_JSON} ({side})", why)
        for side, why in (("left", left_why), ("right", right_why))
        if why
    ]
    if left is None and right is None:
        return [], unknown
    if left is None or right is None:
        return one_sided(left, right), unknown
    return diff_records(left, right), unknown


def one_sided(
    left: Mapping[str, VerificationRecord] | None, right: Mapping[str, VerificationRecord] | None
) -> list[CheckDiff]:
    """The usable side's records, each `unknown`, when the other side's cannot be compared (F237).

    Listing none read as "the other version carries no checks"; these records describe their
    own bytes and are shown with their counts, and the verdict says nothing was compared.
    """
    return [
        CheckDiff(
            check=check,
            verdict="unknown",
            left=(left or {}).get(check),
            right=(right or {}).get(check),
        )
        for check in sorted(set(left or {}) | set(right or {}))
    ]


def diff_records(
    left: Mapping[str, VerificationRecord], right: Mapping[str, VerificationRecord]
) -> list[CheckDiff]:
    """Two record sets, check by check, on `subjects`, `findings` and `skipped` only."""
    out: list[CheckDiff] = []
    for check in sorted(set(left) | set(right)):
        a, b = left.get(check), right.get(check)
        if a is None:
            verdict = "right_only"
        elif b is None:
            verdict = "left_only"
        else:
            verdict = "same" if _outcome(a) == _outcome(b) else "moved"
        out.append(CheckDiff(check=check, verdict=verdict, left=a, right=b))
    return out


def compare_derived(
    left_dir: Path, right_dir: Path, roster: Mapping[str, Any]
) -> tuple[list[DerivedDiff], list[tuple[str, str]]]:
    """Compare the derived sidecars on their fact signatures, recomputed from disk.

    **This is a different question from the authored side and the report must not
    merge them.** The authored section answers *did somebody edit this module*; this
    one answers *did a source say something different*. A single merged count cannot
    tell an edit from an upstream revision, which is the one distinction the identity
    ledger exists to preserve.

    A fact signature is **recomputable**, not merely quotable: running upstream's own
    `*_FACT_FIELDS` over the files on disk reproduces the manifest's signatures
    exactly. So two directories can be compared with no manifest at all — and the
    provenance noise is excluded by construction rather than by our filtering, because
    `fetched_at`, `source` and `status` are not fact fields. A fresh `fetched_at`
    moves the file's bytes and moves no signature.

    **It cannot perform the canary.** Detecting that a source revised an answer means
    deleting a sidecar and re-deriving it, which is `refresh_sidecar`'s job — that tool
    knows which side it just derived, and this one only sees two recorded files. What
    a comparator adds is the case refresh cannot serve: two states no single refresh
    run produced.
    """
    out: list[DerivedDiff] = []
    unknown: list[tuple[str, str]] = []
    for name, sidecar in sorted(roster.items()):
        left_path, right_path = left_dir / name, right_dir / name
        if not left_path.is_file() and not right_path.is_file():
            continue

        left_sig, left_rows, left_why = _read_sidecar(left_path, sidecar, name)
        right_sig, right_rows, right_why = _read_sidecar(right_path, sidecar, name)

        for side, why in (("left", left_why), ("right", right_why)):
            if why and why != "absent":
                unknown.append((f"{name} ({side})", f"could not be read: {why}"))

        if left_sig is None or right_sig is None:
            # Absent on one side is knowledge when a directory listing is the
            # evidence; unreadable is not. Both land as `unknown` here because a
            # signature cannot be compared against nothing either way.
            verdict = "unknown"
            if left_why == "absent" and right_why is None:
                unknown.append((name, "present on the right only, so there is nothing to compare"))
            elif right_why == "absent" and left_why is None:
                unknown.append((name, "present on the left only, so there is nothing to compare"))
        else:
            verdict = "same" if left_sig == right_sig else "moved"

        out.append(
            DerivedDiff(
                csv=name,
                verdict=verdict,
                left_signature=left_sig,
                right_signature=right_sig,
                signature_source="recomputed",
                rows_left=left_rows,
                rows_right=right_rows,
            )
        )
    return out, unknown


# --------------------------------------------------------------------------- #
# A spec directory against a published manifest's fact signatures
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class FactBlock:
    """One fact signature a manifest publishes, and the derived table it hashes."""

    csv: str
    block: str
    field: str
    rows_field: str | None
    #: What a move means where "a source revised an answer" would overclaim.
    reading: str | None = None


_LICENCE_READING = (
    "an authored licence edit moves this too, and licensing.csv sits outside "
    "content_signature, so `content: same` does not mean nobody edited it"
)
_RESOLUTION_READING = (
    "carries rows an author placed by hand (`source=\"manual\"`) beside a source's, so a move "
    "is a source's answer, a hand placement, or a row left behind here for a variant the module no "
    "longer names, which a registry's own copy lacks: `validate_module` names such rows"
)

#: Every fact signature `ModuleManifest` carries, with the table each is computed over.
#: Hand-kept because the compiler pairs them inside its manifest builder and enumerates the
#: pairing nowhere public. `test_every_manifest_fact_signature_is_paired_with_a_table` holds
#: it against the manifest model's own fields and `hints.DERIVED_TABLE_MODELS`, both ways.
FACT_BLOCKS: tuple[FactBlock, ...] = (
    FactBlock(
        "catalog_score_terms.csv",
        "scoring",
        "catalog_terms_signature",
        None,
        "the PGS Catalog's scoring files for the scores pgs.csv binds: a move is a file fetched "
        "again and changed, or a binding added or dropped; `scoring_digest` in pgs.csv says "
        "which terms the author pinned",
    ),
    FactBlock(
        "clin_sig_authority_calls.csv", "clin_sig_concordance", "calls_signature", "call_count"
    ),
    FactBlock("clin_sig_concordance.csv", "clin_sig_concordance", "signature", "row_count"),
    FactBlock("clinical_assertions.csv", "clinical_assertions", "signature", "row_count"),
    FactBlock("colocalisations.csv", "colocalisations", "signature", "row_count"),
    FactBlock("consequences.csv", "consequences", "signature", "row_count"),
    FactBlock("expression_effects.csv", "expression_effects", "signature", "row_count"),
    FactBlock("frequencies.csv", "frequency", "signature", "row_count"),
    FactBlock("gene_metrics.csv", "gene_metrics", "signature", "row_count"),
    FactBlock("gene_validity.csv", "gene_validity", "signature", "row_count"),
    FactBlock("gwas_effects.csv", "gwas_effects", "signature", "row_count"),
    FactBlock("gwas_summary_stats.csv", "gwas_summary_stats", "signature", "row_count"),
    FactBlock("ld_pairs.csv", "ld_pairs", "signature", "row_count"),
    FactBlock("licensing.csv", "sources", "signature", "row_count", _LICENCE_READING),
    FactBlock("literature.csv", "literature", "signature", "row_count"),
    FactBlock("locus_to_gene.csv", "locus_to_gene", "signature", "row_count"),
    FactBlock("resolution.csv", "compilation", "resolution_signature", None, _RESOLUTION_READING),
)

#: Every spelling of each table, preferred first: one table, read under either name (CLAUDE.md §2).
_SPELLINGS: dict[str, tuple[str, ...]] = {
    preferred: (
        preferred,
        *sorted(
            name
            for name in DERIVED_TABLE_MODELS
            if name != preferred and layout.preferred_spelling(name) == preferred
        ),
    )
    for preferred in {layout.preferred_spelling(name) for name in DERIVED_TABLE_MODELS}
}

_LICENCE_TABLE = SignedTable(DERIVED_TABLE_MODELS["licensing.csv"], integrity.source_signature)


@dataclass
class PublishedFact:
    """One fact signature: this directory's and the published manifest's.

    `source` says where this directory's came from: `compiled` (a scratch compile's manifest),
    `replayed` (rebuilt from the file, where that compile refused) or `unavailable`.
    """

    block: FactBlock
    verdict: str
    source: str
    local: str | None
    published: str | None
    rows_local: int | None
    rows_published: int | None


def _attr(obj: object, name: str) -> object:
    return getattr(obj, name, None) if obj is not None else None


def _locate(spec_dir: Path, csv: str) -> tuple[Path | None, str | None]:
    """The table's file under whichever spelling is present; both present is an error."""
    names = _SPELLINGS.get(csv, (csv,))
    present = [spec_dir / n for n in names if (spec_dir / n).is_file()]
    if len(present) > 1:
        return None, (
            f"both {' and '.join(names)} are present; they are one table, and a compile refuses "
            "the pair, so neither is compared"
        )
    return (present[0] if present else None), None


def _load_overrides(spec_dir: Path) -> tuple[list[Any], str | None]:
    path = spec_dir / "overrides.csv"
    if not path.is_file():
        return [], None
    rows, errors, _ = compiler.load_csv_rows(path, OverrideRow, path.name)
    return rows, (f"overrides.csv could not be read: {errors[0]}" if errors else None)


def _as_compiled(
    spec_dir: Path,
    csv: str,
    path: Path,
    table: Any,
    overrides: list[Any],
    overrides_why: str | None,
) -> tuple[str | None, int | None, str | None]:
    """A table's signature over the rows a compile hashes, or why that view is not rebuilt here.

    A compile hashes the table as the module asserts it: after `overrides.csv` is laid over it,
    and for `literature.csv` only the rows something cites (`split_cited_literature`). Hashing
    the file instead reads every corrected module as a source that changed its answer, which is
    what this did through 0.48.34 (F230). Both steps use upstream's public functions with the
    compile's own arguments; where one cannot be rebuilt, the answer is a reason, never a
    signature that could read as `moved`.
    """
    rows, errors, _ = compiler.load_csv_rows(path, table.model, path.name)
    if errors:
        return None, None, f"could not be read: {errors[0]}"
    # The reason first: an overrides.csv whose every row fails to load leaves `overrides`
    # empty, and hashing the raw file then could read `moved`.
    if csv in OVERRIDABLE_TABLES and overrides_why:
        return None, None, f"{overrides_why}, so the corrected view a compile hashes is unknown"
    if csv in OVERRIDABLE_TABLES and overrides:
        # The compile's own argument: `resolution.csv` is in the lossy set too.
        lossy = csv in LOSSY_OVERLAY_TABLES or csv in VINDICATING_OVERLAY_TABLES
        rows, apply_errors, _ = apply_overrides(
            csv, rows, overrides, defer_unmatched=lossy
        )
        if apply_errors:
            return None, None, f"overrides.csv does not apply cleanly: {apply_errors[0]}"
    if csv == "literature.csv":
        studies_path = spec_dir / "studies.csv"
        studies, study_errors, _ = (
            compiler.load_csv_rows(studies_path, StudyRow, studies_path.name)
            if studies_path.is_file()
            else ([], [], [])
        )
        if study_errors:
            return None, None, f"studies.csv could not be read: {study_errors[0]}"
        # Without the citing tables `kept` is a subset of what a compile keeps, so the two are
        # equal exactly when nothing is dropped; anything dropped is not rebuilt here.
        _kept, dropped = compiler.split_cited_literature(
            cast(list[LiteratureRow], rows), studies
        )
        if dropped:
            return None, len(rows), (
                f"{len(dropped)} row(s) are cited by no study, and a compile hashes only the rows "
                "something cites; rows a citing table names are not rebuilt here, so the "
                "published view is unknown"
            )
    if not rows:
        # A compile publishes no block for an empty table; a header-only file is that case.
        return None, 0, "header only, and a compile publishes no signature for an empty table"
    return table.signature(rows), len(rows), None


def _block_values(manifest: object, fb: FactBlock) -> tuple[str | None, int | None]:
    """One fact's signature and row count off a manifest, published or compiled here."""
    block = _attr(manifest, fb.block)
    signature = _attr(block, fb.field)
    rows = _attr(block, fb.rows_field) if fb.rows_field else None
    return (
        None if signature is None else str(signature),
        rows if isinstance(rows, int) else None,
    )


def published_facts(
    spec_dir: Path, manifest: object, roster: Mapping[str, Any], compiled: object = None
) -> tuple[list[PublishedFact], list[tuple[str, str]]]:
    """Each fact signature the manifest carries or this directory would, side by side.

    `compiled` is the manifest of a scratch compile of this directory, read the same way as the
    published one: the producer's own answer, every citing table included (RM150). Without it
    (the directory does not compile yet) each table is replayed by `_as_compiled`.

    `roster` maps a table to its row model and signature function, for the replay (the tool
    passes `refresh.ROSTER` with `SIGNED_ONLY`); the licence table is added here.
    """
    tables = {**roster, "licensing.csv": _LICENCE_TABLE}
    overrides, overrides_why = _load_overrides(spec_dir) if compiled is None else ([], None)
    out: list[PublishedFact] = []
    unknown: list[tuple[str, str]] = []
    for fb in FACT_BLOCKS:
        published, rows_published = _block_values(manifest, fb)
        path, why = _locate(spec_dir, fb.csv)
        local: str | None = None
        rows_local: int | None = None
        if compiled is not None:
            local, rows_local = _block_values(compiled, fb)
            if local is None and published is None:
                continue  # neither compile hashed the table: one fact, nothing to report
            if local is None and path is not None:
                why = (
                    "present here, and a compile of this directory publishes no signature for "
                    "it: no row in it is one a compile hashes (a header-only table, or "
                    "literature nothing cites)"
                )
        elif path is not None and why is None:
            table = tables.get(fb.csv)
            if table is None:
                why = "no signature function is paired with it here"
            else:
                local, rows_local, why = _as_compiled(
                    spec_dir, fb.csv, path, table, overrides, overrides_why
                )
        if local is None and published is None and why is None:
            continue
        if local is not None and published is not None:
            verdict = "same" if local == published else "moved"
        else:
            verdict = "unknown"
            if path is not None and why is not None:
                if published is None and rows_local == 0:
                    continue  # empty here, absent there: one fact, nothing to report
                unknown.append((f"{fb.csv} (local)", why))
            elif path is None and why is not None:
                unknown.append((fb.csv, why))
            elif published is None:
                unknown.append((
                    fb.csv,
                    "present here and absent from the published manifest: added or filled "
                    "since, or empty then, so there is nothing to compare",
                ))
            else:
                unknown.append((
                    fb.csv,
                    "published, and absent from this directory, so there is nothing to compare. "
                    "Either it was removed since, or it was never here: a registry enriches a "
                    "spec while publishing and writes tables its author did not send",
                ))
        out.append(
            PublishedFact(
                block=fb,
                verdict=verdict,
                source="unavailable"
                if local is None
                else ("replayed" if compiled is None else "compiled"),
                local=local,
                published=published,
                rows_local=rows_local,
                rows_published=rows_published,
            )
        )
    return out, unknown


def published_records(
    spec_dir: Path, manifest: object
) -> tuple[list[CheckDiff], list[tuple[str, str]]]:
    """This directory's `verification.json` records against the ones the manifest published."""
    local, why = _records(spec_dir)
    unknown: list[tuple[str, str]] = []
    if why:
        unknown.append((f"{layout.VERIFICATION_JSON} (local)", why))
    verification = _attr(manifest, "verification")
    if verification is None:
        unknown.append((
            "verification (published)",
            "the published manifest carries no verification block, so no check record is "
            "compared: unknown, not 'none ran'",
        ))
        return [], unknown
    records = cast(list[VerificationRecord], _attr(verification, "checks") or [])
    published = {r.check: r for r in records}
    if local is None:
        return one_sided(None, published), unknown
    return diff_records(local, published), unknown
