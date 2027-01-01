"""Thick or thin: the routing decision, and what a routed answer owes its caller (RM30).

**The network boundary is the one thing this suite may exclude**, so the `RegistryClient`
method is where the double goes — never the decision, never the translation, never the
capture. Everything above the socket is the code under test.

The proxy surface is `just-dna-registry` 0.25.0, which is **not released**: these run
against the editable sibling checkout on `preview-0.7`, and against a PyPI 0.18.2 they
skip by naming the symbol they looked for. That is the honest state and the producer says
the same of their own tests — those routes have never been exercised over a network by
anyone, only through `TestClient`.
"""

from __future__ import annotations

import dataclasses
import inspect
import io
import json
import json as _json
import re
import tarfile
import tempfile
from pathlib import Path
from typing import Any

import just_dna_registry.config as registry_config
import just_dna_registry.models.api as registry_api
import just_dna_registry.services.passes as registry_passes
import pytest
from conftest import offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.caches import LaneStatus as EnricherLaneStatus
from just_dna_enricher.enrich.build_declaration import read_draft_spec
from just_dna_enricher.gwas_draft import READING_FLANK, GwasDraftResult
from just_dna_enricher.identifiers import RsidStatus
from just_dna_enricher.key_compare import lane_compare
from just_dna_enricher.lookup import CitationHint, VariantHint
from just_dna_enricher.remote import RemoteRoute
from just_dna_format.findings import CodedWarning
from just_dna_format.layout import SidecarCollision, sidecar_write_path
from just_dna_format.manifest import PanelProvenance
from just_dna_format.resolution import ResolutionRow
from just_dna_registry import RegistryError
from just_dna_registry.client import RegistryClient, VersionMismatchError
from just_dna_registry.models.api import (
    CacheLaneStatus,
    CacheStatusReport,
    HintCost,
    ProxyLiveLeg,
    SpeciesLinkReport,
    VariantHintBatchResponse,
    VariantHintReport,
)
from just_dna_registry.services import drafting
from just_dna_registry.services.lanes import lane_terms
from just_dna_registry.services.passes import INTERVAL_TOO_LARGE, PassOutcome
from just_dna_registry.specfiles import DERIVED_FILES
from just_dna_registry.version import VersionInfo

from just_module_creator import models, routing
from just_module_creator import routing as r
from just_module_creator.models import VariantLookup
from just_module_creator.settings import Settings
from just_module_creator.tools import proxy, research
from just_module_creator.tools.proxy import (
    _WHOLE_REWRITE,
    _absent_from,
    _displacement_lines,
    _key_columns,
    _unpack,
)


def test_the_floor_buys_every_proxy_method_named_here():
    """The roster that `proxy_gap()` used to read at runtime, read by a test instead.

    `proxy_gap` refused by name while the installed client could not proxy. At a
    `just-dna-registry>=0.25.2` floor it can never refuse, so it went — but the roster
    stays and the guard moves here, which is `CLAUDE.md` § 2's rule that a test's
    subject moves when its fact goes unconditional rather than the test being deleted.
    A method retired upstream now fails the suite rather than a caller's first lookup.

    Floored on the roster, not on the answer: an empty `missing` is the good state, so
    the assertion that must not render vacuous is the enumeration itself.
    """
    assert len(routing.PROXY_METHODS) >= 9, (
        "the proxy roster enumerated almost nothing — this guard would pass vacuously"
    )
    assert "cache_status" in routing.PROXY_METHODS
    missing = [n for n in routing.PROXY_METHODS if not hasattr(RegistryClient, n)]
    assert missing == [], (
        f"the installed just-dna-registry client is missing {missing}: the floor in "
        "pyproject.toml no longer buys the caching-proxy surface this layer calls"
    )
    assert hasattr(registry_api, routing.PROXY_MODEL), (
        f"{routing.PROXY_MODEL} is what the hint translation reads; without it the "
        "roster above can be complete and every routed answer still unreadable"
    )


# --------------------------------------------------------------------------- #
# The decision
# --------------------------------------------------------------------------- #
def test_a_lane_nobody_holds_is_the_only_reason_auto_routes_out():
    """`auto` is per lane, which is the whole point of the switch the owner chose.

    A global mode would make a box holding three of fifteen lanes pick one wrong answer
    for everything — and holding Ensembl and nothing else is the *common* shape, since
    it is the one lane `enrich` cannot work without.
    """
    both = {"ensembl": True, "clinvar": True}
    one = {"ensembl": True, "clinvar": False}
    neither = {"ensembl": False, "clinvar": False}

    # `presence` is passed explicitly so this asserts the DECISION rather than this
    # machine's install: the same logic has to hold on an unprovisioned box.
    assert (
        routing.route_for(
            "lookup_variant",
            snapshot_route="auto",
            offline=False,
            target="test",
            presence=both,
        ).answered_by
        == "local"
    )
    for presence in (one, neither):
        route = routing.route_for(
            "lookup_variant",
            snapshot_route="auto",
            offline=False,
            target="test",
            presence=presence,
        )
        # A missing lane is what makes `auto` reach for the proxy — the only reason,
        # which is why this is not a preference. The second arm here used to assert the
        # fall-back for an install whose client could not proxy; the `>=0.25.2` floor
        # retired that install and the arm went with it.
        assert route.answered_by == "registry"
        # The sentence names what was missing either way, because "routed out" without
        # the reason is the silent fall-back this whole sub-model exists to prevent.
        for lane, held in presence.items():
            if not held:
                assert lane in route.why


def test_offline_outranks_every_route_because_routing_out_is_egress():
    """The ceiling may not be loosened by a routing decision — §2, at a new grain.

    A "cache-only" lookup that quietly went to a registry would be lying about the
    flag, which is the one thing it must never be made to do.
    """
    for wanted in ("auto", "registry", "local"):
        route = routing.route_for(
            "lookup_variant",
            snapshot_route=wanted,  # type: ignore[arg-type]
            offline=True,
            target="test",
            presence={"ensembl": False, "clinvar": False},
        )
        assert route.answered_by == "local"
        assert route.target is None, "an offline run names no instance, because none was asked"
        assert route.offline is True


def test_a_tool_with_no_lane_is_unrouted_rather_than_local():
    """Four states, not two, and the fourth is *there was nothing to decide*.

    HGNC and OLS4 publish no snapshot, so a gene or trait lookup is online on a fully
    provisioned server too. Calling that `local` would claim a snapshot answered it.
    """
    route = routing.route_for(
        "lookup_citation", snapshot_route="auto", offline=False, target="test", presence={}
    )
    assert route.answered_by == "unrouted"
    assert route.lanes_needed == ()
    assert "no snapshot lane" in route.why


def test_the_lane_map_names_only_lanes_the_producer_declares():
    """An explicit map is still a hand-kept one, so it is pinned against `CACHE_LANES`.

    The map cannot be *derived* — `hint_variant` needs Ensembl and ClinVar while
    `hint_gene` reaches HGNC, and no rule relates a tool to a lane — but a typo in it
    would silently make a tool route out forever, since a lane nobody holds is exactly
    the trigger.
    """
    declared = {lane.name for lane in routing.CACHE_LANES}
    for tool, lanes in routing.LANES_FOR.items():
        unknown = set(lanes) - declared
        assert not unknown, f"{tool} names lanes no producer declares: {sorted(unknown)}"


def test_local_presence_is_read_from_the_producers_own_resolver():
    """Not a directory walk of ours: `lane.resolve()` is what the pass itself calls.

    A second implementation of "is this snapshot here" would disagree with the pass on
    exactly the cases that matter — a lane pointed at by an env var, a lane whose
    release file is unreadable.
    """
    presence = routing.local_lane_presence()
    assert len(routing.CACHE_LANES) >= 10, (
        "the producer's lane registry enumerated almost nothing — the set equality "
        "below would then hold over two empty sets and measure nothing"
    )
    assert set(presence) == {lane.name for lane in routing.CACHE_LANES}
    assert all(v is None or isinstance(v, bool) for v in presence.values())


@pytest.fixture
def unreadable_clinvar_lane(tmp_path, monkeypatch):
    """The clinvar lane pointed at a directory nobody may read, as the liaison's chmod-000
    probe found it (2026-12-20): enricher 0.12's resolver raises `LaneInspectionError` there."""
    locked = tmp_path / "locked"
    (locked / "clinvar").mkdir(parents=True)
    locked.chmod(0)
    monkeypatch.setenv("JUST_DNA_CLINVAR_CACHE", str(locked / "clinvar"))
    yield locked
    locked.chmod(0o755)


def test_an_unreadable_lane_is_unknown_with_upstreams_reason_never_absent(unreadable_clinvar_lane):
    """0.11 answered such a lane "absent"; 0.12 raises, which took every routed tool down.
    Neither absent nor present is true of it, so it is null, with upstream's sentence."""
    clinvar = next(lane for lane in routing.CACHE_LANES if lane.name == "clinvar")
    held, reason = routing.lane_presence(clinvar)
    assert held is None
    assert reason is not None and "could not inspect" in reason and "clinvar" in reason
    presence = routing.local_lane_presence()
    assert presence["clinvar"] is None, "the map says unknown too, never False"


def test_a_route_names_an_unreadable_lane_apart_from_a_missing_one(unreadable_clinvar_lane):
    """Not held for routing (a pass could not read it either), so `auto` asks the registry,
    and the reason says the lane is unreadable rather than absent."""
    assert "clinvar" in routing.LANES_FOR["lookup_variant"], "the instrument: it reads clinvar"
    route = routing.route_for(
        "lookup_variant", snapshot_route="auto", offline=False, target="test"
    )
    assert "clinvar" not in route.lanes_local
    assert route.answered_by == "registry"
    assert "clinvar could not be inspected here" in route.why
    offline = routing.route_for(
        "lookup_variant", snapshot_route="auto", offline=True, target="test"
    )
    assert "clinvar could not be inspected here" in offline.why


def test_the_lane_rows_carry_an_unreadable_lane_as_null_with_its_reason(unreadable_clinvar_lane):
    """`cache_status`'s rows: the lane is listed, `local` null and the reason given, where the
    0.12 resolver's error used to escape and fail the whole tool."""
    rows = {row.lane: row for row in proxy._lane_rows("test", None)}
    assert rows["clinvar"].local is None
    assert rows["clinvar"].local_reason and "could not inspect" in rows["clinvar"].local_reason
    readable = [row for row in rows.values() if row.local is not None]
    assert readable, "the other lanes are still answered"
    assert all(row.local_reason is None for row in readable)


def test_the_miss_relabel_keeps_the_original_reason_and_adds_the_fall_back():
    """A proxy miss falls through to the live service, and that must be *visible*.

    The values may be identical and the egress is ours, which is a different answer
    from "this came off a snapshot" however equal the cells.
    """
    route = routing.route_for(
        "lookup_variant",
        snapshot_route="auto",
        offline=False,
        target="test",
        presence={"ensembl": False, "clinvar": True},
    )
    relabelled = routing.missed_at_registry(route, detail="503 snapshot_unavailable: ensembl")
    assert relabelled.answered_by == "local_online_after_registry_miss"
    assert route.why in relabelled.why, "the original decision survives the relabel"
    assert "503" in relabelled.why
    assert relabelled.lanes_needed == route.lanes_needed


# --------------------------------------------------------------------------- #
# registry_caches
# --------------------------------------------------------------------------- #
async def test_registry_caches_reports_every_lane_and_requires_a_target(make_client):
    """It walks `CACHE_LANES`, not the instance's list, so an unknown lane reads *null*.

    `remote=None` is *not asked*; `remote="absent"` is a deployment that answered and
    does not hold it. Folding those together would tell an operator to provision a lane
    nobody has ever asked about.
    """
    async with make_client(offline_settings()) as client:
        result = await client.call_tool("registry_caches", {"target": "test"})
    report = result.data

    assert {row.lane for row in report.lanes} == {lane.name for lane in routing.CACHE_LANES}
    assert report.local_count == sum(1 for row in report.lanes if row.local)
    # Offline settings never reach an instance, so the far side is unasked rather than
    # empty — and a null count is the honest shape for that.
    assert report.remote_count is None
    assert all(row.remote is None for row in report.lanes)
    assert report.snapshot_route in ("auto", "local", "registry")
    # And the REASON is the ceiling rather than the client. This assertion is what the
    # three above were missing: until registry 0.25.2 reached PyPI, `proxy_gap()`
    # refused before the instance was ever asked, so the nulls above held by accident
    # and the tool made a live `cache_status` call the moment the capability arrived.
    assert "offline" in report.note.lower(), (
        "the null far side must be explained by the offline ceiling, not left to a "
        "missing client method — see the note in registry_caches"
    )


async def test_a_lane_this_machine_cannot_read_is_not_counted_as_absent(monkeypatch, make_client):
    """F320's second half: `local: null` (a lane whose files could not be read) left the count
    reading "holds 18 of 20", as if both missing lanes were absent."""
    unreadable = routing.CACHE_LANES[0].name

    def _presence(lane):
        if lane.name == unreadable:
            return None, "[Errno 13] Permission denied"
        return True, None

    monkeypatch.setattr(routing, "lane_presence", _presence)
    async with make_client(offline_settings()) as client:
        report = (await client.call_tool("registry_caches", {"target": "test"})).data
    total = len(routing.CACHE_LANES)
    assert report.local_count == total - 1
    assert f"holds {total - 1} of {total} lanes (1 more cannot be told here" in report.note
    assert unreadable in report.note


async def test_the_offline_ceiling_outranks_the_proxy_on_every_route_that_leaves(
    make_client, tmp_path
):
    """`JMC_OFFLINE` is a ceiling over the proxy too, and it was not until 0.35.0.

    All three proxy tools gated on `proxy_gap()` alone. That held the ceiling only
    while the installed client *could not* proxy — so adopting registry 0.25.2 turned
    a read and two writes into live requests under a flag that forbids egress. The
    reads answer locally and say why; the two writes refuse, because there is no local
    answer to give.
    """
    spec_dir = tmp_path / "spec"
    spec_dir.mkdir()
    async with make_client(offline_settings()) as client:
        caches = (await client.call_tool("registry_caches", {"target": "test"})).data
        assert caches.remote_count is None, "asking an instance is egress"

        for tool, args in (
            ("remote_derive", {"spec_dir": str(spec_dir), "namespace": "n", "name": "m"}),
            ("remote_draft", {"spec_dir": str(spec_dir), "source": "clinvar"}),
        ):
            with pytest.raises(ToolError) as caught:
                await client.call_tool(tool, {**args, "target": "test"})
            message = str(caught.value)
            assert "JMC_OFFLINE" in message, tool
            assert "egress" in message, tool
            # A refusal that routes somewhere is the house style: never a bare no.
            assert "registry_caches" in message, tool


