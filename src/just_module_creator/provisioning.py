"""What provisioning the snapshot caches on THIS machine would cost, and doing it.

The enricher's lookups read the snapshot lanes `CACHE_LANES` lists, and some cannot be
pulled from anywhere: PharmVar's bulk data is behind a personal key, PubMind's ANNOVAR table
states no terms, `mitomap_miss` is a join nobody publishes, NCBI states a policy rather
than a licence for MANE, and the ACMG SF list is Elsevier supplementary material. Each
carries that sentence in `lane.unpublished`, and each has a local build route instead.

**Those five are the set worth offering at the top of a session.** They are ~15 MB
together, they are the lanes a registry proxy cannot serve either — so a thin client is
not a substitute — and building them here costs one command instead of a metered round
trip per question for the rest of the session.

**The route is never ours to choose.** `lane.ensure` means downloading is right: a published
snapshot, or for a per-host lane (`lane.per_host`, IPD-IMGT/HLA today) the curators' own release,
fetched directly and never from a mirror. No `ensure` and a `rebuild` means building is the only
route there will ever be.
Upstream's `prepare_lane` already encodes that ladder, licence check included, and this
module calls it rather than restating it. What is ours is the part upstream does not
answer: *does it fit, what does it cost, and should the author be asked at all.*
"""

from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Any

#: The provisioning half of the lane registry. Both imports here were guarded and both
#: went unconditional in 0.35.0, for the reason the guards themselves named: the fact,
#: not the floor. `just_dna_enricher.caches` was absent from every 0.6.x, and
#: `provisioning_closure` — upstream's `S97` answer — landed hours after the module it
#: lives in, so an install could have the registry and not this. The 0.7.0 **wheel** has
#: all seven, which is what a `>=0.7.0,<0.8` floor now buys:
#:
#:   uv run --isolated --no-project --with 'just-dna-enricher[atlas]==0.7.0' python -c \
#:     "from just_dna_enricher.caches import (LicenseRefusal, RebuildRequest, \
#:      check_declared_use, lane_status, parent_snapshots, prepare_lane, \
#:      provisioning_closure); print('ok')"
#:
#: Run 2026-09-12, verbatim: `ok`. Checked against the wheel and not the sibling tree,
#: because a checkout says nothing about what an install has. `LicenseRefusal` and
#: `check_declared_use` come from `licensing`, which defines them: `caches` only imports
#: them, and since 0.13 ships `py.typed` the type checker calls that import private (RM183).
from just_dna_enricher.caches import (
    RebuildRequest,
    lane_status,
    parent_snapshots,
    prepare_lane,
    provisioning_closure,
    rebuild_lane,
)
from just_dna_enricher.licensing import LicenseRefusal, check_declared_use

from just_module_creator.logging_setup import get_logger
from just_module_creator.models import CachePlan, CachePlanLane
from just_module_creator.routing import CACHE_LANES
from just_module_creator.settings import Settings

log = get_logger()

#: The ecosystem's own variable for where every lane lives. Read, never forwarded (§5):
#: we are the one deciding whether to make an offer, and an unset value is the one case
#: where measuring a disk would measure the wrong one. The lanes' `default_dir()` is
#: still what says where they go — this only answers *was it configured*.
CACHE_DIR_VAR = "JUST_DNA_PIPELINES_CACHE_DIR"

#: Headroom, because a disk that fits a download exactly does not fit it. Twenty percent
#: over the estimate and never less than 256 MB of slack — the estimate is stale by
#: construction and a snapshot is unpacked beside its download.
_MARGIN = 1.2
_MIN_SLACK_MB = 256.0

#: The size above which a lane is **reported with its cost instead of offered**, even on a
#: volume with room for it. Twenty gigabytes, which puts Ensembl (14 GB) inside the offer —
#: it is the lane `enrich` cannot work without, and a workstation provisioning the full
#: surface wants it — and holds AlphaGenome's AVI lane (30 GB built, by its own `approx_mb`;
#: the source artifact an operator fetches to build it is 88.5 GB) out of it.
#:
#: **The reason is not the number; the number is where the reason bites.** At this size the
#: fetch stops being a yes/no at a prompt and becomes an operator's deliberate act, and
#: upstream records AlphaGenome's as exactly that: the artifact is *"behind a sign-in whose
#: eligibility clause bars classes of holder outright"*, taken *"under their own
#: acceptance"*. A prompt cannot accept terms on somebody's behalf, and one that offered to
#: is worse than one that stayed quiet. So the lane still appears — in `ask_first`, with its
#: price — and is provisioned only when a caller names it.
_OFFER_CEILING_MB = 20 * 1024.0


