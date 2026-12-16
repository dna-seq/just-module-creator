"""`paper_citations` says how many papers cite this one, not how many it listed (F270)."""

from __future__ import annotations

import httpx
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError

from just_module_creator import net
from just_module_creator.discovery import SEMANTICSCHOLAR, Discovery, citation_graph
from just_module_creator.net import HttpService, NetworkServices, ServiceGate, build_services

FEDER = "PMID:8696333"  # Feder 1996, the paper that named HFE


def _services(monkeypatch, tmp_path, total: httpx.Response, *, cut: bool):
    """Semantic Scholar answering two citing papers, with `next` when the list was cut."""
    monkeypatch.setattr(net, "_JITTER", lambda _state: 0.0)
    asked: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        asked.append(request.url.path.rsplit("/", 1)[-1])
        if request.url.path.endswith("/references"):
            return total  # the withheld list: the answer under test
        if not request.url.path.endswith("/citations"):
            return total
        papers = [{"citingPaper": {"paperId": str(n), "title": f"Paper {n}"}} for n in (1, 2)]
        rest = {"next": 2} if cut else {}
        return httpx.Response(200, json={"offset": 0, "data": papers, **rest})

    service = HttpService(name="s2", base_url="https://s2.test", gate=ServiceGate(interval=0.0))
    service._client = httpx.Client(transport=httpx.MockTransport(handler))
    services: NetworkServices = build_services(offline_settings(workspace=str(tmp_path)))

    def only_s2(_self: Discovery, name: str) -> HttpService:
        assert name == SEMANTICSCHOLAR
        return service

    monkeypatch.setattr(Discovery, "service", only_s2)
    return services, asked


def test_a_cut_list_says_so_and_gives_the_whole_count(monkeypatch, tmp_path) -> None:
    services, asked = _services(
        monkeypatch, tmp_path, httpx.Response(200, json={"citationCount": 3972}), cut=True
    )
    graph = citation_graph(services, paper_id=FEDER, direction="citing", limit=2)
    assert (len(graph.papers), graph.truncated, graph.total) == (2, True, 3972)
    assert asked == ["citations", FEDER]


def test_a_list_that_ended_is_its_own_total_and_costs_one_request(monkeypatch, tmp_path) -> None:
    services, asked = _services(monkeypatch, tmp_path, httpx.Response(500), cut=False)
    graph = citation_graph(services, paper_id=FEDER, direction="citing", limit=20)
    assert (graph.truncated, graph.total) == (False, 2)
    assert asked == ["citations"]


def test_a_total_that_could_not_be_asked_is_unknown_and_the_papers_stay(
    monkeypatch, tmp_path
) -> None:
    services, _ = _services(monkeypatch, tmp_path, httpx.Response(404), cut=True)
    graph = citation_graph(services, paper_id=FEDER, direction="citing", limit=2)
    assert (len(graph.papers), graph.truncated, graph.total) == (2, True, None)


def test_a_list_the_publisher_withholds_is_not_an_empty_one(monkeypatch, tmp_path) -> None:
    withheld = httpx.Response(200, json={"data": None})
    services, _ = _services(monkeypatch, tmp_path, withheld, cut=False)
    graph = citation_graph(services, paper_id=FEDER, direction="cited_by", limit=20)
    assert (graph.total, graph.truncated, graph.sources[0].results) == (None, None, None)
    assert "withholds" in (graph.sources[0].reason or "")


async def test_a_limit_the_source_refuses_is_refused_before_asking(client) -> None:
    with pytest.raises(ToolError, match="1 to 1000"):
        await client.call_tool("paper_citations", {"pmid": "8696333", "limit": 1001})