async def test_registry_caches_says_what_neither_side_holds(make_client):
    """`unreachable` is the field to read first, and it is an intersection of absences.

    A lane neither side holds is the one case where no route exists, so a tool needing
    it fetches live or reports the question as unasked — which is a different sentence
    from either "this machine is unprovisioned" or "the registry is".
    """
    async with make_client(offline_settings()) as client:
        result = await client.call_tool("registry_caches", {"target": "test"})
    report = result.data
    # Nothing was asked of the instance here, so nothing can be known to be held by
    # neither — the field withholds rather than accusing both sides.
    assert report.unreachable == []


async def test_registry_caches_reports_0_32s_sizes_and_live_legs(make_client, monkeypatch):
    """Registry 0.32's cache answer: each lane's size and what provisioning it costs, and the
    proxy's operator-gated live legs. Built from upstream's own models, so a field rename there
    fails here rather than reading as null."""

    lane = routing.CACHE_LANES[0].name
    report = CacheStatusReport(
        enricher_available=True,
        declared_use="research",
        lanes=[
            CacheLaneStatus(
                name=lane,
                serves="test",
                state="present",
                route="local",
                approx_mb=120,
                provision_lanes=[lane],
                provision_mb=120,
            )
        ],
        proxy_live_legs=[
            ProxyLiveLeg(upstream="gnomad", open=False, setting="REGISTRY_GNOMAD_LIVE")
        ],
    )

    class _Status:
        def cache_status(self):
            return report

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Status())
    async with make_client(routed_settings()) as client:
        found = (await client.call_tool("registry_caches", {"target": "test"})).data
    row = next(r for r in found.lanes if r.lane == lane)
    assert (row.approx_mb, row.provision_lanes, row.provision_mb) == (120, [lane], 120)
    assert found.proxy_live_legs and found.proxy_live_legs[0]["upstream"] == "gnomad"
    assert found.proxy_live_legs[0]["open"] is False


async def test_registry_caches_says_what_a_held_lanes_reason_is_about(make_client, monkeypatch):
    """F240: upstream's `route_reason` says why nobody can pull a lane, and a held lane carries
    one (the polygon holds pharmvar, refused by its licence). The row carries the lane's
    `route` beside it, and the description no longer calls it why the instance lacks it."""
    held, missing = routing.CACHE_LANES[0].name, routing.CACHE_LANES[1].name
    reason = "refused: the licence is personal and non-transferable"
    report = registry_api.CacheStatusReport(
        enricher_available=True,
        declared_use="research",
        lanes=[
            registry_api.CacheLaneStatus(
                name=held, serves="test", state="present", route="none", route_reason=reason
            ),
            registry_api.CacheLaneStatus(
                name=missing, serves="test", state="absent", route="pullable"
            ),
        ],
    )

    class _Status:
        def cache_status(self):
            return report

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Status())
    async with make_client(routed_settings()) as client:
        found = (await client.call_tool("registry_caches", {"target": "test"})).data
    rows = {r.lane: r for r in found.lanes}
    assert (rows[held].remote, rows[held].remote_route, rows[held].remote_reason) == (
        "present",
        "none",
        reason,
    )
    assert (rows[missing].remote, rows[missing].remote_route) == ("absent", "pullable")
    assert rows[missing].remote_reason is None
    description = models.LaneStatus.model_fields["remote_reason"].description or ""
    assert "remote: present" in description and "lacks it" not in description


async def test_registry_caches_carries_a_remote_unreadable_lane(make_client, monkeypatch):
    """Registry 0.39 (E1): a lane the instance could not inspect is `state: unreadable` with
    `unreadable_reason`, instead of stopping its boot. The row says `unreadable` with that reason,
    counts as not held there, and so is listed in `unreachable` when this machine lacks it too."""
    lane = next(lane for lane in routing.CACHE_LANES if not routing.lane_presence(lane)[0]).name
    why = "Permission denied: grant the service user read access to the lane's directory"
    report = registry_api.CacheStatusReport(
        enricher_available=True,
        declared_use="research",
        lanes=[
            registry_api.CacheLaneStatus(
                name=lane, serves="test", state="unreadable", route="pullable",
                unreadable_reason=why,
            )
        ],
    )

    class _Status:
        def cache_status(self):
            return report

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Status())
    async with make_client(routed_settings()) as client:
        found = (await client.call_tool("registry_caches", {"target": "test"})).data
    row = next(r for r in found.lanes if r.lane == lane)
    assert (row.remote, row.remote_reason) == ("unreadable", why)
    assert found.remote_count == 0
    assert lane in found.unreachable
    description = models.LaneStatus.model_fields["remote"].description or ""
    assert "unreadable" in description


async def test_registry_caches_counts_a_stale_remote_lane_as_held(make_client, monkeypatch):
    """Registry 0.40 (its note's §1): `state: stale` is a lane on disk and answering, built over
    a parent that moved since. "Treat it as held": counted in `remote_count`, never listed in
    `unreachable`, which would send an operator to pull a lane the instance has. The 0.39 client
    types `state` as a plain string, so an installed release meets it as soon as an instance
    serves 0.40. Its `stale_reason` (0.40, read from the 0.41 client on) is the row's
    `remote_reason`: the sentence below is the shape of the enricher's MITOMAP increment's."""
    lane = next(lane for lane in routing.CACHE_LANES if not routing.lane_presence(lane)[0]).name
    why = (
        "the clinvar parent has moved since this increment was built (pinned 2026-12-01, "
        "now 2026-12-08); rebuild it with `just-dna-enricher mitomap miss`"
    )
    report = registry_api.CacheStatusReport(
        enricher_available=True,
        declared_use="research",
        lanes=[
            registry_api.CacheLaneStatus(
                name=lane,
                serves="test",
                state="stale",
                route="local",
                stale_reason=why,
                route_reason="nothing publishes it",
            )
        ],
    )

    class _Status:
        def cache_status(self):
            return report

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Status())
    async with make_client(routed_settings()) as client:
        found = (await client.call_tool("registry_caches", {"target": "test"})).data
    row = next(r for r in found.lanes if r.lane == lane)
    assert row.remote == "stale" and row.local is False
    assert row.remote_reason == why
    assert found.remote_count == 1
    assert lane not in found.unreachable
    description = models.LaneStatus.model_fields["remote"].description or ""
    assert "stale" in description
    assert "stale_reason" in (models.LaneStatus.model_fields["remote_reason"].description or "")


async def test_registry_caches_says_which_release_each_side_holds(make_client, monkeypatch):
    """RM158, from october against the polygon on 2026-12-22: strchive v2.29.1 here and
    v2.28.0 there, clinvar 2026-12-08 on both, and acmg present on both naming no release.
    Each row carries both labels; the match is true or false only when both name one, and
    the report lists the lanes that differ. The pharmvar row here is synthetic (an
    unparseable local `release.json`), and ipd_imgt_hla is absent there as measured."""
    here = {
        "strchive": ("strchive_v2.29.1", False),
        "clinvar": ("clinvar_2026-12-08", False),
        "acmg": (None, False),
        "pharmvar": (None, True),
    }
    report = registry_api.CacheStatusReport(
        enricher_available=True,
        declared_use="research",
        lanes=[
            registry_api.CacheLaneStatus(
                name=name, serves="test", state="present", route="pullable", release=release
            )
            for name, release in [
                ("strchive", "strchive_v2.28.0"),
                ("clinvar", "clinvar_2026-12-08"),
                ("acmg", None),
                ("pharmvar", "pharmvar_snapshot_1fa9908b2626"),
            ]
        ]
        + [
            registry_api.CacheLaneStatus(
                name="ipd_imgt_hla", serves="test", state="absent", route="pullable"
            )
        ],
    )

    class _Status:
        def cache_status(self):
            return report

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Status())
    monkeypatch.setattr(routing, "local_lane_releases", lambda: here)
    async with make_client(routed_settings()) as client:
        found = (await client.call_tool("registry_caches", {"target": "test"})).data
    rows = {r.lane: r for r in found.lanes}
    assert (rows["strchive"].local_release, rows["strchive"].remote_release) == (
        "strchive_v2.29.1", "strchive_v2.28.0"
    )
    assert rows["strchive"].release_labels_match is False
    assert rows["clinvar"].release_labels_match is True
    assert rows["acmg"].release_labels_match is None, "neither names one: unknown, never a match"
    assert rows["pharmvar"].local_release_unreadable is True
    assert rows["pharmvar"].release_labels_match is None
    assert rows["strchive"].remote_release_unreadable is False
    not_held = next(r for r in found.lanes if r.lane not in here)
    assert (not_held.local_release, not_held.local_release_unreadable) == (None, None)
    assert found.release_differs == ["strchive"]
    assert "strchive" in found.note
    # The instance sends `release_unreadable: false` for a lane it does not hold; that is
    # a question nobody asked there, so null (an auditor's finding).
    assert rows["ipd_imgt_hla"].remote == "absent"
    assert rows["ipd_imgt_hla"].remote_release_unreadable is None


async def test_registry_caches_compares_no_release_when_the_instance_was_not_asked(
    make_client, monkeypatch
):
    """An unreachable instance compared nothing, so `release_differs` is null, never the
    empty list that reads as "both sides agree" (an auditor's finding on RM158)."""

    class _Down:
        def cache_status(self):
            raise RuntimeError("503 down")

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Down())
    monkeypatch.setattr(routing, "local_lane_releases", lambda: {"clinvar": ("c", False)})
    async with make_client(routed_settings()) as client:
        found = (await client.call_tool("registry_caches", {"target": "test"})).data
    assert found.remote_count is None, "the instrument: the instance was not asked"
    assert found.release_differs is None
    assert next(r for r in found.lanes if r.lane == "clinvar").local_release == "c"


def test_local_lane_releases_reads_held_snapshots_only(monkeypatch):
    """`local_lane_releases` keeps a present or stale lane's label (null for an empty one)
    and leaves out a lane with no snapshot here, so not held never reads as "names none"."""

    lanes = {lane.name: lane for lane in routing.CACHE_LANES}
    where = Path("/nonexistent")
    statuses = [
        EnricherLaneStatus(lanes["clinvar"], "present", where, release="clinvar_2026-12-08"),
        EnricherLaneStatus(lanes["mitomap_miss"], "stale", where, release="mitomap_x"),
        EnricherLaneStatus(lanes["acmg"], "present", where, release=None),
        EnricherLaneStatus(lanes["pharmvar"], "present", where, release_unreadable=True),
        EnricherLaneStatus(lanes["ensembl"], "absent", where),
        EnricherLaneStatus(lanes["civic"], "occupied", where),
        EnricherLaneStatus(lanes["mane"], "unreadable", where, unreadable_reason="EACCES"),
    ]
    monkeypatch.setattr(routing, "enricher_lane_status", lambda: statuses)
    assert routing.local_lane_releases() == {
        "clinvar": ("clinvar_2026-12-08", False),
        "mitomap_miss": ("mitomap_x", False),
        "acmg": (None, False),
        "pharmvar": (None, True),
    }