def _kb_for(lane: Any) -> tuple[int | None, str | None]:
    """The lane's own declared size (`approx_mb`, upstream's answer to our `S97`).

    Every lane the floor's enricher registers declares one. A lane that one day does not
    reports `None`, which means nobody answered for it, never that it is small. The dated
    `du` table this used to fall back on came out with F94.
    """
    declared = getattr(lane, "approx_mb", None)
    if declared is None:
        return None, None
    return int(declared) * 1024, "declared by the lane (approx_mb)"


#: Three decimals, not two, for what a present lane measures on disk: a small lane holds a
#: few kilobytes, and rounding to two would report `0.0 MB`, which reads as "nothing
#: measured this". Declared estimates are whole megabytes ("at most a megabyte" is `1`).
_MB_PLACES = 3


def _mb(kb: int | None) -> float | None:
    return None if kb is None else round(kb / 1024, _MB_PLACES)


def cache_root() -> Path | None:
    """Where the lanes actually go, taken from the resolver rather than from the variable.

    `lane.default_dir()` is the same call the resolvers make, so this cannot name a
    directory the enricher ignores — which is exactly what reconstructing
    ``$CACHE_DIR/<lane>`` would do for `constraint` (`gnomad_constraint`) and `acmg`
    (`acmg_sf`). ``None`` when there are no lanes to ask, i.e. a pre-0.7 enricher.
    """
    parents = {lane.default_dir().parent for lane in CACHE_LANES}
    if len(parents) != 1:
        return None
    return next(iter(parents))


def cache_dir_usable(path: Path | None) -> bool | None:
    """Whether the caches can actually be written where they resolve to.

    **Three-valued, and the middle state is the one worth a sentence.** `True`: the
    directory exists and is writable, or the nearest ancestor that exists is, so a first
    run creates it. `False`: something is in the way — a non-directory at that exact path,
    or an ancestor nobody may write to. `None`: unanswerable.

    The `False` case is not hypothetical and is not always a mistake: this box keeps a
    read-only **file** at `~/.cache/just-dna-pipelines` on purpose, so that a run with the
    variable unset raises instead of quietly filling the root filesystem. An author who
    meets that needs the obstruction named and one `.env` line, not a lecture about
    configuring their environment first.
    """
    if path is None:
        return None
    for candidate in (path, *path.parents):
        if not candidate.exists():
            continue
        if candidate == path and not candidate.is_dir():
            return False
        if not candidate.is_dir():
            return False
        return os.access(candidate, os.W_OK)
    return None


def free_mb_at(path: Path | None) -> float | None:
    """Free space on the volume that would hold ``path``, or ``None`` if unanswerable.

    Walks up to the nearest ancestor that exists, because the cache directory itself is
    usually the thing that has not been created yet and `disk_usage` on a missing path
    raises.

    **It stops before ``/``, and that is not fussiness.** `JUST_DNA_PIPELINES_CACHE_DIR`
    pointing into an unmounted volume — ``/mnt/big/cache`` with ``/mnt/big`` not mounted —
    walks all the way up, and answering with the root filesystem's free space would offer
    a 14 GB snapshot against the disk the variable exists to keep it off. So a path whose
    only existing ancestor is ``/`` reports ``None``, the offer is withheld, and nobody is
    asked a question priced on the wrong volume. A cache directory that really is at the
    root is the one case where ``/`` is the answer, and it is passed through.
    """
    if path is None:
        return None
    root = Path(path.anchor or "/")
    for candidate in (path, *path.parents):
        if candidate == root and path != root:
            return None
        if candidate.exists():
            try:
                return round(shutil.disk_usage(candidate).free / 1024 / 1024, 1)
            except OSError:  # pragma: no cover — a vanished mount between the two calls
                return None
    return None


