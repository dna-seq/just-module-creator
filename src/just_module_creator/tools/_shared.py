"""Conversion helpers shared by the tool modules.

Everything here exists to carry upstream's own answer across the MCP boundary
without editing it. The upstream dataclasses distinguish error/warning/info and
applied/refused; these converters preserve that field-for-field instead of
flattening it, because an ``applied: false`` records what the *compiler* did and
restating it as ours would misreport another layer's act. Three-valued answers
stay three-valued for the separate reason that an unasked question is never a
passed check.

This says nothing about what *this* layer may write. It may write; see
CLAUDE.md §2. What it may not do is launder its own writes as upstream's.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Container, Mapping, Sequence
from importlib import metadata
from pathlib import Path
from typing import Any

from fastmcp import Context
from fastmcp.exceptions import ToolError
from just_dna_compiler import compiler
from just_dna_compiler.models import CompilationResult
from just_dna_enricher.answer_store import StoreSetting, answer_run
from just_dna_enricher.locations import default_ensembl_cache_dir
from just_dna_format.pgs import PgsRow
from just_dna_format.vocab import VALID_DECLARED_USE
from mcp_types.version import MODERN_PROTOCOL_VERSIONS

from just_module_creator.models import (
    UPSTREAM,
    LintAlteration,
    LintFinding,
    PublishedVersion,
    SchemaVersions,
)
from just_module_creator.settings import Settings

# Read once, at import, and deliberately: a running process keeps the modules it
# already imported, so re-reading package metadata per call would report a
# version this process is not actually executing the moment anything upgrades the
# environment underneath it (`uv sync` while a stdio server is alive). Read here,
# the stamp describes the code that produced the answer — which is the whole
# point of stamping it.
_SCHEMA_VERSIONS = SchemaVersions(
    format_version=metadata.version("just-dna-format"),
    compiler_version=metadata.version("just-dna-compiler"),
)
# What a compile ran on, read at import for the same reason (issue #12): the
# manifest's `compilation.toolchain` names polars and python only, so a consumer
# whose own environment moved to a newer just-dna had no reading of the release
# that actually wrote its artifact. The plugin is first: two sessions of one
# repository can serve from two cached plugin copies on the same day.
_BUILT_WITH: dict[str, str] = {
    name: metadata.version(name)
    for name in (
        "just-module-creator",
        "just-dna-format",
        "just-dna-compiler",
        "just-dna-enricher",
    )
}


log = logging.getLogger(__name__)


async def narrate(ctx: Context, message: str) -> None:
    """Tell the caller what a long tool is doing, in whichever mode it is running.

    fastmcp 4 runs a `task=True` tool as a background task whenever the client
    declared the tasks extension (its own in-memory client does), and a worker
    context carries no live session — status is polled — so `ctx.info` raises
    there; on the 2026-07-28 wire the logging capability is deprecated outright
    (SEP-2577). `report_progress` reaches both modes, so the sentence rides on it
    as the status message, and stderr keeps it for the operator.
    """
    log.info(message)
    await ctx.report_progress(progress=0, message=message)


def resolve_dir(raw: str, settings: Settings, *, must_exist: bool = True) -> Path:
    """Resolve a user-supplied directory, honouring ``JMC_WORKSPACE``.

    ``workspace`` is a containment boundary, not a convenience: an MCP server
    reachable over HTTP would otherwise compile into any path the process can
    write. Unset (the default) means no restriction, which is right for stdio.
    """
    path = Path(raw).expanduser()
    try:
        path = path.resolve()
    except OSError as exc:  # pragma: no cover - unusual filesystem states
        raise ToolError(f"Cannot resolve path {raw!r}: {exc}") from exc

    if settings.workspace:
        root = Path(settings.workspace).expanduser().resolve()
        if not path.is_relative_to(root):
            raise ToolError(
                f"{path} is outside the configured workspace {root}. "
                "Set JMC_WORKSPACE to widen it, or pass a path inside it."
            )

    if must_exist and not path.is_dir():
        raise ToolError(f"{path} is not an existing directory.")
    return path


def compiled_by() -> str:
    """The manifest's `compilation.compiled_by` for a compile this server runs (F298, issue #12).

    The plugin and its release, so a consumer reading only the artifact learns which plugin copy
    wrote it; `compiler_version` and `toolchain` beside it name the rest. Upstream leaves the field
    null for a local compile, and verifies a registry download by its one trusted value,
    `marketplace-server`, which the registry's own rebuild stamps: this string can never equal it,
    so a local artifact still reads as local. It is outside `artifact.digest` and outside the
    release records' comparison ("an environment fact"), so no digest or signature moves.
    """
    return f"just-module-creator {_BUILT_WITH['just-module-creator']}"


def compile_pinned(spec_dir: Path, output_dir: Path, *, strict: bool) -> CompilationResult:
    """The one call this package makes to upstream's compile, with resolution held on.

    `resolve_with_ensembl` stays True with no cache: despite the name it is the master switch
    for ALL resolution, an injected `resolution.csv` included. Turning it off compiles every
    row with `chrom=None` and still succeeds (CLAUDE.md §2, upstream `S14`).
    """
    return compiler.compile_module(
        spec_dir,
        output_dir,
        resolve_with_ensembl=True,
        ensembl_cache=None,
        strict=strict,
        compiled_by=compiled_by(),
    )


def resolve_source(raw: str, settings: Settings) -> Path:
    """A user-supplied file *or* directory, under `resolve_dir`'s containment.

    For an argument that names a snapshot either way, such as a built STRchive
    directory or a bare `STRchive-loci.json`: `resolve_dir` refuses the file.
    """
    path = resolve_dir(raw, settings, must_exist=False)
    if not path.exists():
        raise ToolError(f"{path} does not exist.")
    return path


# 0.12 (RM542 C2): upstream's `enrich` takes `declared_use` and writes it into one place only,
# the PGS Catalog licence rows `commit_catalog_terms` adds when the module binds a Catalog score
# (`pgs.csv` with `model`) and the pass fetched its scoring file. `prepare_catalog_terms` takes no
# use, so `unstated` gates nothing there. Asking every resolution run for a licence position that
# would land nowhere was the rejected option (a): the refusal's "writes it as the declared_use of
# its source's licence row" would be false for every module without a bound score. Reversal recipe:
# set `records_declared_use=True` on refresh's `enrich` pass, drop `declared_use_when`, and make
# `enrich_module`'s `use` required whenever online; `test_refresh`'s signature test then holds it.
def binds_catalog_scores(spec_dir: Path) -> bool:
    """Whether `pgs.csv` binds a local model to a PGS Catalog score, so `enrich` records a licence.

    Read with upstream's own loader and row model. A `pgs.csv` that does not load says nothing about
    its bindings; it answers true, so the caller asks for `use` rather than assume none is needed
    (upstream's pass refuses that file anyway).
    """
    path = spec_dir / "pgs.csv"
    if not path.exists():
        return False
    rows, errors, _ = compiler.load_csv_rows(path, PgsRow, "pgs.csv")
    return bool(errors) or any(row.model for row in rows)


def normalize_declared_use(use: str) -> str:
    """The one spelling rule for a licence declaration, shared by every caller.

    Both spellings reach us and only one reaches an artifact: the enricher's CLI
    flag is written `non-commercial` and the `declared_use` **column** takes
    `non_commercial`, so an author who has just read a `--use` line types the
    hyphen. Two of our tools normalized it and a third passed it through to the
    registry, which 422s — the same argument accepted in one call and refused in
    the next, with nothing in the refusal naming the hyphen. The vocabulary is
    format's `VALID_DECLARED_USE`, never a list written here.

    Raises `ToolError` on anything outside it. There is deliberately no default:
    the value is the caller's licence position. Where a source's gate is asked,
    `unstated` skips a source whose terms forbid sale (and unknown terms skip under
    every value); a pass that only records the value skips nothing (F201).
    """
    normalized = use.strip().replace("-", "_").lower()
    if normalized not in VALID_DECLARED_USE:
        raise ToolError(
            f"`use` must be one of {', '.join(sorted(VALID_DECLARED_USE))} — got {use!r}. "
            "Hyphens are accepted and folded to underscores; anything else is refused "
            "rather than guessed, because this is your licence position."
        )
    return normalized


# Upstream's RM754 (compiler, high, 2026-12-27): a CPIC draft counts a recommendation's genes
# from CPIC's `phenotypes`, which omits HLA genes, so a row CPIC keys on CYP2C9 *and* HLA-B
# passes as CYP2C9 alone: "No adjustments needed" (strong), with HLA-B*15:02's "do not use"
# dropped. The published `cpic` snapshot carries it too, so offline is no safe route. Upstream
# asked every consumer to draft and publish no phenytoin or fosphenytoin rows from CPIC until
# its 0.15.1 (RM753 with RM754). This is honouring the producer's stated limit, not patching
# its rows. Remove it, and `test_cpic_rm754.py`, once 0.15.1 is in our lock.
CPIC_WITHHELD_DRUGS = frozenset({"phenytoin", "fosphenytoin"})


def refuse_cpic_withheld_drugs(drugs: Sequence[str] | None) -> None:
    """Refuse a CPIC draft that names a drug upstream withheld (RM754), before anything runs."""
    named = sorted({d.strip().casefold() for d in drugs or ()} & CPIC_WITHHELD_DRUGS)
    if named:
        raise ToolError(
            f"CPIC drafts of {', '.join(named)} are withheld until just-dna 0.15.1 (upstream "
            "RM754): the drafter drops CPIC's HLA-B condition, so it would write \"No "
            "adjustments needed\" (strong) where CPIC says not to use the drug for HLA-B*15:02 "
            "carriers. The published snapshot has the same fault, so offline does not avoid it. "
            "Draft the other drugs now, and these once 0.15.1 is installed."
        )


def offline_for(settings: Settings, requested: bool) -> bool:
    """Resolve the effective offline flag. ``JMC_OFFLINE`` is a ceiling.

    A per-call ``offline=False`` must never punch through a server configured
    for zero egress, so the two combine with OR rather than the argument winning.
    """
    return bool(settings.offline or requested)


def frequency_differences_warning(stated: list[str], *, from_disk: bool) -> str | None:
    """The warning for what gnomAD's frequencies pass found against stated model frequencies
    (`FrequencyResult.model_frequency_differences`), worded once for `enrich_facts` and
    `refresh_sidecar` (RM176, RM177). A source disagreeing with an authored value: it names
    both sides and changes nothing. `from_disk`: the pass skipped offline and compared the
    frequencies.csv already written."""
    if not stated:
        return None
    return (
        f"For {len(stated)} model term(s) the stated effect-allele frequency differs from "
        f"gnomAD's global one: {'; '.join(stated)}. Check both sides: a training cohort's "
        "frequency can rightly differ from gnomAD's global, a strand flip or a swapped "
        "effect allele shows the same way, and gnomAD may be the stale side. Nothing was "
        "changed; an edit to a term is the author's, through `record_override`."
        + (" Offline, these compare the frequencies.csv already on disk." if from_disk else "")
    )


def to_findings(items: Any) -> list[LintFinding]:
    """Convert upstream ``Finding`` dataclasses, preserving ``level`` verbatim.

    ``line`` is passed through and never derived. Upstream's ``row`` is a 0-based
    data-row index while ``line`` is the 1-based header-inclusive file line, so
    computing one from the other would bake in an offset that silently becomes
    wrong the day upstream changes either convention.
    """
    out: list[LintFinding] = []
    for f in items or []:
        # The registry's reports carry findings as plain dicts (`VariantHintReport.findings`),
        # where `getattr` reads nothing: every one arrived as `info` with its dict as the
        # message, a PubMind `warning` among them (F194). Read a mapping by key.
        # Since format 0.13 a message may be a `CodedWarning`, a `str` whose `.code` names it;
        # the registry's dict findings carry the code as a key (its 0.42).
        message = _field(f, "message", str(f))
        out.append(
            LintFinding(
                source=UPSTREAM,
                row=_field(f, "row", None),
                column=_field(f, "column", None),
                level=_field(f, "level", "info"),
                message=message,
                code=_field(f, "code", None) or getattr(message, "code", None),
                line=_field(f, "line", None),
            )
        )
    return out


def _field(item: Any, name: str, default: Any) -> Any:
    """One field of an upstream finding, an object's attribute or a mapping's key."""
    if isinstance(item, Mapping):
        return item.get(name, default)
    return getattr(item, name, default)


def to_alterations(items: Any) -> list[LintAlteration]:
    """Convert upstream ``Alteration`` dataclasses.

    ``applied`` and ``refusal`` are the point of this type — a refused
    suggestion is the tool declining to author a redundancy-bearing cell, and
    dropping it would turn a deliberate abstention into a silent omission.
    """
    out: list[LintAlteration] = []
    for a in items or []:
        # The registry's hint reports carry alterations as plain dicts in the enricher's
        # `lookup.as_report_rows` shape: the proposed value under `value`, no `row`,
        # `before` or `kind`. Read as attributes, every key fell to its default and
        # `lookup_variant`'s registry route returned blank entries (RM157, measured on the
        # polygon 2026-12-22; F194 was the same defect for findings).
        mapping = isinstance(a, Mapping)
        after = a.get("after", a.get("value", "")) if mapping else getattr(a, "after", "")
        out.append(
            LintAlteration(
                row=_field(a, "row", 0),
                column=_field(a, "column", "") or "",
                before=str(_field(a, "before", "") or ""),
                after=str(after if after is not None else ""),
                kind=_field(a, "kind", "advisory"),
                applied=bool(_field(a, "applied", False)),
                source=_field(a, "source", "") or "",
                refusal=_field(a, "refusal", None),
                note=_field(a, "note", "") or "",
            )
        )
    return out


def to_published_versions(refs: Any) -> list[PublishedVersion]:
    """Project upstream ``VersionRef``s. ``yanked`` is kept because it is a trap.

    A yank hides a version from resolution; it does **not** release the content
    claim, so a duplicate match that is already yanked still 409s a publish. An
    author who reads "yanked" as "gone" concludes the name is free.

    Lives here rather than beside either caller because two tools answer the
    duplicate question from different tiers — `registry_is_published` (essentials,
    no token) and the pre-flights (gated) — and two projections of one payload is
    how the two start disagreeing about what a match means.
    """
    out: list[PublishedVersion] = []
    for ref in refs or []:
        ns = str(getattr(ref, "namespace", ""))
        name = str(getattr(ref, "name", ""))
        version = str(getattr(ref, "version", ""))
        out.append(
            PublishedVersion(
                canonical_id=f"{ns}/{name}@{version}",
                namespace=ns,
                name=name,
                version=version,
                yanked=bool(getattr(ref, "yanked", False)),
            )
        )
    return out


def answered[T](call: Callable[[], T], store: StoreSetting) -> tuple[T, list[str]]:
    """Run one upstream lookup inside one answer run; return its value and the run's usage.

    Since 0.10 (RM468) every store-backed client asks its source's release once per run, and a
    lookup outside a run opens its own, whose counts nobody reads. Opening the run here keeps one
    release probe per source for the whole tool call and hands back, in upstream's wording, how
    many subjects came from the host's stored answers. Call it inside the worker thread
    (``run_sync(lambda: answered(...))``): the run lives in a context variable.
    """
    with answer_run(store) as run:
        value = call()
    return value, [str(usage) for usage in run.report()]


def jsonable(value: Any) -> Any:
    """Coerce Paths and nested containers into JSON-safe values."""
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [jsonable(v) for v in value]
    return value


def known_kind(csv_name: str, valid: Any, machine_produced: Container[str] = ()) -> str:
    """Normalize and check a table-kind argument, with a usable error.

    ``machine_produced`` is the roster of names that exist in a spec directory but are
    written by a pass rather than by a person. Passing it turns *"Unknown table kind
    'resolution.csv'"* — which was false, and sent a reader looking for a typo — into a
    pointer at the route that does answer. Every caller of this function is an authoring
    route, so the redirect is the same wherever it fires: the file is real, it is not
    yours to write, and its columns are answered elsewhere.
    """
    name = csv_name.strip()
    if not name.endswith(".csv"):
        name = f"{name}.csv"
    if name in valid:
        return name
    if name in machine_produced:
        raise ToolError(
            f"{name} is a machine-produced table, not an authored one: a pass writes it and the "
            f"compiler fact-hashes it, so nothing here templates it, lints it or scaffolds it. "
            f"Call describe_machine_table({name!r}) for its columns — it is yours to read."
        )
    raise ToolError(
        f"Unknown table kind {csv_name!r}. Authorable kinds: {', '.join(sorted(valid))}."
    )


def schema_versions() -> SchemaVersions:
    """The packages that generated a schema answer, for stamping onto it.

    One source for every generated answer, so two tools can never disagree about
    which release they described. A stale plugin cache is the case this exists
    for: it serves an old toolchain silently, and every skill tells an agent to
    ask the tool rather than trust its memory.
    """
    return _SCHEMA_VERSIONS


def built_with() -> dict[str, str]:
    """The plugin and just-dna releases this process runs, read once at import."""
    return dict(_BUILT_WITH)


def on_modern_wire(ctx: Context) -> bool:
    """Whether this request came over the 2026-07-28 wire, where every request is its own
    connection: session state lasts one call unless a transport session id carries it, and
    the server cannot push a question to the person (`ctx.elicit` raises there; a tool asks
    by returning an input-required result instead).
    """
    rc = ctx.request_context
    return rc is not None and rc.protocol_version in MODERN_PROTOCOL_VERSIONS


def supplementary_cache_dir(settings: Settings) -> Path:
    """Where supplements and the tables made from them live: beside the ecosystem's other caches,
    never inside a spec directory.

    A name absent from `specfiles.RECOGNIZED_SPEC_FILES` is dropped by the next server-side
    rebuild, so our own downloads live where the enricher keeps its snapshots. `JMC_WORKSPACE`
    wins when it is set, so containment still holds.
    """
    if settings.workspace:
        return resolve_dir(str(settings.workspace), settings, must_exist=False) / "supplementary"
    return default_ensembl_cache_dir().parent / "supplementary"
