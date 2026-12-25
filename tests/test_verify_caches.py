"""`verify_caches`: upstream's `caches.verify_lanes` (RM612, 0.13), read as ours.

Upstream picks each lane's directory where `cache status` looks, `.env` included, and checks it;
what is ours is the reading: `cache status`'s word beside each lane, `absent` and an unreadable
lane never a pass, Kleene over the lanes. The placement is measured on upstream's real call with
lanes pointed at directories this test made; the verdict rows that need a lane's record (and the
Hub, which is the network) are upstream's own dataclasses, stubbed.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from conftest import offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.caches import LaneVerification as UpstreamLaneVerification
from just_dna_enricher.download import VERIFY_ANSWERS, CacheFileVerification

from just_module_creator import routing
from just_module_creator.models import LaneVerification
from just_module_creator.tools import caches as caches_tool

LANES = {lane.name: lane for lane in routing.CACHE_LANES}


@pytest.fixture
def placed(monkeypatch, tmp_path):
    """Three real lanes, each pointed by its own variable at a directory this test made.

    `pharmvar`: an empty directory (`absent`). `cpic`: a stray download and no snapshot
    (`occupied`). `mane`: one file and no record of it.
    """
    places = {name: tmp_path / name for name in ("pharmvar", "cpic", "mane")}
    for name, directory in places.items():
        directory.mkdir()
        monkeypatch.setenv(LANES[name].env_var, str(directory))
    (places["cpic"] / "download.part").write_text("interrupted", encoding="utf-8")
    (places["mane"] / "mane.parquet").write_bytes(b"PAR1")
    return places


def test_upstream_looks_where_the_lane_variable_points_and_absent_is_no_pass(placed) -> None:
    report = caches_tool.verify_lanes(["mane", "pharmvar", "cpic"])
    by_lane = {row.lane: row for row in report.lanes}
    assert set(by_lane) == {"mane", "pharmvar", "cpic"}, "the instrument: each lane answered"
    assert [row.lane for row in report.lanes] == [name for name in LANES if name in by_lane], (
        "registry order, not the order asked"
    )
    for name, directory in placed.items():
        assert by_lane[name].directory == str(directory), f"{name}: where its variable points"
        assert by_lane[name].env_var == LANES[name].env_var
    assert (by_lane["pharmvar"].state, by_lane["pharmvar"].lane_state) == ("absent", "absent")
    assert by_lane["cpic"].lane_state == "occupied"
    assert by_lane["cpic"].state in {"checked", "not_checked"}
    assert by_lane["cpic"].answers.get("equal", 0) == 0, "a stray download is never intact"
    assert report.intact is not True, "an absent lane is never a pass"


@pytest.fixture
def answered(monkeypatch, tmp_path):
    """Upstream's answer for five lanes, as its own dataclasses. `clinvar`'s lookup raised a
    non-`OSError` before naming a directory, the one way `looked_in` is None (F330): an
    `OSError` such as a refused permission comes back with the directory named."""
    civic, mane, cpic, pharmvar = (tmp_path / n for n in ("civic", "mane", "cpic", "pharmvar"))
    rows = {
        "clinvar": UpstreamLaneVerification(
            lane=LANES["clinvar"],
            looked_in=None,
            files=(CacheFileVerification(Path("."), "cannot_say", "KeyError: 'release'", None),),
        ),
        "pharmvar": UpstreamLaneVerification(lane=LANES["pharmvar"], looked_in=pharmvar, files=()),
        "cpic": UpstreamLaneVerification(
            lane=LANES["cpic"],
            looked_in=cpic,
            files=(
                CacheFileVerification(
                    Path("download.part"), "cannot_say", "There is no record.", None
                ),
            ),
        ),
        "civic": UpstreamLaneVerification(
            lane=LANES["civic"],
            looked_in=civic,
            files=(
                CacheFileVerification(Path("data/civic.parquet"), "equal", "sha256 matches", "m"),
                CacheFileVerification(
                    Path("data/evidence.parquet"), "differs", "sha256 differs", "m"
                ),
            ),
        ),
        "mane": UpstreamLaneVerification(
            lane=LANES["mane"],
            looked_in=mane,
            files=(
                CacheFileVerification(
                    Path("mane.parquet"), "cannot_say", "There is no record.", None
                ),
            ),
        ),
    }
    held = {"clinvar": "unreadable", "pharmvar": "absent", "cpic": "occupied"}

    def _verify(names):
        assert not isinstance(names, str)
        return [rows[name] for name in LANES if name in rows and (not names or name in names)]

    def _status(lanes):
        return [
            type("S", (), {"lane": lane, "state": held.get(lane.name, "present")}) for lane in lanes
        ]

    monkeypatch.setattr(caches_tool, "upstream_verify_lanes", _verify)
    monkeypatch.setattr(caches_tool, "lane_status", _status)
    return {"civic": civic}


def test_upstreams_verdicts_are_read_lane_by_lane_and_one_damaged_file_decides(answered) -> None:
    report = caches_tool.verify_lanes(["clinvar", "pharmvar", "mane", "civic", "cpic"])
    by_lane = {row.lane: row for row in report.lanes}
    assert (by_lane["cpic"].state, by_lane["cpic"].lane_state) == ("checked", "occupied")
    assert by_lane["civic"].lane_state == "present"
    assert by_lane["civic"].state == "checked"
    assert set(by_lane["civic"].answers) == VERIFY_ANSWERS
    assert by_lane["civic"].answers["differs"] == 1 and by_lane["civic"].answers["equal"] == 1
    assert by_lane["civic"].problems == ["differs data/evidence.parquet: sha256 differs"]
    assert by_lane["mane"].cannot_say == {"There is no record.": 1}
    assert by_lane["pharmvar"].state == "absent"
    assert (by_lane["clinvar"].state, by_lane["clinvar"].directory) == ("not_checked", None)
    assert by_lane["clinvar"].reason == (
        "the lookup raised before naming a directory: KeyError: 'release'"
    )
    counts = {"equal": 1, "differs": 1, "cannot_say": 2}
    assert report.totals == {a: counts.get(a, 0) for a in VERIFY_ANSWERS}
    # One damaged file decides `false`, whatever the absent and unreadable lanes leave unknown.
    assert report.intact is False
    env_var = LANES["civic"].env_var
    assert (
        f"{env_var}={answered['civic']} just-dna-enricher cache verify --repair --only civic"
        in report.next_step
    ), "the directory pinned by the lane's variable, so `.env` cannot pick another (S226)"


def test_nothing_damaged_but_something_unknown_is_null_never_true(answered) -> None:
    report = caches_tool.verify_lanes(["mane", "pharmvar"])
    assert report.totals["cannot_say"] == 1
    assert report.intact is None
    assert "not everything was shown intact" in report.next_step


def test_a_lane_the_hub_has_moved_past_is_sent_to_the_re_pull_not_called_unrecorded() -> None:
    """RM165: upstream's own reason for a pulled ClinVar lane after the Hub published 2026-12-08.

    Measured on this machine's `clinvar_2026-11-29` lane (26 files, every one this reason). The
    step used to read it as "built here, or pulled before pull records existed", which sends an
    author nowhere; `provision_caches` with the lane named re-pulls it (upstream's RM420).
    """
    reason = "The hub publishes another release than the one on disk."
    row = LaneVerification(
        lane="clinvar",
        state="checked",
        lane_state="present",
        answers={a: (26 if a == "cannot_say" else 0) for a in VERIFY_ANSWERS},
        cannot_say={reason: 26},
    )
    report = caches_tool._report([row])
    assert report.intact is None
    assert "not everything was shown intact" in report.next_step
    assert "provision_caches(dry_run=false, lanes=[...])" in report.next_step
    assert "another release than the one on disk" in report.next_step


def test_a_lane_nobody_could_read_is_named_with_the_hosts_repair_not_the_two_readings() -> None:
    """F320: the tester's `chmod 000` copy of `dbsnp_history` answered `lane_state: unreadable`,
    two `cannot_say` naming `Errno 13`; the step spent itself on the Hub-release and no-record
    readings, closed "Neither is damage", and offered a re-pull that cannot fix a permission."""
    reason = "[Errno 13] Permission denied: 'data/dbsnp_history.parquet'"
    row = LaneVerification(
        lane="dbsnp_history",
        state="checked",
        lane_state="unreadable",
        answers={a: (2 if a == "cannot_say" else 0) for a in VERIFY_ANSWERS},
        cannot_say={reason: 2},
    )
    report = caches_tool._report([row])
    assert report.intact is None
    assert report.next_step.startswith("dbsnp_history could not be read")
    assert "Fix the access on the host" in report.next_step
    # A readable lane with no record keeps the old step, without the permission sentence.
    plain = caches_tool._report([row.model_copy(update={"lane_state": "present"})])
    assert "not everything was shown intact" in plain.next_step
    assert "could not be read" not in plain.next_step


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


_F322_STATES = json.loads(
    (
        Path(__file__).parent.parent / "assets/cache_lane_states_0_42/verify_caches_0_48_58.json"
    ).read_text(encoding="utf-8")
)["verify_caches"]


@pytest.mark.parametrize("state", sorted(_F322_STATES))
def test_an_unreadable_lane_is_said_in_every_branch_and_at_its_real_width(state) -> None:
    """F322: the tester's eight answers from 0.48.58 (`assets/cache_lane_states_0_42`), each a real
    `verify_caches` call on a `cp -a` copy with one file, a directory or a record made unreadable.
    The sentence used to live in the no-damage arm (damage anywhere hid an unread lane) and said
    "no file in it was compared" where its own answer carried `equal: 1`."""
    recorded = _F322_STATES[state]
    rows = [LaneVerification.model_validate(lane) for lane in recorded["lanes"]]
    report = caches_tool._report(rows)
    assert report.intact == recorded["intact"], "the verdict is not what moved"
    unreadable = [r for r in rows if r.lane_state == "unreadable"]
    if not unreadable:
        assert "unreadable" not in report.next_step
        return
    assert report.next_step.startswith(unreadable[0].lane), "the host's own repair leads"
    for row in unreadable:
        compared = sum(n for answer, n in row.answers.items() if answer != "cannot_say")
        if compared:
            assert f"{row.lane} was read in part ({compared} file(s) compared" in report.next_step
            assert f"{row.lane} could not be read, so no file" not in report.next_step
        else:
            whole = f"{row.lane} could not be read, so no file in it was compared"
            assert whole in report.next_step
    for row in rows:
        if row.answers.get("differs") or row.answers.get("missing"):
            assert f"--repair --only {row.lane}" in report.next_step, "the damage is still said"
            if row.lane_state == "unreadable":
                assert "are floors" in report.next_step


def test_the_f322_answers_cover_both_symptoms() -> None:
    """The instrument: the asset holds a partly-read lane and an unread lane beside damage."""
    assert {
        "damaged_file_unreadable",
        "second_lane_unreadable_this_one_damaged",
        "mixed_one_file_unreadable_one_damaged",
        "readable_control_one_byte_flipped",
    } <= set(_F322_STATES)
