"""`search_trait_terms` — a trait CURIE picked from candidates rather than recalled (RM28).

The payloads are the shape OLS4's `/api/search` returned on 2026-11-16 for the case RM28 records:
"lifespan" finds the current `OBA_VT0005372` ("life span determination trait"), and "longevity"
finds the current `EFO_0007796`, which is "parental longevity" and the wrong trait for a lifespan
module, beside the obsolete `EFO_0004300`, whose record points to `OBA_VT0005372`. Frozen here,
because a test that needs the network reports an outage as a defect.
"""

from __future__ import annotations

import re

import httpx
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.identifiers import TraitStatus
from just_dna_format.spec import StudyRow

from just_module_creator import traitsearch
from just_module_creator.net import HttpService, ServiceGate
from just_module_creator.settings import Settings
from just_module_creator.tools import research


def _docs(*docs: dict, found: int | None = None) -> dict:
    return {"response": {"numFound": len(docs) if found is None else found, "docs": list(docs)}}


_CURRENT = _docs(
    {
        "short_form": "EFO_0007796",
        "label": "parental longevity",
        "ontology_prefix": "EFO",
        "description": [
            "length of an individual's parents' life, either taken individually (paternal or "
            "maternal longevity) or in combination and sometimes used as an indicator of an "
            "individual longevity"
        ],
    },
    {
        "short_form": "MONDO_0015903",
        "label": "hyperalphalipoproteinemia",
        "ontology_prefix": "MONDO",
    },
    found=3,
)
_OBSOLETE = _docs(
    {
        "short_form": "EFO_0004300",
        "label": "obsolete_longevity",
        "ontology_prefix": "EFO",
        "description": ["The  length of time of an organism's life."],
    }
)


def _service(handler) -> HttpService:
    """A real `HttpService` over a mock transport: the code under test is the whole call path."""
    service = HttpService(
        name="ols4_search", base_url=traitsearch.OLS4_BASE, gate=ServiceGate(interval=0.0)
    )
    service._client = httpx.Client(transport=httpx.MockTransport(handler))  # noqa: SLF001
    return service


