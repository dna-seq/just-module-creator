"""`lookup_old_assembly`: which rs-number GRCh37 dbSNP records at an hg19 coordinate.

The service is answered by a mock transport from a reply captured live
(`assets/grch37_replies/README.md`), so upstream's own anchoring and filtering run on the shape the
service sends. The reply carries an HGMD record beside rs429358 at the same position, which is
what makes the rs-number filter something that could fail.
"""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
from fastmcp.exceptions import ToolError
from just_dna_enricher.grch37 import Grch37Client
from just_dna_enricher.locations import ANSWER_STORE_VAR

from just_module_creator import net
from just_module_creator.settings import Settings
from just_module_creator.tools.research import _allele_shape

REPLIES = Path(__file__).resolve().parent.parent / "assets" / "grch37_replies"
APOE_E4 = json.loads((REPLIES / "overlap_19_45411941.json").read_text())


def _online() -> Settings:
    return Settings(offline=False, _env_file=None, api_key=None)  # type: ignore[call-arg]


def _serving(monkeypatch, reply: object) -> list[str]:
    """Hand the server a GRCh37 client whose transport answers every request with `reply`."""
    asked: list[str] = []

    def _answer(request: httpx.Request) -> httpx.Response:
        asked.append(str(request.url))
        return httpx.Response(200, json=reply)

    monkeypatch.setattr(
        net,
        "new_grch37_client",
        lambda: Grch37Client(_client=httpx.Client(transport=httpx.MockTransport(_answer))),
    )
    return asked


async def test_the_rs_number_at_an_hg19_position_comes_back_without_the_hgmd_record(
    make_client, monkeypatch
):
    ids = [record["id"] for record in APOE_E4]
    assert "rs429358" in ids and any(not i.startswith("rs") for i in ids), (
        "the fixture must carry a record that is not an rs-number, or the filter is untested"
    )
    asked = _serving(monkeypatch, APOE_E4)
    async with make_client(settings=_online()) as client:
        result = await client.call_tool(
            "lookup_old_assembly", {"chrom": "19", "start": 45411941, "ref": "T", "alts": "C"}
        )
    payload = result.structured_content or {}
    assert payload["outcome"] == "recovered"
    assert payload["rsids"] == ["rs429358"]
    assert "author that rs-number instead of the coordinate" in payload["message"]
    assert asked and "19:45411941-45411941" in asked[0]


async def test_a_position_dbsnp_does_not_record_is_none_not_unchecked(make_client, monkeypatch):
    _serving(monkeypatch, [])
    async with make_client(settings=_online()) as client:
        result = await client.call_tool("lookup_old_assembly", {"chrom": "1", "start": 1})
    payload = result.structured_content or {}
    assert payload["outcome"] == "none" and payload["rsids"] == []


async def test_an_offline_server_reports_unchecked_and_asks_nothing(make_client, monkeypatch):
    asked = _serving(monkeypatch, APOE_E4)
    settings = Settings(offline=True, _env_file=None, api_key=None)  # type: ignore[call-arg]
    async with make_client(settings=settings) as client:
        result = await client.call_tool("lookup_old_assembly", {"chrom": "19", "start": 45411941})
    payload = result.structured_content or {}
    assert payload["outcome"] == "skipped_offline"
    assert payload["rsids"] == []
    assert asked == []


async def test_one_client_serves_every_call(make_client, monkeypatch):
    """Upstream: hold one per session, or its pacing gate is thrown away on every question."""
    built: list[Grch37Client] = []

    def _build() -> Grch37Client:
        client = Grch37Client(
            _client=httpx.Client(
                transport=httpx.MockTransport(lambda r: httpx.Response(200, json=APOE_E4))
            )
        )
        built.append(client)
        return client

    monkeypatch.setattr(net, "new_grch37_client", _build)
    async with make_client(settings=_online()) as client:
        for _ in range(3):
            await client.call_tool("lookup_old_assembly", {"chrom": "19", "start": 45411941})
    assert len(built) == 1


async def test_a_position_below_one_is_refused_before_any_request(make_client, monkeypatch):
    asked = _serving(monkeypatch, APOE_E4)
    async with make_client(settings=_online()) as client:
        with pytest.raises(ToolError, match="1-based"):
            await client.call_tool("lookup_old_assembly", {"chrom": "19", "start": 0})
    assert asked == []


@pytest.mark.parametrize(
    "fail",
    [
        lambda request: httpx.Response(503, json={"error": "maintenance"}),
        lambda request: (_ for _ in ()).throw(httpx.ConnectError("refused", request=request)),
    ],
)
async def test_a_service_that_cannot_answer_is_unchecked_not_none(make_client, monkeypatch, fail):
    """An outage must not read as "dbSNP records nothing here", and must not raise either."""
    monkeypatch.setattr(
        net,
        "new_grch37_client",
        lambda: Grch37Client(_client=httpx.Client(transport=httpx.MockTransport(fail))),
    )
    async with make_client(settings=_online()) as client:
        result = await client.call_tool("lookup_old_assembly", {"chrom": "19", "start": 45411941})
    payload = result.structured_content or {}
    assert payload["outcome"] == "unchecked"
    assert payload["rsids"] == []
    assert "could not be asked" in payload["message"]