# --------------------------------------------------------------------------- #
# remote_derive: the capture, and the decision list
# --------------------------------------------------------------------------- #
def _archive(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


_RESOLUTION_HEADER = (
    "variant_key,locus_index,rsid,chrom,start,ref,alt,genome_build,status,source,fetched_at\n"
)


def _resolution(rows: list[tuple[str, str, str]]) -> bytes:
    """A minimal real `resolution.csv`. Real rsIDs — `rs4988235` is the lactase one."""
    out = io.StringIO()
    out.write(_RESOLUTION_HEADER)
    for key, rsid, source in rows:
        out.write(f"{key},0,{rsid},2,135851076,G,A,GRCh38,resolved,{source},2026-09-11T00:00:00Z\n")
    return out.getvalue().encode()


def test_a_displaced_row_is_a_decision_line_and_names_a_hand_curated_one():
    """The core of the capture rule: what the incoming tree drops is put in front of you.

    **Not a defect report.** A row missing from the new tree is either the source
    withdrawing an answer or the remote run being unable to ask, and only the author
    tells those apart. A `source="manual"` row is called out because nothing will
    re-derive one.
    """

    with tempfile.TemporaryDirectory() as raw:
        spec_dir = Path(raw)
        (spec_dir / "resolution.csv").write_bytes(
            _resolution(
                [
                    ("2-135851076-G-A", "rs4988235", "ensembl"),
                    ("1-11796321-G-A", "rs1801133", "manual"),
                ]
            )
        )
        incoming = {"resolution.csv": _resolution([("2-135851076-G-A", "rs4988235", "ensembl")])}
        lines, displaced = _displacement_lines(spec_dir, incoming)

    assert displaced and displaced[0].name == "resolution.csv"
    assert len(lines) == 1, lines
    assert "1-11796321-G-A" in lines[0]
    assert 'source="manual"' in lines[0], "a hand-curated row must be marked as one"


def test_a_row_the_new_tree_still_carries_produces_no_line():
    """Because the server gap-fills: the ordinary round trip reports nothing.

    The uploaded spec carries the existing sidecars and `enrich_spec` merges, so a
    hand-curated row normally travels up and comes back. A decision list that fired on
    every run would be noise that hides the real lines — the tautology-zero rule.
    """

    rows = [("2-135851076-G-A", "rs4988235", "ensembl"), ("1-11796321-G-A", "rs1801133", "manual")]
    with tempfile.TemporaryDirectory() as raw:
        spec_dir = Path(raw)
        (spec_dir / "resolution.csv").write_bytes(_resolution(rows))
        lines, displaced = _displacement_lines(spec_dir, {"resolution.csv": _resolution(rows)})

    assert displaced, "the file is still displaced — it is being replaced"
    assert lines == [], "nothing left the table, so there is nothing to decide"


def test_the_concordance_pair_is_not_diffed_and_says_why():
    """Their producer rewrites both whole, so every row would read as withdrawn.

    Skipping the diff is the same reasoning `refresh_sidecar` refuses them on, and
    stating it is what stops the skip looking like an oversight.
    """

    header = "variant_key,genotype,authority_concordance,authored_position\n"
    with tempfile.TemporaryDirectory() as raw:
        spec_dir = Path(raw)
        for name in _WHOLE_REWRITE:
            (spec_dir / name).write_text(header + "2-135851076-G-A,A/A,discordant,matches_some\n")
        lines, displaced = _displacement_lines(
            spec_dir, {name: header.encode() for name in _WHOLE_REWRITE}
        )

    assert len(displaced) == len(_WHOLE_REWRITE)
    assert len(lines) == len(_WHOLE_REWRITE)
    for line in lines:
        assert "rewrites both concordance tables on every run" in line
        assert "Nothing to decide" in line


def test_the_archive_reader_takes_only_recognised_sidecars_by_basename():
    """A third party's bytes: a traversing member name must not reach the spec directory.

    Members are taken by basename and only where the name is a recognised derived file,
    so `derived/../../../etc/passwd` contributes nothing rather than escaping.
    """

    archive = _archive(
        {
            "derived/resolution.csv": _resolution([("2-135851076-G-A", "rs4988235", "ensembl")]),
            "derived/../../evil.csv": b"nope",
            "derived/not_a_spec_file.csv": b"nope",
            "check.json": b"{}",
            "WHERE-THIS-CAME-FROM.md": b"# note",
        }
    )
    tables, extras, absent = _unpack(archive)

    assert set(tables) == {"resolution.csv"}
    assert "check.json" in extras and "WHERE-THIS-CAME-FROM.md" in extras
    assert not any("evil" in name for name in tables)
    # `{}` is a report that does not say, which is not the same fact as a clean run.
    assert absent is None


def test_what_the_run_did_not_produce_is_read_and_kept_three_valued():
    """A table missing from the archive is not a table with nothing in it.

    Upstream's own note: `files_absent` means *"not produced here"*, never *"this module
    has none"* — a gated source whose credential the deployment lacks writes nothing and
    records no reason at all, so the absence has two readings and the archive cannot tell
    them apart. What it can do is enumerate, and what we must not do is flatten the three
    states: a report that lists nothing is a clean run, and **no report at all is a
    question that could not be put**.
    """

    archive = _archive(
        {
            "derived/resolution.csv": _resolution([("2-135851076-G-A", "rs4988235", "ensembl")]),
            "check.json": b'{"files_absent": ["expression_effects.csv", "frequencies.csv"]}',
        }
    )
    _, _, absent = _unpack(archive)
    assert absent == ["expression_effects.csv", "frequencies.csv"]

    clean = _archive({"check.json": b'{"files_absent": []}'})
    assert _unpack(clean)[2] == [], "a report that lists nothing is a clean run"

    # A third party's bytes: every malformed shape answers "it did not say" rather than
    # raising or being read as an empty list.
    for payload in (b"not json at all", b"[1, 2]", b'{"files_absent": "frequencies.csv"}'):
        assert _absent_from(payload) is None, payload


async def test_a_table_the_run_could_not_produce_reaches_the_caller_as_a_question(
    monkeypatch, make_client, tmp_path
):
    """And the sentence names both readings, because upstream deliberately names neither.

    The pass may be gated on a credential this deployment lacks, or the snapshot may be
    missing — `registry_caches` answers the second and nothing answers the first, so the
    honest output is the enumerable fact plus what it does not settle.
    """

    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    archive = _archive(
        {
            "derived/resolution.csv": _resolution([("2-135851076-G-A", "rs4988235", "ensembl")]),
            "check.json": b'{"files_absent": ["expression_effects.csv"]}',
        }
    )

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())

    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        result = await client.call_tool(
            "remote_derive",
            {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_lactose"},
        )
    report = result.data

    assert report.not_produced == ["expression_effects.csv"]
    assert "not_produced" in report.next_step
    assert "registry_caches" in report.next_step
    assert report.decisions == [], "a file nobody produced is not a row decision"


_LICENSING_HEADER = "source,layer,license,fetched_at\n"


def _licensing(rows: list[tuple[str, str]]) -> bytes:
    """A minimal real `licensing.csv` — the keyed columns are `(source, layer)`."""
    body = "".join(f"{source},{layer},CC0-1.0,2026-09-11T00:00:00Z\n" for source, layer in rows)
    return (_LICENSING_HEADER + body).encode()


def test_an_incoming_table_lands_on_the_spelling_the_author_already_has(tmp_path: Path):
    """`sources.csv` on disk and `licensing.csv` in the archive is ONE table, not two.

    The install and the displacement diff ask upstream's `sidecar_write_path` with the
    archive's filename. Before format's RM224 (our F93, their S96) that answer did not follow
    the file on disk when asked by `licensing.csv`, and `proxy` carried a filename-to-key shim;
    every install our floor allows normalises both spellings, so the shim came out. This pins
    the behaviour the install now leans on, for either name asked and either name on disk.
    """
    for on_disk in ("sources.csv", "licensing.csv"):
        spec_dir = tmp_path / on_disk.removesuffix(".csv")
        spec_dir.mkdir()
        (spec_dir / on_disk).write_bytes(_licensing([("ensembl", "resolution")]))
        for asked in ("sources.csv", "licensing.csv"):
            assert sidecar_write_path(spec_dir, asked).name == on_disk, (on_disk, asked)

    empty = tmp_path / "empty"
    empty.mkdir()
    # The preferred spelling, whichever name is asked (positive anchor for the loop above).
    assert {sidecar_write_path(empty, n).name for n in ("sources.csv", "licensing.csv")} == {
        "licensing.csv"
    }


def test_a_displaced_deprecated_spelling_still_produces_its_decision_lines():
    """The diff has to find the file too, not only the write.

    Looking for `licensing.csv` over a spec carrying `sources.csv` finds nothing, reports
    no displacement and captures nothing — so the author's rows would be replaced with no
    line naming what left. Same translation, and this is the half that fails silently.
    """

    with tempfile.TemporaryDirectory() as raw:
        spec_dir = Path(raw)
        (spec_dir / "sources.csv").write_bytes(
            _licensing([("ensembl", "resolution"), ("clinvar", "clinical_assertions")])
        )
        lines, displaced = _displacement_lines(
            spec_dir, {"licensing.csv": _licensing([("ensembl", "resolution")])}
        )

    assert [path.name for path in displaced] == ["sources.csv"]
    assert len(lines) == 1, lines
    assert "clinvar" in lines[0] and "sources.csv" in lines[0]


def test_a_spec_carrying_both_spellings_is_refused_rather_than_chosen_between():
    """Two copies of one table are two claims, and neither can be preferred.

    Upstream raises `SidecarCollision` for exactly that reason; the refusal is passed
    through because there is no correct silent behaviour available to us either.
    """

    with tempfile.TemporaryDirectory() as raw:
        spec_dir = Path(raw)
        rows = _licensing([("ensembl", "resolution")])
        (spec_dir / "sources.csv").write_bytes(rows)
        (spec_dir / "licensing.csv").write_bytes(rows)
        with pytest.raises(SidecarCollision):
            _displacement_lines(spec_dir, {"licensing.csv": rows})


async def test_remote_derive_writes_over_the_deprecated_spelling_not_beside_it(
    monkeypatch, make_client, tmp_path
):
    """Asserted through the tool, because the write is the thing that leaves two files.

    The capture lands under the workspace rather than the developer's cache, and the
    installed name is the author's spelling — a module that arrived carrying
    `sources.csv` goes on carrying exactly one table.
    """

    spec_dir = tmp_path / "module"
    spec_dir.mkdir()
    (spec_dir / "module_spec.yaml").write_text("module:\n  name: x\n")
    (spec_dir / "sources.csv").write_bytes(_licensing([("ensembl", "resolution")]))

    incoming = _licensing([("ensembl", "resolution"), ("clinvar", "clinical_assertions")])
    archive = _archive({"derived/licensing.csv": incoming})

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())

    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        result = await client.call_tool(
            "remote_derive",
            {
                "spec_dir": str(spec_dir),
                "namespace": "test-sheep",
                "name": "test_lactose",
                "dry_run": False,
            },
        )
    report = result.data

    assert report.installed == ["sources.csv"]
    assert not (spec_dir / "licensing.csv").exists(), "two spellings is an error, not a merge"
    assert (spec_dir / "sources.csv").read_bytes() == incoming
    assert report.capture_dir is not None, "the displaced file must have been captured first"


async def test_a_busy_registry_reads_as_busy_through_remote_derive(
    monkeypatch, make_client, tmp_path
):
    """A memory-busy 503 is not the missing snapshot the route's own 503 advice names."""

    spec_dir = tmp_path / "module"
    spec_dir.mkdir()
    (spec_dir / "module_spec.yaml").write_text("module:\n  name: x\n")

    class _Busy:
        def derived(self, *_a, **_k):
            raise RegistryError(
                503, {"error": "spec_memory_busy"}, headers={"Retry-After": "30"}
            )

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Busy())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        with pytest.raises(ToolError) as refused:
            await client.call_tool(
                "remote_derive",
                {"spec_dir": str(spec_dir), "namespace": "test-sheep", "name": "test_x"},
            )
    text = str(refused.value)
    assert "spec_memory_busy" in text and "after about 30s" in text
    assert "lacks that snapshot" not in text


async def test_remote_derive_refuses_with_the_release_name_when_it_cannot_proxy(
    make_client,
):
    """And when it CAN, it is still a registered tool rather than a hidden one.

    A hidden tool answers a call by name with "Unknown tool", which teaches the caller
    nothing — the dead end the tier axis cost four times over.
    """
    async with make_client(offline_settings()) as client:
        names = {t.name for t in await client.list_tools()}
    assert {"registry_caches", "remote_derive"} <= names


def test_the_key_columns_come_from_the_producers_generated_map():
    """`hints.key_fields` reads the model's own `_KEY_FIELDS`, so it cannot name a
    retired column — which is what `modifier_cn` cost for a whole minor.

    Asserted against the live model rather than against a tuple of ours: a guard that
    compared our copy with our copy would measure nothing.
    """

    columns = _key_columns("resolution.csv")
    assert columns, "resolution.csv declares a key and this found none"
    for column in columns:
        assert column in ResolutionRow.model_fields, (
            f"the generated key names {column!r}, which is not a live field on the model"
        )


def test_settings_default_to_auto_and_the_polygon():
    """Both defaults are decisions, so both are pinned.

    `auto` because per-lane is the real world; the polygon because prod and polygon
    resolve to the same IP and share gnomAD's single unbuyable allowance, so spending
    the rehearsal box's ledger is the courteous default.
    """
    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert settings.snapshot_route == "auto"
    assert settings.proxy_target == "test"


def test_the_snapshot_route_is_not_the_stdio_transport():
    """Two settings, two unrelated questions, and the names must not blur.

    `transport` is stdio-versus-http. Reusing that word for thick-versus-thin would
    have made one env var change the other's meaning in a reader's head.
    """
    settings = Settings(_env_file=None)  # type: ignore[call-arg]
    assert settings.transport == "stdio"
    assert settings.snapshot_route != settings.transport


def test_the_registry_hint_models_are_theirs_so_a_translation_is_owed():
    """Measured, because it is the reason a translation layer exists at all.

    Their `VariantHintReport` flattens `rsid_status` into `rsid_state`/`rsid_current`,
    reports what was consulted under `cost.served_from` rather than as `checked`, and
    promotes `ambiguous` — a `@property` upstream, which does not survive serialization
    — to a real field. Reading their model as the enricher's would drop three answers.
    """

    fields = set(VariantHintReport.model_fields)
    assert "rsid_status" not in fields, "if this reappears, the flattening was reverted"
    assert {"rsid_state", "cost"} <= fields


def _live_fields(shape: Any) -> set[str]:
    """Declared field names off a pydantic model or a dataclass, whichever this is."""

    model_fields = getattr(shape, "model_fields", None)
    if model_fields is not None:
        return set(model_fields)
    if dataclasses.is_dataclass(shape):
        return {f.name for f in dataclasses.fields(shape)}
    raise AssertionError(f"{shape!r} is neither a pydantic model nor a dataclass")


def test_every_upstream_field_this_layer_reads_by_name_still_exists():
    """One guard over **every** shape the translation reads, not the one that prompted it.

    The reads are `getattr(obj, "name", default)` throughout, which is right at a version
    boundary and silent at a rename: a renamed field returns the default forever and the
    tool keeps answering, about nothing. That is the failure mode with no symptom — worse
    than a loud one, because the values look like answers.

    **The list is hand-kept on purpose and that is the point of putting it in a test.**
    It cannot be generated: our field names are ours, and the mapping from theirs to ours
    is the thing under test. So a rename upstream fails here naming the symbol, instead of
    surfacing as a null in somebody's module. Prompted by the registry finding the same
    gap on their side, 2026-09-11 — their parity guard covered one hint shape of four.
    """

    reads: list[tuple[Any, set[str]]] = [
        # routing.variant_fields, local branch — plus `snapshots`, which is READ to reverse
        # the label map and never serialized (see the no-path guard below).
        (
            VariantHint,
            {
                "rsid",
                "rsid_status",
                "loci",
                "rsid_candidates",
                "clin_sig",
                "populations",
                "pubmind",
                "vrs_id",
                "checked",
                "snapshots",
                "routes",
                "findings",
                "alterations",
            },
        ),
        (
            RsidStatus,
            {
                "state",
                "current",
                "live_asked",
                "warning",
                "source_release",
                "history_targets",
                "replayed",
            },
        ),
        # tools/research.py::lookup_citation — twelve names, and a rename in any of them
        # nulls a field an author reads as "the source does not say".
        (
            CitationHint,
            {
                "pmid",
                "doi",
                "pmid_exists",
                "doi_exists",
                "registry_doi",
                "pmcid",
                "open_access",
                "abstract_available",
                "title",
                "journal",
                "year",
                "first_author",
                "findings",
                "alterations",
            },
        ),
    ]

    # Unconditional since the `>=0.25.2` floor: these models are what the translation
    # layer reads, and the floor now buys them. It used to be guarded on `proxy_gap()`,
    # which meant the proxied half of this roster went unchecked on a PyPI install.
    reads += [
        # routing.variant_fields, proxied branch
        (
            VariantHintReport,
            {
                "rsid",
                "rsid_state",
                "rsid_current",
                "loci",
                "rsid_candidates",
                "clin_sig",
                "populations",
                "pubmind",
                "vrs_id",
                "ambiguous",
                "cost",
                "routes",
                "findings",
                "alterations",
            },
        ),
        (HintCost, {"charged", "limit", "waited_seconds", "served_from", "remedy"}),
        # research.py reads the batch's list by name; proxy.py walks the cache report.
        (VariantHintBatchResponse, {"results"}),
        (CacheStatusReport, {"lanes"}),
        (
            CacheLaneStatus,
            {"name", "serves", "state", "licence_skip", "route_reason", "build_command"},
        ),
    ]

    for shape, names in reads:
        live = _live_fields(shape)
        missing = sorted(names - live)
        assert not missing, (
            f"{shape.__name__} no longer declares {missing} — this layer reads those by "
            f"name with a default, so a rename returns the default silently. Live fields: "
            f"{sorted(live)}"
        )

    # `ambiguous` is a @property on the enricher's dataclass and a real field on theirs,
    # which is why `variant_fields` takes `proxied` rather than sniffing for it.
    assert "ambiguous" not in {f.name for f in dataclasses.fields(VariantHint)}
    assert isinstance(VariantHint.ambiguous, property)


