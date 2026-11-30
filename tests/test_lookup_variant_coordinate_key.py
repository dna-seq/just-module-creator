"""F179: a coordinate key that names an rsID but brings back no ClinVar call says so.

The enricher 0.9.0's coordinate key answered `clin_sig []` and `loci []` for HFE C282Y
(6:26092913 G>A, ClinVar pathogenic) while `checked` listed clinvar and `rsid_candidates`
named rs1800562. Upstream owns the fix; this layer states the limit rather than re-asking.
"""

from __future__ import annotations

from typing import Any

from conftest import offline_settings
from just_dna_enricher.lookup import VariantHint

from just_module_creator.tools import research

_COORDINATE = {"chrom": "6", "start": 26092913, "ref": "G", "alts": "A"}


def _coordinate_answer() -> VariantHint:
    # The shape the tester recorded at 0.9.0 for the coordinate key.
    hint = VariantHint(rsid=None)
    hint.rsid_candidates = ["rs1800562"]
    hint.checked = {"clinvar", "ensembl"}
    return hint


async def _call(monkeypatch, make_client, hint: VariantHint, args: dict) -> Any:
    monkeypatch.setattr(research.enricher_lookup, "lookup_variant", lambda **_: hint)
    async with make_client(offline_settings()) as client:
        return (await client.call_tool("lookup_variant", args)).data


def _ours(data: Any) -> list[Any]:
    return [f for f in data.findings if f.source == "just-module-creator"]


async def test_an_empty_call_beside_a_candidate_rsid_is_named_as_unreached(
    monkeypatch, make_client
):
    data = await _call(monkeypatch, make_client, _coordinate_answer(), _COORDINATE)

    assert data.rsid_candidates == ["rs1800562"] and data.clin_sig == []
    [warning] = _ours(data)
    assert warning.level == "warning"
    assert "rs1800562" in warning.message
    assert "`rsid`" in warning.message
    assert data.clin_sig == [], "stated, never filled: no ClinVar record is invented here"


async def test_an_rsid_key_or_an_answered_call_gets_no_such_warning(monkeypatch, make_client):
    answered = _coordinate_answer()
    answered.clin_sig = [{"clin_sig": "pathogenic", "review_stars": 2}]
    data = await _call(monkeypatch, make_client, answered, _COORDINATE)
    assert data.clin_sig, "the haystack: a call came back"
    assert _ours(data) == []

    data = await _call(
        monkeypatch, make_client, _coordinate_answer(), {"rsid": "rs1800562", **_COORDINATE}
    )
    assert data.rsid_candidates == ["rs1800562"], "the haystack: same shape, rsid given"
    assert _ours(data) == []
