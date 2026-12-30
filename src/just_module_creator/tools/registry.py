"""KEY-GATED — the registry calls that need a token.

These are ALWAYS listed (so the multi-user HTTP path is safe and discoverable)
and enforce auth PER CALL via ``resolve_api_key``. If no token is resolvable for the
current request they return a friendly ``OpResult`` instead of raising — never a
global state flip, so one client can never ride another client's credential.

Authoring, validating and compiling *locally* need no token. Only these do.

**Not all of them write.** ``registry_whoami`` never did, and the server-side
pre-flights (``registry_validate`` / ``registry_check``) do not either — the
registry requires the PUBLISH capability on the namespace to run them, because
they upload the spec, so they need a credential whatever their effect. The tag is
``registry_write`` for history; read it as "needs a token".
"""

from __future__ import annotations

import csv
import json
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal

from anyio.to_thread import run_sync
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from just_dna_compiler import compiler
from just_dna_format.identity import is_valid_namespace, is_valid_version, validate_namespace
from just_dna_registry import RegistryClient, RegistryError
from just_dna_registry.models.api import ReviewRequest
from just_dna_registry.permissions import VALID_NS_ROLES, VALID_ORG_ROLES
from mcp.types import ToolAnnotations
from pydantic import Field

from just_module_creator import authored_checks, dryrun, localstore, logscan
from just_module_creator.auth import (
    GATED_TAG,
    resolve_api_key,
    session_state_persists,
    state_key,
    unauthenticated_result,
)
from just_module_creator.logging_setup import get_logger
from just_module_creator.logo import NotALogo, name_fits, target_name, warnings_for
from just_module_creator.logo import describe as describe_logo
from just_module_creator.models import OpResult, PublishPreflight
from just_module_creator.settings import RegistryTarget, Settings
from just_module_creator.targets import (
    DEFAULT_WRITE_TARGET,
    TEST_NAMESPACE_PREFIX,
    account_purge_note,
    client_for,
    describe,
    duplicate_content_note,
    instance_note,
    is_test_namespace,
    module_page_url,
    namespace_rename_purge_note,
    org_purge_note,
    polygon_naming_note,
    prod_refusal,
    refusal_codes,
    refusal_codes_note,
    species_note,
    throttle_note,
    version_exists_note,
)
from just_module_creator.tools._shared import (
    jsonable,
    narrate,
    normalize_declared_use,
    resolve_dir,
    resolve_source,
    to_published_versions,
)

log = get_logger()


class _NotAMember(Exception):
    """A namespace re-role asked for an account that is not a member (nothing was sent)."""


#: Where a publish receipt lands, beside the spec it describes.
#:
#: **The registry is the authority on module identity** — it stamps `namespace`,
#: `owner`, `version` and `canonical_id` on publish and overrides anything
#: authored. Those keys must therefore be *received* and kept, and until now this
#: tool returned them in a message and dropped them: nothing on disk recorded that
#: a spec had ever been published, under what identity, or against which digest.
#:
#: It cannot go into `module_spec.yaml`: `module:` is `extra="forbid"` and those
#: exact keys are rejected there precisely because the registry owns them
#: (upstream `S1`). So it is a sibling file, committed with the spec, in the spec
#: directory rather than a cache or a temp dir — a receipt that does not survive
#: the session is not a record.
RECEIPTS_FILE = "published.json"


async def _read_owner(client: RegistryClient, namespace: str, name: str) -> tuple[str | None, str]:
    """The module's owner as the registry's card names it, when the publish answer did not.

    Returns ``(owner, note)``: the note is empty when the owner was read, and says why
    the receipt records it null otherwise.
    """
    try:
        card = await run_sync(lambda: client.get_module(namespace, name))
    except RegistryError as exc:
        return None, (
            f" The receipt's owner is null: reading the module back failed ({exc}); "
            "`registry_get_module` names it."
        )
    owner = card.get("owner") if isinstance(card, dict) else None
    if not owner:
        return None, " The receipt's owner is null: the module card named none."
    return str(owner), ""


