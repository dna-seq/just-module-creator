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
from just_dna_enricher.lookup import CitationHint, VariantHint

from just_module_creator.tools import research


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
    make_client, monkeypatch, tool: str, upstream: str, hint: Any, arguments: dict
) -> None:
    monkeypatch.setattr(research.enricher_lookup, upstream, _counting(hint))
    async with make_client(offline_settings()) as client:
        data = (await client.call_tool(tool, arguments)).structured_content or {}

    assert data["answer_usage"] == [
        "Answer store https://eutils.ncbi.nlm.nih.gov/pubmed release=2026 stored=1 live=0"
    ]