def test_the_server_paces_grch37_with_a_thread_safe_gate() -> None:
    """Tools reach the one client from worker threads; upstream's own gate is not lock-safe."""
    client = net.new_grch37_client()
    assert isinstance(client.gate, net.ServiceGate)


async def test_a_none_for_given_alleles_says_it_is_not_absence(make_client, monkeypatch):
    """F152: F508del as gnomAD spells it (7:117199644 ATCT>A) finds nothing starting there, while
    Ensembl anchors its padded record one base right. Ours names that base, and never suggests
    asking without alleles, which at a padded position returns the anchor base's own record."""
    _serving(monkeypatch, [])
    async with make_client(settings=_online()) as client:
        result = await client.call_tool(
            "lookup_old_assembly", {"chrom": "7", "start": 117199644, "ref": "ATCT", "alts": "A"}
        )
    payload = result.structured_content or {}
    assert payload["outcome"] == "none"
    assert "Not evidence that dbSNP lacks the variant" in payload["next_step"]
    assert "117199645" in payload["next_step"]
    assert "without alleles" not in payload["next_step"]


async def test_an_ambiguity_names_this_tools_arguments_not_the_clis_flags(make_client, monkeypatch):
    two = [
        {**APOE_E4[1], "id": "rs429358"},
        {**APOE_E4[1], "id": "rs869189980"},
    ]
    _serving(monkeypatch, two)
    async with make_client(settings=_online()) as client:
        result = await client.call_tool("lookup_old_assembly", {"chrom": "19", "start": 45411941})
    payload = result.structured_content or {}
    assert payload["outcome"] == "ambiguous" and len(payload["rsids"]) == 2
    # Upstream's own text names the arguments since enricher 0.8.7 (RM444), so ours stays silent.
    assert "`ref`/`alts`" in payload["message"]
    assert "--ref" not in payload["message"]
    assert payload["next_step"] is None


async def test_a_second_ask_says_it_came_from_the_hosts_stored_answers(
    make_client, monkeypatch, tmp_path
):
    """0.10 (RM468): the GRCh37 client keeps answers in the host's store under the release the
    service states. The second ask is answered from disk without reaching the service, and only
    `answer_usage` tells the two answers apart, so it must say which one this was."""
    monkeypatch.setenv(ANSWER_STORE_VAR, str(tmp_path / "answers.sqlite"))
    asked: list[str] = []

    def _answer(request: httpx.Request) -> httpx.Response:
        asked.append(request.url.path)
        if request.url.path.endswith("/info/data"):
            return httpx.Response(200, json={"releases": [75]})
        return httpx.Response(200, json=APOE_E4)

    monkeypatch.setattr(
        net,
        "new_grch37_client",
        lambda: Grch37Client(_client=httpx.Client(transport=httpx.MockTransport(_answer))),
    )
    where = {"chrom": "19", "start": 45411941, "ref": "T", "alts": "C"}
    async with make_client(settings=_online()) as client:
        first = (await client.call_tool("lookup_old_assembly", where)).structured_content or {}
        second = (await client.call_tool("lookup_old_assembly", where)).structured_content or {}

    assert first["rsids"] == second["rsids"] == ["rs429358"]
    overlaps = [path for path in asked if "/overlap/" in path]
    assert len(overlaps) == 1, "the second answer must come from the store, not the service"
    assert [u.split(" release=")[1] for u in first["answer_usage"]] == [
        "ensembl_75 stored=0 live=1"
    ]
    assert [u.split(" release=")[1] for u in second["answer_usage"]] == [
        "ensembl_75 stored=1 live=0"
    ]


# HFE p.C282Y as GRCh37's overlap endpoint records it (assets/old_assembly_strand_flip_hfe), in the
# shape of the recorded reply assets/grch37_replies/overlap_19_45411941.json: compiler 0.13 (RM646)
# refuses a feature without `assembly_name`, `source` and `id`.
C282Y = [
    {
        "id": "rs1800562",
        "source": "dbSNP",
        "assembly_name": "GRCh37",
        "feature_type": "variation",
        "seq_region_name": "6",
        "strand": 1,
        "start": 26093141,
        "end": 26093141,
        "alleles": ["G", "A"],
    }
]


