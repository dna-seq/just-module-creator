"""Provisioning this machine's snapshot lanes, and the offer that goes with it.

One tool, because there is one question — *what would it cost and shall I do it* — and
splitting it would let a caller act on a price it never read. `dry_run` defaults to
`True`, so the expensive answer is never the default one.

The logic is in `provisioning.py`; this file is the wire shape and the docstring an agent
reads. Local only: there is no `target`, because the question is about this box.
"""

from __future__ import annotations

import shlex
from collections import Counter

from anyio.to_thread import run_sync
from fastmcp import Context, FastMCP
from fastmcp.exceptions import ToolError
from just_dna_enricher.caches import LaneVerification as UpstreamLaneVerification
from just_dna_enricher.caches import lane_status
from just_dna_enricher.caches import verify_lanes as upstream_verify_lanes
from just_dna_enricher.download import VERIFY_ANSWERS
from mcp.types import ToolAnnotations

from just_module_creator import provisioning, routing
from just_module_creator.logging_setup import get_logger
from just_module_creator.models import CachePlan, CacheVerification, LaneVerification
from just_module_creator.settings import Settings
from just_module_creator.tools._shared import narrate, offline_for

log = get_logger()

#: How many `differs`/`missing` files one lane lists; `answers` carries the count.
_PROBLEMS_SHOWN = 20


def verify_lanes(names: list[str] | None) -> CacheVerification:
    """Each named lane's bytes against its manifest or published release, by upstream's
    `caches.verify_lanes` (RM612, 0.13).

    Upstream picks the directory where `cache status` looks, `.env` included (RM612 closed
    S226), checks each lane once in registry order, and keeps one lane's failed inspection out
    of the others' answers. What is ours is the reading: `cache status`'s word beside each lane,
    `absent` never a pass, and Kleene over the lanes (`_report`).
    """
    try:
        found = upstream_verify_lanes(names or ())
    except ValueError as exc:
        known = ", ".join(lane.name for lane in routing.CACHE_LANES)
        raise ToolError(f"No such lane: {exc}. The lanes: {known}.") from exc
    held = {
        status.lane.name: status.state
        for status in lane_status(lanes=[verified.lane for verified in found])
    }
    return _report([_lane_row(verified, held.get(verified.lane.name)) for verified in found])


def _lane_row(verified: UpstreamLaneVerification, held: str | None) -> LaneVerification:
    lane = verified.lane
    if verified.looked_in is None:
        # F330: not a failed lookup. `verify_lanes` names the directory first, through a helper
        # that turns an `OSError` from the lane's inspection into the ladder directory anyway,
        # and every lane-resolution error upstream is an `OSError`; so an unreadable lane comes
        # back `checked` with its directory and a `cannot_say`. `looked_in` is None only when
        # that helper raises something else, which no input has produced. Kept because upstream
        # types the field `Path | None` and its `except Exception` would land such a case here.
        why = "; ".join(row.reason for row in verified.files) or "upstream gave no reason"
        return LaneVerification(
            lane=lane.name,
            state="not_checked",
            lane_state=held,
            reason=f"the lookup raised before naming a directory: {why}",
        )
    directory = str(verified.looked_in)
    if held == "absent" and not verified.files:
        return LaneVerification(
            lane=lane.name,
            state="absent",
            lane_state=held,
            directory=directory,
            env_var=lane.env_var,
            reason="no snapshot where the lane looks, so nothing was compared",
        )
    if not verified.files:
        return LaneVerification(
            lane=lane.name,
            state="not_checked",
            lane_state=held,
            directory=directory,
            env_var=lane.env_var,
            reason="upstream compared no file in it",
        )
    counts = Counter(row.answer for row in verified.files)
    return LaneVerification(
        lane=lane.name,
        state="checked",
        lane_state=held,
        directory=directory,
        env_var=lane.env_var,
        answers={answer: counts[answer] for answer in sorted(VERIFY_ANSWERS)},
        problems=[
            f"{row.answer} {row.path}: {row.reason}"
            for row in verified.files
            if row.answer in {"differs", "missing"}
        ][:_PROBLEMS_SHOWN],
        cannot_say=dict(
            sorted(Counter(r.reason for r in verified.files if r.answer == "cannot_say").items())
        ),
    )


