"""RM175: `lookup_litvar_gene` lists the nodes LitVar2 holds under a gene, by tier.

LitVar is answered by a mock transport from upstream's recorded listing for HFE
(`assets/litvar_gene_nodes/`), matched on the exact request URL. Three states stay apart:
answered, none, and unchecked.
"""

from __future__ import annotations

import dataclasses
import json
from collections import Counter
from pathlib import Path

import httpx
import pytest
from conftest import offline_settings
from just_dna_enricher.litvar import VALID_LITVAR_NODE_TIER, LitvarNode, parse_repr_lines

from just_module_creator import net
from just_module_creator.models import LitvarNodeRow
from just_module_creator.settings import Settings
from just_module_creator.tools import research

SLICE = Path(__file__).resolve().parent.parent / "assets" / "litvar_gene_nodes"
INDEX: dict[str, dict] = json.loads((SLICE / "index.json").read_text())
HFE_URL = "https://www.ncbi.nlm.nih.gov/research/litvar2-api/variant/search/gene/HFE"


def _recorded() -> list[LitvarNode]:
    body = (SLICE / INDEX[HFE_URL]["file"]).read_text()
    return [LitvarNode.parse(record) for record in parse_repr_lines(body)]


def _online() -> Settings:
    return Settings(
        offline=False,
        snapshot_route="local",
        _env_file=None,  # type: ignore[call-arg]
        api_key=None,
    )


async def _ask(monkeypatch, make_client, settings, answer, **arguments):
    asked: list[str] = []

    def _transport(request: httpx.Request) -> httpx.Response:
        asked.append(str(request.url))
        return answer(request)

    monkeypatch.setattr(
        net,
        "new_litvar_http",
        lambda contact: httpx.Client(transport=httpx.MockTransport(_transport)),
    )
    async with make_client(settings) as client:
        report = (await client.call_tool("lookup_litvar_gene", arguments)).data
    return report, asked


def _replay(request: httpx.Request) -> httpx.Response:
    entry = INDEX.get(str(request.url))
    if entry is None:
        raise AssertionError(f"a request the recording never answered: {request.url}")
    return httpx.Response(entry["status"], content=(SLICE / entry["file"]).read_bytes())


def test_the_recording_holds_several_tiers_and_nodes_without_identity():
    """The denominator: the cases below are on disk, or a test passes on nothing."""
    nodes = _recorded()
    tiers = Counter(n.tier for n in nodes)
    assert len(tiers) >= 3 and len(nodes) >= 500
    assert any(not n.rsid and not n.clingen_id for n in nodes)


async def test_a_gene_is_grouped_by_the_tiers_upstream_gave_and_ranked_by_papers(
    monkeypatch, make_client
):
    nodes = _recorded()
    report, asked = await _ask(monkeypatch, make_client, _online(), _replay, gene="HFE", limit=5)
    assert asked == [HFE_URL]
    assert report.state == "answered" and report.reason is None
    assert report.total_nodes == len(nodes)
    by_tier = Counter(n.tier for n in nodes)
    assert {row.tier: row.nodes for row in report.tiers} == dict(by_tier)
    assert {row.tier for row in report.tiers} <= VALID_LITVAR_NODE_TIER
    for row in report.tiers:
        stated = [n.pmid_count for n in nodes if n.tier == row.tier and n.pmid_count is not None]
        assert (row.counted, row.paper_node_links) == (len(stated), sum(stated))
    assert report.without_identity == sum(1 for n in nodes if not n.rsid and not n.clingen_id)
    assert len(report.nodes) == 5
    counts = [row.pmid_count for row in report.nodes]
    assert counts == sorted(counts, reverse=True)
    assert counts[0] == max(n.pmid_count or 0 for n in nodes)
    assert any(row.rsid == "rs1800562" for row in report.nodes), "C282Y is HFE's most cited allele"


def test_a_node_that_stated_no_count_is_not_a_zero():
    found = [
        LitvarNode(node_id="litvar@rs1800562##", tier="rsid", rsid="rs1800562", pmid_count=3),
        LitvarNode(node_id="litvar@rs1799945##", tier="rsid", rsid="rs1799945", pmid_count=None),
    ]
    report = research._litvar_gene_report("HFE", found, limit=10)
    (row,) = report.tiers
    assert (row.nodes, row.counted, row.paper_node_links) == (2, 1, 3)
    assert [n.pmid_count for n in report.nodes] == [3, None], "an unstated count ranks last"


async def test_a_symbol_litvar_holds_nothing_under_is_none(monkeypatch, make_client):
    def _not_found(request):
        return httpx.Response(400, json={"detail": "Variant not found"})

    report, asked = await _ask(monkeypatch, make_client, _online(), _not_found, gene="NOTAGENE1")
    assert asked and report.state == "none"
    assert report.total_nodes == 0 and report.nodes == [] and report.tiers == []


@pytest.mark.parametrize(
    ("fail", "reason"),
    [
        (lambda request: httpx.Response(503, text="maintenance"), "unreachable"),
        (lambda request: httpx.Response(410, text="gone"), "retired"),
    ],
)
async def test_a_service_that_cannot_answer_is_unchecked_never_none(
    monkeypatch, make_client, fail, reason
):
    report, _ = await _ask(monkeypatch, make_client, _online(), fail, gene="HFE")
    assert (report.state, report.reason, report.total_nodes) == ("unchecked", reason, None)
    assert report.tiers == [] and "Nothing is known" in report.next_step
    # RM178: an outage is cleared by asking again, a retired endpoint only by an upgrade.
    assert ("ask again later" in report.next_step) is (reason == "unreachable")
    assert ("re-run will not help" in report.next_step) is (reason == "retired")


async def test_offline_asks_nothing(monkeypatch, make_client):
    report, asked = await _ask(monkeypatch, make_client, offline_settings(), _replay, gene="HFE")
    assert asked == []
    assert (report.state, report.reason) == ("unchecked", "offline")


def test_every_litvar_node_field_has_a_home_in_the_row():
    """Upstream's dataclass against our map, two independent producers (RM175)."""
    upstream = {f.name for f in dataclasses.fields(LitvarNode)}
    assert "pmid_count" in upstream, "the enumeration lost the field it is anchored on"
    assert set(research.LITVAR_NODE_FIELDS) == upstream
    assert set(research.LITVAR_NODE_FIELDS.values()) <= set(LitvarNodeRow.model_fields)
