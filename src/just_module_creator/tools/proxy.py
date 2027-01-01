"""The thin-client half: ask a registry what it can do, and have it derive what we cannot.

Two tools, and they answer different questions. `registry_caches` compares this machine's
snapshot lanes against an instance's, so an author can find out *which of these tools will
work here* before anything else. `remote_derive` has the instance build the `derived/`
tree — `resolution.csv` above all, which is what places rsID-authored rows onto coordinates
and which the compiler will never fetch for itself.

**Why `remote_derive` is its own tool rather than a flag on `enrich_module`.** It sends the
module: every authored CSV, `module_spec.yaml` and the `logs/` subtree go up as multipart.
That is outward-facing, and a tool may not decide to do it on the author's behalf to be
helpful — so routing is automatic for reads (see `routing.py`) and explicit here. It also
needs an argument the local form does not, since the archive is addressed
`POST /modules/{ns}/{name}/derived`.

**The capture rule is the hard part and it generalises `refresh_sidecar`'s.** The uploaded
spec carries the existing sidecars, and the server runs the enricher's own `enrich_spec`,
which gap-fills rather than clobbers — so a hand-curated `source="manual"` row normally
travels up and comes back. Normally is not always: a pass that could not reach its source,
and the concordance pair, which is rewritten whole by design. (The third case used to be the
`licensing.csv`/`sources.csv` two spellings, and that one is closed rather than surfaced —
`sidecar_write_path` answers with the file the author already has, for either spelling.) So
the local bytes are captured and **the capture is read back and hashed** before a single
file is replaced, and any row the incoming tree does not carry is a decision line rather than
an applied edit.
"""

from __future__ import annotations

import csv
import io
import json
import tarfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from anyio.to_thread import run_sync
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from just_dna_compiler import hints
from just_dna_enricher.gwas_draft import READING_FLANK
from just_dna_format.layout import (
    SidecarCollision,
    sidecar_write_path,
)
from just_dna_format.manifest import PanelProvenance
from just_dna_registry import RegistryError
from just_dna_registry.models.api import SpeciesLinkReport
from just_dna_registry.specfiles import (
    DERIVED_FILES,
    DERIVED_REPORT_FILE,
    RECOGNIZED_SPEC_FILES,
)
from mcp.types import ToolAnnotations
from pydantic import ValidationError

from just_module_creator import panelspec, routing
from just_module_creator.auth import resolve_api_key, unauthenticated_result
from just_module_creator.dryrun import species_link_sentence
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import (
    CacheReport,
    DerivedTreeReport,
    DraftArchiveReport,
    DraftTableCounts,
    LaneLookup,
    LaneStatus,
    SpeciesLinkAnswer,
)
from just_module_creator.settings import RegistryTarget, Settings
from just_module_creator.targets import (
    client_for,
    describe,
    instance_note,
    refusal_codes,
    refusal_codes_note,
    species_note,
)
from just_module_creator.tools._shared import (
    narrate,
    offline_for,
    resolve_dir,
)
from just_module_creator.tools.refresh import capture_dir, capture_now, finalize_capture

log = get_logger()

#: The two tables the diff skips, and the reason is not "they are noisy". Their producer
#: replaces both whole on every run by design — a subject the authorities stopped
#: contesting has to LEAVE the record — so every row would read as withdrawn on every
#: run and the decision list would be noise that hides the real lines.
_WHOLE_REWRITE = frozenset({"clin_sig_concordance.csv", "clin_sig_authority_calls.csv"})

#: Where the archive puts the tables. The folder is a layout for readers: on disk after
#: enrichment they are at the spec root, and the split is constructed on the way out.
_ARCHIVE_PREFIX = "derived/"


#: `CacheLaneStatus` fields `_lane_rows` reads (registry 0.39; `stale_reason` 0.40), and those
#: left out with the reason; `tests/test_routing.py` holds the two to the model, so a field the
#: registry adds arrives as a failing test rather than as a silently dropped answer.
LANE_READ: frozenset[str] = frozenset(
    {"name", "state", "route", "licence_skip", "route_reason", "unreadable_reason", "approx_mb",
     "provision_lanes", "provision_mb", "release", "release_unreadable", "stale_reason",
     "licence", "licence_reason", "partial_reason", "table_terms"}
)
LANE_LEFT_OUT: dict[str, str] = {
    "serves": "the row carries this machine's `CACHE_LANES` wording for the same lane",
    "build_command": "the row carries the local lane's command: building happens here, not there",
    "configured": "whether the deployment pins a location; its path is never sent, so it "
    "changes nothing an author can do",
    "group": "which `/check` group reads the lane there; `readers` is the wider form of it",
    "readers": "what in the service opens the lane: the operator's question, not the author's",
    "read_here": "true exactly when `readers` is non-empty",
    "parents": "lanes a derived lane is built from: the operator's question",
    "licence_gated": "`licence_skip` carries the consequence, the reason a pull is declined",
    "proxied": "how the proxy answers keyed lookups; `route_for` and `RouteInfo` say which side "
    "answered each call",
}


def _lane_rows(target: RegistryTarget, remote: Any | None) -> list[LaneStatus]:
    """One row per lane, local presence beside whatever the instance said.

    Walks `CACHE_LANES` rather than the instance's list, so a lane the deployment has
    never heard of still appears with `remote=None` — *not asked* rather than *absent*.
    """
    remote_by_name: dict[str, Any] = {}
    for lane in getattr(remote, "lanes", []) or []:
        remote_by_name[getattr(lane, "name", "")] = lane
    # RM158: the release each side names. Both read it through the lane's own
    # `CacheLane.release_label`, so the labels compare when both run one enricher version.
    local_releases = routing.local_lane_releases()

    def _reason(far: Any | None) -> str | None:
        if far is None:
            return None
        # Registry 0.39 (E1): an instance that could not inspect a lane says so as
        # `state: unreadable` with the cause and remedy beside it. That comes first: it is
        # why the lane is not held there, which outranks why it could not be fetched again.
        # Registry 0.40: beside `state: stale`, why the lane no longer matches its parents,
        # naming each moved parent. It is why the lane is held but out of date, which says
        # more to the reader than why it could not be fetched again.
        return (
            getattr(far, "unreadable_reason", None)
            or getattr(far, "stale_reason", None)
            # Registry 0.45: what is wrong with a `partial` lane's files, where it can say.
            or getattr(far, "partial_reason", None)
            or getattr(far, "licence_skip", None)
            or getattr(far, "route_reason", None)
        )

    rows: list[LaneStatus] = []
    for lane in routing.CACHE_LANES:
        far = remote_by_name.get(lane.name)
        local, local_reason = routing.lane_presence(lane)
        far_release = (getattr(far, "release", None) or None) if far is not None else None
        rows.append(
            LaneStatus(
                lane=lane.name,
                serves=lane.serves,
                local=local,
                local_reason=local_reason,
                remote=getattr(far, "state", None) if far is not None else None,
                remote_route=getattr(far, "route", None) if far is not None else None,
                remote_reason=_reason(far),
                env_var=lane.env_var,
                build_command=lane.build_command,
                approx_mb=getattr(far, "approx_mb", None) if far is not None else None,
                provision_lanes=list(getattr(far, "provision_lanes", None) or [])
                if far is not None
                else [],
                provision_mb=getattr(far, "provision_mb", None) if far is not None else None,
                local_release=local_releases.get(lane.name, (None, None))[0],
                local_release_unreadable=local_releases.get(lane.name, (None, None))[1],
                remote_release=far_release,
                # The instance works the flag out for a present lane only and sends `False`
                # for the rest, so a non-present lane's flag is a question nobody asked.
                remote_release_unreadable=(
                    bool(getattr(far, "release_unreadable", False))
                    if far is not None and getattr(far, "state", None) == "present"
                    else None
                ),
                release_labels_match=_labels_match(
                    local_releases.get(lane.name, (None, None))[0], far_release
                ),
                # Registry 0.44: the terms each source of the lane is read under there. `[]`
                # has its reason beside it; null is an older server, or the lane not asked.
                remote_licence=getattr(far, "licence", None) if far is not None else None,
                remote_licence_reason=getattr(far, "licence_reason", None)
                if far is not None
                else None,
                # Registry 0.45 (enricher RM721): tables under terms of their own, by table
                # (CPIC's curation CC0 beside its no-sale allele definitions).
                remote_table_terms=getattr(far, "table_terms", None) if far is not None else None,
            )
        )

    return rows