def _unreadable_sentence(rows: list[LaneVerification]) -> str | None:
    """What could not be read, lane by lane, with how much of each lane was compared anyway."""
    parts: list[str] = []
    for row in rows:
        if row.lane_state != "unreadable":
            continue
        unread = row.answers.get("cannot_say", 0)
        compared = sum(n for answer, n in row.answers.items() if answer != "cannot_say")
        if compared:
            parts.append(
                f"{row.lane} was read in part ({compared} file(s) compared, {unread} could not "
                "be read)"
            )
        else:
            parts.append(f"{row.lane} could not be read, so no file in it was compared")
    if not parts:
        return None
    return (
        f"{'; '.join(parts)} (`lane_state: unreadable`; each `cannot_say` reason names the "
        "error, a permission one for instance): what was not read is not damage, not absent, "
        "unknown. Fix the access on the host and run `verify_caches` again; a re-pull does not "
        "change it."
    )


def _report(rows: list[LaneVerification]) -> CacheVerification:
    totals = Counter[str]()
    for row in rows:
        totals.update(row.answers)
    damaged = [r for r in rows if r.answers.get("differs") or r.answers.get("missing")]
    unknown = [r.lane for r in rows if r.state != "checked" or r.answers.get("cannot_say")]
    # Kleene: one damaged file decides `false` whatever else is unknown; `true` needs every
    # lane checked and every file shown intact.
    intact = False if damaged else (None if unknown or not rows else True)
    if damaged:
        # The lane's variable pins the directory that was checked, so the repair cannot land
        # anywhere else whatever `.env` says (S226 was the bare command reading another).
        repairs = "; ".join(
            f"`{r.env_var}={shlex.quote(r.directory or '')} just-dna-enricher cache verify "
            f"--repair --only {r.lane}`"
            for r in damaged
        )
        next_step = (
            f"Files differ from their record or are missing in "
            f"{', '.join(r.lane for r in damaged)} (`problems`). `provision_caches` leaves a "
            f"lane it finds in place alone, so the damaged files have to be moved aside first, "
            f"the host's step: {repairs}. Then `provision_caches(dry_run=false, lanes=[...])`."
        )
        if partly := [r.lane for r in damaged if r.lane_state == "unreadable"]:
            next_step += (
                f" In {', '.join(partly)} some files could not be read, so its `differs` and "
                "`missing` are floors: fix the access first, or the repair runs over files it "
                "cannot open."
            )
    elif intact:
        next_step = f"Every file of the {len(rows)} lane(s) asked matches its record."
    else:
        # RM165: one `cannot_say` reason is the Hub publishing another release than the one
        # held. Upstream states it as prose, not a constant, so it is not matched here: the
        # step names the route for it beside the other readings, and the reasons say which.
        next_step = (
            "Nothing differs, but not everything was shown intact: read each lane's `state`, "
            "`reason` and `cannot_say`. Where `cannot_say` says the Hub publishes another "
            "release than the one on disk, `provision_caches(dry_run=false, lanes=[...])` "
            "re-pulls a lane that came from a pull of the Hub (one built here is left alone, "
            "and its line says so). A lane built here, or pulled before pull records existed, "
            "has no record to compare against. Neither is damage."
        )
    # F320, F322: an `unreadable` lane (upstream's `cache status`) is a third reading, with the
    # host's own repair, and it leads in every branch: damage elsewhere must not hide it. The
    # state is upstream's word for the lane, not for each file, so the sentence counts what was
    # compared rather than saying nothing was.
    if unreadable := _unreadable_sentence(rows):
        next_step = f"{unreadable} {next_step}"
    return CacheVerification(
        lanes=rows,
        totals={answer: totals[answer] for answer in sorted(VERIFY_ANSWERS)},
        intact=intact,
        next_step=next_step,
    )