def test_every_lane_attribute_this_layer_reads_is_still_a_lane_attribute():
    """The other producer on the local side, and it is a module 0.6.6 does not ship.

    `env_var` is the load-bearing one: it exists precisely so a caller cannot name a
    variable the resolver ignores, and `JUST_DNA_<NAME>_CACHE` is a guess that is already
    wrong for `constraint`. A rename here would put us back to guessing.
    """
    for attribute in ("name", "serves", "resolve", "env_var", "build_command"):
        for lane in routing.CACHE_LANES:
            assert hasattr(lane, attribute), (
                f"lane {lane.name!r} no longer carries {attribute!r} — `_lane_rows` and "
                "`local_lane_presence` both read it"
            )


# --------------------------------------------------------------------------- #
# The translation, and the routed path end to end
# --------------------------------------------------------------------------- #
def test_the_translation_recovers_three_answers_a_naive_read_would_drop():
    """Their model is theirs, and reading it as the enricher's loses `rsid_current`,
    `ambiguous` and the lane names.

    Built from a **real** `VariantHintReport` rather than a stub, so the field names are
    the producer's own: a stub would agree with whatever this function happens to do.
    `rs1801133` is MTHFR c.665C>T and `rs4988235` is the lactase one — real ids, per §6.
    """

    report = VariantHintReport(
        rsid="rs1801133",
        rsid_state="merged",
        rsid_current="rs1801133",
        loci=[{"chrom": "1", "start": 11796321, "ref": "G", "alts": ["A"]}],
        rsid_candidates=[],
        populations=[],
        clin_sig=[{"clin_sig": "benign"}],
        pubmind=[{"pvid": "PV1"}],
        vrs_id="ga4gh:VA.example",
        ambiguous=True,
        findings=[],
        alterations=[],
        cost=HintCost(charged={}, served_from=["ensembl", "clinvar"], limit=None),
    )
    fields = r.variant_fields(report, proxied=True)

    assert fields["rsid_current"] == "rs1801133", "the flattened currency field survives"
    assert fields["ambiguous"] is True, "a @property upstream is a real field here"
    assert fields["pubmind"] == [{"pvid": "PV1"}], "the field added at our asking survives"
    # `checked` comes from cost.served_from, which is LANE NAMES — the producer maps the
    # absolute snapshot paths out deliberately, so nothing here may look like a path.
    assert fields["checked"] == ["clinvar", "ensembl"]
    assert not any("/" in c for c in fields["checked"]), "no filesystem path on the wire"


def test_the_cost_translation_keeps_an_empty_charge_as_a_real_answer():
    """An empty `charged` is the product: it is what teaches a caller their traffic is free.

    Dropping the block when nothing was charged would leave "you are being throttled"
    with two opposite histories and opposite remedies.
    """

    free = VariantHintReport(
        rsid="rs4988235",
        cost=HintCost(charged={}, served_from=["ensembl"], limit=None),
    )
    cost = r.cost_from(free)
    assert cost is not None, "an empty charge is still an answer and must not become null"
    assert cost["charged"] == {}
    assert cost["served_from"] == ["ensembl"]

    paid = VariantHintReport(
        rsid="rs4988235",
        cost=HintCost(
            charged={"gnomad": 3}, served_from=[], limit="10 per 60s", remedy="provision it"
        ),
    )
    paid_cost = r.cost_from(paid)
    assert paid_cost is not None
    assert paid_cost["charged"] == {"gnomad": 3}
    assert paid_cost["limit"] == "10 per 60s", "the allowance is what separates the two histories"


def test_the_local_translation_flattens_the_enrichers_own_status_object():
    """The other half of the seam, read from the enricher's real dataclass.

    `RsidStatus` is a nested object there and two flat fields on the far side; a reader
    that only knew one shape would return `rsid_state=None` for a merged rsID.
    """

    hint = VariantHint(
        rsid="rs1801133",
        rsid_status=RsidStatus(rsid="rs1801133", state="merged", current="rs1801131"),
    )
    fields = r.variant_fields(hint, proxied=False)
    assert fields["rsid_state"] == "merged"
    assert fields["rsid_current"] == "rs1801131"
    # `ambiguous` is a @property here, and reading it is legitimate in-process — it is
    # only serialization that drops it, which is why the far side promoted it.
    assert fields["ambiguous"] in (True, False)


def test_which_link_placed_it_and_whether_currency_was_asked_live_cross_the_seam():
    """Enricher 0.12 (RM528, RM529), registry 0.39: `source` names the link that supplied the
    loci, and `rsid_live_asked` says whether `rsid_state` came from a live dbSNP batch. True,
    false (an outage, the history lane answered) and null (no live batch) are three histories,
    so null stays null on both sides."""
    local = VariantHint(
        rsid="rs1801133",
        rsid_status=RsidStatus(rsid="rs1801133", state="live", live_asked=False),
        source="cache",
    )
    here = routing.variant_fields(local, proxied=False)
    assert (here["source"], here["rsid_live_asked"]) == ("cache", False)
    there = routing.variant_fields(
        registry_api.VariantHintReport(rsid="rs1801133", source="dbsnp", rsid_live_asked=True),
        proxied=True,
    )
    assert (there["source"], there["rsid_live_asked"]) == ("dbsnp", True)
    unasked = routing.variant_fields(VariantHint(rsid="rs4988235"), proxied=False)
    assert (unasked["source"], unasked["rsid_live_asked"]) == (None, None)
    for name in ("source", "rsid_live_asked"):
        assert name in models.VariantLookup.model_fields


def test_whether_the_answer_store_replayed_an_rsid_crosses_the_seam_three_valued():
    """Enricher 0.14 (RM633): `RsidStatus.replayed` says the answer store, not esummary,
    supplied this id. True, false and null are three histories; the registry's report has no
    such field yet, so the proxied half says null, never false."""
    for replayed in (True, False, None):
        hint = VariantHint(
            rsid="rs1801133",
            rsid_status=RsidStatus(
                rsid="rs1801133", state="live", live_asked=True, replayed=replayed
            ),
        )
        assert routing.variant_fields(hint, proxied=False)["rsid_replayed"] is replayed
    there = routing.variant_fields(
        registry_api.VariantHintReport(rsid="rs1801133", rsid_live_asked=True), proxied=True
    )
    assert there["rsid_live_asked"] is True
    assert there["rsid_replayed"] is None
    assert "rsid_replayed" in models.VariantLookup.model_fields


def test_rsid_state_names_the_states_upstream_declares_and_live_asked_points_at_the_ledger():
    """F296: the field once listed `current`, a word nothing returns, while every healthy rsID
    answered `live`. Upstream declares the vocabulary only in a comment on `RsidStatus.state`, so
    this reads that comment (the producer) and holds our description (the consumer) to it.
    F297: `rsid_live_asked` is true for a batch the answer store replayed without a request, so its
    description sends the reader to `answer_usage`, a field of the same answer."""
    source = inspect.getsource(RsidStatus)
    declared = re.search(r"^\s*state: str\s*#\s*(.+)$", source, re.MULTILINE)
    assert declared, "upstream's comment on RsidStatus.state moved: re-read the vocabulary"
    states = {word.strip() for word in declared.group(1).split("|")}
    assert "live" in states and len(states) >= 4, states
    fields = models.VariantLookup.model_fields
    described = set(re.findall(r"[a-z]+", fields["rsid_state"].description or ""))
    assert states <= described, states - described
    assert "current |" not in (fields["rsid_state"].description or ""), "the old list"
    assert "answer_usage" in (fields["rsid_live_asked"].description or "")
    assert "answer_usage" in fields


def _split_merge() -> VariantHint:
    """A real split merge: the `dbsnp_history` lane (dataset `dbsnp_157`, read 2026-12-22)
    records rs5777528 merged into both rs3978522 and rs3978589, so `current` stays null."""
    return VariantHint(
        rsid="rs5777528",
        rsid_status=RsidStatus(
            rsid="rs5777528",
            state="merged",
            source_release="dbsnp_157",
            history_targets=("rs3978522", "rs3978589"),
        ),
    )


def test_the_rsid_warning_code_release_and_merge_targets_cross_the_local_seam():
    """RM174 (registry 0.39 ledger, V13's local twin): `variant_fields` read `state`,
    `current` and `live_asked` off `RsidStatus` and dropped the rest, so a live rsID whose
    history disagrees, or a merge split two ways, reached the author as a bare state.

    Built from the enricher's own `RsidStatus` and `CodedWarning`, so a renamed field fails
    here. The code is one `identifiers` emits (`rsid_currency_disagrees`, a live answer over
    a history that says unsupported); `CodedWarning` refuses a code outside the vocabulary.
    """
    disagrees = CodedWarning(
        "rsid_currency_disagrees", "eutils reports a live rsID with a placement."
    )
    live = VariantHint(
        rsid="rs1801133",
        rsid_status=RsidStatus(rsid="rs1801133", state="live", warning=disagrees),
    )
    here = routing.variant_fields(live, proxied=False)
    assert here["rsid_warning_code"] == "rsid_currency_disagrees"
    assert (here["rsid_source_release"], here["rsid_history_targets"]) == (None, [])

    merged = routing.variant_fields(_split_merge(), proxied=False)
    assert merged["rsid_current"] is None, "a split has no single successor"
    assert merged["rsid_history_targets"] == ["rs3978522", "rs3978589"]
    assert merged["rsid_source_release"] == "dbsnp_157"
    assert merged["rsid_warning_code"] is None

    unchecked = routing.variant_fields(VariantHint(rsid="rs4988235"), proxied=False)
    assert unchecked["rsid_history_targets"] is None, "no status: not reported, not none"

    # Registry 0.40 closed V13: its route carries the three, flattened. An rsID it never
    # checked arrives with `[]` targets and no state, which is no answer: null, as here.
    there = routing.variant_fields(
        registry_api.VariantHintReport(
            rsid="rs7412",
            rsid_state="merged",
            rsid_source_release="dbsnp_157",
            rsid_history_targets=["rs3978522", "rs3978589"],
        ),
        proxied=True,
    )
    assert there["rsid_state"] == "merged", "the instrument"
    assert (there["rsid_source_release"], there["rsid_history_targets"]) == (
        "dbsnp_157",
        ["rs3978522", "rs3978589"],
    )
    coded = routing.variant_fields(
        registry_api.VariantHintReport(
            rsid="rs1801133",
            rsid_state="live",
            rsid_warning=str(disagrees),
            rsid_warning_code=disagrees.code,
        ),
        proxied=True,
    )
    assert (coded["rsid_warning_code"], coded["rsid_history_targets"]) == (
        "rsid_currency_disagrees",
        [],
    )
    never = routing.variant_fields(
        registry_api.VariantHintReport(rsid="rs4988235", rsid_history_targets=[]), proxied=True
    )
    assert never["rsid_history_targets"] is None, "no state: not reported, not none"
    for name in ("rsid_warning_code", "rsid_source_release", "rsid_history_targets"):
        assert name in models.VariantLookup.model_fields


async def test_lookup_variant_hands_the_rsid_history_to_the_caller(monkeypatch, make_client):
    """RM174 through the door: the three fields reach `structured_content`, not only the
    translation. Stubbed at the enricher's `lookup_variant`, the hint upstream's own type."""
    monkeypatch.setattr(research.enricher_lookup, "lookup_variant", lambda **_: _split_merge())
    async with make_client(offline_settings()) as client:
        result = await client.call_tool("lookup_variant", {"rsid": "rs5777528"})
    payload = result.structured_content or {}
    assert payload["rsid_state"] == "merged", "the instrument"
    assert payload["rsid_history_targets"] == ["rs3978522", "rs3978589"]
    assert payload["rsid_source_release"] == "dbsnp_157"
    assert payload["rsid_warning_code"] is None


def test_every_field_of_the_enrichers_rsid_status_is_read_or_left_out() -> None:
    """RM174: the local route dropped three `RsidStatus` fields unnoticed. A field the
    enricher adds next fails here instead of vanishing."""
    status = {f.name for f in dataclasses.fields(RsidStatus)}
    assert {"state", "current", "warning"} <= status, "the instrument"
    assert status == routing.RSID_STATUS_READ | routing.RSID_STATUS_LEFT_OUT
    assert not routing.RSID_STATUS_READ & routing.RSID_STATUS_LEFT_OUT


def test_a_lane_read_from_the_hub_says_so_on_both_sides_of_the_seam():
    """Enricher/registry 0.9 (RM430): a lane the answering host lacks may be read from the
    Hugging Face hub, and `routes` is then the only record of which release and commit
    answered. Attribution, so it crosses the seam from either side; none read stays null.

    The release and commit are CIViC's as the 0.33 lane test records them (2026-11-07).
    """

    commit = "55b72e2bef9d3a4e0f39552a524c73631662236b"
    local = VariantHint(rsid="rs4988235")
    local.routes = {
        "civic": RemoteRoute(route="hf", release="civic_01-Nov-2026", revision=commit)
    }
    proxied = VariantHintReport(
        rsid="rs4988235",
        routes={"civic": {"route": "hf", "release": "civic_01-Nov-2026", "revision": commit}},
    )

    here = r.variant_fields(local, proxied=False)["routes"]
    there = r.variant_fields(proxied, proxied=True)["routes"]
    assert here is not None and here["civic"]["revision"] == commit
    assert here["civic"]["route"] == "hf" and here["civic"]["served_from"] is None
    assert there == {"civic": {"route": "hf", "release": "civic_01-Nov-2026", "revision": commit}}
    assert r.variant_fields(VariantHint(rsid="rs4988235"), proxied=False)["routes"] is None
    assert r.variant_fields(VariantHintReport(rsid="rs4988235"), proxied=True)["routes"] is None