#: The remote lane states that mean the instance holds the lane. Registry 0.40 (its note's §1)
#: added `stale`: on disk and answering, over a parent that moved since it was built. "Treat it
#: as held"; read as absent, it would send an operator to pull a lane that is there.
HELD: tuple[str, ...] = ("present", "stale")


def _labels_match(local: str | None, remote: str | None) -> bool | None:
    """True or false only when both copies name a release; null otherwise, never true."""
    if local is None or remote is None:
        return None
    return local == remote


def _key_columns(csv_name: str) -> tuple[str, ...]:
    """The columns the writing pass itself keys on, or empty when the kind declares none.

    `hints.key_fields` reads the row model's own `_KEY_FIELDS`, generated since format
    0.6.5 (our `S48`) precisely so a hand-kept map cannot name a column upstream has
    deprecated — which is what `modifier_cn` cost for a whole minor. Empty means the
    kind declares no key, and then the diff below withholds rather than guessing at a
    row identity: a wrong key would report every row as displaced.
    """
    key: hints.TableKey | None = hints.key_fields(csv_name)
    return tuple(key.columns) if key is not None else ()


def _read_local_keys(
    path: Path, csv_name: str
) -> tuple[set[tuple[str, ...]], list[dict[str, str]]]:
    """The key tuples in a local sidecar, plus its rows, for the displacement diff.

    The key comes from `hints.key_fields`, which reads each model's own `_KEY_FIELDS` —
    generated since format 0.6.5 (our `S48`) exactly so that a hand-kept map cannot name
    a column upstream has deprecated, which is what `modifier_cn` cost for a whole minor.
    """
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return set(), []
    rows = list(csv.DictReader(io.StringIO(text)))
    columns = _key_columns(csv_name)
    if not columns:
        return set(), rows
    keys = {tuple((row.get(c) or "").strip() for c in columns) for row in rows}
    return keys, rows


def _displacement_lines(spec_dir: Path, incoming: dict[str, bytes]) -> tuple[list[str], list[Path]]:
    """Rows a local sidecar has and the incoming tree does not, as decision lines.

    **Not a defect report, and the wording has to keep that.** A row missing from the
    incoming tree has two readings and only the author can tell them apart: the source
    withdrew the answer, or the remote run could not ask. §2's discriminator, at file
    grain — and `source="manual"` is called out because a row nobody fetched is one
    nothing will reproduce.
    """
    lines: list[str] = []
    displaced: list[Path] = []
    for csv_name, data in sorted(incoming.items()):
        local_path = sidecar_write_path(spec_dir, csv_name)
        if not local_path.is_file():
            continue
        displaced.append(local_path)
        if not csv_name.endswith(".csv"):
            # F149: `DERIVED_FILES` holds `verification.json` too, which has no row key, so
            # `hints.key_fields` refused it and the whole call crashed. A whole-file member
            # is replaced whole; the local copy is in the capture like every displaced file.
            lines.append(
                f"{local_path.name}: replaced whole by the server's — it is not a table, so "
                "there are no rows to compare. Installing captures your copy first; a check "
                "recorded only in it is recorded again by running that check here."
            )
            continue
        if csv_name in _WHOLE_REWRITE:
            lines.append(
                f"{local_path.name}: replaced whole rather than diffed — its producer "
                "rewrites both concordance tables on every run by design, so a row "
                "leaving the record means the authorities stopped contesting that "
                "subject. Nothing to decide here."
            )
            continue
        before, rows = _read_local_keys(local_path, csv_name)
        after, _ = _read_local_keys_from_bytes(data, csv_name)
        gone = sorted(before - after)
        if not gone:
            continue
        columns = _key_columns(csv_name)
        manual = {
            tuple((row.get(c) or "").strip() for c in columns)
            for row in rows
            if (row.get("source") or "").strip() == "manual"
        }
        for key in gone[:40]:
            hand = ' — source="manual", so nothing will re-derive it' if key in manual else ""
            lines.append(f"{local_path.name}: {' / '.join(key)} is not in the new tree{hand}")
        if len(gone) > 40:
            lines.append(f"{local_path.name}: and {len(gone) - 40} more rows not listed")
    return lines, displaced


def _read_local_keys_from_bytes(
    data: bytes, csv_name: str
) -> tuple[set[tuple[str, ...]], list[dict[str, str]]]:
    """`_read_local_keys` over bytes, so the incoming archive is read the same way."""
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    columns = _key_columns(csv_name)
    if not columns:
        return set(), rows
    return {tuple((row.get(c) or "").strip() for c in columns) for row in rows}, rows


def _unpack(archive: bytes) -> tuple[dict[str, bytes], list[str], list[str] | None]:
    """The sidecars out of the tar, the extra members by name, and what was NOT produced.

    Members are taken by their basename under `derived/` and nothing else is written, so
    a path traversal in a member name cannot reach outside the spec directory — the
    archive is a third party's bytes and is treated as such.

    **The third answer is three-valued and that is the point.** `None` means the archive
    carried no report, so the question could not be put; `[]` means it was put and nothing
    was missing. Collapsing the two would report an old deployment's silence as a clean
    run — and the whole reason the field exists is that a gated pass writes nothing and
    says nothing, so silence is exactly the state that must stay distinguishable.
    """
    tables: dict[str, bytes] = {}
    extras: list[str] = []
    absent: list[str] | None = None
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        for member in tar.getmembers():
            if not member.isfile():
                continue
            handle = tar.extractfile(member)
            if handle is None:
                continue
            data = handle.read()
            name = member.name
            if name.startswith(_ARCHIVE_PREFIX):
                base = Path(name).name
                if base in DERIVED_FILES:
                    tables[base] = data
                continue
            base = Path(name).name
            extras.append(base)
            if base == DERIVED_REPORT_FILE:
                absent = _absent_from(data)
    return tables, extras, absent