def _measured_mb(path: Path | None) -> float | None:
    if path is None or not path.is_dir():
        return None
    total = 0
    for root, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += (Path(root) / name).stat().st_size
            except OSError:
                continue
    return round(total / 1024 / 1024, _MB_PLACES)


def _closure(lane: Any) -> tuple[str, ...]:
    """Every lane this one needs before it can be built, transitively, excluding itself.

    `lane.parents` is one level. A grandparent is not hypothetical — `mitomap_miss` pins
    ClinVar today and a future derived lane pinning *it* would be priced at a megabyte —
    so upstream's own `provisioning_closure` answers it (their `S97`, same afternoon).
    The `parents` fallback beside this went with the import guard in 0.35.0: the 0.7.0
    wheel carries the function, so there is no install left that has the lane registry
    and not the closure.
    """
    return tuple(item.name for item in provisioning_closure(lane) if item.name != lane.name)


def _route_for(lane: Any, present: bool) -> tuple[str, str | None]:
    """Which of upstream's four routes this lane has, and why it has none.

    Mirrors `prepare_lane`'s own ladder in the same order — present, then `ensure`, then
    `rebuild`, then nothing — so a plan cannot promise a route the provisioner would
    then decline. It is read off the lane rather than off a list of names, because the
    licensing story that decides it is upstream's to tell and changes per release.
    """
    if present:
        return "present", None
    if lane.ensure is not None:
        # A download either way: a published snapshot, or a per-host lane's own fetch from the
        # curators (`lane.per_host`), which nothing publishes.
        return "pull", None
    if lane.rebuild is not None:
        return "build", None
    return "none", lane.unbuilt or lane.unpublished or "no route on this install"


def _fits(cost_mb: float | None, free: float | None) -> bool | None:
    """Three-valued: fits, does not fit, or **nobody could measure it**.

    A missing estimate and a missing disk reading both give ``None``, and ``None`` is not
    ``False`` — an unmeasurable lane is not one that failed to fit, and an offer made on
    it would be an offer nobody priced.
    """
    if cost_mb is None or free is None:
        return None
    return free >= cost_mb * _MARGIN + _MIN_SLACK_MB


def plan(*, declared_use: str = "unstated", settings: Settings | None = None) -> CachePlan:
    """Price every lane on this machine, and say which offer is still open.

    Read-only: nothing is downloaded, nothing is written, and no lane directory is
    created. Safe to call on every session start, which is what the onboarding flow does.
    """
    root = cache_root()
    configured = bool(os.environ.get(CACHE_DIR_VAR, "").strip())
    free = free_mb_at(root)
    usable = cache_dir_usable(root)
    state_by_lane = {
        (status.lane.name if hasattr(status.lane, "name") else str(status.lane)): status
        for status in lane_status()
    }

    by_name = {lane.name: lane for lane in CACHE_LANES}
    rows: list[CachePlanLane] = []
    for lane in CACHE_LANES:
        status = state_by_lane.get(lane.name)
        state = getattr(status, "state", None)
        path = getattr(status, "path", None)
        present = state == "present"
        route, why_none = _route_for(lane, present)
        unreadable_reason = getattr(status, "unreadable_reason", None)
        if state == "unreadable":
            # `prepare_lane` answers a failed inspection with no route (0.11), so the plan
            # says the same rather than offering a pull over a directory nobody could read.
            route, why_none = "none", unreadable_reason or "the lane could not be inspected"

        # **Both routes are gated, not just the pull.** Upstream runs the declared-use
        # gate inside `rebuild_lane` as well as before an `ensure`, because a build takes
        # bytes too — PharmVar's terms forbid sale, so on an undeclared run its *build* is
        # skipped exactly as a download would be. Checking only the pull would put
        # PharmVar in the offer and have the build decline it, which is the surface
        # teaching a step it cannot run.
        skip: str | None = None
        if route in ("pull", "build") and lane.terms is not None:
            try:
                skip = check_declared_use(lane.terms, declared_use)
            except LicenseRefusal as exc:
                # Caught by type: a typo in `declared_use` raises from the vocabulary
                # checker, and swallowing that here would report every terms-bearing lane
                # as licence-skipped instead of failing the call.
                skip = f"refused: {exc}"

        kb, basis = _kb_for(lane)
        cost = _mb(kb)
        parent_cost = 0.0
        parents_needed: list[str] = []
        for parent in _closure(lane):
            parent_status = state_by_lane.get(parent)
            if getattr(parent_status, "state", None) == "present":
                continue
            parents_needed.append(parent)
            parent_kb, _ = _kb_for(by_name.get(parent))
            parent_cost += _mb(parent_kb) or 0.0

        total = None if cost is None else round(cost + parent_cost, 2)
        rows.append(
            CachePlanLane(
                lane=lane.name,
                serves=lane.serves,
                state=state,
                route=route,
                why_no_route=why_none,
                caution=lane.unbuilt if route == "pull" else None,
                named_only=lane.named_only,
                licence_skip=skip,
                estimate_mb=cost,
                estimate_basis=basis,
                measured_mb=_measured_mb(path) if present else None,
                parents_absent=parents_needed,
                parents_mb=round(parent_cost, 2) if parents_needed else None,
                total_mb=total,
                # F170: free space is read off the volume around the location, so an
                # unusable location still had room; nothing fits where nothing can go.
                fits=_fits(total, free if usable is True else None),
                build_command=lane.build_command,
                env_var=lane.env_var,
                release=getattr(status, "release", None),
                stale_reason=getattr(status, "stale", None) if state == "stale" else None,
                occupied_path=str(path) if state == "occupied" and path else None,
                unreadable_reason=unreadable_reason if state == "unreadable" else None,
            )
        )

    return _decide(
        rows, root=root, configured=configured, usable=usable, free=free, settings=settings
    )