def register_caches(mcp: FastMCP, settings: Settings) -> None:
    """Register `provision_caches` and `verify_caches`.

    Registered unconditionally, which used to be the interesting claim: on an enricher
    with no lane registry it reported `lanes_known=false` rather than vanishing, because
    a tool that is absent teaches nothing about why. The `>=0.7.0` floor retired that
    state — every install has the registry — so the field went and the tool stayed.
    """

    # Parity with `cache verify` (RM542's release, 0.12). Since 0.13 the call is upstream's
    # public `caches.verify_lanes`, which reads `.env` as `cache status` does (RM612, S226).
    # `--repair` is not offered: it moves files aside for a pull, the host operator's step,
    # and `next_step` names it. `lanes` has no default to everything: the manifest route
    # hashes every payload byte, and Ensembl's lane is the size of the whole snapshot set.
    @mcp.tool(
        task=True,
        annotations=ToolAnnotations(
            title="Check this machine's snapshot caches against their records",
            read_only_hint=True,
            idempotent_hint=True,
            open_world_hint=True,
        ),
    )
    async def verify_caches(lanes: list[str], ctx: Context | None = None) -> CacheVerification:
        """Check each snapshot lane's files against its manifest or its published release.

        Reads each lane where the passes read it (`directory`), so it checks what
        `registry_caches` calls held. `lanes` names which (`registry_caches` lists them;
        there is no default to all). **Cost scales with the snapshots**: a lane carrying a
        manifest is hashed byte by byte (Ensembl's 27 GB took 134 s on one disk), and a
        pulled lane without one asks the Hugging Face Hub for the release's listing, so
        `JMC_OFFLINE` refuses it.

        Per lane, `state` is `checked`, `absent` (nothing compared, never a pass) or
        `not_checked` with its `reason`. `intact` is true only when every file asked is
        `equal`, false when one differs or is missing, else null. Writes nothing.
        """
        if offline_for(settings, False):
            raise ToolError(
                "JMC_OFFLINE is set, and a pulled lane is checked against the Hugging Face "
                "Hub's listing of its release, which is egress. `registry_caches` says what "
                "each lane holds without asking anyone."
            )
        if not lanes:
            raise ToolError(
                "Name the lanes to verify (`registry_caches` lists them); there is no default "
                "to all, since the Ensembl lane alone is hashed byte by byte."
            )
        if ctx:
            await narrate(ctx, f"Verifying {', '.join(lanes)}")
        return await run_sync(lambda: verify_lanes(lanes))

    @mcp.tool(
        annotations=ToolAnnotations(
            title="What the snapshot caches would cost here, and build them",
            read_only_hint=False,
            idempotent_hint=True,
            open_world_hint=True,
        )
    )
    async def provision_caches(
        dry_run: bool = True,
        lanes: list[str] | None = None,
        declared_use: str = "unstated",
    ) -> CachePlan:
        """Price this machine's snapshot caches, and provision them when asked.

        **Call this once at the top of a session, before offering anything.** It measures
        the disk, prices every lane, and answers the only question a prompt needs:
        `offer` names the offer still open, or is null for *say nothing*. Null is the
        common answer — already provisioned, already answered, nothing that fits — and it
        means exactly that.

        Most lanes are published parquet, so a pull or a registry proxy serves them.
        **Some are not ours to publish**: PharmVar's bulk data needs a personal key,
        PubMind's source states no terms, NCBI states a policy rather than a licence for
        MANE, the ACMG list is Elsevier supplementary material, and `mitomap_miss` is a
        join nobody distributes. Each carries that sentence. For those there is no pull and
        no proxy — building here is the only route there will ever be, and they are small.
        That is the `prewarm` offer. `full` is the whole provisionable surface, Ensembl's
        14 GB included, offered only once the small set is done and the disk has room.

        `dry_run=True` (the default) measures and writes nothing. `dry_run=False`
        provisions `lanes`, or the `prewarm` set when you name none, each through the
        enricher's own route; a lane already here is left alone unless it was pulled from
        the Hub and the Hub now publishes another release, which is re-pulled when `lanes`
        names it (`verify_caches` shows that gap; `provisioned` carries upstream's line). A
        directory holding no snapshot is refused rather than built over. A lane built only
        when named (`named_only` on its row) is in no offer and is built only when `lanes`
        names it. State `prewarm_build_mb` and
        `prewarm_pull_mb` separately when you ask: a derived lane is small and pins a
        parent that is not.

        `declared_use` records the author's own licence declaration and its vocabulary is
        upstream's (`just_dna_format`'s `VALID_DECLARED_USE`, reported by
        `authoring_reference`). Four lanes forbid sale, and with nothing declared their
        download is **skipped** rather than assumed — the tool may not declare a purpose
        on somebody's behalf. Sizes are each lane's own declared estimate (`approx_mb`); a
        lane already here reports what it measures beside it, and a lane declaring none
        reports null rather than a guess.
        """
        if not dry_run and offline_for(settings, False):
            raise ToolError(
                "JMC_OFFLINE is set and provisioning is egress — a pull downloads and four "
                "of the five buildable lanes fetch their inputs. Re-run with dry_run=true "
                "to read the plan, which touches nothing."
            )
        if dry_run:
            return await run_sync(
                lambda: provisioning.plan(declared_use=declared_use, settings=settings)
            )
        return await run_sync(
            lambda: provisioning.provision(lanes, declared_use=declared_use, settings=settings)
        )