def _ols(current: dict | int, obsolete: dict | int, asked: list[httpx.Request]):
    """Answer by whether `obsoletes=true` was sent; an int is an HTTP status to fail with."""

    def handler(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        payload = obsolete if request.url.params.get("obsoletes") == "true" else current
        if isinstance(payload, int):
            return httpx.Response(payload)
        return httpx.Response(200, json=payload)

    return handler


def _successor(curie: str) -> TraitStatus:
    assert curie == "EFO_0004300", curie
    return TraitStatus(
        curie=curie, state="obsolete", label="obsolete_longevity", replaced_by="OBA_VT0005372"
    )


def test_obsolete_terms_are_kept_with_their_successor() -> None:
    """RM28's case: the obsolete record is the one that names the right term."""
    asked: list[httpx.Request] = []
    result = traitsearch.search(
        _service(_ols(_CURRENT, _OBSOLETE, asked)), "longevity", successor=_successor
    )

    assert result.current is not None and result.obsolete is not None
    assert [h.curie for h in result.current] == ["EFO_0007796", "MONDO_0015903"]
    assert result.current[0].description is not None
    assert result.current[0].description.startswith("length of an individual's parents' life")
    assert result.current_found == 3
    (gone,) = result.obsolete
    assert (gone.curie, gone.state, gone.replaced_by) == (
        "EFO_0004300",
        "obsolete",
        "OBA_VT0005372",
    )
    assert gone.replacement_checked == "obsolete"
    # Two searches, one of them for obsolete terms, both on the defining ontology only.
    assert sorted(str(r.url.params.get("obsoletes")) for r in asked) == ["None", "true"]
    assert {r.url.params["local"] for r in asked} == {"true"}
    assert {r.url.params["ontology"] for r in asked} == {"efo,mondo,oba,hp"}


def test_an_imported_copy_is_dropped_even_if_the_server_sends_it() -> None:
    """`isDefiningOntology=true` was the first flag tried and OLS4 ignored it, returning
    `PR_000009681` under EFO for "longevity" (2026-11-16), an id upstream's checker answers
    `unchecked`. `local=true` works today; this pins the second guard, which reads the
    server's own `is_defining_ontology` and holds whatever the flag does."""
    imported = _docs(
        {
            "short_form": "EFO_0007796",
            "label": "parental longevity",
            "ontology_prefix": "EFO",
            "is_defining_ontology": True,
        },
        {
            "short_form": "PR_000009681",
            "label": "ceramide synthase 5",
            "ontology_prefix": "EFO",
            "is_defining_ontology": False,
        },
    )
    asked: list[httpx.Request] = []
    result = traitsearch.search(
        _service(_ols(imported, _OBSOLETE, asked)), "longevity", successor=_successor
    )
    assert result.current is not None
    assert [h.curie for h in result.current] == ["EFO_0007796"]


def test_a_failed_half_is_unknown_never_empty() -> None:
    """The obsolete search failing must not read as 'no obsolete term exists'."""
    asked: list[httpx.Request] = []
    result = traitsearch.search(
        _service(_ols(_CURRENT, 404, asked)), "longevity", successor=_successor
    )

    assert result.current is not None and len(result.current) == 2
    assert result.obsolete is None
    assert result.obsolete_found is None
    assert len(result.failures) == 1 and result.failures[0].startswith("obsolete terms:")


def test_an_unreadable_answer_is_a_failure_not_an_empty_result() -> None:
    asked: list[httpx.Request] = []
    result = traitsearch.search(
        _service(_ols({"unexpected": True}, _OBSOLETE, asked)), "longevity", successor=_successor
    )
    assert result.current is None
    assert any("no `response` block" in f for f in result.failures)


def test_the_default_ontologies_are_the_ones_the_format_names() -> None:
    """A fact this repo cannot generate, compared with the format's own field description.

    The description is prose ("EFO/MONDO/OBA/HP trait ontology id(s)..."), so the anchor is
    read first: if the prefixes ever left it, this fails on the anchor rather than passing on
    an empty set.
    """
    description = StudyRow.model_fields["trait_efo_id"].description or ""
    named = set(re.findall(r"\b([A-Z]{2,})\b", description.split(" trait", 1)[0]))
    assert "EFO" in named, description
    assert {o.upper() for o in traitsearch.DEFAULT_ONTOLOGIES} == named


async def test_the_tool_returns_both_halves_and_says_how_to_choose(
    make_client, monkeypatch
) -> None:
    asked: list[httpx.Request] = []
    service = _service(_ols(_CURRENT, _OBSOLETE, asked))
    monkeypatch.setattr(research, "_ols_service", lambda _services: service)
    monkeypatch.setattr(research.enricher_lookup, "lookup_trait", _successor)

    networked = Settings(offline=False, _env_file=None)  # type: ignore[call-arg]
    async with make_client(networked) as client:
        result = await client.call_tool(
            "search_trait_terms", {"query": "longevity", "ontologies": ["EFO", "oba"], "limit": 5}
        )
    report = result.data
    assert report.ontologies == ["efo", "oba"]
    assert {r.url.params["ontology"] for r in asked} == {"efo,oba"}
    assert {r.url.params["rows"] for r in asked} == {"5"}
    assert [t.curie for t in report.current] == ["EFO_0007796", "MONDO_0015903"]
    assert report.obsolete[0].replaced_by == "OBA_VT0005372"
    assert "lookup_identifier" in report.next_step
    assert "not by position" in report.next_step


def test_the_next_step_claims_no_successor_state_and_names_an_empty_replaced_by() -> None:
    """F243 and F249, on the tester's real terms: EFO_0006513's successor MONDO_0021001 is
    listed current in the same answer, so that much is known at no cost; nothing else about a
    successor's state is. MONDO_0001445 names no replaced-by, while its record lists HP_0000011
    to consider, which upstream does not read: the answer must not read as a dead end."""
    term = traitsearch.TermHit
    result = traitsearch.TermSearch(
        current=[term("MONDO_0021001", "hereditary hemochromatosis", "MONDO", "current")],
        obsolete=[
            term(
                "EFO_0006513",
                "obsolete_hereditary hemochromatosis",
                "EFO",
                "obsolete",
                replaced_by="MONDO_0021001",
                replacement_checked="obsolete",
            ),
            term(
                "MONDO_0001445",
                "obsolete neurogenic bladder",
                "MONDO",
                "obsolete",
                replacement_checked="obsolete",
            ),
        ],
        current_found=1,
        obsolete_found=2,
        failures=[],
        refused=False,
    )
    step = research._trait_term_search("hemochromatosis", ("mondo", "efo"), result).next_step
    assert "current successor" not in step
    assert "MONDO_0021001 also listed under `current`" in step
    assert "1 obsolete term(s) name no replaced-by" in step and "consider" in step
    assert "lookup_identifier" in step


async def test_a_refused_request_is_named_as_the_arguments_fault(make_client, monkeypatch) -> None:
    """F157: a 4xx is the request's fault, and "try again later" would send the reader round."""

    asked: list[httpx.Request] = []
    service = _service(_ols(400, 400, asked))
    monkeypatch.setattr(research, "_ols_service", lambda _services: service)
    networked = Settings(offline=False, _env_file=None)  # type: ignore[call-arg]
    async with make_client(networked) as client:
        result = await client.call_tool("search_trait_terms", {"query": "longevity"})
    report = result.data
    assert report.current is None and report.obsolete is None
    assert len(report.failures) == 2
    assert "refused the request" in report.next_step
    assert "later" not in report.next_step


def test_an_outage_says_nothing_about_existence() -> None:
    """Both halves unreadable, and not refused: a gap, never "no such term".

    Built on the formatter rather than through the tool, because a real 5xx is retried with
    backoff and would only slow the suite."""

    gone = traitsearch.TermSearch(
        current=None,
        obsolete=None,
        current_found=None,
        obsolete_found=None,
        failures=["current terms: ols4_search: HTTP 503", "obsolete terms: ols4_search: HTTP 503"],
    )
    report = research._trait_term_search("longevity", traitsearch.DEFAULT_ONTOLOGIES, gone)
    assert report.current is None and report.obsolete is None
    assert "says nothing about whether a term exists" in report.next_step


async def test_a_misspelt_ontology_is_refused_not_read_as_no_match(
    make_client, monkeypatch
) -> None:
    """F157: OLS4's search ignores an ontology it does not hold, so `ebo` would read as the trait
    having no term. Only names outside the default four are checked."""

    asked: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        asked.append(request)
        if request.url.path.endswith("/ontologies/ebo"):
            return httpx.Response(404)
        if request.url.path.endswith("/ontologies/go"):
            return httpx.Response(200, json={"ontologyId": "go"})
        return httpx.Response(200, json=_docs())

    service = _service(handler)
    monkeypatch.setattr(research, "_ols_service", lambda _services: service)
    networked = Settings(offline=False, _env_file=None)  # type: ignore[call-arg]
    async with make_client(networked) as client:
        with pytest.raises(ToolError, match="no ontology named ebo"):
            await client.call_tool(
                "search_trait_terms", {"query": "longevity", "ontologies": ["efo", "ebo"]}
            )
        assert [r.url.path for r in asked] == ["/ols4/api/ontologies/ebo"]

        asked.clear()
        result = await client.call_tool(
            "search_trait_terms", {"query": "longevity", "ontologies": ["go"]}
        )
    assert result.data.current == [] and result.data.obsolete == []
    assert asked[0].url.path == "/ols4/api/ontologies/go"
    assert "No term matched" in result.data.next_step


async def test_limit_is_capped_before_anything_is_asked(make_client) -> None:
    networked = Settings(offline=False, _env_file=None)  # type: ignore[call-arg]
    async with make_client(networked) as client:
        with pytest.raises(ToolError, match="between 1 and 100"):
            await client.call_tool("search_trait_terms", {"query": "longevity", "limit": 101})


async def test_the_tool_refuses_offline(make_client) -> None:
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError):
            await client.call_tool("search_trait_terms", {"query": "longevity"})


def test_the_service_is_built_once_on_its_own_gate() -> None:

    class _Services:
        def __init__(self) -> None:
            self._extra: list[HttpService] = []

        def register(self, service: HttpService) -> HttpService:
            self._extra.append(service)
            return service

        def contact_email(self) -> str:
            return "someone@example.org"

    services = _Services()
    first = research._ols_service(services)  # type: ignore[arg-type]
    assert research._ols_service(services) is first  # type: ignore[arg-type]
    assert len(services._extra) == 1
    assert first.base_url == traitsearch.OLS4_BASE