def test_what_was_consulted_is_labels_on_both_sides_and_never_a_path():
    """`VariantHint.checked` changed meaning under an unchanged name, and this pins it.

    Before the enricher's RM205 (our `S93`) it mixed `str(reference)` — an absolute
    snapshot path — with live-source labels; after it, labels only, with the paths moved
    to `snapshots`, *"the one place a path lives in the payload"*. So a reader written
    against either shape is right about one toolchain and wrong about the other, and the
    field a host is expected to **drop** is the one we must never serialize.

    Both shapes are asserted as data rather than probed for, because the point is the
    output vocabulary: labels, whichever side and whichever release answered.
    """

    # Post-split: the producer's own map is reversed rather than a lane name guessed.
    assert r._labels_only(
        {"/data/just-dna-cache/ensembl/ensembl.db", "ensembl-live"},
        snapshots={"ensembl": "/data/just-dna-cache/ensembl/ensembl.db"},
    ) == ["ensembl", "ensembl-live"]

    # Pre-split: no map exists, so the path is WITHHELD rather than emitted or guessed at.
    assert r._labels_only({"/data/just-dna-cache/clinvar/clinvar.db", "ensembl-live"}) == [
        "ensembl-live"
    ]
    assert r._labels_only(None) == []


def test_the_local_side_serializes_no_snapshot_path_and_no_snapshot_map():
    """Read off the enricher's real dataclass, so it is the installed contract being pinned.

    Two separate promises. The values we emit are labels — asserted by shape (no separator
    can appear) rather than against a known path, so it fails earlier than a string match
    would. And `snapshots` is never carried across the boundary at all: a host that does
    not want to publish its layout drops that field, and this layer is a host.
    """

    hint = VariantHint(rsid="rs4988235")
    hint.checked.add("ensembl")
    hint.checked.add("ensembl-live")
    if hasattr(hint, "snapshots"):
        hint.snapshots["ensembl"] = "/data/just-dna-cache/ensembl/ensembl.db"
        hint.checked.add("/data/just-dna-cache/ensembl/ensembl.db")

    fields = r.variant_fields(hint, proxied=False)
    assert fields["checked"] == ["ensembl", "ensembl-live"]
    for value in fields["checked"]:
        assert "/" not in value and "\\" not in value, "no filesystem path in a hint payload"
    assert "snapshots" not in fields
    assert "snapshots" not in VariantLookup.model_fields


async def test_a_routed_lookup_reports_the_registry_and_its_cost(monkeypatch, make_client):
    """The whole seam, with the double at the `RegistryClient` method — the one boundary
    the suite is allowed to exclude, because it is the socket.

    The decision, the batch choice, the translation and the reporting are all real code.
    """

    report = VariantHintReport(
        rsid="rs4988235",
        rsid_state="current",
        loci=[{"chrom": "2", "start": 135851076, "ref": "G", "alts": ["A"]}],
        cost=HintCost(charged={}, served_from=["ensembl"], limit=None),
    )

    class _Double:
        def __init__(self) -> None:
            self.batched: list[Any] = []

        def hint_variants(self, *, keys, frequencies=False, offline=True):
            self.batched.append(keys)
            return VariantHintBatchResponse(
                results=[report], total_charged={}, cost=HintCost(charged={})
            )

        def hint_variant(self, **_: Any):  # pragma: no cover — the batch is the path
            raise AssertionError("the single form egresses unconditionally; use the batch")

    double = _Double()
    monkeypatch.setattr(research, "client_for", lambda *_a, **_k: double)
    # Force the routed branch: no lane held, proxy available, not offline.
    monkeypatch.setattr(r, "local_lane_presence", lambda: {"ensembl": False, "clinvar": False})

    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=False,
        snapshot_route="auto",
        proxy_target="test",
    )
    async with make_client(settings) as client:
        result = await client.call_tool("lookup_variant", {"rsid": "rs4988235"})
    data = result.data

    assert data.route is not None
    assert data.route.answered_by == "registry"
    assert data.route.target == "test"
    assert "ensembl" in data.route.why
    assert data.cost is not None and data.cost.charged == {}
    assert data.checked == ["ensembl"], "lane names from cost.served_from"
    assert data.loci and data.loci[0]["start"] == 135851076
    # The batch, not the single form: an online single lookup egresses unconditionally
    # because dbSNP merge status has no snapshot in that tree.
    assert double.batched == [[{"rsid": "rs4988235"}]]
    # F192: on a hit the registry's offline pass asked no one for rsID currency, and says so.
    assert "rsID currency (merged or withdrawn) was not asked on this route" in data.route.why


async def test_a_registry_report_with_no_locus_falls_back_live_and_says_so(
    monkeypatch, make_client
):
    """F192 (tester 209b6ca): the registry's batch is its offline pass (an anonymous online
    batch is refused 401), so an rsID its snapshots lack came back `loci: []` labelled answered
    by the registry, though the caller asked online and the live service places it
    (rs2152382691, 6:56464724 C>A). A report with no locus is a miss: the fallback asks live and
    the route says the registry did not place it."""
    report = registry_api.VariantHintReport(
        rsid="rs2152382691",
        loci=[],
        cost=registry_api.HintCost(charged={}, served_from=["clinvar", "ensembl"], limit=None),
    )
    batched: list[Any] = []

    class _Double:
        def hint_variants(self, *, keys, frequencies=False, offline=True):
            batched.append((keys, offline))
            return registry_api.VariantHintBatchResponse(
                results=[report], total_charged={}, cost=registry_api.HintCost(charged={})
            )

    live = VariantHint(
        rsid="rs2152382691",
        loci=[{"chrom": "6", "start": 56464724, "ref": "C", "alts": "A"}],
    )
    asked_live: list[bool] = []

    def lookup_variant(**kwargs: Any) -> VariantHint:
        asked_live.append(kwargs["offline"])
        return live

    monkeypatch.setattr(research, "client_for", lambda *_a, **_k: _Double())
    monkeypatch.setattr(research.enricher_lookup, "lookup_variant", lookup_variant)
    monkeypatch.setattr(
        routing, "local_lane_presence", lambda: {"ensembl": False, "clinvar": False}
    )

    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=False,
        snapshot_route="auto",
        proxy_target="test",
    )
    async with make_client(settings) as client:
        data = (await client.call_tool("lookup_variant", {"rsid": "rs2152382691"})).data

    assert batched == [([{"rsid": "rs2152382691"}], True)], "the registry was asked first"
    assert asked_live == [False], "then the live service, online"
    assert data.route is not None
    assert data.route.answered_by == "local_online_after_registry_miss"
    assert "no snapshot the registry holds placed this rsID" in data.route.why
    # F195: the kept decision sentence must not say the registry answered what it could not.
    assert "answered by the registry" not in data.route.why
    assert data.loci and data.loci[0]["start"] == 56464724


async def test_a_coordinate_lookup_the_registry_answered_is_not_a_miss(monkeypatch, make_client):
    """F193 (tester f28042f): F192's rule called every report with no locus a miss, and a
    coordinate key never comes back with one on either route, so `22:42130692 G>A` fell back
    live and lost the registry's ClinVar `drug_response` call. Only an rsID-only key asks for a
    placement. The report also carries upstream's findings as dicts (F194): a PubMind
    `warning` must arrive as a warning with its column, not as `info` holding a dict's text."""
    pubmind = "PubMind's own records disagree here: conflicting, pathogenic"
    report = registry_api.VariantHintReport(
        loci=[],
        clin_sig=[{"clin_sig": "drug_response", "review_stars": 2, "variation_id": "16893"}],
        findings=[
            {"level": "info", "column": None, "message": "offline: rsID currency was not checked"},
            {"level": "warning", "column": "clin_sig", "message": pubmind},
        ],
        cost=registry_api.HintCost(charged={}, served_from=["clinvar", "ensembl"], limit=None),
    )

    class _Double:
        def hint_variants(self, *, keys, frequencies=False, offline=True):
            return registry_api.VariantHintBatchResponse(
                results=[report], total_charged={}, cost=registry_api.HintCost(charged={})
            )

    def no_live(**_: Any) -> VariantHint:
        raise AssertionError("the registry answered; nothing should fall back live")

    monkeypatch.setattr(research, "client_for", lambda *_a, **_k: _Double())
    monkeypatch.setattr(research.enricher_lookup, "lookup_variant", no_live)
    monkeypatch.setattr(
        routing, "local_lane_presence", lambda: {"ensembl": False, "clinvar": False}
    )
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=False,
        snapshot_route="auto",
        proxy_target="test",
    )
    async with make_client(settings) as client:
        data = (
            await client.call_tool(
                "lookup_variant", {"chrom": "22", "start": 42130692, "ref": "G", "alts": "A"}
            )
        ).data

    assert data.route is not None and data.route.answered_by == "registry"
    assert [c["clin_sig"] for c in data.clin_sig] == ["drug_response"]
    warning = next(f for f in data.findings if f.message == pubmind)
    assert warning.level == "warning" and warning.column == "clin_sig"
    assert not any(f.message.startswith("{") for f in data.findings)


async def test_the_registry_route_keeps_what_was_withheld(monkeypatch, make_client):
    """RM157, live on the polygon 2026-12-22: the registry carries alterations as dicts in the
    enricher's `as_report_rows` shape (`value`, no `row`), and `lookup_variant` read them as
    attributes, so rs4988235 came back with 17 entries whose every field was blank. Each must
    keep its column, value, source and refusal, and PubMind's collapse into one as on the
    local route."""
    clinvar_note = "ClinVar's own call. Yours is cross-checked against it"
    rows = [
        {"column": "clin_sig", "value": "association", "source": "clinvar", "applied": False,
         "refusal": "redundancy_bearing", "note": clinvar_note},
    ] + [
        {"column": "clin_sig", "value": call, "source": "pubmind", "applied": False,
         "refusal": "redundancy_bearing", "note": f"PubMind {pvid}"}
        for pvid, call in [("PVID172175", "uncertain_significance"),
                           ("PVID540394", "conflicting"), ("PVID917013", "uncertain_significance")]
    ]
    report = registry_api.VariantHintReport(
        rsid="rs4988235",
        loci=[{"chrom": "2", "start": 135851076, "ref": "G", "alts": "A,C,T"}],
        alterations=rows,
        cost=registry_api.HintCost(charged={}, served_from=["clinvar", "ensembl"], limit=None),
    )

    class _Double:
        def hint_variants(self, *, keys, frequencies=False, offline=True):
            return registry_api.VariantHintBatchResponse(
                results=[report], total_charged={}, cost=registry_api.HintCost(charged={})
            )

    def no_live(**_: Any) -> VariantHint:
        raise AssertionError("the registry answered; nothing should fall back live")

    monkeypatch.setattr(research, "client_for", lambda *_a, **_k: _Double())
    monkeypatch.setattr(research.enricher_lookup, "lookup_variant", no_live)
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=False,
        snapshot_route="registry",
        proxy_target="test",
    )
    async with make_client(settings) as client:
        data = (await client.call_tool("lookup_variant", {"rsid": "rs4988235"})).data

    assert data.route is not None and data.route.answered_by == "registry"
    assert len(data.withheld) == 2, "one ClinVar entry, and PubMind's three collapsed into one"
    clinvar = next(w for w in data.withheld if w.source == "clinvar")
    assert (clinvar.column, clinvar.after, clinvar.refusal) == (
        "clin_sig", "association", "redundancy_bearing"
    )
    assert clinvar.note == clinvar_note and clinvar.applied is False
    pubmind = next(w for w in data.withheld if w.source == "pubmind")
    assert pubmind.after == "uncertain_significance" and "2 more PubMind" in pubmind.note


async def test_a_proxy_failure_falls_back_live_and_says_so(monkeypatch, make_client):
    """A 503 means the deployment lacks the lane too — so the fall-back is legitimate
    and **must be visible**.

    Answering `local` here would claim a snapshot served it. It did not: nothing did.
    """

    class _Broken:
        def hint_variants(self, **_: Any):
            raise RuntimeError("503 snapshot_unavailable: ensembl")

    monkeypatch.setattr(research, "client_for", lambda *_a, **_k: _Broken())
    monkeypatch.setattr(r, "local_lane_presence", lambda: {"ensembl": False, "clinvar": False})

    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=True,
        snapshot_route="registry",
        proxy_target="test",
    )
    async with make_client(settings) as client:
        result = await client.call_tool("lookup_variant", {"rsid": "rs4988235"})
    data = result.data

    # `offline=True` here, so the route never left the machine in the first place —
    # which is the assertion that matters: the ceiling outranks `snapshot_route`.
    assert data.route is not None
    assert data.route.answered_by == "local"
    assert data.route.offline is True
    assert data.cost is None


async def test_every_remote_draft_source_has_a_local_drafter_the_description_names(client):
    """F238: the description said four sources had no local drafter, while each has had one
    since 0.34.0, so an author was taught an upload a local call avoids. Held against the
    registry client's own list (its server-side table needs the server's dependencies)."""
    doc = RegistryClient.draft.__doc__ or ""
    _, _, after = doc.partition("`source` is one of")
    sources = re.findall(r"`([a-z-]+)`", after.split(".", 1)[0])
    assert "clinvar" in sources and len(sources) >= 5, f"the instrument: {sources}"
    tools = {t.name: t for t in await client.list_tools()}
    description = tools["remote_draft"].description or ""
    for source in sources:
        local = "draft_from_" + source.removesuffix("-miss").replace("-", "_")
        assert local in tools, f"{source}: no local {local}"
        assert f"`{local}`" in description, f"{source}: the description does not name {local}"
    assert "does not have" not in description


async def test_remote_draft_refuses_a_stray_parameter_rather_than_dropping_it(
    monkeypatch, make_client, tmp_path
):
    """A silently ignored filter produces a draft answering a different question.

    The refusal is the server's; what is asserted here is that its text reaches the
    caller naming the parameter, rather than being flattened into "the draft failed".
    """

    class _Fussy:
        def draft(self, spec_dir, **kwargs):
            if kwargs.get("source") == "clinvar" and "min_evidence_level" in kwargs:
                raise RuntimeError(
                    "422 unsupported_parameter: min_evidence_level is not read by clinvar"
                )
            raise AssertionError("expected the refusal")

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Fussy())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        result = await client.call_tool(
            "remote_draft",
            {
                "spec_dir": str(tmp_path),
                "source": "clinvar",
                "min_evidence_level": "1A",
            },
            raise_on_error=False,
        )
    text = str(result.content)
    assert "min_evidence_level" in text
    assert "refusal rather than a dropped filter" in text


async def test_remote_draft_names_the_lane_a_deployment_lacks(monkeypatch, make_client, tmp_path):
    """`503 snapshot_unavailable` naming a lane is a different failure from the tier
    being absent, and only one of the two is fixed by provisioning.

    So the error text has to carry the lane through and point at `registry_caches`,
    rather than collapsing both into "the registry could not draft".
    """

    class _Unprovisioned:
        def draft(self, spec_dir, **kwargs):
            raise RuntimeError("503 snapshot_unavailable: civic")

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Unprovisioned())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        result = await client.call_tool(
            "remote_draft",
            {"spec_dir": str(tmp_path), "source": "civic"},
            raise_on_error=False,
        )
    text = str(result.content)
    assert "civic" in text
    assert "registry_caches" in text
    assert "build_command" in text


