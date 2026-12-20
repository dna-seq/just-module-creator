"""`verify_caches`: 0.12's `cache verify`, at the directory the passes read.

Upstream's command finds each lane's directory itself and, until its RM612, skips the `.env`
that `cache status` reads, so a lane named only there verifies `absent` with exit 0 (S226). Here
each lane is handed `lane.resolve()`'s directory explicitly, and an absent or unreadable lane is
never a pass. The comparison itself is upstream's `verify_lane`; the Hub it may ask is the
network, so it is stubbed with upstream's own verdict rows.
"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest
from conftest import offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.download import VERIFY_ANSWERS, CacheFileVerification
from just_dna_enricher.lane_io import LaneInspectionError

from just_module_creator import routing
from just_module_creator.tools import caches as caches_tool


def _unreadable() -> Path:
    denied = PermissionError(13, "Permission denied")
    raise LaneInspectionError(Path("/just-dna-cache/clinvar"), denied)


@pytest.fixture
def lanes(monkeypatch, tmp_path):
    """Four real lanes, each resolving somewhere this test chose; the rest of the registry kept."""
    held = {name: tmp_path / name for name in ("civic", "mane")}
    for directory in held.values():
        directory.mkdir()
    resolvers = {
        "civic": lambda: held["civic"],
        "mane": lambda: held["mane"],
        "pharmvar": lambda: None,
        "clinvar": _unreadable,
    }
    patched = [
        dataclasses.replace(lane, resolve=resolvers[lane.name]) if lane.name in resolvers else lane
        for lane in routing.CACHE_LANES
    ]
    assert {lane.name for lane in patched} >= set(resolvers), "the instrument: real lane names"
    monkeypatch.setattr(routing, "CACHE_LANES", patched)
    asked: dict[str, Path] = {}
    answers = {
        "civic": (
            CacheFileVerification(Path("data/civic.parquet"), "equal", "sha256 matches", "m"),
            CacheFileVerification(Path("data/evidence.parquet"), "differs", "sha256 differs", "m"),
        ),
        "mane": (
            CacheFileVerification(Path("mane.parquet"), "cannot_say", "There is no record.", None),
        ),
    }

    def _verify(lane, cache, *, repair=False):
        assert not repair, "this surface never repairs"
        asked[lane.name] = cache
        return answers[lane.name]

    monkeypatch.setattr(caches_tool, "verify_lane", _verify)
    return held, asked


def test_each_lane_is_read_where_the_passes_read_it_and_absent_is_no_pass(lanes) -> None:
    held, asked = lanes
    report = caches_tool.verify_lanes(["clinvar", "pharmvar", "mane", "civic"])
    by_lane = {row.lane: row for row in report.lanes}
    assert asked == held, "verify_lane got the resolver's directory, explicitly"
    assert [row.lane for row in report.lanes] == [
        lane.name for lane in routing.CACHE_LANES if lane.name in by_lane
    ], "registry order, not the order asked"
    assert by_lane["civic"].state == "checked"
    assert set(by_lane["civic"].answers) == VERIFY_ANSWERS
    assert by_lane["civic"].answers["differs"] == 1 and by_lane["civic"].answers["equal"] == 1
    assert by_lane["civic"].problems == ["differs data/evidence.parquet: sha256 differs"]
    assert by_lane["mane"].cannot_say == {"There is no record.": 1}
    assert (by_lane["pharmvar"].state, by_lane["pharmvar"].directory) == ("absent", None)
    assert by_lane["clinvar"].state == "not_checked"
    assert "Permission denied" in (by_lane["clinvar"].reason or "")
    once = {"equal", "differs", "cannot_say"}
    assert report.totals == {a: (1 if a in once else 0) for a in VERIFY_ANSWERS}
    # One damaged file decides `false`, whatever the absent and unreadable lanes leave unknown.
    assert report.intact is False
    assert "civic" in report.next_step and "--repair" in report.next_step


def test_nothing_damaged_but_something_unknown_is_null_never_true(lanes) -> None:
    report = caches_tool.verify_lanes(["mane", "pharmvar"])
    assert report.totals["cannot_say"] == 1
    assert report.intact is None
    assert "not everything was shown intact" in report.next_step


def test_an_unknown_lane_is_refused_naming_the_lanes() -> None:
    with pytest.raises(ToolError) as refused:
        caches_tool.verify_lanes(["civic", "ensemble"])
    assert "ensemble" in str(refused.value) and "ensembl_rsid_index" in str(refused.value)


async def test_the_tool_asks_for_lanes_and_refuses_offline(make_client) -> None:
    async with make_client(routed_settings()) as client:
        with pytest.raises(ToolError, match="Name the lanes"):
            await client.call_tool("verify_caches", {"lanes": []})
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="JMC_OFFLINE"):
            await client.call_tool("verify_caches", {"lanes": ["civic"]})
