"""Registry 0.44: `registry_lane_lookup` reads the instance's two lane refusals by code.

`503 lane_unreachable` is a re-run; `404 lane_not_available` is a lane that instance does not
serve, which no re-run changes. The bodies are the shape the registry's lanes router answers
(`_refusal`: `{"error": code, "errors": [message]}`), with the messages its lane service writes
(`services/lanes.py`, 0.44.0), raised as its client raises a non-2xx answer.
"""

from __future__ import annotations

import pytest
from conftest import routed_settings
from fastmcp.exceptions import ToolError
from just_dna_registry import RegistryError

from just_module_creator.tools import proxy

_UNREACHABLE = RegistryError(
    503,
    {
        "error": "lane_unreachable",
        "errors": [
            "this box does not hold gtex_eqtl, and the hub did not answer for "
            "just-dna-seq/gtex_eqtl: re-run"
        ],
    },
)
_NOT_AVAILABLE = RegistryError(
    404,
    {
        "error": "lane_not_available",
        "errors": ["this box does not hold mane, and it has no published repo to read from"],
    },
)


@pytest.mark.parametrize(
    ("refusal", "reading", "not_said"),
    [
        (_UNREACHABLE, "Re-run the same call", "registry_caches"),
        (_NOT_AVAILABLE, "`registry_caches` says which lanes it holds", "Re-run the same call"),
    ],
)
async def test_a_lane_refusal_says_whether_a_re_run_helps(
    monkeypatch, make_client, refusal, reading, not_said
):
    class _Refusing:
        def lane_tables(self, lane):
            raise refusal

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Refusing())
    async with make_client(routed_settings()) as client:
        with pytest.raises(ToolError) as refused:
            await client.call_tool("registry_lane_lookup", {"lane": "mane", "target": "test"})
    text = str(refused.value)
    assert refusal.detail["error"] in text, "the instrument: the instance's code reached us"
    assert reading in text and not_said not in text, text


async def test_the_description_says_an_absent_eqtl_row_is_not_no_eqtl(client):
    tools = {t.name: t for t in await client.list_tools()}
    description = tools["registry_lane_lookup"].description or ""
    assert "gtex_eqtl" in description
    for table in ("significant", "tested_variants", "tested_genes"):
        assert f"`{table}`" in description, table