def _offerable(row: CachePlanLane) -> bool:
    """A lane an offer may name: it has a route, it is permitted, and it fits.

    `fits is True` rather than `is not False` on purpose — a lane nobody could price is
    not offered, because the whole point of the offer is that it states the cost.
    """
    # A lane built only when named (`named_only`, the rsID index's 42 minutes and 6 GB) is never
    # in an offer: upstream's `prepare_lane` declines it named or not, so an offer naming it would
    # promise a build the provisioner then refuses. It is built only from an explicit `lanes`.
    return (
        row.route in ("pull", "build")
        and row.named_only is None
        and row.licence_skip is None
        and row.fits is True
        and (row.total_mb or 0.0) <= _OFFER_CEILING_MB
    )


def _offer(
    *, withheld: str | None, prewarm: list[str], full: list[str], settings: Settings | None
) -> str | None:
    """Which offer is open, or ``None`` for *say nothing* — and that is the common answer.

    **The one escalation this refuses is the one a helpful agent would make.** An author
    who declined the 15 MB set is not asked about the 14 GB one: a refusal is an answer to
    the question of whether they want caches at all, and coming back with a bigger number
    is the nag that gets a first-run prompt turned off for good. So the full offer needs
    the small one *satisfied* — accepted, or already on disk with nothing left to build —
    rather than merely not-refused.
    """
    if withheld is not None or settings is None:
        return None
    if prewarm and settings.cache_prewarm is None:
        return "prewarm"
    if settings.cache_prewarm is False:
        return None
    # **Accepted, not exhausted.** `acmg` builds from a workbook that ships in the format
    # checkout and not in the wheel, so on a PyPI install it stays absent and buildable
    # for ever — and a second offer gated on an *empty* small set would then never arrive
    # on the installs most people have. An explicit yes is the condition; nothing left to
    # build is the other way to satisfy it.
    if full and (settings.cache_prewarm is True or not prewarm) and settings.cache_full is None:
        return "full"
    return None