def _absent_from(report: bytes) -> list[str] | None:
    """`files_absent` out of the run's own report, or `None` when it does not say.

    A third party's bytes, so a report that is not JSON, is not an object, or carries the
    key as something other than a list of strings answers `None` — *it did not say* —
    rather than raising or being read as an empty list. Same reason as `_unpack`'s: the
    two silences are different facts.
    """
    try:
        parsed = json.loads(report.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(parsed, dict):
        return None
    listed = parsed.get("files_absent")
    if not isinstance(listed, list):
        return None
    return sorted({str(item) for item in listed})


#: The pass whose cost `plan_only` asks about (registry 0.42).
_EXPRESSION_PASS = "alphagenome expression"
#: Registry 0.44's summary-statistics pass, the one reader of `study=` on `/derived`.
_SUMSTATS_PASS = "gwas-summary-stats"

#: The `/derived` route's 422 codes that refuse an argument of the call rather than the spec
#: (registry 0.43, `api/routers/publish.py`, before any upload is read). A spec too broken to
#: derive is `invalid_spec`, and only that one is the spec's. Keyed on the code, as upstream keys
#: its own advisory, never on the sentence (F326: an interval past the cap was glossed as a spec
#: that did not validate, and `registry_validate` then answered green). Registry 0.44's
#: `species_mismatch` is not here: it names passes the module's organism rules out, and
#: `targets.species_note` reads it first, for this route, `registry_check` and `remote_draft`.
#: The registry's code for an interval past its cap, the server's `INTERVAL_TOO_LARGE` (a
#: server module, outside a consumer install; a test compares the two).
INTERVAL_TOO_LARGE = "expression_interval_too_large"
_ARGUMENT_REFUSALS: frozenset[str] = frozenset(
    {"unknown_pass", "plan_needs_expression", "expression_needs_interval", INTERVAL_TOO_LARGE}
)



#: Registry 0.44's two lane refusals, keyed on the wire's `error` code: one is a re-run, the
#: other a lane that instance does not serve, which no re-run changes.
_LANE_REFUSALS: dict[str, str] = {
    "lane_unreachable": " `lane_unreachable`: the instance does not hold the lane and its "
    "published copy did not answer. Re-run the same call.",
    "lane_not_available": " `lane_not_available`: that instance does not serve this lane "
    "(registered but unpublished, or not built there), so a re-run gets the same answer; "
    "`registry_caches` says which lanes it holds.",
}


def _lane_refusal_note(exc: BaseException) -> str:
    """The reading of a lane refusal by its code; empty for any other failure."""
    detail = getattr(exc, "detail", None)
    code = detail.get("error") if isinstance(detail, dict) else None
    return _LANE_REFUSALS.get(code, "") if isinstance(code, str) else ""


def _argument_refusal(exc: BaseException) -> str | None:
    """The code of a 422 that refused the call's arguments, or None for any other failure."""
    detail = getattr(exc, "detail", None)
    if isinstance(exc, RegistryError) and exc.status_code == 422 and isinstance(detail, dict):
        code = detail.get("error")
        if code in _ARGUMENT_REFUSALS:
            return str(code)
    return None

#: Every `passes[].status` the registry writes as of 0.42 (`services/passes.py`'s
#: `PassOutcome`s). One outside it is read as did-not-run, as the registry's note says.
_PASS_STATUSES: frozenset[str] = frozenset(
    {"ran", "skipped", "failed", "unavailable", "retired", "planned"}
)


def _report_from(archive: bytes) -> dict | None:
    """The run's own report member (`check.json`), parsed, or `None` when it carries none.

    A third party's bytes: a report that is not JSON or not an object answers `None`.
    """
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        for member in tar.getmembers():
            if member.isfile() and Path(member.name).name == DERIVED_REPORT_FILE:
                handle = tar.extractfile(member)
                if handle is None:
                    return None
                try:
                    parsed = json.loads(handle.read().decode("utf-8-sig"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    return None
                return parsed if isinstance(parsed, dict) else None
    return None


def _passes_from(archive: bytes) -> list[dict] | None:
    """The run's `passes` list (registry 0.30): one `{command, status, detail, tables}` per pass.

    Read off the report member only, and only its object entries. `None` when the archive
    carries no report or the report has no `passes` list: an older server, or a run that
    asked for none. F150: an earlier reading took it for a dict and so always said `None`.
    """
    report = _report_from(archive)
    passes = report.get("passes") if report is not None else None
    if not isinstance(passes, list):
        return None
    return [entry for entry in passes if isinstance(entry, dict)]


def _withheld_from(archive: bytes, field: str) -> dict[str, list[str]] | None:
    """Registry 0.46's `enrichment.withheld_rsids` or `.partially_withheld_rsids`, by reason.

    `None` where the report carries no such block (an older server): not said, never none.
    """
    report = _report_from(archive)
    enrichment = report.get("enrichment") if report is not None else None
    found = enrichment.get(field) if isinstance(enrichment, dict) else None
    if not isinstance(found, dict):
        return None
    return {
        str(reason): [str(r) for r in rsids]
        for reason, rsids in sorted(found.items())
        if isinstance(rsids, list)
    }


def _species_link_from(archive: bytes) -> SpeciesLinkReport | None:
    """Registry 0.44's `enrichment.species_link`: what Ensembl's own species answered.

    `None` for a human module, an older server, or a block this client cannot read; the
    registry's own model validates it, so a shape it would not send is not guessed at.
    """
    report = _report_from(archive)
    enrichment = report.get("enrichment") if report is not None else None
    link = enrichment.get("species_link") if isinstance(enrichment, dict) else None
    if not isinstance(link, dict):
        return None
    try:
        return SpeciesLinkReport.model_validate(link)
    except ValidationError:
        return None


#: Every spec file name a draft archive may legitimately carry, so a member outside the
#: set contributes nothing rather than being written. Derived from the registry's own
#: roster: a drafter that starts writing a new table appears here with no edit, and a
#: traversing member name has nowhere to land.
_DRAFTABLE_NAMES = frozenset(RECOGNIZED_SPEC_FILES)


def _unpack_draft(archive: bytes) -> tuple[dict[str, bytes], list[tuple[str, bytes]]]:
    """Spec files out of a draft archive, plus the extras, keyed by relative name.

    Same containment rule as `_unpack`: a member is taken only where its **basename** is
    a recognised spec file, so `../../etc/passwd` is dropped rather than resolved. The
    archive is a third party's bytes.
    """
    rows: dict[str, bytes] = {}
    extras: list[tuple[str, bytes]] = []
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        for member in tar.getmembers():
            if not member.isfile():
                continue
            handle = tar.extractfile(member)
            if handle is None:
                continue
            data = handle.read()
            base = Path(member.name).name
            if base in _DRAFTABLE_NAMES:
                rows[base] = data
            else:
                extras.append((base, data))
    return rows, extras


def _draft_report(extras: list[tuple[str, bytes]]) -> dict[str, Any]:
    """`draft-report.json`'s contents, or an empty mapping when the archive carried none.

    **Empty is not zero.** A report with no `tables[]` leaves every count null, and
    `next_step` says the archive did not describe itself. Nothing here invents a count
    from the rows, because the server's `already_present` and `differs` are about the
    merge it performed and cannot be recovered from the merged result.
    """
    for name, data in extras:
        if name != "draft-report.json":
            continue
        try:
            payload = json.loads(data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return {}
        return payload if isinstance(payload, dict) else {}
    return {}


def _local_drafter(source: str) -> str:
    """The local tool drafting the same source: `mitomap-miss` is `draft_from_mitomap`."""
    return "draft_from_" + source.removesuffix("-miss").replace("-", "_")


def register_proxy(mcp: FastMCP, settings: Settings) -> None:
    """Register the two thin-client tools.

    Both are registered unconditionally and refuse with a named reason when the
    installed client cannot proxy. **A hidden tool answers a call by name with "Unknown
    tool" instead of the sentence that says what would make it work**, which is the dead
    end the tier axis cost us four times over.
    """

    async def _route_token(
        ctx: Context | None, target: RegistryTarget, namespace: str | None
    ) -> str:
        """The bearer token for `/derived` and `/drafts`, or a refusal saying how to get one."""
        token = (
            await resolve_api_key(ctx, settings, target, namespace)
            if ctx
            else settings.registry_token(target)
        )
        if not token:
            raise ToolError(unauthenticated_result(settings, target, namespace).message)
        return token

    # Registry 0.30: a keyed read on any snapshot lane, answered by the deployment. A read, so
    # no token and no upload; but it is egress, so the offline ceiling refuses it, and the
    # answer names the instance and where it read the lane (`served_from`), so a routed answer
    # never hides who gave it.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Look up rows in a registry's snapshot lane",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_lane_lookup(
        lane: str,
        target: RegistryTarget,
        table: str | None = None,
        keys: dict[str, list[str | int]] | None = None,
    ) -> LaneLookup:
        """Read a snapshot lane the registry holds, by key, without downloading it.

        With only `lane`, it returns the lane's tables and the key columns each answers by.
        With `table` and `keys` (e.g. `{"symbol": ["APOE"]}` on `mane`/`summary`, or
        `{"chrom": ["22"], "start": [17000001]}`), it returns the matching rows; `truncated`
        says more matched than one request returns. `served_from` says whether the
        deployment read its own snapshot or the lane's published repository; from registry
        0.33, `release` names the lane release that answered and `revision` the commit a
        remote read was pinned to.

        Nothing is uploaded and no token is needed. Terms that restrict a use (`licence`, its
        notice) and the `redistribution` status come with every answer: some lanes are
        NonCommercial or not redistributable. A null `licence` is not "unlicensed": from
        registry 0.44, `source_licences` carries each source's own licence and attribution.
        A module leaning on any lane's rows owes a `licensing.csv` row. These
        rows check a cell; they are not a value to copy into one. On `gtex_eqtl`, no row
        in `significant` is not "no eQTL": look in `tested_variants` and `tested_genes`
        too, since a pair GTEx never tested says nothing either way.
        """
        if offline_for(settings, False):
            raise ToolError(
                "JMC_OFFLINE is set and this is a request to a registry. `registry_caches` "
                "says which lanes this machine holds locally."
            )
        if (table is None) != (keys is None):
            raise ToolError(
                "Give `table` and `keys` together for rows, or neither for the lane's tables."
            )
        client = client_for(target, settings)
        try:
            if table is None or keys is None:
                answer = await run_sync(lambda: client.lane_tables(lane))
            else:
                answer = await run_sync(lambda: client.lane_rows(lane, table, keys))
        except RegistryError as exc:
            raise ToolError(
                f"{describe(target, settings)} refused the lane lookup: {exc}{instance_note(exc)}"
                f"{_lane_refusal_note(exc)}"
            ) from exc
        # F148: the lane's terms travel with its rows, so a row read from an NC-ND or refused
        # lane says so where it is read. Since registry 0.32 (S29) the answer carries them
        # (`terms`, `unpublished`) as the deployment states them, and those win. An older
        # instance sends neither, and then the installed enricher's catalogue answers, named in
        # `terms_from` rather than passed off as the registry's.
        if "terms" in answer or "unpublished" in answer:
            stated = answer.get("terms") or {}
            licence, notice, url = (
                stated.get("license"),
                stated.get("notice"),
                stated.get("license_url"),
            )
            unpublished, terms_from = answer.get("unpublished"), "registry"
        else:
            declared = next((c for c in routing.CACHE_LANES if c.name == lane), None)
            terms = declared.terms if declared is not None else None
            licence = terms.license if terms is not None else None
            notice = terms.notice if terms is not None else None
            url = terms.license_url if terms is not None else None
            unpublished = declared.unpublished if declared is not None else None
            terms_from = "installed enricher (the registry is older than 0.32)"
        return LaneLookup(
            target=target,
            registry=describe(target, settings),
            licence=licence,
            licence_notice=notice,
            licence_url=url,
            # Registry 0.44 (F277): each source's own licence, beside the declared-use gate
            # above. Absent from an older registry, and then null, never an empty list.
            source_licences=answer.get("licence"),
            source_licences_reason=answer.get("licence_reason"),
            redistribution=unpublished,
            terms_from=terms_from,
            lane=lane,
            table=table,
            served_from=answer.get("served_from"),
            tables=answer.get("tables") if table is None else None,
            rows=answer.get("rows") if table is not None else None,
            truncated=answer.get("truncated") if table is not None else None,
            release=answer.get("release"),
            release_unreadable=answer.get("release_unreadable"),
            revision=answer.get("revision"),
            compares=answer.get("compares") if table is not None else None,
        )

    @mcp.tool(
        annotations=ToolAnnotations(
            title="Which snapshot caches exist, here and there",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_caches(target: RegistryTarget) -> CacheReport:
        """Which snapshot lanes this machine holds, and which the registry holds for you.

        **Ask this first if a lookup or an enrichment behaved unexpectedly.** The
        enricher's answers come from snapshot caches, one row per lane the installed
        enricher declares, the Ensembl one about 14 GB, and a machine holding none of them
        cannot place an rsID at all. A registry that holds them can answer instead, which
        is what makes a laptop a usable authoring seat; `JMC_SNAPSHOT_ROUTE` decides
        whether that happens, and it decides **per lane**, so holding a few of them is a
        normal state rather than a broken one.

        `target` is required, like every other catalog read: this reports on one
        deployment and a rehearsal read back against the other tells you about the wrong
        box. Read `unreachable` first — those are lanes **neither** side holds, so no
        route can produce them from a snapshot and a tool needing one either fetches live
        or reports that the question was not put. `remote` is three-valued, and `partial`
        is the state provisioning refuses to act on rather than overwrite. A null
        `remote_count` means the instance was not asked, which is not zero. A lane held
        here that still answers oddly may be damaged: `verify_caches` checks its files.
        `release_differs` names the lanes whose two copies name different releases, so the
        same lookup can answer differently depending on the side that serves it.
        `proxy_live_legs` says which live legs the instance runs, and `note` names each
        closed one with the instance's reason.

        Costs one anonymous request and no credential.
        """
        offline = offline_for(settings, False)
        remote: Any | None = None
        reach_note = ""
        if not offline:
            client = client_for(target, settings)
            try:
                remote = await run_sync(client.cache_status)
            except Exception as exc:  # noqa: BLE001 — any transport failure is "not asked"
                reach_note = (
                    f" The instance could not be asked ({type(exc).__name__}: {exc}), so "
                    "every `remote` reads null — not asked, which is not absent."
                )
                log.warning("cache_status against %s failed: %s", target, exc)

        rows = _lane_rows(target, remote)
        local_count = sum(1 for r in rows if r.local)
        remote_count = sum(1 for r in rows if r.remote in HELD) if remote is not None else None
        unreachable = [r.lane for r in rows if not r.local and r.remote not in (*HELD, None)]
        # Null when no label was compared at all (offline, or the instance not reached),
        # never an empty list that reads as "both sides agree".
        release_differs = (
            [r.lane for r in rows if r.release_labels_match is False]
            if remote is not None
            else None
        )

        here = f"This machine holds {local_count} of {len(rows)} lanes"
        # F320: `local: null` is a lane this machine could not read (its reason says why), not
        # one it lacks; counted apart so "holds 18 of 20" does not read as two absent.
        unknown_here = [r.lane for r in rows if r.local is None]
        if unknown_here:
            here += (
                f" ({len(unknown_here)} more cannot be told here, not absent: "
                f"{', '.join(unknown_here)}; each row's reason says why)"
            )
        if offline:
            note = (
                f"{here}. The offline ceiling is set, and asking an instance what it "
                "holds is egress — so every `remote` reads null: the question was not "
                "put, which is not the same as the registry holding nothing. Clear "
                "`JMC_OFFLINE` to ask. `just-dna-enricher cache prepare` provisions "
                "what this machine can have either way."
            )
        elif remote is None:
            note = f"{here}; {describe(target, settings)} was not reached.{reach_note}"
        else:
            note = (
                f"{here} and {describe(target, settings)} holds {remote_count}. Lanes in "
                "`unreachable` are held by neither, so a tool needing one fetches live "
                "or reports the question as unasked. `just-dna-enricher cache prepare` "
                "provisions what this machine can have; a lane's `build_command` is how "
                "to make one it cannot pull."
            )
            if release_differs:
                note += (
                    f" {len(release_differs)} lane(s) held on both sides name different "
                    f"releases ({', '.join(release_differs)}): the same lookup can answer "
                    "differently depending on which side serves it."
                )

        legs = getattr(remote, "proxy_live_legs", None)
        live_legs = [dict(leg) for leg in legs] if legs is not None else None
        # Registry 0.43 (S46): a closed leg carries the instance's reason; through 0.42 a leg
        # switched on without its client read open, and the pass then failed. Say the
        # sentence, decide on `open`.
        closed = [
            f"`{leg.get('upstream')}` ({leg['closed_because']})"
            for leg in live_legs or []
            if leg.get("open") is False and leg.get("closed_because")
        ]
        if closed:
            note += (
                f" Live leg(s) closed on this instance, so the passes that need them skip it: "
                f"{'; '.join(closed)}."
            )

        return CacheReport(
            snapshot_route=settings.snapshot_route,
            target=target,
            lanes=rows,
            local_count=local_count,
            remote_count=remote_count,
            unreachable=unreachable,
            release_differs=release_differs,
            proxy_live_legs=live_legs,
            note=note,
        )

    @mcp.tool(
        task=True,
        annotations=ToolAnnotations(
            title="Have a registry derive the tables this machine cannot",
            read_only_hint=False,
            idempotent_hint=False,
            open_world_hint=True,
        ),
    )
    async def remote_derive(
        spec_dir: str,
        namespace: str,
        name: str,
        target: RegistryTarget = "test",
        dry_run: bool = True,
        passes: list[str] | None = None,
        live: bool = False,
        gene: str | None = None,
        chrom: str | None = None,
        start: int | None = None,
        end: int | None = None,
        plan_only: bool = False,
        studies: list[str] | None = None,
        ctx: Context | None = None,
    ) -> DerivedTreeReport:
        """Enrich a spec on a registry that holds the snapshots, and install the result.

        **The tool for a machine without the caches.** `resolution.csv` is what places
        rsID-authored rows onto coordinates and the compiler never fetches, so it has to
        travel with the spec — and producing it needs the Ensembl and ClinVar snapshots.
        Run `registry_caches` first: a lane the deployment lacks comes back naming that
        lane rather than failing vaguely.

        **This UPLOADS your module** — every authored CSV, `module_spec.yaml` and the
        `logs/` subtree — which is why it is a tool of its own rather than a flag, and
        why it is aimed with `target`. Nothing is written to any catalog, no identifier is
        claimed and no version is spent; the bearer token is an access bound on
        licence-gated snapshots, not a publish. Without a token for `target` it refuses
        before uploading anything.

        **`dry_run` defaults to true and reports what installing would displace.** The
        uploaded spec carries your existing sidecars and the server gap-fills rather than
        clobbers, so a hand-curated row normally survives the round trip — but not always,
        and `decisions` is every row your files have that the new tree does not. Those are
        **not applied**: a missing row is either the source withdrawing an answer or the
        remote run being unable to ask, and only you can tell those apart. With
        `dry_run=false` the previous bytes are copied out and the copy is read back and
        hashed before anything is replaced.

        By default it runs what a publish runs. `passes` adds upstream's other derived-table
        passes by command name (`gwas`, `frequencies`, `gene-metrics`, `literature`,
        `alphagenome expression`, …; registry 0.30); `passes_report` says what each did.
        They answer from the server's snapshots unless `live=true`: `gwas` from the server's
        dated release, named in each row's `dataset`, and `skipped` still means nobody was
        asked. `live=true` lets a pass's
        live leg run, charged to your daily allowance per upstream before it runs:
        `frequencies` spends one gnomAD lookup per rsID and per placed model term of a
        bound score, up to three per unplaced term, and refuses past your budget with
        nothing spent.
        `alphagenome expression` scores one interval
        (`gene`, `chrom`, `start`, `end`) where the operator enabled it; with
        `plan_only=true` (registry 0.42) it says what the interval would cost, status
        `planned`, and asks nothing. `gwas-summary-stats` (registry 0.44) reads the GWAS
        Catalog studies named in `studies` (`GCST…`), live only; no row is not "no effect".
        A spec too broken to enrich is a refusal here rather
        than an empty archive.
        """
        if offline_for(settings, False):
            raise ToolError(
                "JMC_OFFLINE is set and this route is egress: "
                "deriving a spec on a registry uploads every authored CSV, "
                "`module_spec.yaml` and the `logs/` subtree to it, and downloads "
                "the result. The offline ceiling is not "
                "loosened by a per-call argument, so this run answers locally or not "
                "at all — `enrich_module` and the `draft_from_*` tools work from this "
                "machine's own snapshot lanes, and `registry_caches` says which it "
                "holds."
            )

        source = resolve_dir(spec_dir, settings)
        if not source.is_dir():
            raise ToolError(f"{source} is not a directory.")
        if plan_only and _EXPRESSION_PASS not in (passes or []):
            # A stray argument is refused rather than ignored: the plan is the expression
            # pass's alone, and a run without it would answer a question nobody asked.
            raise ToolError(
                f"`plan_only` plans the `{_EXPRESSION_PASS}` pass and nothing else: add it to "
                "`passes` with its interval (`gene`, `chrom`, `start`, `end`), or drop "
                "`plan_only`."
            )
        # Registry 0.44 answers either mismatch with a 422 (`summary_stats_needs_studies`) after
        # the upload; refused here first, so nothing is sent for a call that cannot run.
        if bool(studies) != (_SUMSTATS_PASS in (passes or [])):
            raise ToolError(
                f"`studies` are read by the `{_SUMSTATS_PASS}` pass and only by it: "
                + (
                    f"add `{_SUMSTATS_PASS}` to `passes`, or drop `studies`."
                    if studies
                    else "name the GWAS Catalog studies (`GCST…`) it should read in `studies`."
                )
            )

        # The derived route is bearer-gated: resolve the token the same way the
        # registry write tools do, or the server answers 401 missing_bearer_token.
        # With none, refuse here with the message that says how to get one, before
        # anything is uploaded.
        token = await _route_token(ctx, target, namespace)
        client = client_for(target, settings, token=token)
        if ctx:
            await narrate(ctx, f"Deriving {source.name} on {describe(target, settings)}")
            await ctx.report_progress(progress=1, total=3)

        # Sent only when named, so a call without them is the call it was before 0.44.
        named_studies: dict[str, Any] = {"study": studies} if studies else {}
        try:
            archive = await run_sync(
                lambda: client.derived(
                    namespace,
                    name,
                    source,
                    passes=passes or None,
                    offline=not live,
                    gene=gene,
                    chrom=chrom,
                    start=start,
                    end=end,
                    plan_only=plan_only,
                    **named_studies,
                )
            )
        except Exception as exc:  # noqa: BLE001 — upstream's error text is the answer
            # A contract skew is the instance's (F144): its note replaces the 503/422
            # advice, which would send the author to look at their spec.
            refused_argument = _argument_refusal(exc)
            raise ToolError(
                f"the registry could not derive this spec: {str(exc).rstrip('.')}."
                + refusal_codes_note(refusal_codes(exc))
                + (
                    instance_note(exc)
                    or species_note(exc, "passes")
                    or (
                        f" `{refused_argument}` refuses this call's arguments and is not "
                        "about your spec: nothing was sent to be validated, and the "
                        "instance's words above say what to change in the call."
                        if refused_argument
                        else ""
                    )
                    or " A 503 naming a lane means the deployment lacks that snapshot — "
                    "`registry_caches` says which it holds. A 422 means the spec did not "
                    "validate there; this route's contract is to produce, so it refuses "
                    "rather than returning an empty archive, and `registry_validate` is "
                    "the tool that reports instead."
                )
            ) from exc

        tables, extras, absent = _unpack(archive)
        try:
            lines, displaced = _displacement_lines(source, tables)
        except SidecarCollision as exc:
            raise ToolError(
                f"{exc} Nothing was written, and the derived tree is still on the "
                "server — this call is safe to re-run once one copy is gone."
            ) from exc

        if ctx:
            await ctx.report_progress(progress=2, total=3)

        capture: Path | None = None
        installed: list[str] = []
        if not dry_run and tables:
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            # The same rule `refresh_sidecar` holds, through the same two functions
            # rather than a second implementation of them: copy out, READ THE COPY BACK
            # and hash it, and only then replace. **A capture that did not verify means
            # nothing is touched at all** — not "nothing is touched for that one file",
            # because a half-installed tree is worse than an uninstalled one: the
            # sidecars are read together and a `resolution.csv` from this run beside a
            # `frequencies.csv` from the last describes no module that ever existed.
            for path in displaced:
                directory = capture_dir(settings, source, path.name)
                pending, verified = await run_sync(
                    lambda d=directory, s=path: capture_now(
                        d,
                        s,
                        {
                            "reason": "remote_derive",
                            "target": target,
                            "namespace": namespace,
                            "name": name,
                            "captured_at": stamp,
                        },
                    )
                )
                if not verified:
                    raise ToolError(
                        f"the capture of {path.name} did not verify — the copy at "
                        f"{pending} does not hash equal to the original, so nothing has "
                        "been replaced and your sidecars are untouched. This is a local "
                        "filesystem problem rather than anything to do with the "
                        "registry; the derived tree is still on the server and this call "
                        "is safe to re-run."
                    )
                capture = directory.parent
                await run_sync(lambda d=directory: finalize_capture(d, stamp))

            for csv_name, data in sorted(tables.items()):
                dest = sidecar_write_path(source, csv_name)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                installed.append(dest.name)

        if ctx:
            await ctx.report_progress(progress=3, total=3)

        # `not_produced` is a decision but not a ROW decision, so it stays out of
        # `decisions` — mixing the two grains is what makes a list unreadable. The
        # sentence below is what turns an enumerable fact into something to act on:
        # upstream deliberately refuses to say WHY a name is absent (a gated pass leaves
        # no note at all), so naming the two readings is ours to do and guessing between
        # them is not.
        missing = (
            " "
            + (
                f"{len(absent)} derived table(s) the run did not produce are in "
                "`not_produced` — that may be a gated pass or a snapshot this deployment "
                "lacks rather than anything about your module, and `registry_caches` "
                "answers the snapshot half."
            )
            if absent
            else ""
        )

        next_step = (
            (
                "Nothing was written. Read `decisions`: each line is a row your files "
                'carry and the new tree does not, and a `source="manual"` one is hand '
                "curation nothing will re-derive. Re-run with `dry_run=false` when you "
                "have decided, then `validate_module` and `compile_module`." + missing
            )
            if dry_run
            else (
                f"Installed {len(installed)} table(s). Run `validate_module` then "
                "`compile_module(strict=true)`. A table you already carry under its "
                "deprecated spelling was written to that file rather than beside it, so "
                "this never leaves you two copies of one table." + missing
            )
        )

        passes_report = _passes_from(archive)
        # Registry 0.42: `planned` joined the statuses, and its note says to read one this
        # client does not know as did-not-run, never as a run.
        unknown = sorted(
            {
                str(entry.get("status"))
                for entry in passes_report or []
                if entry.get("status") not in _PASS_STATUSES
            }
        )
        if unknown:
            next_step += (
                f" A pass came back with a status this client does not know ({', '.join(unknown)}):"
                " read it as did not run."
            )
        # Registry 0.45: a pass whose every study failed for one reason answers `unavailable`
        # (the source did not answer: re-run) or `retired` (the source is gone: a re-run
        # gets the same), both `failed` before. The remedies are opposite, so say which.
        for status, remedy in (
            ("unavailable", "its source did not answer; re-run it later"),
            ("retired", "its source is retired, so a re-run gets the same answer"),
        ):
            named = sorted(
                str(e.get("command")) for e in passes_report or [] if e.get("status") == status
            )
            if named:
                listed = ", ".join(f"`{n}`" for n in named)
                next_step += f" {listed} came back `{status}`: {remedy}."
        planned = [e for e in passes_report or [] if e.get("status") == "planned"]
        if planned:
            detail = str(planned[0].get("detail") or "")
            # Registry 0.44 (our S48, F326): the plan names the error a run of it would get,
            # `would_refuse`, null when it would run; absent only from an older server.
            refusal = planned[0].get("would_refuse")
            next_step += f" `{_EXPRESSION_PASS}` was planned, not run: {detail.rstrip('.')}." + (
                f" A run of this interval is refused there (`{refusal}`): split the interval "
                "into pieces under that cap and plan or run each."
                if refusal == INTERVAL_TOO_LARGE
                else f" A run as asked is refused there (`{refusal}`)."
                if refusal
                else " Drop `plan_only` to score the interval."
                if "would_refuse" in planned[0]
                else " The instance did not say whether a run would be refused (it is older "
                "than registry 0.44)."
            )
        # F317: a plan that came back anything but `planned` planned nothing, and the dry-run
        # sentence above ("re-run with dry_run=false") sends the caller to a run the same
        # instance answers the same way. Say the plan's own outcome, in the instance's words.
        # It leads the step (the tester, on 0.48.57): it is the answer the call was made for.
        if plan_only and not planned:
            asked = [e for e in passes_report or [] if e.get("command") == _EXPRESSION_PASS]
            if asked:
                detail = str(asked[0].get("detail") or "").strip().rstrip(".")
                lead = (
                    f"The plan was not made: `{_EXPRESSION_PASS}` came back "
                    f"`{asked[0].get('status')}`: {detail}. A run without `plan_only` asks the "
                    "same instance the same pass, so expect the same answer there until that "
                    "changes."
                )
            else:
                lead = (
                    "The plan was not made: the instance's report carries no "
                    f"`{_EXPRESSION_PASS}` entry, so nothing says what the interval would cost."
                )
            next_step = f"{lead} {next_step}"

        species_link = _species_link_from(archive)
        if species_link is not None:
            # Registry 0.44 (RM683): an animal module's positions are Ensembl's species', not
            # the human snapshots'. Said in `registry_check`'s words, with this route's lever.
            next_step += " " + species_link_sentence(species_link, "Re-run with `live=true`.")[1]

        return DerivedTreeReport(
            spec_dir=str(source),
            target=target,
            installed=installed,
            capture_dir=str(capture) if capture else None,
            decisions=lines,
            not_produced=absent,
            passes_report=passes_report,
            dry_run=dry_run,
            validation_errors=[],
            notes=[f"archive carried {m}" for m in sorted(extras)],
            species_link=(
                SpeciesLinkAnswer(**species_link.model_dump()) if species_link is not None else None
            ),
            withheld_rsids=_withheld_from(archive, "withheld_rsids"),
            partially_withheld_rsids=_withheld_from(archive, "partially_withheld_rsids"),
            next_step=next_step,
        )

    @mcp.tool(
        task=True,
        annotations=ToolAnnotations(
            title="Draft rows on a registry that holds the snapshot",
            read_only_hint=False,
            idempotent_hint=False,
            open_world_hint=True,
        ),
    )
    async def remote_draft(
        spec_dir: str,
        source: str,
        genes: list[str] | None = None,
        drugs: list[str] | None = None,
        alleles: list[str] | None = None,
        population: str | None = None,
        clin_sig: list[str] | None = None,
        min_review_stars: int | None = None,
        max_citations: int | None = None,
        min_confidence: int | None = None,
        min_evidence_level: str | None = None,
        trait: str | None = None,
        include_flank: bool = False,
        max_p: float | None = None,
        max_variants: int | None = None,
        use: str | None = None,
        definitions: bool | None = None,
        target: RegistryTarget = "test",
        dry_run: bool = True,
        ctx: Context | None = None,
    ) -> DraftArchiveReport:
        """Draft spec rows from a source the registry holds a snapshot for.

        **Every source it takes has a local drafter that uploads nothing**:
        `draft_from_clinvar`, `draft_from_cpic`, `draft_from_clinpgx`, `draft_from_pubmind`,
        `draft_from_civic`, `draft_from_mitomap` (for `mitomap-miss`), `draft_from_strchive`
        and `draft_from_gwas` (for `gwas`: `trait`, `include_flank`, `max_p`,
        `max_variants`), each reading this machine's snapshot. This route is for a
        source whose lane this machine lacks and the registry holds. Run `registry_caches`
        first: a lane the deployment lacks comes back naming that lane, which is a
        different failure from the tier being absent and only one of the two is fixed by
        provisioning.

        **This UPLOADS your module**, so it is aimed with `target` and is never automatic.
        Nothing reaches a catalog; the token is an access bound on licence-gated
        snapshots, and without one for `target` it refuses. **Draft into a fresh spec
        directory**: drafting is append-only, so drafting twice into one tree puts
        corrected rows beside the ones they supersede,
        and `already_present` and `differs` are how that shows up. `dry_run` defaults to
        true, which is the documented first move. A ClinVar draft's `panel_provenance:`
        block goes into module_spec.yaml as `draft_from_clinvar` writes it, read back and
        logged.

        Every parameter is per source and a stray one is **refused rather than ignored**
        — `min_evidence_level` with `source="clinvar"` is an error, because a silently
        dropped filter produces a draft answering a different question from the one asked.
        `use` is the licence declaration those sources gate on. For `source="cpic"` it
        decides what comes back: CPIC's curation under any `use`, its allele definitions
        (`haplotypes.csv`, `haplotype_open_positions.csv`) only under `"non_commercial"`,
        so their absence otherwise is withholding, never a gene without definitions.
        `definitions=false` leaves them out there too and `true` refuses the draft where
        `use` forbids them (registry 0.46; an older instance ignores it). A
        folder whose licence table records a use is read under it when `use` is unset, and
        one holding a no-sale CPIC row refuses `"commercial"`; draft into a fresh folder to
        separate the two rows.

        What comes back will not validate yet, by design: drafted rows carry a placeholder
        wherever only a curator can decide, so `needs_curation` names the tables that
        actually hold one. Snapshot-only and so it makes no outbound request of its own.
        """
        if offline_for(settings, False):
            raise ToolError(
                "JMC_OFFLINE is set and this route is egress: "
                "drafting on a registry sends the request out and downloads rows "
                "back. The offline ceiling is not "
                "loosened by a per-call argument, so this run answers locally or not "
                "at all — `enrich_module` and the `draft_from_*` tools work from this "
                "machine's own snapshot lanes, and `registry_caches` says which it "
                "holds."
            )

        target_dir = resolve_dir(spec_dir, settings)
        if not target_dir.is_dir():
            raise ToolError(f"{target_dir} is not a directory.")

        token = await _route_token(ctx, target, None)
        client = client_for(target, settings, token=token)
        if ctx:
            await narrate(ctx, f"Drafting {source} on {describe(target, settings)}")
            await ctx.report_progress(progress=1, total=2)

        kwargs: dict[str, Any] = {"source": source, "dry_run": dry_run}
        for key, value in (
            ("gene", tuple(genes or ())),
            ("drug", tuple(drugs or ())),
            ("allele", tuple(alleles or ())),
            ("clin_sig", tuple(clin_sig or ())),
            ("population", population),
            ("min_review_stars", min_review_stars),
            ("max_citations", max_citations),
            ("min_confidence", min_confidence),
            ("min_evidence_level", min_evidence_level),
            ("trait", trait),
            ("max_p", max_p),
            ("max_variants", max_variants),
            ("declared_use", use),
            ("definitions", definitions),
        ):
            if value not in (None, ()):
                kwargs[key] = value
        if include_flank:
            kwargs["include_flank"] = True

        try:
            archive = await run_sync(lambda: client.draft(target_dir, **kwargs))
        except Exception as exc:  # noqa: BLE001 — upstream's own text is the answer
            detail = str(exc).rstrip(".")
            note = instance_note(exc) or species_note(exc, "source")
            lane = None
            if "snapshot_unavailable" in detail:
                lane = detail.split("snapshot_unavailable")[-1].strip(" :\"'")[:60] or None
            raise ToolError(
                f"the registry could not draft from {source!r}: {detail}."
                + (note or " ")
                + (
                    f"It named the lane {lane!r}, so that deployment does not hold that "
                    "snapshot — `registry_caches` says which it holds, and the lane's "
                    "`build_command` is how an operator makes one. "
                    if lane and not note
                    else ""
                )
                + (
                    ""
                    if note
                    else "A 422 naming a parameter means that source does not read it, "
                    "which is a refusal rather than a dropped filter: a silently ignored "
                    "one would produce a draft answering a different question."
                )
            ) from exc

        rows, extras = _unpack_draft(archive)
        report = _draft_report(extras)

        installed: list[str] = []
        if not dry_run:
            for rel, data in sorted(rows.items()):
                dest = target_dir / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                # Append-only, exactly as the local drafters are: an existing file keeps
                # every row it has and the drafted ones go after. The server already did
                # the merge against the spec we uploaded, so these bytes ARE the merged
                # table — writing them whole is not a clobber, and `already_present`
                # counts what it left alone.
                dest.write_bytes(data)
                installed.append(rel)

        if ctx:
            await ctx.report_progress(progress=2, total=2)

        needs = [str(n) for n in (report.get("needs_curation") or [])]
        # F239: the registry writes its counts per table under `tables[]`; reading `added`
        # at the top level answered 0 for every draft. A report with no tables is "not
        # counted" (null), never zero.
        tables = [
            DraftTableCounts(
                csv=str(t.get("csv") or "?"),
                **{
                    k: int(t.get(k) or 0)
                    for k in ("added", "already_present", "differs", "appended_unkeyed", "invalid")
                },
                # Registry 0.42 (format 0.13, RM562): a repeat within this draft, apart from
                # `already_present`; absent from an older instance, so null, never zero.
                repeated_in_batch=int(t["repeated_in_batch"])
                if t.get("repeated_in_batch") is not None
                else None,
                other={
                    str(k): int(v)
                    for k, v in sorted((t.get("other") or {}).items())
                    if v is not None
                },
            )
            for t in (report.get("tables") or [])
            if isinstance(t, dict)
        ]
        counted = "tables" in report and isinstance(report.get("tables"), list)
        warnings = [str(w) for w in (report.get("warnings") or [])] + [
            str(w) for w in (report.get("normalization_warnings") or [])
        ]
        next_step = (
            (
                "Nothing was written. Read `differs` — those are rows where the source "
                "disagrees with something you authored, and a source that lags the edge "
                "is as likely to be the wrong side as your row is. Re-run with "
                "`dry_run=false` into a FRESH spec directory."
            )
            if dry_run
            else (
                f"Wrote {len(installed)} file(s). Decide the placeholder cells in "
                + (", ".join(needs) if needs else "nothing — no table holds one")
                + ", then `lint_rows`, then `validate_module(strict=true)`."
            )
        )
        if warnings:
            next_step += (
                f" The drafter warned {len(warnings)} time(s); read `warnings` first. A "
                "remedy there that says to re-run online means the local `draft_from_*` "
                "tool, where this plugin has one: the registry's run is the one you got."
            )
        if not counted:
            next_step += (
                " The archive's report carried no per-table counts, so `added`, "
                "`already_present` and `differs` are null: not counted."
            )
        # Registry 0.39 (S40, F239): passed through without coalescing. A missing key (an
        # older instance) and null (a drafter that keeps no account) are both "not counted";
        # a reason counted null could not be measured, and stays null.
        def _account(key: str) -> dict[str, int | None] | None:
            raw = report.get(key)
            if not isinstance(raw, dict):
                return None
            return {str(k): (int(v) if v is not None else None) for k, v in sorted(raw.items())}

        def _count(key: str) -> int | None:
            raw = report.get(key)
            return int(raw) if isinstance(raw, int) else None

        unknown = sorted({k for t in tables for k in t.other})
        if unknown:
            next_step += (
                f" Rows came back under a status this client does not know "
                f"({', '.join(unknown)}): counted in each table's `other`, never dropped."
            )
        # Registry 0.40: ClinVar's `panel_provenance`, which upstream leaves writing to the
        # caller. Carried into module_spec.yaml exactly as `draft_from_clinvar` carries it.
        panel_raw = report.get("panel_provenance")
        panel_status: str | None = None
        if isinstance(panel_raw, dict):
            if dry_run:
                panel_status = "preview"
            else:
                carried = panelspec.carry(
                    target_dir, PanelProvenance.model_validate(panel_raw), by="remote_draft"
                )
                panel_status = f"{carried.status}: {carried.why}" if carried.why else carried.status

        # Registry 0.44: the GWAS drafter's second table, which no `tables[]` entry counts.
        # `rows: null` is the pass not having run, never zero rows; `error` is the pass failing
        # after the stubs were written; `drawn` says which stubs only the nearest gene names.
        gwas_raw = report.get("gwas_effects")
        gwas = gwas_raw if isinstance(gwas_raw, dict) else None
        if gwas is not None:
            if gwas.get("error"):
                next_step += (
                    f" The stubs were drafted, then the registry's gwas pass failed "
                    f"({str(gwas['error']).rstrip('.')}): `enrich_gwas_effects` here, or "
                    '`remote_derive(passes=["gwas"])`, records their effects.'
                )
            elif gwas.get("rows") is None and not dry_run:
                next_step += " The gwas pass did not run, so gwas_effects.csv holds nothing new."
            drawn = gwas.get("drawn")
            flank = sorted(
                str(rsid)
                for rsid, reading in (drawn.items() if isinstance(drawn, dict) else [])
                if reading == READING_FLANK
            )
            if flank:
                next_step += (
                    f" {len(flank)} stub(s) drawn between genes ({', '.join(flank)}) carry the "
                    "nearest gene in `gene`, not one they lie inside: review those cells."
                )

        withheld = _account("withheld")
        unconsulted = (withheld or {}).get("caid_unresolved")
        if unconsulted:
            next_step += (
                f" {unconsulted} row(s) were withheld as `caid_unresolved`: they can be placed "
                "only through the ClinGen Allele Registry, which the registry does not ask when "
                f"it drafts. `{_local_drafter(source)}` on this machine, online, tries them."
            )

        return DraftArchiveReport(
            spec_dir=str(target_dir),
            source=source,
            target=target,
            added=sum(t.added for t in tables) if counted else None,
            already_present=sum(t.already_present for t in tables) if counted else None,
            differs=sum(t.differs for t in tables) if counted else None,
            tables=tables,
            warnings=warnings,
            withheld=withheld,
            withheld_brackets=_account("withheld_brackets"),
            unjudged_links=_count("unjudged_links"),
            folded_variants=_count("folded_variants"),
            folded_studies=_count("folded_studies"),
            panel_provenance=panel_raw if isinstance(panel_raw, dict) else None,
            panel_provenance_status=panel_status,
            gwas_effects=gwas,
            lanes_read=[str(lane) for lane in (report.get("lanes_read") or [])],
            skipped=report["skipped"] if isinstance(report.get("skipped"), bool) else None,
            needs_curation=needs,
            installed=installed,
            dry_run=dry_run,
            lane=None,
            next_step=next_step,
        )