def _producer_report(
    tables: list[dict], needs: list[str], warnings: tuple[str, ...] = ()
) -> dict:
    """`draft-report.json` in the shape the registry writes it (0.38, `services/drafting.py`,
    `_tables` and the report beside it): counts per table under `tables[]`, never at the top
    level. F239: our old fixture put them at the top level, so the tests agreed with a reader
    the producer never fed."""
    keys = ("added", "already_present", "differs", "appended_unkeyed", "invalid")
    return {
        "source": "civic",
        "declared_use": "commercial",
        "dry_run": False,
        "skipped": False,
        "tables": [
            {**dict.fromkeys(keys, 0), "written": True, "header_extended": [], "shifted": [],
             "differences": [], **t}
            for t in tables
        ],
        "lanes_read": ["civic"],
        "warnings": list(warnings),
        "normalized": [],
        "normalization_warnings": [],
        "validates": False,
        "placeholder": "<<REPLACE>>",
        "needs_curation": needs,
    }


async def test_a_gwas_draft_sends_its_arguments_and_reads_its_effects_block(
    monkeypatch, make_client, tmp_path
):
    """Registry 0.44 `source=gwas`: the four arguments reach the client, and the report's
    `gwas_effects` (which no `tables[]` entry counts) reaches the caller. Built from the
    enricher's own `GwasDraftResult`, keyed as `services/drafting.py` writes the block."""
    result = GwasDraftResult(
        dataset="gwas_catalog_2026-11-19",
        drawn={"rs1800562": READING_FLANK, "rs1799945": "inside"},
        effects=None,
        effects_error="the GWAS Catalog lane could not be read",
    )
    # The installed server's own builder of the block, so a renamed key goes red here.
    block = drafting._gwas_effects(result, str)
    report = _producer_report([{"csv": "variants.csv", "added": 2}], needs=["variants.csv"])
    report["gwas_effects"] = block
    archive = _archive({"draft-report.json": _json.dumps(report).encode()})
    sent: dict = {}

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            sent.update(kwargs)
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        drafted = (
            await client.call_tool(
                "remote_draft",
                {"spec_dir": str(tmp_path), "source": "gwas", "trait": "EFO_0004528",
                 "include_flank": True, "max_p": 5e-8, "max_variants": 50},
            )
        ).data
    assert (sent["trait"], sent["include_flank"], sent["max_p"], sent["max_variants"]) == (
        "EFO_0004528", True, 5e-8, 50
    )
    assert drafted.gwas_effects == block
    assert "gwas pass failed (the GWAS Catalog lane could not be read)" in drafted.next_step
    assert "1 stub(s) drawn between genes (rs1800562)" in drafted.next_step
    assert "rs1799945" not in drafted.next_step


@pytest.mark.parametrize("asked", [True, False, None])
async def test_the_cpic_definitions_choice_reaches_the_registry_in_all_three_states(
    monkeypatch, make_client, tmp_path, asked
):
    """Registry 0.46 (RM755): unset is not `false`, so it is not sent at all."""
    report = _producer_report([{"csv": "diplotypes.csv", "added": 2}], needs=["diplotypes.csv"])
    archive = _archive({"draft-report.json": _json.dumps(report).encode()})
    sent: dict = {}

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            sent.update(kwargs)
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    args = {"spec_dir": str(tmp_path), "source": "cpic", "genes": ["CYP2C19"],
            "use": "non_commercial"}
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        await client.call_tool(
            "remote_draft", args if asked is None else {**args, "definitions": asked}
        )
    assert sent["source"] == "cpic"
    assert sent.get("definitions", "not sent") == ("not sent" if asked is None else asked)


async def test_a_draft_archive_writes_only_recognised_spec_files(
    monkeypatch, make_client, tmp_path
):
    """A third party's tar: a member outside the recognised set has nowhere to land.

    Asserted through the tool rather than on the helper, because it is the write that
    matters — the containment is pointless if the write path does not honour it.
    """

    payload = {
        "variants.csv": b"variant_key,genotype\n2-135851076-G-A,A/A\n",
        "../../escaped.csv": b"nope",
        "draft-report.json": _json.dumps(
            _producer_report([{"csv": "variants.csv", "added": 1}], needs=["variants.csv"])
        ).encode(),
    }
    archive = _archive(payload)

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        result = await client.call_tool(
            "remote_draft",
            {"spec_dir": str(tmp_path), "source": "clinvar", "dry_run": False},
        )
    report = result.data

    assert report.installed == ["variants.csv"]
    assert report.added == 1
    assert report.needs_curation == ["variants.csv"]
    assert not (tmp_path.parent.parent / "escaped.csv").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["module_spec.yaml", "variants.csv"]


async def test_a_registry_draft_reads_its_counts_per_table_and_keeps_its_warnings(
    monkeypatch, make_client, tmp_path
):
    """F239, the tester's VHL draft on the polygon: 120 variants and 309 studies rows
    installed, every counter 0, and the drafter's sentence on the 138 rows it could not
    place dropped."""

    warning = (
        "138 CIViC row(s) could only be placed through the ClinGen Allele Registry and it was "
        "not consulted (offline, or the lookup failed)."
    )
    report_json = _producer_report(
        [{"csv": "variants.csv", "added": 120}, {"csv": "studies.csv", "added": 309}],
        needs=["variants.csv"],
        warnings=(warning,),
    )

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            return _archive({
                "variants.csv": b"variant_key,genotype\n2-135851076-G-A,A/A\n",
                "draft-report.json": _json.dumps(report_json).encode(),
            })

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        report = (
            await client.call_tool(
                "remote_draft", {"spec_dir": str(tmp_path), "source": "civic", "dry_run": False}
            )
        ).data
    assert report.added == 429
    assert {t.csv: t.added for t in report.tables} == {"variants.csv": 120, "studies.csv": 309}
    assert report.warnings == [warning]
    assert report.lanes_read == ["civic"] and report.skipped is False
    assert "read `warnings`" in report.next_step


async def test_a_registry_draft_reads_what_0_40_and_0_42_added_and_carries_clinvars_panel(
    monkeypatch, make_client, spec_dir
):
    """Registry 0.42 splits a repeat within the draft (`repeated_in_batch`) from a key the spec
    already held, counts a status the client does not know under `other`, and names CIViC's
    folds; 0.40 sent ClinVar's `unjudged_links` and `panel_provenance`, which upstream leaves
    writing to the caller. The block goes into module_spec.yaml the way `draft_from_clinvar`
    writes it: read back and logged. Built in the producer's shape (`services/drafting.py`)."""
    panel = PanelProvenance(
        genes=["MCM6", "LCT"], genes_unmatched=["LCT"],
        significance=["likely_pathogenic", "pathogenic"],
    )
    report_json = {
        **_producer_report(
            [{"csv": "variants.csv", "added": 2, "already_present": 1,
              "repeated_in_batch": 3, "other": {"superseded": 1}}],
            needs=[],
        ),
        "source": "clinvar",
        "unjudged_links": 5,
        "folded_variants": None,
        "folded_studies": None,
        "panel_provenance": panel.model_dump(mode="json"),
    }

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            return _archive({"draft-report.json": json.dumps(report_json).encode()})

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        report = (
            await client.call_tool(
                "remote_draft", {"spec_dir": str(spec_dir), "source": "clinvar", "dry_run": False}
            )
        ).data
    (table,) = report.tables
    assert (table.already_present, table.repeated_in_batch) == (1, 3)
    assert table.other == {"superseded": 1} and "superseded" in report.next_step
    assert (report.unjudged_links, report.folded_variants, report.folded_studies) == (5, None, None)
    assert report.panel_provenance_status == "written"
    config = read_draft_spec(spec_dir, reading=("panel", "panel_provenance"))
    assert config is not None and config.panel_provenance == panel
    assert "remote_draft" in (spec_dir / "logs" / "authoring.log").read_text()


async def test_a_draft_from_an_older_registry_reads_its_new_counts_as_not_counted(
    monkeypatch, make_client, tmp_path
):
    """A 0.39 instance sends neither key: null, never zero, and no panel block is carried."""
    report_json = _producer_report([{"csv": "variants.csv", "added": 1}], needs=[])

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            return _archive({"draft-report.json": json.dumps(report_json).encode()})

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        report = (
            await client.call_tool(
                "remote_draft", {"spec_dir": str(tmp_path), "source": "civic", "dry_run": False}
            )
        ).data
    assert report.tables[0].repeated_in_batch is None and report.tables[0].other == {}
    assert (report.unjudged_links, report.panel_provenance_status) == (None, None)


@pytest.mark.parametrize(
    ("sent", "expected"),
    [
        # Registry 0.39 (S40, F239): what the drafter found and would not write, by reason.
        ({"withheld": {"caid_unresolved": 4, "role_blind": None, "no_pmid": 0}},
         {"caid_unresolved": 4, "role_blind": None, "no_pmid": 0}),
        # A drafter that keeps no such account sends null: not counted, never zero.
        ({"withheld": None}, None),
        # A 0.38 server sends no key at all: not reported, also null.
        ({}, None),
    ],
)
async def test_a_registry_draft_carries_what_it_withheld_without_coalescing(
    monkeypatch, make_client, tmp_path, sent, expected
):
    """`withheld` passes through as the producer sent it: a reason counted null could not be
    measured, an empty account withheld nothing, and an absent or null one was not counted.
    `caid_unresolved` is the one reason the author can act on, by drafting locally online."""
    report_json = {
        **_producer_report([{"csv": "variants.csv", "added": 1}], needs=["variants.csv"]),
        **sent,
    }
    if "withheld" not in sent:
        report_json.pop("withheld", None)

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            return _archive({
                "variants.csv": b"variant_key,genotype\n2-135851076-G-A,A/A\n",
                "draft-report.json": json.dumps(report_json).encode(),
            })

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        report = (
            await client.call_tool(
                "remote_draft", {"spec_dir": str(tmp_path), "source": "civic", "dry_run": False}
            )
        ).data
    assert report.withheld == expected
    if expected and expected.get("caid_unresolved"):
        assert "caid_unresolved" in report.next_step and "draft_from_civic" in report.next_step
    else:
        assert "caid_unresolved" not in report.next_step


async def test_an_archive_with_no_report_counts_nothing_and_says_it_did_not_describe_itself(
    monkeypatch, make_client, tmp_path
):
    """Empty is not zero, and the counts cannot be recovered from the merged result.

    `already_present` and `differs` are about the merge the server performed; reading
    them off the rows that came back would invent them.
    """

    class _Terse:
        def draft(self, spec_dir, **kwargs):
            return _archive({"variants.csv": b"variant_key,genotype\n2-135851076-G-A,A/A\n"})

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Terse())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        result = await client.call_tool(
            "remote_draft", {"spec_dir": str(tmp_path), "source": "clinvar"}
        )
    report = result.data
    assert (report.added, report.already_present, report.differs) == (None, None, None)
    assert "not counted" in report.next_step
    assert report.needs_curation == []
    assert report.dry_run is True
    assert report.installed == [], "a dry run writes nothing"


# --------------------------------------------------------------------------- #
# remote_derive / remote_draft: the bearer token (d26f0fb)
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("remote_derive", {"namespace": "test-sheep", "name": "test_lactose"}),
        ("remote_draft", {"source": "clinvar"}),
    ],
)
async def test_a_remote_route_without_a_token_refuses_before_uploading(
    monkeypatch, make_client, tmp_path, tool, args
):
    """Both routes are bearer-gated on the registry; with no token the server answered a
    bare 401 `missing_bearer_token`. The refusal is ours now, raised before any client is
    built, and it names how to get a token on the instance the call was aimed at.
    """
    built: list[Any] = []
    monkeypatch.setattr(proxy, "client_for", lambda *a, **k: built.append(k))
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    async with make_client(routed_settings(test_api_key="")) as client:
        result = await client.call_tool(
            tool, {"spec_dir": str(tmp_path), **args}, raise_on_error=False
        )
    # The text itself, not `str(result.content)`: a repr escapes `'` once the message
    # also carries `"` (F123 added `registry_accounts(action="add", ...)`).
    text = " ".join(getattr(part, "text", "") for part in result.content)
    assert result.is_error
    assert "authenticate(token, target='test')" in text
    assert "registry_accounts(action=\"add\", target='test'" in text
    assert "registry_register" in text
    assert built == [], "nothing may be uploaded without a token"


@pytest.mark.parametrize(
    ("tool", "args", "method"),
    [
        ("remote_derive", {"namespace": "test-sheep", "name": "test_lactose"}, "derived"),
        ("remote_draft", {"source": "clinvar"}, "draft"),
    ],
)
async def test_a_remote_route_hands_the_polygon_token_to_its_client(
    monkeypatch, make_client, tmp_path, tool, args, method
):
    """The token that reaches the client is the polygon's, for a call aimed at the polygon."""
    seen: dict[str, Any] = {}

    class _Stop:
        def __getattr__(self, name):
            def _call(*_a, **_k):
                seen["method"] = name
                raise RuntimeError("stub: stop after the client was built")

            return _call

    def _client_for(target, settings, **kwargs):
        seen["target"] = target
        seen["token"] = kwargs.get("token")
        return _Stop()

    monkeypatch.setattr(proxy, "client_for", _client_for)
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    async with make_client(
        routed_settings(test_api_key="mk_poly_stub", api_key="mk_prod_stub")
    ) as client:
        await client.call_tool(tool, {"spec_dir": str(tmp_path), **args}, raise_on_error=False)
    assert seen == {"target": "test", "token": "mk_poly_stub", "method": method}