async def test_a_substitution_on_the_other_strand_is_never_sent_to_a_neighbouring_base(
    make_client, monkeypatch
):
    """F213: C>T is the record's G>A on the other strand. The old next_step read every `none`
    with alleles as an indel and named 26093142, whose record is another variant
    (rs1177377262). For a substitution it now names the same position, complemented."""
    _serving(monkeypatch, C282Y)
    async with make_client(settings=_online()) as client:
        result = await client.call_tool(
            "lookup_old_assembly", {"chrom": "6", "start": 26093141, "ref": "C", "alts": "T"}
        )
    payload = result.structured_content or {}
    assert payload["outcome"] == "none"
    step = payload["next_step"]
    assert "substitution" in step and "as G>A" in step
    assert "different variant, never author it" in step
    assert "one base right" not in step


@pytest.mark.parametrize(
    ("ref", "alts", "shape"),
    [
        ("C", "T", "snv"),
        ("c", "T, G", "snv"),
        ("AG", "TC", "same_length"),
        ("ATCT", "A", "indel"),
        ("A", "T,AT", "indel"),
        ("C", None, "unknown"),
        (None, "T", "unknown"),
    ],
)
def test_the_allele_shape_decides_whether_an_anchor_can_move(ref, alts, shape) -> None:
    assert _allele_shape(ref, alts) == shape


async def test_alleles_given_on_one_side_only_say_the_neighbour_is_for_an_indel_only(
    make_client, monkeypatch
):
    _serving(monkeypatch, C282Y)
    async with make_client(settings=_online()) as client:
        result = await client.call_tool(
            "lookup_old_assembly", {"chrom": "6", "start": 26093141, "ref": "C"}
        )
    step = (result.structured_content or {})["next_step"]
    assert "26093142" in step and "Only for an indel" in step


def _refusing(monkeypatch, error: str) -> None:
    """The service's measured answer for a contig it lacks (F248, curl at 2026-12-15 03:31Z)."""
    monkeypatch.setattr(
        net,
        "new_grch37_client",
        lambda: Grch37Client(
            _client=httpx.Client(
                transport=httpx.MockTransport(lambda _r: httpx.Response(400, json={"error": error}))
            )
        ),
    )


async def test_hg19s_chrm_is_place_unknown_and_our_step_asks_at_mt_by_m_number(
    make_client, monkeypatch
):
    """F248, then RM559: at `chrM:3243` A>G (m.3243A>G, rs199474657 at `MT`) the service 400s.
    Since enricher 0.12 upstream asks whether it has the place and answers `place_unknown`, with
    its own NC_001807 words. Our step is only the next ask, by `m.` number at `MT`, never the
    other strand, and does not repeat upstream's sentence."""
    _refusing(monkeypatch, "No slice found for location chrM:3243-3243")
    async with make_client(settings=_online()) as client:
        result = await client.call_tool(
            "lookup_old_assembly", {"chrom": "chrM", "start": 3243, "ref": "A", "alts": "G"}
        )
    payload = result.structured_content or {}
    assert payload["outcome"] == "place_unknown", "the instrument: upstream's RM559 verdict"
    assert "NC_001807" in payload["message"], "upstream names hg19's chrM itself"
    step = payload["next_step"]
    assert "`m.` number" in step and "`MT`" in step
    assert "NC_001807" not in step, "one fact, one home: upstream's message carries it"
    assert "other strand" not in step


async def test_an_unknown_contig_is_upstreams_to_explain_and_offers_no_strand_flip(
    make_client, monkeypatch
):
    """F248, then RM559: `chr99` gets `place_unknown`, and upstream's message says to check the
    contig and the build. We add no step: a strand flip or a neighbour cannot answer a question
    that named no GRCh37 place."""
    _refusing(monkeypatch, "No slice found for location chr99:3243-3243")
    async with make_client(settings=_online()) as client:
        bare = await client.call_tool("lookup_old_assembly", {"chrom": "chr99", "start": 3243})
        typed = await client.call_tool(
            "lookup_old_assembly", {"chrom": "chr99", "start": 3243, "ref": "A", "alts": "G"}
        )
    for result in (bare, typed):
        payload = result.structured_content or {}
        assert payload["outcome"] == "place_unknown"
        assert "contig" in payload["message"]
        assert payload["next_step"] is None


async def test_a_record_starting_here_with_other_alleles_is_shown_never_a_candidate(
    make_client, monkeypatch
):
    """Enricher 0.12: rs429358 starts at 19:45411941 as T>C. Asked for T>G, the outcome is
    `none` and rs429358 comes back in `starting_here`, for comparison, never in `rsids`."""
    _serving(monkeypatch, APOE_E4)
    async with make_client(settings=_online()) as client:
        result = await client.call_tool(
            "lookup_old_assembly", {"chrom": "19", "start": 45411941, "ref": "T", "alts": "G"}
        )
    payload = result.structured_content or {}
    assert payload["outcome"] == "none" and payload["rsids"] == []
    assert [r["rsid"] for r in payload["starting_here"]] == ["rs429358"]
    assert payload["service_error"] is None