def _decide(
    rows: list[CachePlanLane],
    *,
    root: Path | None,
    configured: bool,
    usable: bool | None,
    free: float | None,
    settings: Settings | None,
) -> CachePlan:
    prewarm = [r for r in rows if r.route == "build" and _offerable(r)]
    full = [r for r in rows if _offerable(r)]

    def _sum(items: list[CachePlanLane]) -> tuple[float, float]:
        """What the set costs to build, and what it costs to pull — two numbers, not one.

        **A derived lane's price is dominated by a parent it pins.** `mitomap_miss` is a
        megabyte built and pins ClinVar, which is 300 MB to download, so *"the five
        unpublishable lanes are about 15 MB"* is true of the build and false of the
        session. One number would make the offer understate itself twentyfold, and an
        author who said yes to 15 MB did not say yes to a third of a gigabyte.

        The parents are counted once across the whole set rather than per lane: adding
        ClinVar again for `clinvar` itself would double a download that happens once.
        """
        named = {r.lane for r in items}
        own = sum(r.estimate_mb or 0.0 for r in items if r.route == "build")
        pull = sum(r.estimate_mb or 0.0 for r in items if r.route == "pull")
        extra: set[str] = set()
        for r in items:
            extra.update(p for p in r.parents_absent if p not in named)
        pull += sum(r.estimate_mb or 0.0 for r in rows if r.lane in extra)
        return round(own, 2), round(pull, 1)

    # **An unset variable is NOT a reason to say nothing, and it used to be.** Nobody
    # configures an environment as their first act; expecting it made the offer conditional
    # on the one thing an author has no reason to have done, which is a developer's
    # mindset wearing a prompt. Unset simply means the location the resolvers already
    # chose, `cache_dir` names it, and the small offer fits under `$HOME` anyway. What
    # still withholds is a location that cannot be *used* — and then the obstruction is
    # named with the one saved setting that moves it, which is a fix rather than a
    # prerequisite. Size is handled by `fits`, per lane, so a cramped `$HOME` declines
    # Ensembl and still builds the 15 MB set.
    withheld: str | None = None
    if usable is False:
        withheld = (
            f"The caches resolve to {root}, and that path cannot be written: something "
            "that is not a directory is in the way, or nothing there is writable. One saved "
            f'setting moves them — `remember_setting("{CACHE_DIR_VAR}", <a directory on a volume '
            "with room>)` — "
            "and nothing here is offered until they have somewhere to go."
        )
    elif free is None:
        withheld = (
            "Free space on the volume holding the caches could not be read, and an offer "
            "that cannot state what it costs is not an offer."
        )

    return CachePlan(
        cache_dir=str(root) if root else None,
        cache_dir_configured=configured,
        cache_dir_var=CACHE_DIR_VAR,
        free_mb=free,
        lanes=rows,
        prewarm_lanes=[r.lane for r in prewarm],
        prewarm_build_mb=_sum(prewarm)[0],
        prewarm_pull_mb=_sum(prewarm)[1],
        prewarm_mb=round(sum(_sum(prewarm)), 1),
        full_lanes=[r.lane for r in full],
        full_mb=round(sum(_sum(full)), 1),
        unavailable=[
            f"{r.lane}: {r.why_no_route or r.licence_skip or r.caution}"
            for r in rows
            if r.route == "none"
            or r.licence_skip is not None
            or (
                r.route in ("pull", "build")
                and r.fits is True
                and (r.total_mb or 0.0) > _OFFER_CEILING_MB
            )
        ],
        too_large=[
            f"{r.lane}: {r.estimate_mb} MB estimated, {free} MB free"
            for r in rows
            if r.fits is False
        ],
        cache_dir_usable=usable,
        prewarm_answered=None if settings is None else settings.cache_prewarm,
        full_answered=None if settings is None else settings.cache_full,
        offer=_offer(
            withheld=withheld,
            prewarm=[r.lane for r in prewarm],
            full=[r.lane for r in full],
            settings=settings,
        ),
        record_with=[
            "JMC_CACHE_PREWARM=true    # built the locally-built lanes",
            "JMC_CACHE_PREWARM=false   # declined; do not ask again",
            "JMC_CACHE_FULL=true       # provisioned the whole surface",
            "JMC_CACHE_FULL=false      # declined the whole surface",
            # Last, and only when somebody wants the caches somewhere else. It is not a
            # prerequisite for anything above: unset means the location `cache_dir`
            # already names.
            f"{CACHE_DIR_VAR}=/path/with/room   # only to MOVE the caches",
        ],
        offer_withheld=withheld,
        note=_note(
            rows,
            prewarm,
            full,
            configured=configured,
            usable=usable,
            root_note=str(root) if root else "nowhere",
        ),
    )