def _record_receipt(
    spec_dir: Path,
    *,
    target: RegistryTarget,
    registry_url: str,
    identity: object,
    artifact: object,
    manifest: object,
    fallback: tuple[str, str, str],
    owner: str | None,
) -> tuple[dict, str]:
    """Append the registry-stamped identity to ``published.json`` and return it. Never overwrites.

    **Every publish the registry accepted appends its own receipt, and the one returned
    is always this publish's** (issue #10). The registry accepting a version means it
    holds no other bytes under it now: on the polygon the earlier one was deleted, and
    anywhere else the file disagrees with the registry. Returning the earlier entry
    instead handed a caller a digest naming bytes no longer served, which it then
    committed as the record. The earlier entry stays, as history, and the note names
    what moved.

    **Prior receipts are matched on version AND target.** A polygon rehearsal of
    1.0.0 is not a prior publish of production's 1.0.0 — treating it as one would
    make the real publish look like a duplicate and hide the identity the
    registry stamped on it. Rehearsals stay in the file on purpose: which
    versions were rehearsed, and where, is part of the record.
    """
    ns, name, version = fallback
    receipt = {
        "target": target,
        "canonical_id": getattr(identity, "canonical_id", None) or f"{ns}/{name}@{version}",
        "namespace": getattr(identity, "namespace", None) or ns,
        "name": getattr(identity, "name", None) or name,
        "version": getattr(identity, "version", None) or version,
        # Not from `identity`, which has no owner field (F22): the caller passes the
        # manifest's, or the module card's. Null means neither named it.
        "owner": owner,
        "artifact_digest": getattr(artifact, "digest", None),
        "content_signature": getattr(manifest, "content_signature", None),
        "registry_url": registry_url,
        # ISO-8601 UTC. Never a naive local timestamp — it is misparsed as local
        # time and breaks string comparison against every other ISO value here.
        "published_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }

    path = spec_dir / RECEIPTS_FILE
    existing: list[dict] = []
    if path.is_file():
        loaded = json.loads(path.read_text() or "[]")
        existing = loaded if isinstance(loaded, list) else [loaded]

    prior = next(
        (
            r
            for r in existing
            # `target` is absent from receipts written before the split; those
            # were all production publishes, which is what the default reads as.
            if r.get("version") == receipt["version"] and r.get("target", "prod") == target
        ),
        None,
    )
    existing.append(receipt)
    path.write_text(json.dumps(existing, indent=2) + "\n")
    note = f"Identity recorded in {RECEIPTS_FILE}; commit it with the spec."
    if prior is None:
        return receipt, note
    changed = [
        k
        for k in ("canonical_id", "artifact_digest", "content_signature")
        if prior.get(k) != receipt[k]
    ]
    return receipt, note + (
        f" It already held a receipt for {receipt['version']} on {target}, published "
        f"{prior.get('published_at') or 'at an unrecorded time'}, kept as history. "
        + (
            f"This publish differs in {', '.join(changed)}: the earlier entry names bytes the "
            "registry no longer serves under this version, and the newest entry is the live one."
            if changed
            else "This publish matches it."
        )
    )


def _unauthenticated_preflight(
    *, spec_dir: str, namespace: str, name: str, target: RegistryTarget
) -> PublishPreflight:
    """ "No token" as a pre-flight, not as a verdict.

    The other gated tools return ``OpResult(success=False)``, which is honest there
    because they either did the thing or did not. A pre-flight returns a *verdict*,
    and the one thing this must never do is let "we could not ask" arrive shaped like
    "would not publish". So ``verdict`` stays null, with ``verdict_unavailable``
    naming the reason.

    **The three-valued fields were honest and the plain booleans beside them were not
    (`D22`).** Measured on a module that ``validate_module(strict=true)`` passes clean:
    ``valid: false`` and ``name_matches_path: false``, both of them unrun checks
    defaulting to the negative, and ``valid`` is the field a caller branches on because
    it carries ``validate_module``'s own name. So both are null here, and so is
    ``registry_url`` — no instance answered, and naming one would claim a round trip
    that never left. ``module_level_clear`` is null for the same reason and not false:
    it composes three gates, none of which is asked without a token, and `false` would
    assert that something module-level blocks a publish — as unestablished as the clear
    answer. A check that could not run is not a check that passed, and it did not fail
    either. ``strict`` stays `True` because it echoes the mode the call would grade
    under, which is a statement about the request rather than about a result.
    """
    return PublishPreflight(
        spec_dir=spec_dir,
        namespace=namespace,
        name=name,
        strict=True,
        valid=None,
        module_level_clear=None,
        name_matches_path=None,
        verdict=None,
        verdict_unavailable="no_registry_token",
        blocking=[],
        unchecked=["nothing was checked: no registry token is available for this instance."],
        target=target,
        registry_url=None,
        next_step=(
            "Not a verdict — nothing ran. Get a token with `registry_register`, store it with "
            "`authenticate`, then call this again. Meanwhile `validate_module(strict=true)` is the "
            "local pre-flight and needs no credential."
        ),
    )


def _repeated_quotes(spec: Path) -> str | None:
    """Our own line about repeated quotes. A `studies.csv` that will not decode has none.

    The registry is about to read the same file and says what is wrong with it, so failing
    the dry run here would only replace its answer with ours.
    """
    try:
        return authored_checks.repeated_quote_summary(spec)
    except (UnicodeDecodeError, csv.Error) as exc:
        log.info("repeated quotes not read from %s: %s", spec.name, exc)
        return None


#: The online re-run a next step points at is refused over the instance's subject cap; the step
#: says so itself rather than leaving it to the `unchecked` line a reader may not reach.
_ONLINE_CAP_NOTE = (
    " An online check is refused (HTTP 422) over the instance's `enrich_max_variants` subjects "
    f"({dryrun.ONLINE_CHECK_CAP_DEFAULT} unless its operator changed it)."
)


def _preflight(
    report: object,
    *,
    spec_dir: str,
    namespace: str,
    name: str,
    target: RegistryTarget,
    registry_url: str,
    requested: tuple[str, ...] | None = None,
    repeated_quotes: str | None = None,
) -> PublishPreflight:
    """Project a ``ValidationReport`` or a ``CheckReport`` onto one model.

    One model for both because they answer one question at two depths, and a caller
    should not have to reshape its branching to add the network tier. ``verdict``
    stays ``None`` for a bare validate — **that is the honest value**, not a
    placeholder: `/validate` never runs the enrichment tier, so it has no verdict to
    report, and defaulting it to `False` would read as "would not publish".

    The two verdicts are kept apart on purpose. ``would_publish_module_level`` is
    upstream's name and upstream's meaning — the gates that do not scale with variant
    count — and it is surfaced as ``module_level_clear`` so nothing reads it as a
    green light. A skip must never produce a positive verdict.

    ``requested`` names the optional passes a `registry_check` asked for; ``None`` is a bare
    validate, which has none. ``repeated_quotes`` is this layer's own line about the local
    `studies.csv`, never the registry's.
    """
    # A CheckReport wraps the ValidationReport; a ValidationReport is one.
    validation = getattr(report, "validation", None) or report
    enrichment = getattr(report, "enrichment", None)

    published = to_published_versions(getattr(validation, "published_as", []))
    # F257: only a hit under another (namespace, name) is what a publish refuses. A hit under
    # this one is an earlier version, and a later one with the same rows is a review pass.
    elsewhere = to_published_versions(getattr(validation, "published_elsewhere", []))
    module_clear = bool(getattr(validation, "would_publish_module_level", False))
    name_ok = bool(getattr(validation, "name_matches_path", False))
    errors = [str(e) for e in getattr(validation, "errors", []) or []]
    # Registry 0.44: the client model defaults the field to `{}`, so an older server's report
    # (no field sent) is told apart by what was set, and stays null rather than reading empty.
    fields_set = getattr(validation, "model_fields_set", None)
    summary = (
        getattr(validation, "errors_summary", None)
        if fields_set is None or "errors_summary" in fields_set
        else None
    )

    # `verdict` exists only on a CheckReport, and only once the tier ran.
    skipped = getattr(report, "skipped_reason", None)
    is_check = hasattr(report, "would_publish")
    verdict: bool | None = None
    if is_check and not skipped:
        verdict = bool(getattr(report, "would_publish", False))

    blocking: list[str] = []
    non_blocking: list[str] = []
    unchecked: list[str] = []
    rerun: list[str] = []
    rerun_online = False

    if errors:
        blocking.append(f"{len(errors)} validation error(s) under strict — see `errors`.")
    if not name_ok:
        blocking.append(
            "`module.name` does not match the name you published under: a publish 422s."
        )
    if elsewhere:
        ids = ", ".join(v.canonical_id for v in elsewhere)
        blocking.append(
            f"identical authored data is already published under another name, as {ids} — a "
            "publish would 409 duplicate_content, and on production that claim is permanent (a "
            "yank does not release it)."
            + (
                " The polygon's publish counts only versions your own account published, which "
                "this answer does not tell apart."
                if target == "test"
                else ""
            )
        )
    others = {v.canonical_id for v in elsewhere}
    own = [v.canonical_id for v in published if v.canonical_id not in others]
    if own:
        non_blocking.append(
            f"these rows are already published as {', '.join(own)}, this same module. A later "
            "version with unchanged rows is allowed: that is a review pass."
        )

    advisory = getattr(validation, "format_advisory", None)
    if advisory:
        # Context beside the errors, never a diagnosis of them: upstream derives it from the two
        # version strings alone. On the validation half, so a bare validate carries it too.
        non_blocking.append(f"format: {advisory}")

    causes: dict[str, list[str]] = {}
    settled = False
    if enrichment is not None:
        strict = bool(getattr(validation, "strict", False))
        reading = dryrun.read_always_run(enrichment, strict=strict)
        blocking += reading.blocking
        non_blocking += reading.non_blocking
        unchecked += reading.unchecked
        rerun = reading.rerun
        rerun_online = reading.rerun_online
        causes = reading.causes
        settled = reading.settled
        misapplied = dryrun.cache_remedy_misapplied(errors, causes)
        if misapplied:
            # Right under the errors line it qualifies (F284): `errors` is the field read first.
            blocking.insert(1, misapplied)

    passes: dict[str, str] = {}
    if requested is not None:
        reading = dryrun.read_passes(enrichment, requested)
        passes = reading.statuses
        non_blocking += reading.non_blocking
        unchecked += reading.unchecked
    if repeated_quotes:
        non_blocking.append(repeated_quotes)
    # Registry 0.45: an animal build with no `species` validates (`valid: true`) and is not
    # clear module-level, its reason in `warnings` with no error. Without this, `blocking` was
    # empty beside "not clear yet", and the reason sat in a field read last.
    warned = [str(w) for w in getattr(validation, "warnings", []) or []]
    if not module_clear and not blocking:
        # Only the species warning is known to be such a reason; any other is quoted as the
        # first of `warnings`, never as the reason.
        species = [w for w in warned if "species" in w.lower()]
        if species:
            tail = f"; its reason is in `warnings`: {species[0]}"
        elif warned:
            tail = (
                f"; read `warnings` ({len(warned)}) for it, which one is not marked. "
                f"The first: {warned[0]}"
            )
        else:
            tail = ", and names no warning: registry_validate gives its whole answer."
        blocking.append(
            "the registry says this would not publish and reports no validation error" + tail
        )

    if skipped:
        next_step = (
            f"No verdict: the network tier was skipped ({skipped}). The validation findings above "
            "are already the answer — fix those and check again."
        )
    elif verdict is True:
        next_step = (
            "The dry run found nothing blocking. Read `non_blocking` and `unchecked` before "
            "publishing anyway — a clean verdict is not a claim that the module is good."
        )
    elif verdict is False and rerun and (settled or errors or not name_ok or elsewhere):
        how = " with `offline=false`" if rerun_online else ""
        next_step = (
            f"Would not publish, for two kinds of reason. A re-run{how} may clear the rsIDs in "
            "`rerun_rather_than_fix`; it repeats the rest of `blocking`, so fix that in the spec "
            "and then re-run." + (_ONLINE_CAP_NOTE if rerun_online else "")
        )
    elif verdict is False and rerun and rerun_online:
        next_step = (
            "Would not publish — but some rsIDs could not be asked about offline "
            "(`rerun_rather_than_fix`): the registry's snapshot could not place them, and an "
            "offline re-run gives the same answer. RE-RUN with `offline=false` before changing "
            "the spec; `unchecked` says what else to look at. That says nothing about whether "
            "the variants exist." + _ONLINE_CAP_NOTE
        )
    elif verdict is False and rerun:
        next_step = (
            "Would not publish — but some rsIDs failed for a reason a re-run may clear "
            "(`rerun_rather_than_fix`), so RE-RUN this before changing the spec. A strict "
            "publish against an unreachable Ensembl really does "
            "refuse; that says nothing about whether the variants exist."
        )
    elif verdict is False:
        next_step = "Would not publish. `blocking` lists what stands in the way."
    elif module_clear:
        next_step = (
            "Nothing module-level blocks this. That is NOT 'it will publish' — the network tier "
            "was not run. Use `registry_check` for the full dry run."
        )
    else:
        next_step = "Module-level gates are not clear yet. `blocking` lists what stands in the way."

    stats = getattr(validation, "stats", None)
    _reported_valid = getattr(validation, "valid", None)
    return PublishPreflight(
        spec_dir=spec_dir,
        namespace=namespace,
        name=name,
        strict=bool(getattr(validation, "strict", False)),
        # `None` when upstream reported no verdict at all, never `False`: a field that is
        # absent is a check whose answer we do not have, and coercing it to the negative is
        # the same defect the no-token path above was fixed for.
        valid=None if _reported_valid is None else bool(_reported_valid),
        errors=errors,
        # Registry 0.44 (a client below it has no such field, and then this stays null).
        errors_summary=dict(summary) if isinstance(summary, dict) else None,
        warnings=warned,
        info=[str(i) for i in getattr(validation, "info", []) or []],
        module_level_clear=module_clear,
        name_matches_path=name_ok,
        published_as=published,
        published_elsewhere=elsewhere,
        content_signature=getattr(validation, "content_signature", None),
        verdict=verdict,
        verdict_unavailable=str(skipped) if skipped else None,
        rerun_rather_than_fix=rerun,
        unresolved_causes=causes,
        passes=passes,
        unchecked=unchecked,
        blocking=blocking,
        non_blocking=non_blocking,
        stats=jsonable(stats.model_dump()) if stats is not None else {},
        elapsed_seconds=getattr(report, "elapsed_seconds", None),
        target=target,
        registry_url=registry_url,
        next_step=next_step,
    )


def _rename_in(owner: localstore.StoredAccount, moved: dict[str, str]) -> None:
    """Swap each moved namespace on a saved account for its new name."""
    owner.namespaces = sorted({moved.get(ns, ns) for ns in owner.namespaces})


def _amend_saved_account(
    target: RegistryTarget,
    token: str,
    change: Callable[[localstore.StoredAccount], None],
    *,
    what: str,
) -> str:
    """Apply `change` to the saved account holding `token`; a note when it could not be.

    A token saved nowhere (a header, `authenticate` with a key never saved) has no record to
    update, and that is not an error; it is said, so nobody reads silence as recorded.
    """

    def _apply(state: localstore.State) -> bool:
        owner = localstore.account_for_token(state, target, token)
        if owner is None:
            return False
        change(owner)
        return True

    try:
        recorded = localstore.update(_apply)
    except OSError as exc:
        return f"Not recorded on this machine ({exc})."
    if recorded:
        return ""
    return (
        f"No saved account holds this token, so nothing here knows {what}: "
        f'`registry_accounts(action="add")` saves it.'
    )


#: The registry release that answers `POST /auth/rotate` (client `rotate_key`, 0.34.1).
ROTATE_RELEASE = (0, 34, 1)


def serves_rotation(release: str | None) -> bool | None:
    """Whether a `/version` registry release answers a key rotation; `None` when unreadable."""
    if not release:
        return None
    parts = str(release).split(".")[:3]
    if not all(p.isdigit() for p in parts) or len(parts) < 2:
        return None
    return tuple(int(p) for p in parts) >= ROTATE_RELEASE


def _swap_saved_token(
    target: RegistryTarget, old: str, new: str, *, account: str | None, revoked_others: bool
) -> str | None:
    """Put `new` where `old` was saved, read it back, and say what happened.

    Returns ``None`` when `new` is saved and read back; otherwise the reason it is not, which
    the caller turns into "keep this token, it is shown once". With `revoked_others`, the
    account's other saved keys on this instance are marked `invalid`, since the registry has
    just revoked them and selection should stop offering them.
    """

    def _apply(state: localstore.State) -> bool:
        owner = localstore.account_for_token(state, target, old)
        if owner is None:
            return False
        owner.token = new
        owner.status = "valid"
        owner.status_at = localstore.now()
        owner.status_detail = "rotated by registry_rotate_key"
        if revoked_others:
            for other in localstore.accounts_for(state, target):
                if other is not owner and other.account == (account or owner.account):
                    other.status = "invalid"
                    other.status_at = localstore.now()
                    other.status_detail = "revoked by registry_rotate_key(revoke_others=true)"
        return True

    try:
        saved = localstore.update(_apply)
    except OSError as exc:
        return f"saving it on this machine failed ({exc})"
    if not saved:
        return "no saved account held the old token"
    if localstore.account_for_token(localstore.load(), target, new) is None:
        return "the saved account did not read back with the new token"
    return None


def register_registry(mcp: FastMCP, settings: Settings) -> None:
    """Register the token-gated registry tools (tag: registry_write)."""

    def _client(token: str, target: RegistryTarget):
        return client_for(target, settings, token=token)

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: would this spec publish (module-level)",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_validate(
        namespace: str,
        name: str,
        spec_dir: str,
        ctx: Context,
        strict: bool = True,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> PublishPreflight:
        """Validate a spec **on the registry**, without publishing it or spending a version.

        This is not the same question as `validate_module`. That one asks whether
        the compiler accepts your spec; this one asks the *server* the gates a
        publish would apply — including two your machine cannot know: whether
        `module.name` matches the path, and whether identical authored data is
        already published under some other name.

        **`module_level_clear` means "nothing module-level blocks this", never
        "this will publish".** It composes exactly three gates and deliberately
        leaves out the network tier, so a clear answer is not a green light — use
        `registry_check` for the full dry run. `verdict` stays null here for the
        same reason: this endpoint never runs that tier, and null is not a pass.

        Writes nothing, and the module need not exist yet. Needs a token because
        the registry requires the publish capability on the namespace to accept a
        spec upload at all.
        """
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return _unauthenticated_preflight(
                spec_dir=spec_dir, namespace=namespace, name=name, target=target
            )
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        spec = resolve_dir(spec_dir, settings)
        repeated = await run_sync(lambda: _repeated_quotes(spec))
        try:
            report = await run_sync(
                lambda: _client(token, target).validate(namespace, name, spec, strict=strict)
            )
        except RegistryError as exc:
            raise ToolError(
                f"{describe(target, settings)} could not validate the spec: "
                f"{exc}{instance_note(exc)}{throttle_note(exc, 'validate')}"
            ) from exc

        return _preflight(
            report,
            spec_dir=str(spec),
            namespace=namespace,
            name=name,
            target=target,
            registry_url=settings.registry_url_for(target),
            repeated_quotes=repeated,
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: full publish dry run",
            read_only_hint=True,
            idempotent_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_check(
        namespace: str,
        name: str,
        spec_dir: str,
        ctx: Context,
        strict: bool = True,
        offline: bool = False,
        frequencies: bool = False,
        literature: bool = False,
        identifiers: bool = False,
        acmg: bool = False,
        pgx: bool = False,
        declared_use: str | None = None,
        repeat_bands: bool = False,
        drug_labels: bool = False,
        variant_impact: bool = False,
        impact_threshold: float | None = None,
        litvar: bool = False,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> PublishPreflight:
        """The full publish dry run: validation plus everything the network tier finds.

        The call that turns "rehearse the publish" into "ask whether it would
        publish" **without spending a version number**. It checks what nothing
        offline can: an authored reference allele against the actual genome, a
        `clin_sig` against ClinVar, an rsID dbSNP has merged away.

        **Read `verdict` with `rerun_rather_than_fix` beside it.** A false verdict
        alongside unreachable rsIDs means *re-run* (online, if this check ran
        offline), not *go fix your spec* — a strict publish against an unreachable
        Ensembl really does refuse, and that says nothing about whether the variants
        exist. `unresolved_causes` names
        why a position did not resolve where the registry said, and the
        `unresolved:` lines give each cause's remedy. And `verdict: null` means
        the tier did not run at all, which is never a pass.

        **Expensive, and the cost is the operator's.** gnomAD is paced at roughly
        six seconds per twenty variants, so this can take minutes and is capped
        process-wide on the server. Use `offline=true` for a large panel: it has
        **no variant ceiling**, because it issues no request for one to bound.
        Online above the ceiling comes back as a refusal that still carries the
        module-level half. `offline=true` clamps the REGISTRY's egress, not ours:
        this call still reaches the registry and can still be rate-limited, because
        asking it anything is a network call whatever it then does.

        **Budgeted per account, on the smallest bucket the registry has** — the dry
        run spends the deployment's shared standing with gnomAD and NCBI, and the
        instance runs one at a time. A batch of these comes back as `429
        rate_limited` and `503 enrichment_busy`, both about the instance rather than
        the module, so re-run sequentially; `registry_validate` is on its own,
        larger bucket and is the pre-flight for a batch.

        The optional passes are off by default and each costs egress.
        `identifiers=true` never moves the verdict — a publish does not run that
        pass — but it is where a fabricated row shows up. `pgx=true` asks CPIC (CC0)
        under `unstated`; PharmVar and ClinPGx forbid sale, so they run only under
        `declared_use="non_commercial"`, and `"commercial"` is refused for the whole call
        wherever one of them would be asked: send `unstated` to have CPIC alone. A module
        whose licence table records no-sale CPIC terms is refused under `commercial` too.
        Four more legs, also off:
        `repeat_bands` (STRchive), `drug_labels` (five regulators' labels, ClinPGx's
        terms, so `declared_use` again), `variant_impact` (AlphaGenome's snapshot scores;
        with `impact_threshold`, each allele's side of it; a straddling one stays undecided
        unless the run is live, `offline=false` with `declared_use="non_commercial"`, or a
        threshold outside its interval decides it) and `litvar`
        (papers per locus).
        """
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return _unauthenticated_preflight(
                spec_dir=spec_dir, namespace=namespace, name=name, target=target
            )
        # `offline` here is the REGISTRY's egress, not ours — two different ceilings,
        # and conflating them is the trap. Our ceiling still refuses the whole tool,
        # because reaching the registry at all is a network call whatever the server
        # then does. So `offline=true` never buys a way past `JMC_OFFLINE`.
        if settings.offline:
            raise ToolError(
                "The server is configured offline (JMC_OFFLINE). `offline=true` here clamps the "
                "REGISTRY's own egress, not ours — reaching it is still a network call, so this "
                "tool cannot run. `validate_module` is the local pre-flight."
            )

        spec = resolve_dir(spec_dir, settings)
        # Normalized here rather than passed through. `enrich_facts` and
        # `refresh_sidecar` both fold `non-commercial` to `non_commercial`; this call
        # did not, and the registry answers a hyphen with a 422 that names neither the
        # hyphen nor the accepted spellings. So the same argument was accepted by two
        # tools of ours and refused by the third, which is the shape an author reads
        # as the registry being broken (`F74`).
        if declared_use is not None:
            declared_use = normalize_declared_use(declared_use)
        asked = {
            "frequencies": frequencies,
            "literature": literature,
            "identifiers": identifiers,
            "acmg": acmg,
            "pgx": pgx,
            "repeat_bands": repeat_bands,
            "drug_labels": drug_labels,
            "variant_impact": variant_impact,
            "litvar": litvar,
        }
        repeated = await run_sync(lambda: _repeated_quotes(spec))
        try:
            report = await run_sync(
                lambda: _client(token, target).check(
                    namespace,
                    name,
                    spec,
                    strict=strict,
                    offline=offline,
                    declared_use=declared_use,
                    impact_threshold=impact_threshold,
                    **asked,
                )
            )
        except RegistryError as exc:
            raise ToolError(
                f"{describe(target, settings)} could not complete the dry run: "
                f"{exc}{instance_note(exc)}{species_note(exc, 'options')}"
                f"{throttle_note(exc, 'check')}"
            ) from exc

        return _preflight(
            report,
            spec_dir=str(spec),
            namespace=namespace,
            name=name,
            target=target,
            registry_url=settings.registry_url_for(target),
            requested=tuple(name for name, on in asked.items() if on),
            repeated_quotes=repeated,
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: who am I",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_whoami(
        ctx: Context, target: RegistryTarget = DEFAULT_WRITE_TARGET
    ) -> OpResult:
        """Confirm one registry instance accepts your token, and report the account.

        Call this after `authenticate` — nothing local validated the token, so
        this is the first thing that actually checks it.

        `target` picks the instance and defaults to the polygon. An account lives
        on one instance only, so this answers for that one: a token accepted here
        says nothing about the other.
        """
        token = await resolve_api_key(ctx, settings, target)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            payload = await run_sync(lambda: _client(token, target).whoami())
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} rejected the token: {exc}. A token issued by "
                    "the other instance is an unknown key here, not a weaker one — check which "
                    f"one you stored.{instance_note(exc)}"
                ),
                data={"target": target, "registry_url": settings.registry_url_for(target)},
            )
        return OpResult(
            success=True,
            message=f"Token accepted by {describe(target, settings)}.",
            data={**dict(payload), "target": target},
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: fix a published module's readme",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_amend_readme(
        namespace: str,
        name: str,
        version: str,
        ctx: Context,
        spec_dir: str | None = None,
        readme_text: str | None = None,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> OpResult:
        """Replace a published version's readme — **no version bump, nothing burned**.

        The rare registry write that is cheap and reversible. The readme sits
        **outside `artifact.digest`**, deliberately: prose must not change a
        module's content identity, or editing a caveat would mint a new digest and
        collide with the duplicate-content claim of the module it is a copy of. So
        unlike everything else about a published version, this is repairable.

        It is also the field where a module says what it is **not** — that its rows
        are candidates, that one association was not significant, which population
        the evidence came from. `description` is meant to be the card's
        one-sentence subtitle and cannot carry that; rewording what the card shows
        is `registry_set_subtitle`, which spends no version either.

        Give it **one** of two things, and the distinction matters because both
        arrive as strings over this wire: `spec_dir` reads `README.md` from that
        directory (the usual case — you have the file), or `readme_text` is the
        markdown itself (fixing one sentence). Passing a path as `readme_text`
        would publish the path *as* the prose, so they are separate arguments
        rather than one that guesses.

        Last-publish-wins, and a publish carrying no readme leaves the existing one
        alone rather than blanking it — so this does not fight the next publish.
        """
        if not spec_dir and readme_text is None:
            raise ToolError(
                "Provide either spec_dir (to read README.md from it) or readme_text (the markdown)."
            )
        if spec_dir and readme_text is not None:
            raise ToolError(
                "Provide spec_dir or readme_text, not both — only you know which one is current."
            )

        # Everything decidable without a credential is decided first, the same order
        # `registry_publish` uses and for the same reason: sending an author off to
        # get a token for a call that could never have succeeded is a dead end.
        if spec_dir:
            spec = resolve_dir(spec_dir, settings)
            readme = spec / "README.md"
            if not readme.is_file():
                raise ToolError(
                    f"No README.md in {spec}. The registry reads that exact name — a "
                    "`MODULE.md` is renamed on upload, and any other spelling is carried but "
                    "never read. Write one, or pass the markdown as readme_text."
                )
            body = readme.read_text(encoding="utf-8")
        else:
            body = str(readme_text)

        if not body.strip():
            raise ToolError(
                "The readme is empty, and sending it would blank the card rather than fix it. "
                "Last-publish-wins applies to this field, so an empty body replaces what is "
                "there instead of leaving it alone."
            )

        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            payload = await run_sync(
                lambda: _client(token, target).amend_readme(namespace, name, version, body)
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the readme: {exc}{instance_note(exc)}"
                ),
                data={"target": target},
            )
        log.info("Amended readme for %s/%s@%s on %s", namespace, name, version, target)
        return OpResult(
            success=True,
            message=(
                f"Readme replaced on {namespace}/{name}@{version} at "
                f"{describe(target, settings)}. No version was spent and the artifact digest is "
                "unchanged — the readme is outside it."
            ),
            data={**dict(payload), "target": target},
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: claim a namespace",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_claim_namespace(
        namespace: str, ctx: Context, target: RegistryTarget = DEFAULT_WRITE_TARGET
    ) -> OpResult:
        """Claim a publishing namespace. Irreversible on production — check it first.

        A namespace is claimed once and then owns every module published under
        it, so this is not a step to run speculatively. Call
        `registry_namespace_available` first: it is read-only, needs no token, and
        answers both halves of the question.

        `target` picks the instance and defaults to the polygon, where a claim is
        recoverable — an operator's `purge-test-data` sweeps `test-`prefixed
        namespaces. On production a claim is permanent, and production refuses a
        `test-`prefixed namespace outright: rehearse under that spelling on the
        polygon, and claim the real name on production once.

        Legal names are lowercase letters and digits with single hyphens between
        them. An underscore is **rejected**, not normalised, so `my_ns` fails —
        and the same rule governs your *account* name. Module names use the
        opposite convention and do take underscores, which is why a spec can hold
        `my-ns/lactose_tolerance`.
        """
        # Name checks before credentials, for the reason given in registry_publish.
        try:
            validate_namespace(namespace)
        except Exception as exc:
            raise ToolError(f"Invalid namespace {namespace!r}: {exc}") from exc

        refusal = prod_refusal(target, namespace=namespace)
        if refusal is not None:
            return OpResult(
                success=False,
                message=f"Nothing was claimed. {refusal}",
                data={"target": target, "namespace": namespace},
            )

        token = await resolve_api_key(ctx, settings, target)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            payload = await run_sync(lambda: _client(token, target).claim_namespace(namespace))
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the claim: {exc}{instance_note(exc)}"
                ),
                data={"target": target, "namespace": namespace},
            )
        note = polygon_naming_note(target, namespace=namespace)

        # The saved account that made the claim now owns the namespace, so the next publish
        # to it picks this token by itself. A token saved nowhere (a header, `authenticate`
        # with a key never saved) has no record to update, and that is not an error.
        def _record(state: localstore.State) -> bool:
            owner = localstore.account_for_token(state, target, token)
            if owner is None:
                return False
            owner.namespaces = sorted({*owner.namespaces, namespace})
            return True

        try:
            recorded = localstore.update(_record)
        except OSError as exc:
            recorded = False
            note = f"{note} The claim is not recorded on this machine ({exc}).".strip()
        if not recorded:
            note = (
                f"{note} No saved account holds this token, so nothing here knows it owns "
                f'{namespace}: `registry_accounts(action="add")` saves it.'
            ).strip()
        return OpResult(
            success=True,
            message=f"Claimed {namespace} on {describe(target, settings)}."
            + (f" {note}" if note else ""),
            data={**dict(payload), "target": target},
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: publish a module version",
            read_only_hint=False,
            idempotent_hint=False,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_publish(
        namespace: str,
        name: str,
        version: str,
        spec_dir: str,
        ctx: Context,
        changelog: str = "",
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
        pack: bool = False,
    ) -> OpResult:
        """Publish a spec directory as a module version. The server recompiles it.

        **`target` defaults to the polygon, where publishing is a rehearsal.**
        Rehearse first, always. On production a published version is immutable
        AND its authored data is claimed by a content hash that `yank` does not
        release, so a botched publish there burns the version number *and* the
        right to publish that data under any other name — permanently. On the
        polygon, `registry_delete_version` frees both and you go again.

        Publish for real with `target="prod"` once the rehearsal is clean. The
        two instances share no data, so a polygon publish never becomes a
        production one: promoting means publishing again. Before either:
        `validate_module(strict=true)` must pass — the registry
        compiles with strict, so a best-effort-only pre-flight answers for a
        different compile.

        Version deliberately. A rebuild that changes *what variants are in the
        module* or how they are grounded is a **major** — someone pinned to the
        old major would otherwise silently receive different content. Write the
        changelog as a continuation of the previous one, not a fresh
        "initial release". Refused when `version` or `name` differs from the
        spec's `module.version` or `module.name`: the spec ships as written, and
        the registry refuses a name mismatch, a `test_` rehearsal name included.

        On success, `data.page_url` is the module's page in that registry's web
        console. Hand it to the author: it is how they see what was published.

        `pack=true` uploads the spec as one compressed archive instead of loose
        files, for a spec over the 25 MiB transfer bound. It needs a registry
        server at 0.27 or later; an older one refuses the archive. A dropped
        connection on a large publish is not a failed publish: check
        `registry_is_published` before retrying.
        """
        # `pack` is registry 0.27.0's `publish(pack=True)` (their S25), wrapped under
        # the parity rule. Off by default: loose files are the route every publish has
        # taken, and an instance older than 0.27 refuses the archive part (both live
        # ones served 0.27.0 on 2026-09-27). The retry sentence is their S26.
        # The naming refusal comes FIRST, before the credential and before the
        # offline ceiling: it needs neither to be decided, and telling an author
        # to go and get a token for a call that could never succeed is the dead
        # end this surface keeps removing.
        refusal = prod_refusal(target, namespace=namespace, name=name)
        if refusal is not None:
            return OpResult(
                success=False,
                message=f"Nothing was published. {refusal}",
                data={"target": target, "namespace": namespace, "name": name},
            )

        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        spec = resolve_dir(spec_dir, settings)

        if not is_valid_version(version):
            raise ToolError(
                f"{version!r} is not a SemVer version. Use e.g. '1.0.0' — and quote it "
                "in YAML, where an unquoted 1 parses as an int and is rejected."
            )

        pre = await run_sync(lambda: compiler.validate_spec(spec, strict=True))
        if not pre.valid:
            return OpResult(
                success=False,
                message=(
                    "Not published: the spec does not pass validate --strict, which is "
                    "what the registry runs. Fix these first."
                ),
                data={"errors": list(pre.errors), "warnings": list(pre.warnings)},
            )

        # F158: the registry takes the identity from these arguments, and ships the spec as
        # authored, so a `module_spec.yaml` naming another version reaches the next author who
        # downloads it, who then bumps from the wrong base. Which of the two is right is the
        # author's, so this refuses rather than rewriting either. After validation, so a spec
        # that does not load gets the validator's message rather than a traceback. The name must
        # match exactly: the registry refuses any other (`422 name_mismatch`, F160), a `test_`
        # rehearsal prefix included, which an allowance here once let through to the upload.
        authored = (await run_sync(lambda: compiler.load_spec(spec / "module_spec.yaml"))).module
        disagree: list[str] = []
        if authored.version is not None and str(authored.version) != version:
            disagree.append(
                f"version: the call says {version!r}, module_spec.yaml says {authored.version!r}"
            )
        if authored.name and name != authored.name:
            disagree.append(
                f"name: the call says {name!r}, module_spec.yaml says {authored.name!r}"
            )
        if disagree:
            return OpResult(
                success=False,
                message=(
                    "Not published: the spec and the call name different modules ("
                    + "; ".join(disagree)
                    + "). The registry would publish under the call's identity and ship the "
                    "spec as written, so whoever downloads it reads the other, and the "
                    "registry refuses a name that differs. Make module_spec.yaml say what you "
                    "are publishing (a `test_` rehearsal name included), then publish again."
                ),
                data={"target": target, "disagree": disagree},
            )

        # The log pre-flight (RM25). Every `*.log` in the spec is swept into the
        # artifact with no opt-out, and a published version is immutable — so the
        # one moment this can still be acted on is here, before the upload. It
        # never refuses: publishing a flagged log is a legitimate decision and it
        # is the author's. It only ensures nobody publishes a file unseen.
        log_note = ""
        swept = logscan.logs_in(spec)
        if swept:
            flagged = {
                str(path.relative_to(spec)): flags
                for path in swept
                if (flags := logscan.scan_file(path))
            }
            if flagged:
                kinds = sorted({f.kind for flags in flagged.values() for f in flags})
                log_note = (
                    f" NOTE: {len(swept)} log(s) travelled with this module, and "
                    f"{len(flagged)} carry something worth having seen ({', '.join(kinds)}) — "
                    f"{', '.join(sorted(flagged))}. `review_logs` shows the lines. A published "
                    f"version is immutable, so this is a thing to know now rather than later."
                )

        # The dedup pre-flight. `content_signature` is computed locally from the
        # authored rows — no upload, no recompile — and the registry gates
        # `409 duplicate_content` on that same value. Worth asking BEFORE the
        # publish because on production the claim is what a later publish under
        # any other name will collide with, and `yank` never releases it.
        #
        # Its failure is reported, never swallowed: a check that could not run is
        # not a check that passed, and the publish still goes ahead because the
        # server runs the authoritative version of it anyway.
        #
        # F257: the module is named, so its own earlier versions are not hits; a later
        # version with unchanged rows is a review pass and the registry takes it. And only
        # production refuses here: the polygon's gate counts the publishing account's
        # versions alone, which a lookup cannot tell apart, so there the server decides.
        duplicate_note = ""
        try:
            already = await run_sync(
                lambda: _client(token, target).is_published(spec, namespace=namespace, name=name)
            )
        except RegistryError as exc:
            already = None
            duplicate_note = (
                f" The duplicate-content pre-flight could not run ({exc}), so nothing here "
                f"confirmed this data is unpublished — the registry's own check decided."
                f"{instance_note(exc)}"
            )
        refs = [v.canonical_id for v in to_published_versions(already)]
        if refs and target == "test":
            duplicate_note = (
                f" These rows are also published as {', '.join(refs)}; on production a second "
                "name for them is refused, permanently."
            )
        elif refs:
            return OpResult(
                success=False,
                message=(
                    f"Not published: {describe(target, settings)} already holds this exact "
                    f"authored data as {', '.join(refs)}, another module. The registry refuses "
                    "one set of rows under a second name, and a yank does not release the "
                    "claim. A new version of the module that holds them is allowed."
                ),
                data={"target": target, "published_elsewhere": refs},
            )

        if ctx:
            await narrate(
                ctx, f"Publishing {namespace}/{name}@{version} to {describe(target, settings)}"
            )

        try:
            manifest = await run_sync(
                lambda: _client(token, target).publish(
                    namespace, name, version, spec, changelog=changelog, pack=pack
                )
            )
        except RegistryError as exc:
            summary = refusal_codes(exc)
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the publish: "
                    f"{exc}{instance_note(exc)}{throttle_note(exc, 'publish')}"
                    f"{duplicate_content_note(exc, target)}{version_exists_note(exc, target)}"
                    f"{species_note(exc, 'options')}"
                    f"{refusal_codes_note(summary)}"
                ),
                data={"target": target, "errors_summary": summary},
            )

        identity = getattr(manifest, "identity", None)
        artifact = getattr(manifest, "artifact", None)
        canonical = getattr(identity, "canonical_id", None) or f"{namespace}/{name}@{version}"

        # F22: the receipt read `identity.owner`, a field format's `Identity` lacks, so it was
        # null on every publish. The server stamps `ModuleManifest.owner`, the namespace's
        # owner (an org's, for an org namespace, so not `whoami` or the token's account).
        # Only when the answer names none is the module card read, one request; a failed
        # read leaves the owner null and says so, never failing a publish that happened.
        owner = getattr(manifest, "owner", None)
        owner_note = ""
        if not owner:
            owner, owner_note = await _read_owner(_client(token, target), namespace, name)

        receipt, note = _record_receipt(
            spec,
            target=target,
            registry_url=settings.registry_url_for(target),
            identity=identity,
            artifact=artifact,
            manifest=manifest,
            fallback=(namespace, name, version),
            owner=owner,
        )
        rehearsal = (
            " This was a rehearsal on the polygon, not a release: publish again with "
            'target="prod" when it is right, and delete this one with '
            "`registry_delete_version` so the data is free to publish again here."
            if target == "test"
            else ""
        )
        naming = polygon_naming_note(target, namespace=namespace, name=name)
        # Kept out of the receipt: `published.json` records what the registry stamped,
        # and this is our derivation from `registry_url` and the identity beside it.
        page_url = module_page_url(
            target,
            settings,
            namespace=str(receipt.get("namespace") or namespace),
            name=str(receipt.get("name") or name),
        )
        # Registry 0.45: what the publish rewrote, found or could not check, one line each. Not
        # part of the manifest (the client never dumps it), so it stays out of the receipt and
        # out of `logs/`; `None` is "not known" (an older server, or a recovered answer).
        notes = getattr(manifest, "publish_notes", None)
        notes_note = (
            f" The registry noted {len(notes)} thing(s) about this publish (`publish_notes`): "
            "read each; a check that did not run is not a check that passed."
            if notes
            else ""
        )
        return OpResult(
            success=True,
            message=f"Published {canonical} to {describe(target, settings)}. "
            f"Its page: {page_url} — give the author this link. {note}"
            + notes_note
            + owner_note
            + rehearsal
            + duplicate_note
            + log_note
            + (f" {naming}" if naming else ""),
            data={
                **receipt,
                "page_url": page_url,
                "receipt_file": str(spec / RECEIPTS_FILE),
                "publish_notes": list(notes) if notes is not None else None,
            },
        )

    # ----------------------------------------------------------------- #
    # Polygon-only cleanup — what makes a rehearsal repeatable
    # ----------------------------------------------------------------- #
    #
    # `yank` is the production answer to "we published something wrong", and it
    # was reachable from the client and from nowhere on this surface until RM21.
    # An agent that can publish is an agent that can publish a mistake, and the
    # discovery of one ended at a dead end with the bad version still at `latest`
    # — the `F12` shape, where the only route to a fix lives outside the surface
    # that created the need for it.
    #
    # It is NOT a repair and the wording everywhere below says so. Yank stops a
    # version being recommended; it does not correct anything, it does not
    # release the content claim, and publishing the fixed version is a separate
    # act that still has to happen.

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Yank a published version",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_yank(
        namespace: str,
        name: str,
        version: str,
        ctx: Context,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> OpResult:
        """Stop recommending a published version. It stays fetchable for anyone pinned to it.

        The production answer to a bad publish. The version drops out of default
        listings and out of `latest`, so nobody new resolves it — and anyone who
        already installed it keeps verifying, which is what an immutable registry
        owes them.

        **This is not a repair, and it fixes nothing on its own.** It stops the
        version being handed out. The corrected module is a separate publish that
        still has to happen. Until it does, new installs get the newest version not
        yanked, and a module's only version yanked leaves nothing to install at all
        (`latest` then answers "no published version"). Say that out loud rather
        than reporting a yank as though the mistake were undone.

        **It does not release the content claim.** The authored data stays claimed
        by its name-independent content hash, so the same rows cannot be published
        under a different name afterwards. On the polygon,
        `registry_delete_version` is the verb that frees both; production has no
        such verb by design.

        Reversible with `registry_unyank` — which is exactly why it is the right
        first move when something looks wrong and you are not yet certain.
        """
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            await run_sync(lambda: _client(token, target).yank(namespace, name, version))
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the yank: {exc}{instance_note(exc)}"
                ),
                data={"target": target},
            )
        log.info("Yanked %s/%s@%s on %s", namespace, name, version, target)
        return OpResult(
            success=True,
            message=(
                f"Yanked {namespace}/{name}@{version} on {describe(target, settings)}. It is "
                "out of default listings and out of `latest`, and still fetchable for anyone "
                "pinned to it. Nothing is corrected by this — publish the fixed version "
                "separately. Until you do, new installs get the newest version not yanked; if "
                "this was the module's only one, there is none, and `latest` answers that it "
                "has no published version. The content claim is NOT released. Reverse with "
                "`registry_unyank`."
            ),
            data={"target": target, "yanked": f"{namespace}/{name}@{version}"},
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Un-yank a version",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_unyank(
        namespace: str,
        name: str,
        version: str,
        ctx: Context,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> OpResult:
        """Put a yanked version back into listings and `latest` eligibility.

        For a yank made in haste, or one whose reason turned out not to hold. It
        restores nothing about the module itself — the bytes never changed, which
        is why this is safe.
        """
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            await run_sync(lambda: _client(token, target).unyank(namespace, name, version))
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the un-yank: {exc}{instance_note(exc)}"
                ),
                data={"target": target},
            )
        log.info("Un-yanked %s/%s@%s on %s", namespace, name, version, target)
        return OpResult(
            success=True,
            message=(
                f"Un-yanked {namespace}/{name}@{version} on {describe(target, settings)}. It is "
                "listed again and eligible for `latest`."
            ),
            data={"target": target, "unyanked": f"{namespace}/{name}@{version}"},
        )

    # ----------------------------------------------------------------- #
    #
    # These are the reason the polygon exists. A published version is immutable
    # and its authored data is claimed by a name-independent content hash that
    # `yank` does NOT release, so without a hard delete every rehearsal
    # permanently spends a version number and the right to publish that data
    # under any other name. Deleting frees both.
    #
    # Production does not mount the verb at all and answers 405. We refuse before
    # sending rather than letting the 405 be the answer: a 405 is a safe failure
    # but an uninformative one, and the useful reply here names `yank` — the
    # thing production actually offers, with the different guarantee that
    # anyone who already installed the version keeps verifying it.

    def _prod_delete_refusal(target: RegistryTarget, what: str) -> OpResult | None:
        if target != "prod":
            return None
        return OpResult(
            success=False,
            message=(
                f"Nothing was deleted. Hard deletion is a polygon verb: production does not "
                f"mount it (405) because a published {what} is immutable and consumers are "
                "entitled to keep resolving it. What production offers instead is "
                "`registry_yank`, which delists a version while leaving it fetchable. Note "
                "that a yank does NOT release the content claim, so the authored data stays "
                "unpublishable under any other name."
            ),
            data={"target": target},
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Polygon: delete a rehearsed version",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_delete_version(
        namespace: str,
        name: str,
        version: str,
        ctx: Context,
        target: RegistryTarget = "test",
    ) -> OpResult:
        """Hard-delete one rehearsed version from the polygon. Frees its content claim.

        The cleanup half of a rehearsal: it removes the rows, the artifacts and
        the content claim, so the same authored data can be published again —
        which `yank` does not do. Use it between rehearsal rounds, and before
        publishing the same data to production if you rehearsed it under a
        different name.

        Polygon only. `target` exists so the refusal on production is explicit
        rather than a 405 from the far end; there is no way to make this work
        there, by design.
        """
        blocked = _prod_delete_refusal(target, "version")
        if blocked is not None:
            return blocked
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            await run_sync(lambda: _client(token, target).delete_version(namespace, name, version))
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the delete: {exc}{instance_note(exc)}"
                ),
                data={"target": target},
            )
        log.info("Deleted %s/%s@%s from %s", namespace, name, version, target)
        return OpResult(
            success=True,
            message=(
                f"Deleted {namespace}/{name}@{version} from {describe(target, settings)}. The "
                "version number and the content claim are both free again. `published.json` "
                "still records the rehearsal — that is the history, not a live claim."
            ),
            data={"target": target, "deleted": f"{namespace}/{name}@{version}"},
        )

    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Polygon: delete a rehearsed module",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_delete_module(
        namespace: str,
        name: str,
        ctx: Context,
        target: RegistryTarget = "test",
    ) -> OpResult:
        """Hard-delete every rehearsed version of a module from the polygon.

        The whole-module form, because a rehearsal usually leaves several
        versions behind and deleting them one at a time is how a cleanup
        half-finishes. Polygon only, for the same reason as
        `registry_delete_version`.
        """
        blocked = _prod_delete_refusal(target, "module")
        if blocked is not None:
            return blocked
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            await run_sync(lambda: _client(token, target).delete_module(namespace, name))
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the delete: {exc}{instance_note(exc)}"
                ),
                data={"target": target},
            )
        log.info("Deleted module %s/%s from %s", namespace, name, target)
        return OpResult(
            success=True,
            message=(
                f"Deleted every version of {namespace}/{name} from "
                f"{describe(target, settings)}, with their artifacts and content claims."
            ),
            data={"target": target, "deleted": f"{namespace}/{name}"},
        )

    # Registry 0.29 reversed S28: a namespace now renames in place, every version moving with
    # its digest, content_signature and signature untouched, and the old name kept as a
    # permanent alias. Dry run by default because it is upstream's default and because the
    # report it returns (what would move) is the thing to read before the real call. Not
    # polygon-only like the deletes: nothing is destroyed and the alias keeps old links working.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: rename a namespace",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_rename_namespace(
        namespace: str,
        new_name: str,
        ctx: Context,
        dry_run: bool = True,
        target: RegistryTarget = "test",
    ) -> OpResult:
        """Rename a namespace you own, moving every version in it to the new name.

        Each version keeps its digest, content signature and signature; only its
        namespace and canonical id change. The old name becomes a permanent alias,
        so `old/module` links keep resolving and nobody else can claim it.

        `dry_run=true` (the default) returns the registry's report of what would move
        and changes nothing; read it, then call again with `dry_run=false`. Running the
        same rename again finishes one a storage error interrupted. A `test-` name is
        refused on production, as at a claim. On the polygon a rename into `test-` puts the
        whole namespace in reach of the operator's `purge-test-data` sweep, and one out of
        it takes it out of reach; the answer says which. The registry caps how many old
        names stay reserved, and refuses a rename past that.
        """
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            report = await run_sync(
                lambda: _client(token, target).rename_namespace(
                    namespace, new_name, dry_run=dry_run
                )
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the rename: {exc}{instance_note(exc)}"
                ),
                data={"target": target},
            )
        log.info(
            "Renamed namespace %s -> %s on %s (dry_run=%s)", namespace, new_name, target, dry_run
        )
        note = ""
        if report.get("applied"):
            # The saved account picks its token by namespace, so the old name must give way
            # to the new one here too, or the next publish to the new name finds no owner.
            note = _amend_saved_account(
                target,
                token,
                lambda owner: _rename_in(owner, {namespace: new_name}),
                what=f"that it now owns {new_name}",
            )
        purge = namespace_rename_purge_note(target, old=namespace, new=new_name)
        return OpResult(
            success=True,
            message=(
                f"Dry run on {describe(target, settings)}: nothing changed. Read `report` for "
                f"what would move, then call again with dry_run=false."
                if dry_run
                else f"Renamed {namespace} to {new_name} on {describe(target, settings)}; "
                f"{namespace} stays as an alias." + (f" {note}" if note else "")
            )
            + (f" {purge}" if purge else ""),
            data={"target": target, "dry_run": dry_run, "report": jsonable(report)},
        )

    # Registry 0.28 (namespace half 0.29). Upstream's own default is to apply; ours is a dry
    # run, as for the namespace rename, because the report (every version whose `owner` is
    # amended, which namespace renames with the handle) is what to read before the real call.
    # The account renamed is the one whose token the call resolves, which is why `namespace`
    # is accepted: it picks among several saved accounts the way every other gated tool does.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: rename your account",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_rename_account(
        new_name: str,
        ctx: Context,
        dry_run: bool = True,
        namespace: str | None = None,
        target: RegistryTarget = "test",
    ) -> OpResult:
        """Rename your own account handle on the registry.

        Nothing published changes identity: each version whose manifest `owner` names
        you is amended (outside its digest and signature), the old handle stays
        reserved to you, and a namespace spelled like the old handle that you own
        renames with it, the old name kept as an alias. An organisation's handle is
        renamed by a site admin, not here.

        `dry_run=true` (the default) returns the registry's report and changes nothing;
        read it, then call again with `dry_run=false`. The account renamed is the one
        this call's token belongs to; `namespace` picks among several saved accounts by
        one it owns. Running the same rename again finishes versions listed under `failed`.
        `versions_unattributed` are those of `versions` with no recorded publisher; they are
        amended too. The registry caps how many old handles stay reserved, and refuses a
        rename past that.

        **Never rename an account you mean to keep to a `test-` name**: that prefix is for
        namespaces and modules, and the operator's `purge-test-data` sweep deletes an
        account whose handle carries it. The registry gives no warning on the polygon; the
        answer here does.
        """
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            report = await run_sync(
                lambda: _client(token, target).rename_account(new_name, dry_run=dry_run)
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the rename: {exc}{instance_note(exc)}"
                ),
                data={"target": target},
            )
        log.info("Renamed account to %s on %s (dry_run=%s)", new_name, target, dry_run)
        note = ""
        if report.get("applied"):
            # The server writes each entry as f"{old} -> {new}" (services/accounts.py).
            renamed = report.get("namespaces_renamed", [])
            moved = dict(pair.split(" -> ", 1) for pair in renamed if " -> " in pair)
            unread = [pair for pair in renamed if " -> " not in pair]

            def _rename(owner: localstore.StoredAccount) -> None:
                owner.account = report["name"]
                _rename_in(owner, moved)

            note = _amend_saved_account(
                target, token, _rename, what=f"that this account is now {report['name']}"
            )
            if unread:
                note = (
                    f"{note} Not recorded here, in a form this server could not read: "
                    f"{', '.join(unread)}; `registry_accounts` refreshes the saved namespaces."
                ).strip()
        old = report.get("account", "your account")
        # A dry run lists these too, so the consequence is read before the real call (F343).
        purge = [account_purge_note(report.get("name", new_name))]
        for pair in report.get("namespaces_renamed", []):
            before, arrow, after = pair.partition(" -> ")
            if arrow:
                purge.append(namespace_rename_purge_note(target, old=before, new=after))
        purge_note = " ".join(p for p in purge if p)
        return OpResult(
            success=True,
            message=(
                f"Dry run on {describe(target, settings)}: nothing changed. Read `report` for "
                f"what would be amended, then call again with dry_run=false."
                if dry_run
                else f"Renamed {old} to {report.get('name', new_name)} on "
                f"{describe(target, settings)}; {old} stays reserved to you."
                + (f" {note}" if note else "")
            )
            + (f" {purge_note}" if purge_note else ""),
            data={"target": target, "dry_run": dry_run, "report": jsonable(report)},
        )

    # Registry 0.34.1. The old key is dead the moment the server answers, and the new one is
    # shown once, so the order is: refuse on an instance that cannot rotate (asked first, as
    # an older server would 404 only after nothing changed), rotate, then put the new token
    # everywhere this server holds the old one — the saved account (backed-up write, read
    # back) and this session's slot. The token goes into the reply only when it could not be
    # saved: echoing a saved secret writes it into the transcript for nothing (F126's reason),
    # while withholding an unsaved one loses the account's only working key.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: replace your API key",
            read_only_hint=False,
            idempotent_hint=False,
            destructive_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_rotate_key(
        ctx: Context,
        revoke_others: bool = False,
        namespace: str | None = None,
        target: RegistryTarget = "test",
    ) -> OpResult:
        """Replace the registry API key this call uses with a new one, for a key that leaked.

        The old key stops working at once. The new key replaces it in the saved account
        and in this session; it is returned in the reply only when it could not be saved,
        since the registry shows it once. `revoke_others=true` also revokes every other key
        of the account (other machines' included), and marks this machine's other saved
        keys for it invalid. `namespace` picks among saved accounts by one it owns.
        Refused on an instance older than registry 0.34.1.
        """
        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        def _rotate() -> tuple[str | None, dict | None]:
            with _client(token, target) as client:
                info = client.server_version()
                release = getattr(info, "registry", None) if info is not None else None
                if serves_rotation(release) is not True:
                    return release, None
                return release, client.rotate_key(revoke_others=revoke_others)

        try:
            release, rotated = await run_sync(_rotate)
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the rotation: {exc}"
                    f"{instance_note(exc)} The key in use is unchanged unless the registry "
                    f"says otherwise; `registry_whoami` tells whether it still works."
                ),
                data={"target": target},
            )
        if rotated is None:
            said = f"runs registry {release}" if release else "did not say which registry it runs"
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} {said}, and replacing a key is registry "
                    f"0.34.1. Nothing was sent; the key in use is unchanged."
                ),
                data={"target": target, "registry": release},
            )

        new = str(rotated["token"])
        account = rotated.get("account")
        revoked = rotated.get("revoked")
        log.info("Rotated the API key of %s on %s (revoked: %s)", account, target, revoked)
        unsaved = _swap_saved_token(
            target, token, new, account=account, revoked_others=revoke_others
        )
        session_note = ""
        if await ctx.get_state(state_key(target)) == token:
            if session_state_persists(ctx):
                await ctx.set_state(state_key(target), new)
            else:
                session_note = " This session held the old key and cannot store the new one."
        data: dict = {"target": target, "account": account, "revoked": jsonable(revoked)}
        if unsaved is None:
            message = (
                f"Replaced the API key of {account} on {describe(target, settings)}; the saved "
                f"account now holds the new key (read back), and the old one is dead."
            )
        else:
            data["token"] = new
            message = (
                f"Replaced the API key of {account} on {describe(target, settings)}; the old one "
                f"is dead. The new key is in `data.token` and is shown this once: "
                f'{unsaved}, so save it now with `registry_accounts(action="add")`, or put it '
                f"where the old one came from (an environment variable or a header)."
            )
        if revoke_others:
            message += f" Other keys revoked: {revoked}."
        return OpResult(success=True, message=message + session_note, data=data)

    # An org is an account the caller owns; `create_org_namespace` needs one, and no other
    # call here could make it. Since registry 0.32 (S31) `registry_whoami` lists the orgs an
    # account belongs to (`orgs`) and the namespaces it reaches through them (`member_of`).
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: create an organisation",
            read_only_hint=False,
            idempotent_hint=False,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_create_org(
        name: str, ctx: Context, target: RegistryTarget = "test"
    ) -> OpResult:
        """Create an organisation account on the registry; you become its owner. No call undoes it.

        An organisation owns namespaces its members publish to by their role in it
        (`registry_create_org_namespace`). Its name follows the account-name rule:
        lowercase letters and digits with single hyphens; anything else is refused before a
        request. `registry_whoami` lists your organisations (`orgs`) and the namespaces you
        reach through them (`member_of`).
        """
        # Name check before credentials, as the two namespace claims do (F339): the server
        # applies the same `is_valid_namespace` and answers a bare `invalid_org_name`.
        if not is_valid_namespace(name):
            raise ToolError(
                f"{name!r} is not a legal organisation name: lowercase letters and digits with "
                "single hyphens between them, the rule accounts and namespaces follow. An "
                "underscore is refused, not normalised. Nothing was sent."
            )
        token = await resolve_api_key(ctx, settings, target)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            payload = await run_sync(lambda: _client(token, target).create_org(name))
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the organisation: "
                    f"{exc}{instance_note(exc)}"
                ),
                data={"target": target, "org": name},
            )
        # Said, not refused: production takes a `test-` handle for an organisation as it does for
        # an account, and `registry_register` reports the consequence rather than inventing a rule.
        test_note = (
            f" It is marked as test data, and production refuses a {TEST_NAMESPACE_PREFIX!r} "
            "namespace, so its namespaces need names without that prefix."
            if target == "prod" and is_test_namespace(name)
            else ""
        )
        purge = org_purge_note(target, name)
        return OpResult(
            success=True,
            message=f"Created the organisation {name} on {describe(target, settings)}; you own it."
            + test_note
            + (f" {purge}" if purge else ""),
            data={**jsonable(payload), "target": target},
        )

    # The claim's org twin. Recorded on the saved account so the next publish to it picks
    # this token. Since registry 0.32 `whoami` lists it under `member_of`, and the account
    # check keeps it (`accountcheck.publishable`); before, the next refresh dropped it (S31).
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: claim a namespace for an organisation",
            read_only_hint=False,
            idempotent_hint=False,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_create_org_namespace(
        org: str, namespace: str, ctx: Context, target: RegistryTarget = "test"
    ) -> OpResult:
        """Claim a namespace owned by an organisation you administer.

        Its members publish to it by their role in the organisation, with no grant per
        person. Needs the admin or owner role in `org`. The name rules and the polygon
        and production split are `registry_claim_namespace`'s: a `test-` name is refused
        for production, and a claim there is permanent.
        """
        try:
            validate_namespace(namespace)
        except Exception as exc:
            raise ToolError(f"Invalid namespace {namespace!r}: {exc}") from exc
        # Ours alone at this step: registry 0.45.2's org claim applies no test-data rule, where
        # its personal claim does, and only the later publish is refused (F341).
        refusal = prod_refusal(target, namespace=namespace)
        if refusal is not None:
            return OpResult(
                success=False,
                message=f"Nothing was claimed. {refusal}",
                data={"target": target, "namespace": namespace, "org": org},
            )

        token = await resolve_api_key(ctx, settings, target)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        try:
            payload = await run_sync(
                lambda: _client(token, target).create_org_namespace(org, namespace)
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused the claim: {exc}{instance_note(exc)}"
                ),
                data={"target": target, "namespace": namespace, "org": org},
            )
        note = _amend_saved_account(
            target,
            token,
            lambda owner: setattr(owner, "namespaces", sorted({*owner.namespaces, namespace})),
            what=f"that it can publish to {namespace}",
        )
        return OpResult(
            success=True,
            message=(
                f"Claimed {namespace} for {org} on {describe(target, settings)}."
                + (f" {note}" if note else "")
            ),
            data={**jsonable(payload), "target": target},
        )

    # Seven client calls, one tool: who may publish to a namespace or act for an
    # organisation. 0.48.10 shipped `registry_create_org` and nothing could add anyone to
    # it. Even the listing needs a token (both instances answer `members` 401 without one,
    # measured 2026-11-14), so the whole tool is gated. A namespace's re-role is upstream's
    # `add_member` again ("add or re-role"); an organisation's is `set_org_role`.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: members of a namespace or organisation",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_members(
        ctx: Context,
        target: RegistryTarget = "test",
        namespace: str | None = None,
        org: str | None = None,
        action: Literal["list", "add", "remove", "role"] = "list",
        account: str | None = None,
        role: Annotated[
            str | None,
            Field(
                description="The role to grant: one of "
                f"{', '.join(sorted(VALID_NS_ROLES | VALID_ORG_ROLES))}, as the registry "
                "defines them."
            ),
        ] = None,
    ) -> OpResult:
        """List, add, remove or re-role the members of one namespace or one organisation.

        Pass exactly one of `namespace` or `org`. `add` takes `account` and a `role`
        (default `member`); `role` changes an existing member's role; `remove` takes
        `account`; `role` on a namespace first checks they are a member, since the registry
        would add a stranger. Any member may list; adding or removing needs admin or owner, and
        granting or removing an owner needs owner, which the registry enforces.
        """
        if (namespace is None) == (org is None):
            raise ToolError("Pass exactly one of `namespace` or `org`.")
        if action != "list" and not account:
            raise ToolError(f"`{action}` needs the `account` it applies to.")
        if action == "role" and role is None:
            raise ToolError("`role` needs the new `role`.")
        valid_roles = VALID_NS_ROLES if namespace is not None else VALID_ORG_ROLES
        if role is not None and role not in valid_roles:
            raise ToolError(
                f"{role!r} is not a role here: one of {', '.join(sorted(valid_roles))}."
            )
        if namespace is not None:
            try:
                validate_namespace(namespace)
            except Exception as exc:
                raise ToolError(f"Invalid namespace {namespace!r}: {exc}") from exc

        token = await resolve_api_key(ctx, settings, target, namespace=namespace)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        who = f"namespace {namespace}" if namespace is not None else f"organisation {org}"
        member = account or ""
        new_role = role or "member"

        def _call() -> object:
            client = _client(token, target)
            if namespace is not None:
                if action == "list":
                    return client.members(namespace)
                if action == "remove":
                    return client.remove_member(namespace, member)
                if action == "role" and member not in {
                    str(m.get("account")) for m in client.members(namespace) if isinstance(m, dict)
                }:
                    raise _NotAMember(member)
                return client.add_member(namespace, member, new_role)
            assert org is not None
            if action == "list":
                return client.org_members(org)
            if action == "remove":
                return client.remove_org_member(org, member)
            if action == "role":
                return client.set_org_role(org, member, new_role)
            return client.add_org_member(org, member, new_role)

        data: dict = {"target": target, "namespace": namespace, "org": org, "action": action}
        try:
            payload = await run_sync(_call)
        except _NotAMember:
            return OpResult(
                success=False,
                message=f"{member} is not a member of the {who}, so there is no role to change "
                "and nothing was sent. Use `add` to make them one.",
                data={**data, "account": account},
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=(
                    f"{describe(target, settings)} refused `{action}` on the {who}: "
                    f"{exc}{instance_note(exc)}"
                ),
                data={**data, "account": account},
            )
        if action == "list":
            members = sorted(
                (dict(m) for m in payload if isinstance(m, dict))
                if isinstance(payload, list)
                else [],
                key=lambda m: (str(m.get("role") or ""), str(m.get("account") or "")),
            )
            return OpResult(
                success=True,
                message=f"The {who} has {len(members)} member(s) on {describe(target, settings)}.",
                data={**data, "members": jsonable(members)},
            )
        done = {
            "add": f"Added {member} to the {who} as {new_role}",
            "role": f"{member} is now {new_role} in the {who}",
            "remove": f"Removed {member} from the {who}",
        }[action]
        return OpResult(
            success=True,
            message=f"{done} on {describe(target, settings)}.",
            data={**data, "account": account, "result": jsonable(payload)},
        )

    # `update_profile` and `update_org_settings` take the same four fields, one for the caller
    # and one for an organisation it owns. `funding_url` is what a module card shows as
    # `author_funding_url`. Nothing is filled in from the session: an email the agent knows is
    # the author's to give, never ours to publish.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: edit your profile or an organisation's",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_profile(
        ctx: Context,
        target: RegistryTarget = "test",
        org: str | None = None,
        display_name: str | None = None,
        funding_url: str | None = None,
        avatar_url: str | None = None,
        email: str | None = None,
    ) -> OpResult:
        """Edit your own registry profile, or with `org` the profile of an organisation you own.

        Only the fields you pass are sent, and `""` clears one. `funding_url` is the link
        a module card shows beside its author. The card names that author by account handle:
        `display_name` shows on the profile alone (`registry_rename_account` changes the
        handle). Pass `email` only when the author gives it.
        """
        fields = {
            "display_name": display_name,
            "funding_url": funding_url,
            "avatar_url": avatar_url,
            "email": email,
        }
        # Trimmed as the registry's own form does, so a blank clears rather than being a name.
        sent = {k: v.strip() for k, v in fields.items() if v is not None}
        if not sent:
            raise ToolError(
                "Pass at least one of `display_name`, `funding_url`, `avatar_url` or `email`."
            )

        token = await resolve_api_key(ctx, settings, target)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        def _call() -> dict:
            client = _client(token, target)
            if org is None:
                return client.update_profile(**sent)
            return client.update_org_settings(org, **sent)

        whose = "your profile" if org is None else f"the profile of {org}"
        data: dict = {"target": target, "org": org, "fields": sorted(sent)}
        try:
            payload = await run_sync(_call)
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused to edit {whose}: {exc}"
                f"{instance_note(exc)}",
                data=data,
            )
        cleared = sorted(k for k, v in sent.items() if v == "")
        return OpResult(
            success=True,
            message=f"Edited {whose} on {describe(target, settings)}: {', '.join(sorted(sent))}"
            + (f" (cleared: {', '.join(cleared)})" if cleared else "")
            + ".",
            data={**data, "result": jsonable(payload)},
        )

    # `registry_amend_readme`'s two siblings on one published version: the changelog and
    # the logo. Both sit outside `artifact.digest`, so neither spends a version. One tool
    # because they answer one question ("fix what this version's page says"); the readme
    # keeps its own because its spec_dir/readme_text split is a trap of its own.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: amend a version's changelog or logo",
            read_only_hint=False,
            idempotent_hint=False,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_amend_version(
        namespace: str,
        name: str,
        version: str,
        ctx: Context,
        changelog: str | None = None,
        append: bool = False,
        logo_path: str | None = None,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> OpResult:
        """Replace a published version's changelog or logo, with no version bump.

        Both sit outside the artifact digest, like the readme (`registry_amend_readme`).
        `changelog` replaces the text, or with `append=true` adds to it. `logo_path` is
        a PNG or JPEG on this machine; its bytes are read first, and anything else, or a name
        whose extension says another format, is refused before any request. Needs the
        owner's token.
        """
        if changelog is None and logo_path is None:
            raise ToolError("Pass `changelog`, `logo_path`, or both.")
        if changelog is not None and not changelog.strip():
            raise ToolError(
                "The changelog is empty, and sending it would blank the version's entry "
                "rather than fix it."
            )
        logo: Path | None = None
        logo_warnings: list[str] = []
        if logo_path is not None:
            logo = resolve_source(logo_path, settings)
            if not logo.is_file():
                raise ToolError(f"{logo} is not a file; `logo_path` names one image.")
            # A registry before 0.45.2 checks the name's extension only (F337), so the bytes are
            # read here, before the changelog goes out: a refusal then leaves nothing done.
            try:
                facts = describe_logo(await run_sync(logo.read_bytes))
            except NotALogo as exc:
                raise ToolError(f"{exc} Nothing was sent; the card is unchanged.") from exc
            logo_warnings = warnings_for(facts)
            # Registry 0.45.2 refuses the mismatch too, after the round trip (F340).
            if not name_fits(facts.kind, logo.name):
                raise ToolError(
                    f"The bytes are a {facts.kind.upper()} and the file is named {logo.name}, "
                    f"which the registry refuses: pass a copy named `{target_name(facts.kind)}`. "
                    "Nothing was sent; the card is unchanged."
                )

        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        where = f"{namespace}/{name}@{version}"
        done: list[str] = []
        result: dict = {}
        client = _client(token, target)
        try:
            if changelog is not None:
                text = changelog
                result["changelog"] = jsonable(
                    await run_sync(
                        lambda: client.amend_changelog(
                            namespace, name, version, text, append=append
                        )
                    )
                )
                done.append("changelog appended to" if append else "changelog replaced on")
            if logo is not None:
                image = logo
                result["logo"] = jsonable(
                    await run_sync(lambda: client.amend_logo(namespace, name, version, image))
                )
                done.append("logo replaced on")
                if logo_warnings:
                    result["logo_warnings"] = logo_warnings
        except RegistryError as exc:
            # The changelog may have gone through before the logo was refused; say which.
            landed = f" Already done: {', '.join(done)} {where}." if done else ""
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused the amendment of {where}: "
                f"{exc}{instance_note(exc)}.{landed}",
                data={"target": target, **result},
            )
        log.info("Amended %s on %s: %s", where, target, ", ".join(done))
        return OpResult(
            success=True,
            message=f"{' and '.join(done).capitalize()} {where} at {describe(target, settings)}. "
            "No version was spent; the artifact digest is unchanged."
            + "".join(f" {w}" for w in logo_warnings),
            data={"target": target, **result},
        )

    # F59's open half: the card's subtitle, held by the registry beside the module rather
    # than in `module_spec.yaml`, so rewording it spends no version and leaves the content
    # identity alone. Upstream keeps "clear the override" (None) apart from "a deliberately
    # blank subtitle" (""), and both arrive as strings over this wire, so clearing is its own
    # flag rather than a value that guesses. Length and the one-line rule are the server's,
    # refused there by name; restating its cap here would be a hand-kept copy.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: set a module's subtitle",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_set_subtitle(
        namespace: str,
        name: str,
        ctx: Context,
        subtitle: str | None = None,
        clear: bool = False,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> OpResult:
        """Set the subtitle a listing shows for a published module, with no version bump.

        It overrides what the card renders for every version; `module.description` in the
        spec stays as authored and its content identity does not move. `clear=true` drops
        the override so the authored description shows again. One line; the registry
        refuses one past its length limit rather than cutting it.
        """
        if (subtitle is None) == (not clear):
            raise ToolError("Pass `subtitle`, or `clear=true` to show the authored one again.")

        token = await resolve_api_key(ctx, settings, target, namespace)
        if token is None:
            return unauthenticated_result(settings, target, namespace)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        value = None if clear else subtitle
        try:
            payload = await run_sync(
                lambda: _client(token, target).set_short_description(namespace, name, value)
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused the subtitle of "
                f"{namespace}/{name}: {exc}{instance_note(exc)}",
                data={"target": target},
            )
        what = (
            "The subtitle override is cleared; the card shows the authored description"
            if clear
            else "The subtitle is set"
        )
        return OpResult(
            success=True,
            message=f"{what} for {namespace}/{name} at {describe(target, settings)}. "
            "No version was spent.",
            data={**jsonable(payload), "target": target},
        )

    # Stars: idempotent both ways upstream, so one tool with a flag.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: star or unstar a module",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=False,
            open_world_hint=True,
        ),
    )
    async def registry_star(
        namespace: str,
        name: str,
        ctx: Context,
        starred: bool = True,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> OpResult:
        """Star a module, or with `starred=false` take your star back.

        A star is public and counted on the card. Give one when the person asks.
        """
        token = await resolve_api_key(ctx, settings, target)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")
        try:
            payload = await run_sync(
                lambda: (
                    _client(token, target).star(namespace, name)
                    if starred
                    else _client(token, target).unstar(namespace, name)
                )
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused the star on {namespace}/{name}: "
                f"{exc}{instance_note(exc)}",
                data={"target": target},
            )
        return OpResult(
            success=True,
            message=f"{'Starred' if starred else 'Unstarred'} {namespace}/{name} on "
            f"{describe(target, settings)}.",
            data={**jsonable(payload), "target": target},
        )

    # Four client calls, one tool: the caller's own review (post or delete) and the owner's
    # highlight, which is the `curated` signal on a card. A review is a public judgement of
    # somebody else's work signed by the person's account, so the description says it is
    # theirs to give. The rating range and verdict tiers are the registry's: the two
    # parameters carry `ReviewRequest`'s own field descriptions, so they move when it does.
    @mcp.tool(
        tags={GATED_TAG},
        annotations=ToolAnnotations(
            title="Registry: review a module version",
            read_only_hint=False,
            idempotent_hint=True,
            destructive_hint=True,
            open_world_hint=True,
        ),
    )
    async def registry_review(
        namespace: str,
        name: str,
        version: str,
        ctx: Context,
        action: Literal["post", "delete", "highlight", "unhighlight"] = "post",
        rating: Annotated[
            int | None, Field(description=ReviewRequest.model_fields["rating"].description)
        ] = None,
        verdict: Annotated[
            str | None, Field(description=ReviewRequest.model_fields["verdict"].description)
        ] = None,
        notes: str | None = None,
        reviewer: str | None = None,
        target: RegistryTarget = DEFAULT_WRITE_TARGET,
    ) -> OpResult:
        """Post or delete your review of a module version, or as its owner highlight one.

        `post` takes a `rating` and optionally a `verdict` and `notes`, each as the
        registry defines it; posting again replaces yours. `delete`
        removes yours. `highlight` and `unhighlight` take the `reviewer` whose review the
        owner marks. Since registry 0.32 a card is curated only by a highlighted `verified`
        review from outside the module's namespace, so an owner's own review never curates.
        A review is public and signed by your account: post one only with the person's own
        words.
        """
        if action == "post" and rating is None:
            raise ToolError("`post` needs a `rating`.")
        if action in ("highlight", "unhighlight") and not reviewer:
            raise ToolError(f"`{action}` needs the `reviewer` whose review it marks.")

        # A highlight is the module owner's act, so it is signed by the account saved for
        # that namespace; a review is the reviewer's own, signed by the default account.
        owner_act = action in ("highlight", "unhighlight")
        token = await resolve_api_key(ctx, settings, target, namespace if owner_act else None)
        if token is None:
            return unauthenticated_result(settings, target)
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")

        where = f"{namespace}/{name}@{version}"
        score = rating or 0
        marked = reviewer or ""

        def _call() -> object:
            client = _client(token, target)
            if action == "post":
                return client.review(
                    namespace, name, version, rating=score, verdict=verdict, notes=notes
                )
            if action == "delete":
                return client.delete_review(namespace, name, version)
            return client.highlight_review(
                namespace, name, version, marked, highlighted=action == "highlight"
            )

        try:
            payload = await run_sync(_call)
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused `{action}` on the reviews of "
                f"{where}: {exc}{instance_note(exc)}",
                data={"target": target, "action": action},
            )
        # The registry answers a delete or an unhighlight of a review that does not exist
        # with the list as it stands (F153), so the message reads that list instead of
        # claiming an act that may not have happened.
        rows = [r for r in payload if isinstance(r, dict)] if isinstance(payload, list) else []
        theirs = [r for r in rows if str(r.get("reviewer") or "") == marked]
        done = {
            "post": f"Your review is posted on {where}",
            "delete": f"No review of yours is on {where} now ({len(rows)} review(s) left)",
            "highlight": f"{marked}'s review is highlighted on {where}",
            "unhighlight": (
                f"{marked}'s review on {where} is not highlighted"
                if theirs
                else f"The registry lists no review by {marked} on {where}, so none is highlighted"
            ),
        }[action]
        return OpResult(
            success=True,
            message=f"{done}, at {describe(target, settings)}.",
            data={"target": target, "action": action, "reviews": jsonable(payload)},
        )

    # The read half needs no token (upstream: "Anonymous"), so it is not gated, and it is a
    # catalog read: `target` has no default, like every tool that reads a catalog.
    @mcp.tool(
        annotations=ToolAnnotations(
            title="Registry: read a module's reviews",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def registry_reviews(
        target: RegistryTarget, namespace: str, name: str, version: str | None = None
    ) -> OpResult:
        """Read the reviews of a published module, or of one `version`, highlighted first.

        A highlighted review is one the module's owner marked. A card counts as curated only
        a highlighted `verified` review from outside the namespace (registry 0.32): read the
        verdict and the reviewer here. `target` is required: `prod`
        for the catalog, `test` for the polygon.
        """
        if settings.offline:
            raise ToolError("The server is configured offline (JMC_OFFLINE).")
        try:
            payload = await run_sync(
                lambda: client_for(target, settings).reviews(namespace, name, version)
            )
        except RegistryError as exc:
            return OpResult(
                success=False,
                message=f"{describe(target, settings)} refused the reviews of "
                f"{namespace}/{name}: {exc}{instance_note(exc)}",
                data={"target": target},
            )
        rows = (
            [dict(r) for r in payload if isinstance(r, dict)] if isinstance(payload, list) else []
        )
        highlighted = sum(1 for r in rows if r.get("highlighted"))
        what = f"{namespace}/{name}" + (f"@{version}" if version else "")
        return OpResult(
            success=True,
            message=f"{len(rows)} review(s) of {what} on {describe(target, settings)}, "
            f"{highlighted} highlighted by its owner.",
            data={"target": target, "reviews": jsonable(rows)},
        )
