"""The citation graph, and getting somebody else's module onto disk.

``register_citation_graph`` holds one tool, ``paper_citations``: one page of a paper's
citations, sized by the caller's ``limit``, and the whole list's total. It used to be
described as a traversal the corpus sizes, and it never was one (F270).

``register_artifact_reads`` holds ``reverse_module`` and ``registry_download``,
which moved out of the tier on 2026-08-22 when the clause that put them there —
"or that reads back somebody else's compiled artifact" — was deleted rather than
narrowed. It was never a cost argument. Fetching one named version of one named
module is bounded by exactly what the caller named; reversing one artifact
directory is a local read with no network at all.

That clause cost two unattended runs their whole task. Both ran in the default
tier, neither could see ``registry_download``, and both concluded no tool fetches
a published module — one of them wrote a bespoke script against an undocumented
``/files/`` endpoint to get past it. Worse, ``compare_to_published`` was in the
default tier and its docstring hands the caller a ``registry_download`` +
``compare_modules`` pair, so that tier taught a step it could not run. The same
defect had already been fixed for ``enrich_module`` in 0.4.0 and did not
generalise; removing the axis is what finally generalises it.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from anyio.to_thread import run_sync
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from just_dna_compiler import compiler
from just_dna_compiler.compiler import reverse_loss_notice
from just_dna_format.manifest import read_manifest
from just_dna_registry import RegistryError
from mcp.types import ToolAnnotations

from just_module_creator.discovery import citation_graph
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import (
    CitationGraph,
    OpResult,
)
from just_module_creator.net import NetworkServices
from just_module_creator.settings import RegistryTarget, Settings
from just_module_creator.targets import (
    client_for,
    instance_note,
)
from just_module_creator.tools._shared import offline_for, resolve_dir
from just_module_creator.tools.comparison import scratch_root

log = get_logger()


def _entries(root: Path) -> set[str]:
    """Every file under `root` by relative path; a linked folder is one entry, never entered."""
    found = set()
    for folder, subfolders, files in root.walk():
        links = [d for d in subfolders if (folder / d).is_symlink()]
        found |= {(folder / name).relative_to(root).as_posix() for name in [*files, *links]}
    return found


def _in_the_way(staged: Path, dest: Path) -> tuple[list[str], list[str]]:
    """What `dest` holds that this download would change, and what it holds beside it.

    A hidden name at the top (`.git`) is the author's own and not looked at, unless the download
    carries it: `logs/.x.log` publishes like any log, so hidden names below the top count.
    """
    if not dest.is_dir():
        return [], []
    arriving = _entries(staged)
    tops = {name.split("/")[0] for name in arriving}
    held = {n for n in _entries(dest) if not n.startswith(".") or n.split("/")[0] in tops}
    changed = [
        name
        for name in arriving
        if ((there := dest / name).is_symlink() or there.exists())
        and not (there.is_file() and there.read_bytes() == (staged / name).read_bytes())
    ]
    return sorted(changed), sorted(held - arriving)


def _add_missing(staged: Path, dest: Path) -> None:
    """Put the staged files `dest` lacks into it, each whole or not at all."""
    dest.mkdir(parents=True, exist_ok=True)
    for name in sorted(_entries(staged)):
        out = dest / name
        if out.exists():
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_name(f".{out.name}.part")
        try:
            shutil.copyfile(staged / name, part)
            part.replace(out)
        finally:
            part.unlink(missing_ok=True)


def _named(names: list[str]) -> str:
    more = f" and {len(names) - 8} more" if len(names) > 8 else ""
    return ", ".join(f"`{n}`" for n in names[:8]) + more


def register_citation_graph(mcp: FastMCP, settings: Settings, services: NetworkServices) -> None:
    """Register ``paper_citations``: one tool, sized by its `limit`."""

    # ----------------------------------------------------------------- #
    # Reading a paper
    # ----------------------------------------------------------------- #
    def _require_network(what: str) -> None:
        if offline_for(settings, False):
            raise ToolError(
                f"{what} needs the network and the server is configured offline (JMC_OFFLINE). "
                "There is no offline literature snapshot."
            )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Who cited this paper",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def paper_citations(
        pmid: str | None = None,
        doi: str | None = None,
        arxiv_id: str | None = None,
        direction: str = "citing",
        limit: int = 20,
    ) -> CitationGraph:
        """Papers that cite this one (`citing`), or the papers it cites (`references`).

        **Read the direction names carefully — one of them is a trap.** Everywhere
        else in bibliometrics "cited by" labels the citations a paper *received*
        (Scholar's "Cited by 1,234"), and here the legacy spelling `cited_by`
        means the opposite: the works in its own bibliography. `references` and
        `cites` are accepted as unambiguous spellings of that, and `cited_by`
        still works so nothing scripted against it breaks. If you want "was this
        replicated", you want **`citing`**.

        This is where you start on **whether a finding was replicated**, which is most
        of the `weight` and `state` judgement. `total` says how many works cite it;
        `papers` holds at most `limit` of them, and `truncated` says when more exist.
        A citation is not a replication: read the titles and abstracts.

        Semantic Scholar only — it is the source that publishes the graph. Coverage
        is uneven for older clinical literature, so a short list is weak evidence
        of little citation rather than proof of none.

        **What it costs is the size of the answer**: one request, two when the list
        was cut, and abstracts for every paper, about 1.5 MB at the `limit` ceiling
        of 1000. Raise `limit` for the papers you will read, not for the count.

        A rate limit or outage comes back as `results=null`, never an empty list:
        "S2 could not answer" and "nobody cited this" are different facts, and the
        second one is a real finding you would act on.
        """
        # The argument check comes FIRST, before the offline ceiling — the same
        # order `registry_publish` uses for its naming refusal and for the same
        # reason: a bad `direction` is decidable without a network, and answering
        # "you are offline" to a call that could never have succeeded sends the
        # caller to fix the wrong thing.
        # `cited_by` is kept because the surface is a contract, and dropped
        # spellings break callers silently. The two clear names are what the
        # docstring leads with; measured live, `cited_by` reads as its own
        # opposite to anyone who has met the phrase anywhere else.
        backwards = {"references", "cites", "cited_by"}
        if direction not in {"citing", *backwards}:
            raise ToolError(
                "`direction` must be 'citing' (papers that cite this one) or 'references' "
                "(the papers it cites; also spelled 'cites' or 'cited_by')."
            )
        direction = "cited_by" if direction in backwards else direction
        # Semantic Scholar answers 400 above this, which came back reading like an outage (F270).
        if not 1 <= limit <= 1000:
            raise ToolError("`limit` runs from 1 to 1000, the most Semantic Scholar gives at once.")
        _require_network("Citation lookup")
        identifier = (
            f"PMID:{pmid}"
            if pmid
            else (f"DOI:{doi}" if doi else (f"ARXIV:{arxiv_id}" if arxiv_id else None))
        )
        if not identifier:
            raise ToolError("Provide a pmid, doi or arxiv_id.")
        return await run_sync(
            lambda: citation_graph(services, paper_id=identifier, direction=direction, limit=limit)
        )


def register_artifact_reads(mcp: FastMCP, settings: Settings, services: NetworkServices) -> None:
    """Always registered: get a published module onto disk, and read an artifact back.

    Both are bounded by what the caller named — one version of one module, one
    artifact directory — so neither belongs behind the mode flag. See the module
    docstring for what the flag used to claim and why it was wrong.
    """
    del services  # Neither tool takes a network client; the signature matches its siblings.

    # ----------------------------------------------------------------- #
    # Round-trip
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Reverse an artifact to a spec",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
        ),
    )
    async def reverse_module(parquet_dir: str, output_dir: str) -> OpResult:
        """Turn a compiled artifact back into an authored spec directory.

        Use it to recover a spec from a compiled-only module, or to prove a
        round-trip: `module_signature` on the original spec and on the reversed
        one must match. That fixed point is what the format guarantees.

        **The content round-trips; the attestation does not.** When the artifact's
        manifest records a closure or check records, the reversed spec does not carry
        them: `data.lost` says which, and `data.lost_checks` names each check and the
        producer that recorded it, which is what to re-run before `close_module`.
        """
        source = resolve_dir(parquet_dir, settings)
        out = resolve_dir(output_dir, settings, must_exist=False)
        # RM531 (0.12): upstream's finished remedy is public now, read before the reverse
        # as its docstring asks; it reaches the caller verbatim in `data.upstream_notice`.
        notice = await run_sync(lambda: reverse_loss_notice(source, out))
        written = await run_sync(lambda: compiler.reverse_module(source, out))
        # F212: upstream said this at the reverse only as a log line on stderr, which
        # no MCP caller reads, and the signature comparison we point at passes. We still
        # count it ourselves from the public manifest: `lost_checks` names each check and
        # its producer, which upstream's sentence does not.
        manifest_path = source / "manifest.json"
        verification = (
            read_manifest(manifest_path).verification if manifest_path.is_file() else None
        )
        lost: list[str] = []
        lost_checks: list[str] = []
        if verification is not None:
            if verification.checks:
                lost.append(f"{len(verification.checks)} check record(s)")
                lost_checks = sorted(
                    {
                        f"{c.check} ({c.producer or 'producer not recorded'})"
                        for c in verification.checks
                    }
                )
            if verification.closure is not None:
                lost.append("the closure")
        message = f"Spec written to {written}."
        next_step = "Compare `module_signature` on this and on the original spec."
        if lost:
            message += (
                f" The source artifact recorded {' and '.join(lost)}; the reversed spec does not "
                "carry them, because they were put against sources and a sign-off this step "
                "cannot repeat."
            )
            next_step += " That match is the content only."
            if lost_checks:
                next_step += (
                    " To restore the check records, re-run what produced them on the reversed "
                    "spec (`lost_checks` names each check and its producer: an enricher's are "
                    "its enrich passes, the check tools record their own). `enrich_module` "
                    "writes `placement_agreement` back over 0 subjects, since it keeps the "
                    "reversed resolution.csv; `refresh_sidecar(sidecar='resolution.csv')` "
                    "re-derives it and brings that comparison back."
                )
            if verification is not None and verification.closure is not None:
                next_step += " Then `close_module` once you are satisfied with it."
        return OpResult(
            success=True,
            message=message,
            data={
                "spec_dir": str(written),
                "lost": lost,
                "lost_checks": lost_checks,
                "upstream_notice": notice,
                "next": next_step,
            },
        )

    # ----------------------------------------------------------------- #
    # Registry reads
    # ----------------------------------------------------------------- #
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Download a registry module",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_download(
        target: RegistryTarget,
        namespace: str,
        name: str,
        version: str,
        dest: str,
        include_inputs: bool = True,
    ) -> OpResult:
        """Download and integrity-verify a published module version.

        Verification happens as part of the download — a failure raises rather
        than writing a module you cannot trust.

        **Give each version a new or empty `dest`.** A folder holding anything this
        download would change, or a file it does not bring, is refused with both
        lists and nothing is written: a compile there would take another version's
        table as this one's. The same download again, unedited, is fine.

        **`include_inputs` defaults to `true` here, and upstream's client defaults
        it to `false`.** That is deliberate rather than an oversight: without it a
        download is the compiled parquets and `manifest.json` alone, and the
        authored CSVs stay on the server — so the published spec, which is the most
        instructive thing a registry holds, would not arrive. Measured against
        `eric-mods/lactose_tolerance@1.0.0`: 4 files without, 7 with, and the three
        extra are `module_spec.yaml`, `variants.csv` and `studies.csv`. Pass
        `false` when you genuinely want only the artifact.

        With the inputs present you usually do not need `reverse_module` on a
        downloaded module — that tool reconstructs a spec from parquet, and here the
        spec arrived as itself.

        `target` is REQUIRED and has no default. `prod` is the catalog a module
        is installed from; the polygon holds rehearsals, so downloading from it is
        for checking your own — never for consuming somebody's module.
        """
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")
        dest_dir = resolve_dir(dest, settings, must_exist=False)
        if dest_dir.exists() and not dest_dir.is_dir():
            raise ToolError(f"{dest_dir} is a file, not a folder to download into.")
        scratch = scratch_root(settings)

        # F348: upstream's client writes into `dest` as it finds it, so a second version left the
        # first one's tables beside its own and an author's edit was overwritten, both reported
        # as verified. The version lands in a scratch folder first and is compared with `dest`.
        # Nothing is deleted or merged for the author: which side is wanted is theirs to say.
        def _download() -> tuple[object, list[str], list[str]]:
            scratch.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=scratch, prefix="download-") as tmp:
                staged = Path(tmp)
                manifest = _fetch(staged)
                changed, foreign = _in_the_way(staged, dest_dir)
                if not changed and not foreign:
                    _add_missing(staged, dest_dir)
                return manifest, changed, foreign

        def _fetch(staged: Path) -> object:
            client = client_for(target, settings)
            # `layout` stays flat and is not exposed. 0.14 added `layout="split"`,
            # which emits the enricher's files under `derived/` — genuinely useful
            # for seeing which files an author wrote, and a tree
            # `just-dna-compiler compile` REFUSES, because it wants the authored
            # tables at the spec root. Offering it from an authoring surface would
            # hand someone a directory that cannot be rebuilt.
            return client.download(namespace, name, version, staged, include_inputs=include_inputs)

        try:
            manifest, changed, foreign = await run_sync(_download)
        except RegistryError as exc:
            return OpResult(success=False, message=f"Registry error: {exc}{instance_note(exc)}")
        except OSError as exc:
            return OpResult(
                success=False,
                message=(
                    f"The download could not be written ({exc}). Any file already in {dest_dir} is "
                    "whole and nothing was overwritten, but some may be missing: once the cause is "
                    "fixed, the same call adds them."
                ),
            )
        identity = getattr(manifest, "identity", None)
        if changed or foreign:
            found = []
            if changed:
                found.append(f"{len(changed)} it would overwrite: {_named(changed)}")
            if foreign:
                found.append(f"{len(foreign)} not in this download: {_named(foreign)}")
            return OpResult(
                success=False,
                message=(
                    f"Nothing was written: {dest_dir} already holds files that differ from this "
                    f"download ({'; '.join(found)}). They may be another version's, or edits of "
                    "yours. Download into a new or empty folder; `compare_modules` then says how "
                    "the two modules' tables differ."
                ),
                data={
                    "dest": str(dest_dir),
                    "target": target,
                    "canonical_id": getattr(identity, "canonical_id", None),
                    "would_overwrite": changed,
                    "not_in_this_download": foreign,
                },
            )
        return OpResult(
            success=True,
            message=f"Downloaded and verified into {dest_dir}.",
            data={
                "dest": str(dest_dir),
                "target": target,
                "canonical_id": getattr(identity, "canonical_id", None),
            },
        )
