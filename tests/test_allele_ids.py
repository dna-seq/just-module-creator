"""RM151: `lookup_variant(allele_ids=true)` names the ClinGen allele ids LitVar lists for an rsID.

LitVar is answered by a mock transport from upstream's recorded slice (`assets/litvar_rsid_nodes/`),
matched on the exact request URL, so a node id built from the grammar instead of echoed fails here.
Four outcomes stay apart: listed, a node listing none, no node, and nothing established.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
import pytest
from conftest import offline_settings
from just_dna_enricher.litvar import LitvarClient
from just_dna_enricher.lookup import VariantHint

from just_module_creator import alleles, net
from just_module_creator.settings import Settings
from just_module_creator.tools import research

SLICE = Path(__file__).resolve().parent.parent / "assets" / "litvar_rsid_nodes"
INDEX: dict[str, dict] = json.loads((SLICE / "index.json").read_text())


def _replay(asked: list[str]) -> httpx.MockTransport:
    def _answer(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        asked.append(url)
        entry = INDEX.get(url)
        if entry is None:
            raise AssertionError(f"a request the recording never answered: {url}")
        return httpx.Response(entry["status"], content=(SLICE / entry["file"]).read_bytes())

    return httpx.MockTransport(_answer)


def _client(asked: list[str]) -> LitvarClient:
    return LitvarClient(client=httpx.Client(transport=_replay(asked)), gate=net.ServiceGate(0.0))


def test_the_recording_holds_each_case_the_tests_name():
    """The denominator: every case below has its answer on disk, or a test passes on nothing."""
    files = {entry["file"] for entry in INDEX.values()}
    for rsid in ("rs146519482", "rs1800562", "rs9366637", "rs776994377"):
        assert f"autocomplete_{rsid}.json" in files
    for rsid in ("rs146519482", "rs1800562", "rs9366637"):
        assert f"node_{rsid}.json" in files


def test_a_multi_allelic_rsid_returns_each_caid():
    answer = alleles.litvar_allele_ids(_client([]), "rs146519482")
    assert answer.state == "listed"
    assert answer.caids == ["CA346923", "CA354214"]
    assert answer.node_id == "litvar@rs146519482##"


def test_a_single_allele_rsid_returns_its_one_caid():
    answer = alleles.litvar_allele_ids(_client([]), "rs1800562")
    assert (answer.state, answer.caids) == ("listed", ["CA113795"])


def test_a_node_listing_no_id_and_no_node_are_both_empty_and_told_apart():
    listed_none = alleles.litvar_allele_ids(_client([]), "rs9366637")
    absent = alleles.litvar_allele_ids(_client([]), "rs776994377")
    assert listed_none.caids == [] and listed_none.state == "indexed_without_ids"
    assert listed_none.node_id == "litvar@rs9366637##"
    assert absent.caids == [] and absent.state == "not_indexed" and absent.node_id is None


@pytest.mark.parametrize(
    ("fail", "reason"),
    [
        (lambda request: httpx.Response(503, text="maintenance"), "index_unreachable"),
        (lambda request: httpx.Response(410, text="gone"), "index_retired"),
    ],
)
def test_an_index_that_cannot_answer_is_unchecked_never_empty(fail, reason):
    client = LitvarClient(
        client=httpx.Client(transport=httpx.MockTransport(fail)), gate=net.ServiceGate(0.0)
    )
    answer = alleles.litvar_allele_ids(client, "rs1800562")
    assert (answer.state, answer.caids, answer.reason) == ("unchecked", None, reason)


def test_the_gate_shares_ncbis_keyless_budget_and_never_runs_at_the_keyed_rate():
    keyless = net.ServiceGate(interval=1 / 3)
    assert net.litvar_gate(keyless) is keyless
    keyed = net.ServiceGate(interval=0.1)
    own = net.litvar_gate(keyed)
    assert own is not keyed and own.interval == pytest.approx(1 / 3)


# ── through the tool ────────────────────────────────────────────────────────────────────────


def _hint() -> VariantHint:
    hint = VariantHint(rsid="rs1800562")
    hint.loci = [{"chrom": "6", "start": 26092913, "ref": "G", "alts": "A"}]
    return hint


async def _lookup(monkeypatch, make_client, settings: Settings, args: dict) -> tuple[Any, list]:
    asked: list[str] = []
    monkeypatch.setattr(research.enricher_lookup, "lookup_variant", lambda **_: _hint())
    monkeypatch.setattr(
        net, "new_litvar_http", lambda contact: httpx.Client(transport=_replay(asked))
    )
    async with make_client(settings) as client:
        result = await client.call_tool("lookup_variant", args)
    return result.structured_content or {}, asked


def _online() -> Settings:
    return Settings(
        offline=False, snapshot_route="local", _env_file=None, api_key=None  # type: ignore[call-arg]
    )


async def test_not_asked_is_null(monkeypatch, make_client):
    payload, asked = await _lookup(monkeypatch, make_client, _online(), {"rsid": "rs1800562"})
    assert payload["clingen_alleles"] is None and asked == []


async def test_the_ids_arrive_named_with_their_source_and_without_the_position_label(
    monkeypatch, make_client
):
    node = json.loads((SLICE / "node_rs1800562.json").read_text())
    assert "pathogenic" in node["data_clinical_significance"], "the fixture must carry the label"
    payload, asked = await _lookup(
        monkeypatch, make_client, _online(), {"rsid": "rs1800562", "allele_ids": True}
    )
    ids = payload["clingen_alleles"]
    assert ids["source"] == "litvar" and ids["caids"] == ["CA113795"]
    assert "resolution.csv" in ids["refusal"]
    assert "pathogenic" not in json.dumps(ids)
    assert payload["clin_sig"] == []
    assert asked, "LitVar was never asked"


async def test_offline_asks_nothing_and_says_unchecked(monkeypatch, make_client):
    payload, asked = await _lookup(
        monkeypatch, make_client, offline_settings(), {"rsid": "rs1800562", "allele_ids": True}
    )
    ids = payload["clingen_alleles"]
    assert (ids["state"], ids["caids"], ids["reason"]) == ("unchecked", None, "offline")
    assert asked == []


async def test_a_coordinate_key_is_unchecked_for_want_of_an_rsid(monkeypatch, make_client):
    payload, asked = await _lookup(
        monkeypatch, make_client, _online(), {"chrom": "6", "start": 26092913, "allele_ids": True}
    )
    ids = payload["clingen_alleles"]
    assert (ids["state"], ids["reason"]) == ("unchecked", "no_rsid") and asked == []