@pytest.mark.parametrize(
    ("tool", "args"),
    [
        ("remote_derive", {"namespace": "test-sheep", "name": "test_lactose"}),
        ("remote_draft", {"source": "clinvar"}),
    ],
)
async def test_a_remote_route_says_a_contract_skew_is_the_instance_not_the_spec(
    monkeypatch, make_client, tmp_path, tool, args
):
    """F144: a 409 contract mismatch is the deployment's, as every other registry arm says.

    The routes used to append their 503/422 advice to it, which sends an author to look at
    a spec nothing in which can change the answer; and upstream's text already ends in a
    full stop, so the old join doubled it.
    """

    class _Skewed:
        def __getattr__(self, name):
            def _call(*_a, **_k):
                raise VersionMismatchError(
                    "just-dna-format contract mismatch: server speaks 0.8, client 0.7; "
                    "upgrade the client before downloading.",
                    server=VersionInfo(registry="0.28.5", format="0.8.0"),
                    client=VersionInfo(registry="0.27.0", format="0.7.1"),
                )

            return _call

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Skewed())
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        result = await client.call_tool(
            tool, {"spec_dir": str(tmp_path), **args}, raise_on_error=False
        )
    text = str(result.content)
    assert "contract mismatch" in text, "upstream's own text is carried through"
    assert "This is the instance, not your module" in text
    assert "A 503" not in text and "A 422" not in text
    assert "downloading.." not in text


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (
            {},
            {"passes": None, "offline": True, "gene": None, "chrom": None}
            | {"start": None, "end": None, "plan_only": False},
        ),
        (
            {
                "passes": ["alphagenome expression"],
                "live": True,
                "gene": "LCT",
                "chrom": "2",
                "start": 135850000,
                "end": 135852000,
            },
            {
                "passes": ["alphagenome expression"],
                "offline": False,
                "gene": "LCT",
                "chrom": "2",
                "start": 135850000,
                "end": 135852000,
                "plan_only": False,
            },
        ),
    ],
)
async def test_remote_derive_passes_registry_030s_options_and_reports_each_pass(
    monkeypatch, make_client, tmp_path, args, expected
):
    """Registry 0.30's `derived()` options reach the client, defaulting to a snapshot-only run.

    `live` maps onto upstream's `offline` inverted, so an unasked call never spends a live
    leg; the run's own `passes` block comes back as it was sent.
    """
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    # The shape the polygon sent on 2026-11-13 (F150; the tester's raw capture): a list.
    passes_block = [
        {
            "command": "gwas",
            "status": "skipped",
            "tables": ["gwas_effects.csv"],
            "detail": "offline: this pass needs a live source (ask with offline=false)",
        }
    ]
    archive = _archive(
        {
            "derived/resolution.csv": _resolution([("2-135851076-G-A", "rs4988235", "ensembl")]),
            "check.json": json.dumps({"files_absent": [], "passes": passes_block}).encode(),
        }
    )
    seen: dict[str, Any] = {}

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            seen.update(kwargs)
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        report = (
            await client.call_tool(
                "remote_derive",
                {
                    "spec_dir": str(tmp_path),
                    "namespace": "test-sheep",
                    "name": "test_lactose",
                    **args,
                },
            )
        ).data

    assert seen == expected
    assert report.passes_report == passes_block


def test_every_pass_status_the_registry_writes_is_one_remote_derive_knows() -> None:
    """`proxy._PASS_STATUSES` is held to the registry's own `PassOutcome(command, status, …)`
    calls, read off its installed source: a status it adds fails here instead of reaching
    an author as a run."""
    written = set(
        re.findall(
            r'PassOutcome\(\s*(?:"[^"]+"|\w+)\s*,\s*"([a-z_]+)"',
            inspect.getsource(registry_passes),
        )
    )
    assert {"ran", "planned"} <= written, "the instrument"
    assert written == set(proxy._PASS_STATUSES)


async def test_remote_derive_plans_the_expression_pass_and_reads_an_unknown_status_as_not_run(
    monkeypatch, make_client, tmp_path
):
    """Registry 0.42: `plan_only` reaches the client, the pass comes back `planned` with its
    cost (the producer's sentence, `services/passes.py`), and a status the client does not
    know is read as did-not-run. `plan_only` without the expression pass is refused, since
    a stray argument is refused rather than ignored."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    passes_block = [
        {
            "command": "alphagenome expression",
            "status": "planned",
            "tables": [],
            "detail": "2,000 bp is 6,000 variants, about 90 s of Atlas time; nothing was asked",
        },
        {"command": "gwas", "status": "deferred", "tables": [], "detail": "a later release"},
    ]
    report_bytes = json.dumps({"files_absent": [], "passes": passes_block}).encode()
    archive = _archive({"check.json": report_bytes})
    seen: dict[str, Any] = {}

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            seen.update(kwargs)
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    base = {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_lactose"}
    interval = {"gene": "LCT", "chrom": "2", "start": 135850000, "end": 135852000}
    async with make_client(settings) as client:
        report = (
            await client.call_tool(
                "remote_derive",
                {**base, **interval, "passes": ["alphagenome expression", "gwas"],
                 "live": True, "plan_only": True},
            )
        ).data
        with pytest.raises(ToolError, match="plan_only"):
            await client.call_tool(
                "remote_derive", {**base, "passes": ["gwas"], "plan_only": True}
            )
    assert seen["plan_only"] is True
    assert "was planned, not run: 2,000 bp is 6,000 variants" in report.next_step
    assert "status this client does not know (deferred)" in report.next_step


#: The polygon's words at 20,001 bp (registry 0.43.6, assets/remote_derive_plan_only, 0.48.60).
_OVER_CAP_PLAN = (
    "20,001 bp is 60,003 variants, about 55 s of Atlas time; nothing was asked. This server "
    "scores at most 20,000 bp per request, so split it"
)
_OVER_CAP_REFUSAL = {
    "error": "expression_interval_too_large",
    "errors": [
        "20,001 bp, both ends counted; this server scores at most 20,000 bp per request (a gene "
        "with its flanks is ~50 minutes of Atlas time). Split the interval, or run "
        "just-dna-enricher's `alphagenome expression` on your own key."
    ],
}


async def test_a_plan_over_the_instances_cap_says_split_not_run(monkeypatch, make_client, tmp_path):
    """F326: the step said to drop `plan_only` right after the instance said it would refuse."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    call = {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_hfe",
            "gene": "HFE", "chrom": "6", "start": 26090000, "end": 26110000,
            "passes": ["alphagenome expression"], "live": True, "plan_only": True}

    async def plan(entry: dict) -> str:
        body = json.dumps({"files_absent": [], "passes": [entry]}).encode()
        archive = _archive({"check.json": body})

        class _Stub:
            def derived(self, namespace, name, spec_dir, **kwargs):
                return archive

        monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
        settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
        async with make_client(settings) as client:
            return (await client.call_tool("remote_derive", call)).data.next_step

    # Registry 0.44 (S48): the plan carries `would_refuse`, serialised as `services/derived.py`
    # writes each `PassOutcome` into check.json. The cap is read off that field, not the prose.
    def entry(would_refuse: str | None) -> dict:
        o = PassOutcome(
            "alphagenome expression", "planned", _OVER_CAP_PLAN, would_refuse=would_refuse
        )
        return {"command": o.command, "status": o.status, "detail": o.detail,
                "tables": o.tables, "would_refuse": o.would_refuse}

    over = await plan(entry(INTERVAL_TOO_LARGE))
    assert "was planned, not run: 20,001 bp is 60,003 variants" in over
    assert "Drop `plan_only`" not in over
    assert "split the interval" in over.lower() and f"`{INTERVAL_TOO_LARGE}`" in over
    assert "Drop `plan_only`" in await plan(entry(None)), "null: the run would be taken"
    # A 0.43 entry has no field: its prose is no longer matched, and the gap is said.
    older = {k: v for k, v in entry(None).items() if k != "would_refuse"}
    said = await plan(older)
    assert "did not say whether a run would be refused" in said and "Drop" not in said


def test_the_cap_code_is_the_servers() -> None:
    """Our copy of the code (the server's module is outside a consumer install) is the server's."""
    assert proxy.INTERVAL_TOO_LARGE == INTERVAL_TOO_LARGE


async def test_remote_derive_says_what_ensembls_species_answered(
    monkeypatch, make_client, tmp_path
):
    """Registry 0.44: check.json's `enrichment.species_link`, as `services/derived.py` writes it."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    link = SpeciesLinkReport(
        species="canis_lupus_familiaris", genome_build="ROS_Cfam_1.0", served=None,
        outcome="not_asked",
    ).model_dump()
    # Registry 0.46 sends the withheld rsIDs beside it, by reason.
    withheld = {"withheld_rsids": {"ref_mismatch": ["rs850683"]}, "partially_withheld_rsids": {}}
    enrichment = {"species_link": link, **withheld}
    body = json.dumps({"files_absent": [], "enrichment": enrichment}).encode()
    archive = _archive({"check.json": body})

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    base = {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_dog"}
    async with make_client(settings) as client:
        report = (await client.call_tool("remote_derive", base)).data
    assert report.species_link.outcome == "not_asked"
    assert report.withheld_rsids == {"ref_mismatch": ["rs850683"]}
    assert report.partially_withheld_rsids == {}, "said and empty, which is not null"
    assert "canis_lupus_familiaris" in report.next_step
    assert "Re-run with `live=true`" in report.next_step and "offline=false" not in report.next_step


async def test_a_refused_argument_is_not_called_a_spec_that_did_not_validate(
    monkeypatch, make_client, tmp_path
):
    """F326: a 422 about the interval sent the author to `registry_validate`, which was green."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            raise RegistryError(422, _OVER_CAP_REFUSAL)

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    call = {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_hfe",
            "gene": "HFE", "chrom": "6", "start": 26090000, "end": 26110000,
            "passes": ["alphagenome expression"], "live": True}
    async with make_client(settings) as client:
        with pytest.raises(ToolError) as refused:
            await client.call_tool("remote_derive", call)
    text = str(refused.value)
    assert "expression_interval_too_large" in text, "the instrument: the instance's words"
    assert "did not validate" not in text and "registry_validate" not in text
    assert "not about your spec" in text


async def test_a_failed_plan_says_its_own_outcome_not_the_dry_run_advice(
    monkeypatch, make_client, tmp_path
):
    """F317: the polygon answered a plan `failed`, "no Atlas client" (tester, 2026-12-23), and
    `next_step` said only "re-run with dry_run=false", a run the same instance refuses alike."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    detail = "no Atlas client, so nothing was queried: the `[atlas]` extra is not installed."
    passes_block = [
        {"command": "alphagenome expression", "status": "failed", "tables": [], "detail": detail}
    ]
    archive = _archive(
        {"check.json": json.dumps({"files_absent": [], "passes": passes_block}).encode()}
    )

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        report = (
            await client.call_tool(
                "remote_derive",
                {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_fto",
                 "gene": "FTO", "chrom": "16", "start": 53767032, "end": 53767052,
                 "passes": ["alphagenome expression"], "live": True, "plan_only": True},
            )
        ).data
    assert report.next_step.startswith(
        "The plan was not made: `alphagenome expression` came back `failed`"
    ), "the plan's outcome leads the step"
    assert ".." not in report.next_step
    assert "no Atlas client" in report.next_step
    assert "was planned, not run" not in report.next_step



async def test_a_plan_the_instance_skipped_says_its_own_outcome(monkeypatch, make_client, tmp_path):
    """Registry 0.43 (S46): a closed Atlas leg answers the expression pass `skipped` with
    `closed_because`'s sentence (on the polygon, switched on with no client, 0.42 answered
    `failed`). The plan's outcome still leads the step, in the instance's words. The sentence
    here is upstream's producer's for a switched-off leg (`leg_closed_because`): the other arm
    needs an enricher without its Atlas client, which this environment's may not be."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    reason = registry_passes.leg_closed_because(
        registry_config.Settings(proxy_alphagenome=False), "alphagenome"
    )
    assert reason and "REGISTRY_PROXY_ALPHAGENOME" in reason
    detail = f"AlphaGenome's Atlas is closed here: {reason}"
    passes_block = [
        {"command": "alphagenome expression", "status": "skipped", "tables": [], "detail": detail}
    ]
    archive = _archive(
        {"check.json": json.dumps({"files_absent": [], "passes": passes_block}).encode()}
    )

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        report = (
            await client.call_tool(
                "remote_derive",
                {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_fto",
                 "gene": "FTO", "chrom": "16", "start": 53767032, "end": 53767052,
                 "passes": ["alphagenome expression"], "live": True, "plan_only": True},
            )
        ).data
    assert report.next_step.startswith(
        "The plan was not made: `alphagenome expression` came back `skipped`"
    ), "the plan's outcome leads the step"
    assert reason.rstrip(".") in report.next_step
    assert "was planned, not run" not in report.next_step


async def test_registry_caches_names_each_closed_live_leg_with_the_instances_reason(
    make_client, monkeypatch
):
    """Registry 0.43 (S46): each live leg carries `closed_because`. The legs are built by
    upstream's own `live_legs`, so the field arrives the way the server sends it; the note names
    each closed leg with its sentence, and an open leg is not named."""
    legs = registry_passes.live_legs(
        registry_config.Settings(hint_allow_gnomad=True, proxy_alphagenome=False)
    )
    by_upstream = {leg.upstream: leg for leg in legs}
    assert by_upstream["gnomad"].open is True and by_upstream["gnomad"].closed_because is None
    closed = by_upstream["alphagenome"]
    assert closed.open is False and closed.closed_because
    report = registry_api.CacheStatusReport(
        enricher_available=True, declared_use="research", lanes=[], proxy_live_legs=legs
    )

    class _Status:
        def cache_status(self):
            return report

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Status())
    async with make_client(routed_settings()) as client:
        found = (await client.call_tool("registry_caches", {"target": "test"})).data
    carried = {leg["upstream"]: leg for leg in found.proxy_live_legs}
    assert carried["alphagenome"]["closed_because"] == closed.closed_because
    assert f"`alphagenome` ({closed.closed_because})" in found.note
    assert "`gnomad` (" not in found.note


async def test_registry_get_module_carries_drafted_from_in_all_three_states(
    make_client, monkeypatch
):
    """Registry 0.43: `drafted_from` on a module detail. Upstream's note asks the three states
    rendered apart (`dataset: null`, `[]`, `null`); the tool passes the payload through, so
    each must arrive as sent, never coalesced. The payload is upstream's `DraftedSource`."""
    sources = [
        registry_api.DraftedSource(source="clinvar", dataset="clinvar_2026-06-27").model_dump(),
        registry_api.DraftedSource(source="pmid:11325323").model_dump(),
    ]
    for sent in (sources, [], None):
        payload = {"namespace": "dna-seq", "name": "hfe", "drafted_from": sent}

        class _Detail:
            def get_module(self, namespace, name, _payload=payload):
                return _payload

        monkeypatch.setattr(research, "client_for", lambda *_a, **_k: _Detail())
        async with make_client(routed_settings()) as client:
            result = (
                await client.call_tool(
                    "registry_get_module", {"target": "prod", "namespace": "dna-seq", "name": "hfe"}
                )
            ).data
        assert result.success
        assert "drafted_from" in result.data
        assert result.data["drafted_from"] == sent
    assert sources[1]["dataset"] is None


