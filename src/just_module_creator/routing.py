"""Thick or thin: where a snapshot-backed answer comes from, and who says so.

The enricher's lookups read **snapshot caches** — fifteen lanes, several of them
multi-gigabyte, the Ensembl one about 14 GB. A provisioned server has them. A module
author on a laptop, an agent in a container and a plugin installed this morning do not,
and the compiler never fetches, so the whole authoring half of the ecosystem was
available only to whoever had already downloaded them.

`just-dna-registry` 0.25.0 closes that: it turns the registry into a **caching proxy**
whose standing position is *a thin client's cache miss is answered by the registry, and
the registry's own miss is answered by the remote source.* This module is our side of it.

**The switch is per lane, not per install, because that is what the real world looks
like.** A box holding three of fifteen lanes must not have to pick one wrong answer for
everything — and holding the Ensembl snapshot while holding nothing else is the *common*
shape, since it is the one lane `enrich` cannot work without. So `route_for` asks which
lanes an answer needs, checks those, and reports what it decided.

**Every routed answer names who answered it.** That is § 2's *never silently fall back*
at a new grain: the caller cannot see that the source differed, and "the registry had no
snapshot either, so this went to Ensembl's REST API" is a different answer from "this
came off the local snapshot" even when the values agree.

**What is deliberately NOT automatic: anything that uploads the author's spec.** A hint
is a read of a public identifier. `POST /drafts` and `POST .../derived` send the module —
every authored CSV, `module_spec.yaml` and the `logs/` subtree — to a third party, and
that is an outward-facing act a tool may not take on its own initiative to be helpful.
Those are separate tools and an explicit `via=` argument. **Reversal recipe** if that
turns out to be one hop too many: flip `remote_derive` into `enrich_module(via=…)` and
default `via` to `"auto"`; nothing in here has to change.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict
from typing import Any, Literal

#: The enricher's own lane registry. Unconditional since 0.35.0: the floor is
#: `just-dna-enricher>=0.7.0,<0.8` and the guard came out when the fact went
#: unconditional rather than when the floor moved, which is a different claim and the
#: one that matters. `caches` landed two days *after* the 0.7.0 stamp, so `>=0.7.0` did
#: not buy it until there was a published wheel to check — verified against that wheel
#: rather than a checkout, which is the only thing that says what users have:
#:
#:   uv run --isolated --no-project --with 'just-dna-enricher[atlas]==0.7.0' python -c \
#:     "from just_dna_enricher.caches import CACHE_LANES; print(len(CACHE_LANES))"
#:
#: Run 2026-09-12, verbatim: `15`. `LANES_KNOWN` and every `None`-means-unasked branch
#: below it went with the guard — `local_lane_presence` had exactly one way to be
#: unanswerable and it no longer exists.
from just_dna_enricher.caches import CACHE_LANES, CacheLane
from just_dna_enricher.caches import lane_status as enricher_lane_status
from just_dna_enricher.lane_io import LaneInspectionError

from just_module_creator.logging_setup import get_logger

log = get_logger()


#: Where a snapshot-backed answer may come from. `auto` is per lane; the other two are
#: overrides for a caller who knows better than the probe — a lane directory that exists
#: but holds a half-downloaded snapshot resolves as present here and will not serve.
SnapshotRoute = Literal["local", "registry", "auto"]

#: Who actually answered, on every routed result. Four states and each is a different
#: fact, which is why this is not a boolean:
#:
#: * ``local`` — a lane on this machine served it.
#: * ``registry`` — the proxy served it, at whatever its own `cost` says.
#: * ``local_online_after_registry_miss`` — the proxy had no snapshot either and this
#:   fell through to the live service. **The slow, metered path**, and the one a caller
#:   most needs told about: the values may be identical and the egress is ours.
#: * ``unrouted`` — no lane is involved, so there was nothing to decide. HGNC and OLS4
#:   publish no snapshot, so a gene or trait lookup is online wherever it runs.
AnsweredBy = Literal["local", "registry", "local_online_after_registry_miss", "unrouted"]


#: Which lanes each proxied answer actually needs. **An explicit map rather than a rule**,
#: because the rule does not exist: `hint_variant` needs Ensembl to place an rsID and
#: ClinVar to say anything about significance, while `hint_gene` and `hint_trait` reach
#: HGNC and OLS4, which publish no snapshot at all and are therefore online on a fully
#: provisioned server too. Deriving this from lane names would invent a correspondence.
#:
#: Keyed on OUR tool name, not upstream's route, so a reader of this file can see which
#: of our tools changes behaviour. Empty tuple = no lane, so no routing decision.
LANES_FOR: dict[str, tuple[str, ...]] = {
    "lookup_variant": ("ensembl", "clinvar"),
    # RM148: the window search reads only the `ensembl` lane; a route out asks the
    # registry's `lane_range` (registry 0.39, S37; RM156). A gene's span comes from the
    # `mane` lane, which is not routed: its absence is `gene_span`'s own `no_snapshot`,
    # said by the tool.
    "variants_in_region": ("ensembl",),
    # Registry 0.45: GTEx's eQTL lane; a route out asks the registry's `hint_eqtl`, which reads
    # the deployment's copy. No live leg: GTEx publishes no per-allele API.
    "lookup_eqtl": ("gtex_eqtl",),
    "lookup_citation": (),
    "lookup_identifier": (),
    "lookup_allele_identity": (),
    "lookup_open_access": (),
}


def lane_presence(lane: CacheLane) -> tuple[bool | None, str | None]:
    """Whether this machine holds `lane`: true, false, or **null with the reason it could not
    be asked**.

    Since enricher 0.12, `CacheLane.resolve()` raises `LaneInspectionError` (an `OSError`)
    when the lane's directory cannot be inspected, a permission refused or an I/O error,
    where 0.11 answered "absent". Neither "absent" nor "present" is true of such a lane, and
    letting the error out took `cache_status` and every routed tool down with it (the
    liaison's chmod-000 probe, 2026-12-20). So it is null here, never `False`, and the reason
    is upstream's own sentence, which names the directory.
    """
    try:
        return lane.resolve() is not None, None
    except LaneInspectionError as exc:
        return None, f"unreadable: {exc}"


def local_lane_presence() -> dict[str, bool | None]:
    """Which snapshot lanes this machine holds.

    `caches.CACHE_LANES` replaced a hand-kept list that had drifted three lanes behind
    reality (upstream RM176), so it is read rather than restated — and `lane.resolve()`
    is the same resolver the pass itself calls, so this cannot disagree with what a pass
    would find.

    **Three-valued again since enricher 0.12**: `None` is a lane whose directory could not be
    inspected (`lane_presence`). It is not held for routing, since a pass could not read it
    either, and a route names it apart from a lane that is simply missing.

    **Still not the server's three states.** The registry's `/caches` reports `partial` for a
    directory holding something that is not a readable snapshot, because provisioning
    *refuses* to act on that rather than overwriting. `resolve()` gives us present-or-not for
    a directory it can read, so a half-downloaded lane reads as present and then fails in the
    pass. `JMC_SNAPSHOT_ROUTE=registry` is the override for exactly that case, which is why it
    exists.
    """
    return {lane.name: lane_presence(lane)[0] for lane in CACHE_LANES}


def local_lane_releases() -> dict[str, tuple[str | None, bool]]:
    """`(release, release_unreadable)` of each lane this machine holds (RM158).

    The enricher's own `lane_status`. The registry reads its side through its own helper,
    but both call the lane's `CacheLane.release_label`, so the two labels compare when both
    run the same enricher version. A lane not held here is left out rather
    than given `(None, False)`: not held is not "names no release". Read-only; an
    uninspectable directory comes back `unreadable` from upstream and is left out too.
    """
    return {
        status.lane.name: (status.release or None, bool(status.release_unreadable))
        for status in enricher_lane_status()
        if status.state in ("present", "stale")
    }


#: The registry client's proxy surface, as the floor buys it. This layer calls five of the
#: nine (`cache_status`, `derived`, `draft`, `hint_variant`, `hint_variants`); the four other
#: hints are left uncalled on purpose, since a local tool asks the same source with no snapshot
#: lane behind it (the reasons are in `docs/just-dna-format-pending-fixes.md`).
#: **The runtime probe is gone and the roster is not**, which is the distinction `CLAUDE.md`
#: § 2 draws: a fact
#: you cannot generate is guarded by a test, and when the fact goes unconditional the
#: test's subject moves rather than the test being deleted.
#:
#: `proxy_gap()` refused by name while the installed client could not proxy. It cannot
#: refuse any more — the floor is `just-dna-registry>=0.25.2`, and that wheel carries all
#: nine plus the model. Verified against the wheel rather than a checkout, because seven
#: of the nine (`draft` and all six `hint_*`) landed on their client **after** the tree
#: was stamped `0.25.0`: the stamp is 03:45 and `60bab83` is 04:09 the same morning, so a
#: `0.25.0` exists carrying two of the nine and a floor naming it would have asserted a
#: surface it did not pin. `0.25.2` is the first that does.
#:
#:   uv run --isolated --no-project --with 'just-dna-registry==0.25.2' python -c \
#:     "from just_dna_registry.client import RegistryClient as C; \
#:      import just_dna_registry.models.api as api; \
#:      print([n for n in ('cache_status','derived','draft') if not hasattr(C, n)], \
#:            hasattr(api, 'VariantHintReport'))"
#:
#: Run 2026-09-12, verbatim: `[] True`. What keeps that true is
#: `test_the_floor_buys_every_proxy_method_named_here`, which reads this roster
#: against the installed client — so a method retired upstream fails the suite here
#: rather than at a caller's first proxied lookup.
PROXY_METHODS: tuple[str, ...] = (
    "cache_status",
    "derived",
    "draft",
    "hint_variant",
    "hint_variants",
    "hint_citation",
    "hint_gene",
    "hint_trait",
    "hint_old_assembly",
    "hint_eqtl",
)

#: One response model, guarded the same way and for a second reason: this is what the
#: translation layer reads, so its disappearance is a breakage the roster above cannot see.
PROXY_MODEL = "VariantHintReport"


class Route:
    """What was decided, why, and who is expected to answer. Not a pydantic model.

    It crosses no wire: the tools copy its fields into their own response models, which
    is where the field descriptions an agent reads belong. Keeping it a plain object
    stops it becoming a second place those descriptions live.
    """

    __slots__ = ("answered_by", "lanes_needed", "lanes_local", "why", "offline", "target")

    def __init__(
        self,
        *,
        answered_by: AnsweredBy,
        lanes_needed: tuple[str, ...],
        lanes_local: tuple[str, ...],
        why: str,
        offline: bool,
        target: str | None,
    ) -> None:
        self.answered_by = answered_by
        self.lanes_needed = lanes_needed
        self.lanes_local = lanes_local
        self.why = why
        self.offline = offline
        self.target = target

    def as_dict(self) -> dict[str, Any]:
        return {
            "answered_by": self.answered_by,
            "lanes_needed": list(self.lanes_needed),
            "lanes_local": list(self.lanes_local),
            "why": self.why,
            "offline": self.offline,
            "target": self.target,
        }


def route_for(
    tool: str,
    *,
    snapshot_route: SnapshotRoute,
    offline: bool,
    target: str | None,
    presence: Mapping[str, bool | None] | None = None,
) -> Route:
    """Decide where `tool`'s answer should come from, and say why in a sentence.

    **`offline` wins over everything, and it is not a preference.** `JMC_OFFLINE`
    combines with a per-call `offline` by OR before this is called, and a routed call to
    the registry is egress — so an offline run answers locally or reports that the
    question was not put. Sending a "cache-only" lookup over the network would be lying
    about the ceiling, which is the one thing the flag must never be made to do.

    **A lane we do not hold is the only reason to route out under `auto`.** Not
    slowness, not a stale snapshot, not a preference: those are the caller's to judge
    with `snapshot_route`, because this cannot tell a lane that will serve from one that
    resolves and then fails.
    """
    lanes = LANES_FOR.get(tool, ())
    if presence is None:
        presence = local_lane_presence()
    local = tuple(name for name in lanes if presence.get(name))
    missing = tuple(name for name in lanes if not presence.get(name))
    unreadable = tuple(name for name in lanes if name in presence and presence[name] is None)
    unread = (
        f" Of those, {', '.join(unreadable)} could not be inspected here (its directory "
        "is unreadable), which is not the same as absent."
        if unreadable
        else ""
    )

    if not lanes:
        return Route(
            answered_by="unrouted",
            lanes_needed=(),
            lanes_local=(),
            why=(
                f"{tool} reads no snapshot lane — its sources publish none — so it is "
                "online wherever it runs and there was nothing to route."
            ),
            offline=offline,
            target=None,
        )

    if offline:
        return Route(
            answered_by="local",
            lanes_needed=lanes,
            lanes_local=local,
            why=(
                "offline: answered from local snapshots only, because routing to the "
                "registry is egress and the offline ceiling may not be loosened by a "
                "routing decision. "
                + (
                    f"Missing {', '.join(missing)}, so any answer that needed them is "
                    "unchecked rather than absent."
                    + unread
                    if missing
                    else "Every lane it needs is present."
                )
            ),
            offline=True,
            target=None,
        )

    if snapshot_route == "local":
        return Route(
            answered_by="local",
            lanes_needed=lanes,
            lanes_local=local,
            why="JMC_SNAPSHOT_ROUTE=local: never routed out, whatever is missing here.",
            offline=False,
            target=None,
        )

    if snapshot_route == "registry":
        return Route(
            answered_by="registry",
            lanes_needed=lanes,
            lanes_local=local,
            why="JMC_SNAPSHOT_ROUTE=registry: routed out even where a local lane exists.",
            offline=False,
            target=target,
        )

    # auto
    if not missing:
        return Route(
            answered_by="local",
            lanes_needed=lanes,
            lanes_local=local,
            why=f"every lane this needs is on this machine: {', '.join(lanes)}.",
            offline=False,
            target=None,
        )
    return Route(
        answered_by="registry",
        lanes_needed=lanes,
        lanes_local=local,
        why=(
            # "asked", not "answered": `missed_at_registry` keeps this sentence and adds the
            # fall-back, so it must still be true when the registry could not serve it (F195).
            f"missing {', '.join(missing)} on this machine, so the registry's snapshots were "
            "asked rather than fetching."
            + unread
        ),
        offline=False,
        target=target,
    )


def missed_at_registry(route: Route, *, detail: str) -> Route:
    """Re-label a routed answer the proxy could not serve, so the fall-back is visible.

    The proxy answers a lane it lacks with `503 snapshot_unavailable` naming the lane;
    falling through to the live service is the right behaviour and a **silent** fall-back
    is not. Called by the tool, not by `route_for`, because only the tool knows whether
    the retry actually happened.
    """
    return Route(
        answered_by="local_online_after_registry_miss",
        lanes_needed=route.lanes_needed,
        lanes_local=route.lanes_local,
        why=(
            f"{route.why} The registry could not serve it either ({detail}), so this "
            "fell through to the live service: the egress is this machine's and the "
            "answer is not from any snapshot."
        ),
        offline=route.offline,
        target=route.target,
    )


def _labels_only(values: Any, *, snapshots: Any = None) -> list[str]:
    """What was consulted, as LABELS — one vocabulary on both sides of the seam.

    `VariantHint.checked` changed meaning under an unchanged name: before the enricher's
    RM205 it mixed `str(reference)` — an absolute snapshot path — with live-source labels
    like `ensembl-live`; after it, labels only, with the paths in `snapshots`. So this
    reverses the producer's **own** map where there is one, and otherwise keeps the entries
    that are already labels.

    **This filter does not come out when the floor moves to 0.7, and that argument will be
    made.** It reads as belt-and-braces over a floor that appears to cover it, and it is
    not: the split landed *after* `0.7.0` already existed, so `just-dna-enricher>=0.7.0`
    is satisfied by installs on either side of it and **there is no version to raise the
    pin to**. A capability check comes out when its fact goes unconditional, never because
    a floor now appears to guarantee it — `F93` carries the measurement.

    **A bare path on a pre-split enricher is WITHHELD rather than emitted, and nothing is
    lost by that**: there is no map to recover its lane from, inventing one would be a
    vocabulary of ours in a field that is upstream's, and *that a snapshot answered* is
    already said twice over — by `route.answered_by` and by the enricher's own findings.
    What a withheld entry must never become is a filesystem path in a payload.
    """
    by_path = {str(path): label for label, path in dict(snapshots or {}).items()}
    labels: set[str] = set()
    for value in values or ():
        text = str(value)
        if text in by_path:
            labels.add(by_path[text])
        elif "/" not in text and "\\" not in text:
            labels.add(text)
    return sorted(labels)


def cost_from(hint: Any) -> dict[str, Any] | None:
    """Their `HintCost` as a plain mapping, or ``None`` when nothing was proxied.

    **`served_from` holds lane NAMES and never a path**, which is the producer mapping
    our own finding out: `VariantHint.checked` used to carry absolute snapshot paths and
    one finding interpolated one into prose, so a payload that cannot leak a filesystem
    layout is safe by construction rather than by audit. Do not reconstruct paths from it.

    **The enricher then split the field the same way (their RM205, our `S93`)**: `checked`
    is labels only and `snapshots` is the label → path map, *"the one place a path lives in
    the payload, so a host that does not want to publish its layout drops this field"*. So
    the two sides now agree, which is a change of meaning under an unchanged name — see
    `_labels_only`, which reads it on both toolchains.
    """
    cost = getattr(hint, "cost", None)
    if cost is None:
        return None
    return {
        "charged": dict(getattr(cost, "charged", {}) or {}),
        "limit": getattr(cost, "limit", None),
        "waited_seconds": float(getattr(cost, "waited_seconds", 0.0) or 0.0),
        "served_from": list(getattr(cost, "served_from", []) or []),
        "remedy": getattr(cost, "remedy", None),
    }


#: Every `VariantHintReport` field the proxied half of `lookup_variant` reads (registry 0.39;
#: the rsID warning code, history release and merge targets from 0.40), and the one left out
#: with its reason: `variant_fields` reads the most, `cost_from` the charge, and the tool the
#: findings and alterations. `tests/test_routing.py` holds the two to a partition of the model.
VARIANT_HINT_READ: frozenset[str] = frozenset(
    {"rsid", "rsid_state", "rsid_current", "rsid_live_asked", "source", "loci", "rsid_candidates",
     "clin_sig", "populations", "pubmind", "vrs_id", "ambiguous", "cost", "routes", "findings",
     "alterations", "rsid_warning_code", "rsid_source_release", "rsid_history_targets",
     "rsid_replayed"}
)
VARIANT_HINT_LEFT_OUT: dict[str, str] = {
    "rsid_warning": "the same sentence reaches `findings`: the enricher appends the rsID warning "
    "there, and the registry passes its findings through, code included",
}

#: Every `RsidStatus` field the local half of `lookup_variant` reads (RM174), and the one it
#: leaves out: the status's own `rsid` repeats the hint's, which is read instead.
#: `tests/test_routing.py` holds the two to a partition of the enricher's dataclass.
RSID_STATUS_READ: frozenset[str] = frozenset(
    {"state", "current", "live_asked", "warning", "source_release", "history_targets",
     "replayed"}
)
RSID_STATUS_LEFT_OUT: frozenset[str] = frozenset({"rsid"})


def variant_fields(hint: Any, *, proxied: bool) -> dict[str, Any]:
    """One variant answer as our own field names, from either side of the seam.

    **The two shapes are genuinely different and this is why a translation is owed.**
    The registry's models are theirs, not the enricher's: `rsid_status` is flattened into
    `rsid_state` + `rsid_current`, what was consulted arrives as `cost.served_from` rather
    than as `checked`, and `ambiguous` — a `@property` upstream, which does not survive
    serialization — is a real field there. Reading one as the other drops three answers
    silently.

    So this reads whichever is in front of it and returns our names. `proxied` picks the
    shape rather than sniffing for a field, because a sniff would guess wrong on the day
    either side adds the other's spelling.
    """
    if proxied:
        return {
            "rsid": getattr(hint, "rsid", None),
            "rsid_state": getattr(hint, "rsid_state", None),
            "rsid_current": getattr(hint, "rsid_current", None),
            "loci": list(getattr(hint, "loci", []) or []),
            "rsid_candidates": list(getattr(hint, "rsid_candidates", []) or []),
            "clin_sig": list(getattr(hint, "clin_sig", []) or []),
            "populations": list(getattr(hint, "populations", []) or []),
            "pubmind": list(getattr(hint, "pubmind", []) or []),
            "vrs_id": getattr(hint, "vrs_id", None),
            "ambiguous": getattr(hint, "ambiguous", None),
            # Lane names, deliberately — see `cost_from`. The local side reads the
            # enricher's `checked` through `_labels_only`, so both halves speak labels
            # and the `route` beside them says which half answered.
            "checked": _labels_only(
                getattr(getattr(hint, "cost", None), "served_from", []) or []
            ),
            "routes": _remote_routes(getattr(hint, "routes", None)),
            # 0.39: which link supplied the loci, and whether currency was asked live.
            # `rsid_live_asked` is three-valued; null is "no live batch", never false.
            "source": getattr(hint, "source", None),
            "rsid_live_asked": getattr(hint, "rsid_live_asked", None),
            # Enricher 0.14 (RM633), registry 0.44: whether the answer store supplied the id;
            # null (not asked) from an older server.
            "rsid_replayed": getattr(hint, "rsid_replayed", None),
            # Registry 0.40 (its V13 closed): the rest of `RsidStatus`, flattened. The
            # registry sends `[]` targets for an rsID it never checked; with no state there
            # is no answer, so that reads null here, as on the local route.
            "rsid_warning_code": getattr(hint, "rsid_warning_code", None),
            "rsid_source_release": getattr(hint, "rsid_source_release", None),
            "rsid_history_targets": list(getattr(hint, "rsid_history_targets", None) or [])
            if getattr(hint, "rsid_state", None) is not None
            else None,
        }

    status = getattr(hint, "rsid_status", None)
    return {
        "rsid": getattr(hint, "rsid", None),
        "rsid_state": getattr(status, "state", None) if status else None,
        "rsid_current": getattr(status, "current", None) if status else None,
        "loci": list(getattr(hint, "loci", []) or []),
        "rsid_candidates": list(getattr(hint, "rsid_candidates", []) or []),
        "clin_sig": list(getattr(hint, "clin_sig", []) or []),
        "populations": list(getattr(hint, "populations", []) or []),
        "pubmind": list(getattr(hint, "pubmind", []) or []),
        "vrs_id": getattr(hint, "vrs_id", None),
        "ambiguous": getattr(hint, "ambiguous", None),
        "checked": _labels_only(
            getattr(hint, "checked", ()), snapshots=getattr(hint, "snapshots", None)
        ),
        "routes": _remote_routes(getattr(hint, "routes", None)),
        # Enricher 0.12 (RM528, RM529): the same two answers, nested on `rsid_status` here.
        "source": getattr(hint, "source", None),
        "rsid_live_asked": getattr(status, "live_asked", None) if status else None,
        # RM633: whether the answer store supplied this id rather than esummary; null when no
        # live batch completed or the client cannot say, never false.
        "rsid_replayed": getattr(status, "replayed", None) if status else None,
        # RM174: the rest of `RsidStatus`. The warning's sentence already reaches `findings`
        # (the enricher appends it there); its code, the history release and the merge
        # targets did not. `CodedWarning` is a `str` carrying `.code`.
        "rsid_warning_code": getattr(getattr(status, "warning", None), "code", None)
        if status
        else None,
        "rsid_source_release": getattr(status, "source_release", None) if status else None,
        "rsid_history_targets": list(getattr(status, "history_targets", ()) or ())
        if status
        else None,
    }


def _remote_routes(routes: Any) -> dict[str, dict] | None:
    """Lane -> where a remotely read lane came from, from either side of the seam (0.9, RM430).

    Attribution, so never dropped: a lane the answering host does not hold may be read from
    the Hugging Face hub, and its release and revision are then the only record of which
    bytes answered. The enricher hands `RemoteRoute` dataclasses, the registry's `/hint`
    plain dicts; both become dicts. `None` stays `None`: no lane was read remotely.
    """
    if routes is None:
        return None
    return {
        str(lane): dict(how) if isinstance(how, dict) else asdict(how)
        for lane, how in sorted(routes.items())
    }