def _note(
    rows: list[CachePlanLane],
    prewarm: list[CachePlanLane],
    full: list[CachePlanLane],
    *,
    configured: bool,
    usable: bool | None,
    root_note: str,
) -> str:
    held = sum(1 for r in rows if r.state == "present")
    occupied = [r.lane for r in rows if r.state == "occupied"]
    parts = [
        f"{held} of {len(rows)} lanes are already here; "
        f"{len(prewarm)} of the remainder can be built locally and {len(full)} provisioned at all."
    ]
    if occupied:
        parts.append(
            "Occupied, which is neither present nor absent — the directory exists and holds no "
            "snapshot, and provisioning refuses rather than building over it: "
            f"{', '.join(occupied)}. "
            "Move it aside or `cache prune --only <lane>`."
        )
    unreadable = [r for r in rows if r.state == "unreadable"]
    if unreadable:
        parts.append(
            "Unreadable, so neither present nor absent — inspecting the directory failed, and "
            "nothing is offered over it until the fault is repaired: "
            + "; ".join(
                f"{r.lane} ({r.unreadable_reason or 'no reason given'})" for r in unreadable
            )
            + "."
        )
    if not configured and usable is True:
        parts.append(
            f"The caches resolve to {root_note} because {CACHE_DIR_VAR} is unset — which is "
            "a default, not a problem, and the small set fits there. Worth moving before a "
            "multi-gigabyte pull, and one `remember_setting` call does it."
        )
    elif not configured and usable is False:
        parts.append(
            f"The caches resolve to {root_note} because {CACHE_DIR_VAR} is unset, and that "
            "path cannot be written, so no lane is priced against it: `offer_withheld` says "
            "how one saved setting moves them."
        )
    elif not configured:
        parts.append(
            f"The caches resolve to {root_note} because {CACHE_DIR_VAR} is unset; whether "
            "that path can be written could not be told."
        )
    parts.append(
        "Each size is the lane's own declared estimate (`approx_mb`, whole megabytes); a present "
        "lane reports what it actually measures beside it."
    )
    return " ".join(parts)


def provision(
    lanes: list[str] | None, *, declared_use: str = "unstated", settings: Settings
) -> CachePlan:
    """Actually provision, then re-plan so the result reports the machine as it now is.

    Each lane goes through upstream's `prepare_lane` — one call per lane rather than
    `prepare_caches` over the whole registry — so a caller who asked for the five
    buildable ones does not silently start a 14 GB download, and so a lane's own
    refusal (`already provisioned`, `needs the ACMG SF workbook`, a licence skip) comes
    back verbatim instead of being re-derived here.
    """
    before = plan(declared_use=declared_use, settings=settings)
    if before.offer_withheld:
        return before

    wanted = set(lanes or before.prewarm_lanes)
    by_name = {lane.name: lane for lane in CACHE_LANES}
    unknown = sorted(wanted - set(by_name))
    outcomes: list[str] = []
    for name in sorted(wanted & set(by_name)):
        lane = by_name[name]
        request = RebuildRequest(out_dir=lane.default_dir(), declared_use=declared_use, parents={})
        found, missing = parent_snapshots(lane, request)
        if missing:
            outcomes.append(
                f"{name}: not attempted — its parents are not here yet ({', '.join(missing)}); "
                "provision those first."
            )
            continue
        named_request = RebuildRequest(
            out_dir=lane.default_dir(), declared_use=declared_use, parents=found
        )
        if lane.named_only is not None and lanes and name in lanes:
            # `prepare_lane` never builds a lane built only when named (RM431), so an explicit
            # `lanes=[...]` naming it goes to `rebuild_lane`, upstream's `cache rebuild --only`.
            # Named only by the caller: the default set comes from the offers, which exclude it.
            built = rebuild_lane(lane, named_request)
            ready = (
                "ready"
                if built.built is True
                else ("failed" if built.built is False else "skipped")
            )
            outcomes.append(f"{name}: {ready} via build — {built.detail}")
            log.info("provisioned lane %s: %s", name, ready)
            continue
        outcome = prepare_lane(lane, named_request)
        ready = (
            "ready"
            if outcome.ready is True
            else ("failed" if outcome.ready is False else "skipped")
        )
        outcomes.append(f"{name}: {ready} via {outcome.route} — {outcome.detail}")
        log.info("provisioned lane %s: %s", name, ready)

    after = plan(declared_use=declared_use, settings=settings)
    return after.model_copy(
        update={
            "provisioned": outcomes,
            "note": (
                (f"Not a lane on this install: {', '.join(unknown)}. " if unknown else "")
                + after.note
            ),
        }
    )