class _LaneStub:
    """Answers as the polygon answered on 2026-11-13 for `mane` / `summary`, APOE."""

    def __init__(self) -> None:
        self.asked: list[tuple] = []

    def lane_tables(self, lane):
        self.asked.append(("tables", lane))
        return {
            "lane": lane,
            "served_from": "local",
            "tables": [{"table": "summary", "kind": "parquet", "files": 1, "keys": ["symbol"]}],
        }

    def lane_rows(self, lane, table, keys):
        self.asked.append(("rows", lane, table, keys))
        return {
            "lane": lane,
            "table": table,
            "served_from": "local",
            "rows": [{"symbol": "APOE", "chr_start": 44905796, "chr_end": 44909393}],
            "truncated": False,
        }


async def test_a_lane_lookup_reads_tables_or_rows_and_says_who_served_them(
    monkeypatch, make_client
):
    stub = _LaneStub()
    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: stub)
    async with make_client(routed_settings()) as client:
        tables = (
            await client.call_tool("registry_lane_lookup", {"lane": "mane", "target": "test"})
        ).data
        rows = (
            await client.call_tool(
                "registry_lane_lookup",
                {
                    "lane": "mane",
                    "target": "test",
                    "table": "summary",
                    "keys": {"symbol": ["APOE"]},
                },
            )
        ).data
        half = await client.call_tool(
            "registry_lane_lookup",
            {"lane": "mane", "target": "test", "table": "summary"},
            raise_on_error=False,
        )

    assert stub.asked == [
        ("tables", "mane"),
        ("rows", "mane", "summary", {"symbol": ["APOE"]}),
    ], "the half-asked call reached nothing"
    assert tables.tables and tables.tables[0]["keys"] == ["symbol"] and tables.rows is None
    assert rows.rows == [{"symbol": "APOE", "chr_start": 44905796, "chr_end": 44909393}]
    assert (rows.served_from, rows.truncated, rows.target) == ("local", False, "test")
    assert half.is_error and "together" in str(half.content)


async def test_a_lane_lookup_carries_the_lanes_terms(monkeypatch, make_client):
    """F148: rows from an NC-ND, not-redistributable lane say so where they are read.

    The terms come from upstream's own lane catalogue, the same one `registry_caches` reports
    from, so the two cannot disagree about a lane.
    """
    declared = next(c for c in routing.CACHE_LANES if c.name == "pubmind")
    assert declared.terms is not None and declared.unpublished, "the catalogue lost PubMind's terms"
    stub = _LaneStub()
    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: stub)
    async with make_client(routed_settings()) as client:
        found = (
            await client.call_tool("registry_lane_lookup", {"lane": "pubmind", "target": "test"})
        ).data

    assert found.licence == declared.terms.license == "CC-BY-NC-ND-4.0"
    assert found.licence_notice == declared.terms.notice
    assert found.redistribution == declared.unpublished
    assert found.redistribution.startswith("refused:")
    # The stub answers as a pre-0.32 registry (no `terms`), so the source is named.
    assert found.terms_from is not None and "older than 0.32" in found.terms_from


async def test_a_0_32_registry_states_the_terms_and_they_win(monkeypatch, make_client):
    """S29: since registry 0.32 the answer carries the lane's `terms` and `unpublished` as the
    deployment states them. Those are reported, not the installed catalogue's, and named so."""

    class _Lane032(_LaneStub):
        def lane_tables(self, lane):
            answer = super().lane_tables(lane)
            answer["terms"] = {"license": "CC-BY-4.0", "notice": "Attribute the deployment."}
            answer["unpublished"] = None
            return answer

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Lane032())
    async with make_client(routed_settings()) as client:
        found = (
            await client.call_tool("registry_lane_lookup", {"lane": "pubmind", "target": "test"})
        ).data
    # pubmind's installed catalogue says CC-BY-NC-ND-4.0 and refused: the registry's word wins.
    assert (found.licence, found.licence_notice) == ("CC-BY-4.0", "Attribute the deployment.")
    assert found.redistribution is None and found.terms_from == "registry"


async def test_a_0_44_registry_names_each_sources_own_licence(monkeypatch, make_client):
    """F277: MITOMAP's declared-use terms are null (CC BY refuses no use) while its licence is
    CC-BY-3.0 with an attribution duty. Registry 0.44 sends the second as `licence`; the answer
    here is built by the installed server's own `lane_terms`, so it is the shape the route sends."""
    said = lane_terms("mitomap")
    assert said.terms is None and said.licence, "MITOMAP no longer shows the F277 split"

    class _Lane044(_LaneStub):
        def lane_tables(self, lane):
            answer = super().lane_tables(lane)
            answer.update(
                terms=said.terms,
                unpublished=said.unpublished,
                licence=said.licence,
                licence_reason=said.licence_reason,
            )
            return answer

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Lane044())
    async with make_client(routed_settings()) as client:
        found = (
            await client.call_tool("registry_lane_lookup", {"lane": "mitomap", "target": "test"})
        ).data
    assert found.licence is None, "the gate stays what the registry states"
    assert [s["license"] for s in found.source_licences] == ["CC-BY-3.0"]
    assert found.source_licences[0]["attribution"]
    # The pre-0.44 stub sends no `licence`: not reported, never an empty list.
    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _LaneStub())
    async with make_client(routed_settings()) as client:
        older = (
            await client.call_tool("registry_lane_lookup", {"lane": "mitomap", "target": "test"})
        ).data
    assert (older.source_licences, older.source_licences_reason) == (None, None)


async def test_a_0_33_registry_says_which_release_answered(monkeypatch, make_client):
    """Registry 0.33 (our S34): both lane answers carry `release` and `release_unreadable`, and a
    remote read the `revision` it was pinned to. Passed through as stated; absent stays null.

    Values are real: CIViC's label as `release_label` reads it on a box pulled 2026-11-07, and
    the head commit of its published repo, `just-dna-seq/civic`, that day.
    """

    class _Lane033(_LaneStub):
        def lane_rows(self, lane, table, keys):
            answer = super().lane_rows(lane, table, keys)
            answer.update(
                served_from="remote:just-dna-seq/civic",
                release="civic_01-Nov-2026",
                release_unreadable=False,
                revision="55b72e2bef9d3a4e0f39552a524c73631662236b",
            )
            return answer

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Lane033())
    async with make_client(routed_settings()) as client:
        rows = (
            await client.call_tool(
                "registry_lane_lookup",
                {
                    "lane": "civic",
                    "target": "test",
                    "table": "summary",
                    "keys": {"symbol": ["APOE"]},
                },
            )
        ).data
        older = (
            await client.call_tool("registry_lane_lookup", {"lane": "civic", "target": "test"})
        ).data
    assert (rows.release, rows.release_unreadable) == ("civic_01-Nov-2026", False)
    assert rows.revision == "55b72e2bef9d3a4e0f39552a524c73631662236b"
    # The stub's lane_tables answers as 0.32: nothing is invented for it.
    assert (older.release, older.release_unreadable, older.revision) == (None, None, None)


async def test_a_0_35_registry_says_how_each_key_was_compared(monkeypatch, make_client):
    """Registry 0.35 (S36): lane rows say per key column how it was compared, so a short
    answer reads apart from an absent one (`apoe` finds `APOE` under a gene fold). The words
    are upstream's own, read from the compare the lane declares; absent stays null."""
    described = lane_compare("mane", "summary", "symbol").described
    assert described != "exactly", "mane's symbol lost its declared fold; pick another column"

    class _Lane035(_LaneStub):
        def lane_rows(self, lane, table, keys):
            answer = super().lane_rows(lane, table, keys)
            answer["compares"] = {"symbol": described}
            return answer

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Lane035())
    async with make_client(routed_settings()) as client:
        rows = (
            await client.call_tool(
                "registry_lane_lookup",
                {
                    "lane": "mane",
                    "target": "test",
                    "table": "summary",
                    "keys": {"symbol": ["apoe"]},
                },
            )
        ).data
        tables = (
            await client.call_tool("registry_lane_lookup", {"lane": "mane", "target": "test"})
        ).data
    assert rows.compares == {"symbol": described}
    assert tables.compares is None, "a tables answer compares nothing"


async def test_remote_derive_replaces_a_local_verification_json_whole_rather_than_crashing(
    monkeypatch, make_client, tmp_path
):
    """F149: `verification.json` is in `DERIVED_FILES` but has no row key.

    The displacement diff asked `hints.key_fields` for its key, which refuses a non-table,
    and the whole call crashed on any spec that had ever run a check. It is now replaced
    whole, with a line saying so, and the old copy is captured like every displaced file.
    """
    assert "verification.json" in DERIVED_FILES, "the case this test pins has moved upstream"
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    (tmp_path / "verification.json").write_text('{"records": []}\n')
    archive = _archive(
        {
            "derived/resolution.csv": _resolution([("2-135851076-G-A", "rs4988235", "ensembl")]),
            "derived/verification.json": b'{"records": [{"check": "server"}]}\n',
            "check.json": b'{"files_absent": []}',
        }
    )

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        report = (
            await client.call_tool(
                "remote_derive",
                {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_lactose"},
            )
        ).data

    lines = [d for d in report.decisions if d.startswith("verification.json")]
    assert len(lines) == 1 and "replaced whole" in lines[0]
    unchanged = (tmp_path / "verification.json").read_text()
    assert unchanged == '{"records": []}\n', "a dry run writes nothing"


async def test_an_unreadable_lane_reaches_the_caller_as_words_never_as_an_oserror(
    make_client, unreadable_clinvar_lane
):
    """The door, not just the decision: `registry_caches` answers with the lane unknown and
    its reason, and an offline `lookup_variant` (routed local, so upstream's resolver runs)
    answers with upstream's own warning instead of raising.

    Enricher 0.12.3 words that warning "ClinVar snapshot could not be read: could not inspect
    ..." where 0.12.0 said "clinvar was not consulted locally", so the test holds the part both
    carry: a warning naming the lane, with upstream's `LaneInspectionError` text."""
    async with make_client(offline_settings()) as client:
        lookup = await client.call_tool(
            "lookup_variant", {"rsid": "rs4988235"}, raise_on_error=False
        )
        caches = await client.call_tool("registry_caches", {"target": "test"}, raise_on_error=False)
    assert not lookup.is_error and not caches.is_error
    warnings = [
        f["message"].casefold()
        for f in (lookup.structured_content or {})["findings"]
        if f["level"] == "warning"
    ]
    assert any("clinvar" in m and "could not inspect" in m for m in warnings), warnings
    lanes = {row["lane"]: row for row in (caches.structured_content or {})["lanes"]}
    assert lanes["clinvar"]["local"] is None
    assert "could not inspect" in lanes["clinvar"]["local_reason"]


def test_every_field_of_the_registrys_lane_and_variant_answers_is_read_or_left_out() -> None:
    """RM157: registry 0.39 added `unreadable_reason`, `source` and `rsid_live_asked`, and all
    three were dropped until read. A field it adds next fails here instead."""
    lane = set(registry_api.CacheLaneStatus.model_fields)
    assert {"name", "state", "unreadable_reason"} <= lane, "the instrument"
    assert set(proxy.LANE_READ) | set(proxy.LANE_LEFT_OUT) == lane
    assert not set(proxy.LANE_READ) & set(proxy.LANE_LEFT_OUT)
    variant = set(registry_api.VariantHintReport.model_fields)
    assert {"rsid", "source", "rsid_live_asked", "rsid_warning_code"} <= variant, "the instrument"
    assert set(routing.VARIANT_HINT_READ) | set(routing.VARIANT_HINT_LEFT_OUT) == variant
    assert not set(routing.VARIANT_HINT_READ) & set(routing.VARIANT_HINT_LEFT_OUT)


async def test_remote_derive_sends_named_studies_only_with_their_pass(
    monkeypatch, make_client, tmp_path
):
    """Registry 0.44: `studies` reach the client as `study=`; either half alone is refused."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    archive = _archive(
        {"derived/resolution.csv": _resolution([("2-135851076-G-A", "rs4988235", "ensembl")])}
    )
    sent: list[dict] = []

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            sent.append(kwargs)
            return archive

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    base = {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_lactose"}
    async with make_client(settings) as client:
        await client.call_tool(
            "remote_derive",
            {**base, "passes": ["gwas-summary-stats"], "studies": ["GCST90448601"], "live": True},
        )
        assert [k["study"] for k in sent] == [["GCST90448601"]]
        assert sent[0]["passes"] == ["gwas-summary-stats"] and sent[0]["offline"] is False
        with pytest.raises(ToolError, match="add `gwas-summary-stats` to `passes`"):
            await client.call_tool("remote_derive", {**base, "studies": ["GCST90448601"]})
        with pytest.raises(ToolError, match="name the GWAS Catalog studies"):
            await client.call_tool("remote_derive", {**base, "passes": ["gwas-summary-stats"]})
        await client.call_tool("remote_derive", base)
    assert len(sent) == 2, "neither refused call reached the registry"
    assert "study" not in sent[1], "no study is sent when none was named"


async def test_remote_derive_tells_an_unavailable_pass_from_a_retired_one(
    monkeypatch, make_client, tmp_path
):
    """Registry 0.45: `gwas-summary-stats` answers `unavailable` (re-run) or `retired` (a re-run
    gets the same) where every study failed for one reason; both read `failed` before."""
    (tmp_path / "module_spec.yaml").write_text("module:\n  name: x\n")
    written = set(re.findall(r'"(unavailable|retired)"', inspect.getsource(registry_passes)))
    assert written == {"unavailable", "retired"}, "the instrument: the producer writes both"

    async def derive(status: str) -> str:
        entry = {"command": "gwas-summary-stats", "status": status, "tables": [], "detail": "x"}
        body = json.dumps({"files_absent": [], "passes": [entry]}).encode()
        archive = _archive({"check.json": body})

        class _Stub:
            def derived(self, namespace, name, spec_dir, **kwargs):
                return archive

        monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
        settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
        call = {"spec_dir": str(tmp_path), "namespace": "test-sheep", "name": "test_hfe",
                "passes": ["gwas-summary-stats"], "studies": ["GCST009391"]}
        async with make_client(settings) as client:
            return (await client.call_tool("remote_derive", call)).data.next_step

    unavailable = await derive("unavailable")
    retired = await derive("retired")
    assert "`gwas-summary-stats` came back `unavailable`" in unavailable
    assert "re-run it later" in unavailable and "same answer" not in unavailable
    assert "`gwas-summary-stats` came back `retired`" in retired
    assert "same answer" in retired and "re-run it later" not in retired
