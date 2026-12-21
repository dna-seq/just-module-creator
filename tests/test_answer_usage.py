"""0.10 (RM468): which lookup answers came from the host's stored answers.

The enricher keeps live answers in a host-wide store and counts, per run, how many subjects it
served from disk. A lookup outside a run opens its own and nobody reads the count, so a stored
answer reaches the caller looking live. Each lookup tool opens the run around the upstream call
and returns the count; `lookup_old_assembly` is covered end to end in `test_old_assembly.py`.
Here the upstream call is stood in for by one that counts into the caller's run the way a
store-backed client does, so a tool that forgets the run returns an empty list and fails.
"""

from __future__ import annotations

from typing import Any

import pytest
from conftest import offline_settings
from just_dna_enricher.answer_store import AnswerRun
from just_dna_enricher.identifiers import GeneStatus
from just_dna_enricher.literature import LiteratureResult
from just_dna_enricher.lookup import CitationHint, LookupClients, TraitStatus, VariantHint

from just_module_creator.settings import Settings
from just_module_creator.tools import passes, research


def _counting(hint: Any):
    def upstream(**_: Any) -> Any:
        AnswerRun.current().count("https://eutils.ncbi.nlm.nih.gov/pubmed", "2026", stored=1)
        return hint

    return upstream


@pytest.mark.parametrize(
    ("tool", "upstream", "hint", "arguments"),
    [
        ("lookup_variant", "lookup_variant", VariantHint(rsid="rs4988235"), {"rsid": "rs4988235"}),
        ("lookup_citation", "lookup_citation", CitationHint(pmid="11788828"), {"pmid": "11788828"}),
    ],
)
async def test_a_lookup_says_how_many_answers_came_from_the_store(
    make_client, monkeypatch, answer_store_on, tool: str, upstream: str, hint: Any, arguments: dict
) -> None:
    monkeypatch.setattr(research.enricher_lookup, upstream, _counting(hint))
    async with make_client(offline_settings()) as client:
        data = (await client.call_tool(tool, arguments)).structured_content or {}

    assert data["answer_usage"] == [
        "Answer store https://eutils.ncbi.nlm.nih.gov/pubmed release=2026 stored=1 live=0"
    ]


async def test_the_literature_pass_says_how_many_answers_came_from_the_store(
    make_client, monkeypatch, tmp_path, answer_store_on
) -> None:
    """The literature pass asks PubMed's `esummary` once per batch; outside one answer run each
    batch opened its own, asked the release again and dropped its count."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    def enrich_literature(*_: Any, **__: Any) -> LiteratureResult:
        AnswerRun.current().count(
            "https://eutils.ncbi.nlm.nih.gov/pubmed", "2026", stored=4, live=1
        )
        return LiteratureResult(rows=[])

    monkeypatch.setattr(passes, "enrich_literature", enrich_literature)
    async with make_client(offline_settings()) as client:
        data = (
            await client.call_tool("enrich_literature_pass", {"spec_dir": str(spec)})
        ).structured_content or {}

    assert data["answer_usage"] == [
        "Answer store https://eutils.ncbi.nlm.nih.gov/pubmed release=2026 stored=4 live=1"
    ]


async def test_with_the_store_off_the_line_says_every_answer_was_asked_live(
    make_client, monkeypatch, tmp_path
) -> None:
    """0.11 (RM486): an off store reports live lookups only, under its own wording, so the line
    cannot be misread as a store that served nothing. The conftest turns the store off."""
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")

    def enrich_literature(*_: Any, **__: Any) -> LiteratureResult:
        AnswerRun.current().count("https://eutils.ncbi.nlm.nih.gov/pubmed", "2026", live=5)
        return LiteratureResult(rows=[])

    monkeypatch.setattr(passes, "enrich_literature", enrich_literature)
    async with make_client(offline_settings()) as client:
        data = (
            await client.call_tool("enrich_literature_pass", {"spec_dir": str(spec)})
        ).structured_content or {}

    assert data["answer_usage"] == [
        "Live lookups (answer store off) https://eutils.ncbi.nlm.nih.gov/pubmed live=5"
    ]


async def test_a_gene_check_uses_the_servers_one_client_set(make_client, monkeypatch) -> None:
    """Upstream asks for one held `LookupClients`: a fresh set per call reopens a connection and
    loses its pacing state. `lookup_identifier` used to let upstream build one per question."""
    seen: list[object] = []

    def lookup_gene(symbol: str, *, clients: object = None) -> GeneStatus:
        seen.append(clients)
        return GeneStatus(symbol=symbol, state="approved", hgnc_id="HGNC:6614")

    monkeypatch.setattr(research.enricher_lookup, "lookup_gene", lookup_gene)
    online = Settings(offline=False, api_key=None, _env_file=None)  # type: ignore[call-arg]
    async with make_client(online) as client:
        data = (
            await client.call_tool("lookup_identifier", {"kind": "gene", "identifier": "LCT"})
        ).structured_content or {}

    assert data["state"] == "approved"
    assert len(seen) == 1 and isinstance(seen[0], LookupClients)


async def test_an_obsolete_trait_carries_the_terms_its_record_says_to_consider(
    make_client, monkeypatch
) -> None:
    """Enricher 0.12 (RM558, F249): an obsolete term's `consider` CURIEs are candidates, never
    folded into `current`. A gene has no such field, so its `consider` is null, not empty."""

    def lookup_trait(curie: str, *, clients: object = None) -> TraitStatus:
        return TraitStatus(curie=curie, state="obsolete", consider=("HP_0000011",))

    monkeypatch.setattr(research.enricher_lookup, "lookup_trait", lookup_trait)
    monkeypatch.setattr(
        research.enricher_lookup,
        "lookup_gene",
        lambda symbol, *, clients=None: GeneStatus(symbol=symbol, state="approved"),
    )
    online = Settings(offline=False, api_key=None, _env_file=None)  # type: ignore[call-arg]
    async with make_client(online) as client:
        trait = (
            await client.call_tool(
                "lookup_identifier", {"kind": "trait", "identifier": "MONDO_0001445"}
            )
        ).structured_content or {}
        gene = (
            await client.call_tool("lookup_identifier", {"kind": "gene", "identifier": "LCT"})
        ).structured_content or {}
    assert (trait["state"], trait["current"], trait["consider"]) == (
        "obsolete", None, ["HP_0000011"]
    )
    assert gene["consider"] is None
