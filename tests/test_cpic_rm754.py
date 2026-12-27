"""Upstream RM754: no phenytoin or fosphenytoin drafted from CPIC until just-dna 0.15.1.

The drafter drops CPIC's HLA-B condition, so `draft --gene CYP2C9 --drug phenytoin` writes "No
adjustments needed" (strong) where CPIC says not to use the drug for HLA-B*15:02 carriers, and the
published snapshot carries the same fault. Upstream asked every consumer to draft none until its
fix (compiler correspondence, 2026-12-27). Delete this file with the guard once 0.15.1 is locked.
"""

import pytest
from conftest import offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.pgx_draft import PgxDraftResult

from just_module_creator.tools import passes, proxy


def _spec(tmp_path):
    spec = tmp_path / "spec"
    spec.mkdir()
    (spec / "module_spec.yaml").write_text("module:\n  name: spec\n", encoding="utf-8")
    return spec


async def test_a_local_cpic_draft_of_phenytoin_is_refused_and_another_drug_drafts(
    make_client, tmp_path, monkeypatch
):
    spec = _spec(tmp_path)
    asked: list[tuple] = []

    def _draft(*_a, drugs=(), **_k):
        asked.append(tuple(drugs))
        return PgxDraftResult()

    monkeypatch.setattr(passes, "draft_gene", _draft)
    call = {"spec_dir": str(spec), "use": "non-commercial", "offline": True, "gene": "CYP2C9"}
    async with make_client(offline_settings()) as client:
        # Offline too: the published snapshot carries the same fault, so it is no way round.
        with pytest.raises(ToolError, match=r"phenytoin.*RM754"):
            await client.call_tool("draft_from_cpic", {**call, "drugs": ["Phenytoin"]})
        with pytest.raises(ToolError, match=r"fosphenytoin.*HLA-B\*15:02"):
            await client.call_tool(
                "draft_from_cpic", {**call, "drugs": ["celecoxib", " fosphenytoin "]}
            )
        # The denominator: a drug RM754 does not touch still reaches upstream.
        await client.call_tool("draft_from_cpic", {**call, "drugs": ["celecoxib"]})

    assert asked == [("celecoxib",)], "a refused draft reached upstream"


async def test_a_registry_cpic_draft_of_phenytoin_is_refused_before_the_upload(
    make_client, tmp_path, monkeypatch
):
    spec = _spec(tmp_path)
    sent: list[dict] = []

    class _Recorder:
        def draft(self, spec_dir, **kwargs):
            sent.append(kwargs)
            raise RuntimeError("503 snapshot_unavailable: clinpgx")

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Recorder())
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        refused = await client.call_tool(
            "remote_draft",
            {"spec_dir": str(spec), "source": "cpic", "drugs": ["phenytoin"]},
            raise_on_error=False,
        )
        # Another source naming the drug is not RM754's path, and still goes out.
        await client.call_tool(
            "remote_draft",
            {"spec_dir": str(spec), "source": "clinpgx", "drugs": ["phenytoin"]},
            raise_on_error=False,
        )

    assert refused.is_error
    assert "RM754" in str(refused.content)
    assert [k["source"] for k in sent] == ["clinpgx"], "the CPIC draft was uploaded"
