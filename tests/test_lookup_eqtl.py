"""0.14 (RM555): `lookup_eqtl` over a GTEx eQTL lane on this machine, through the in-memory client.

The lane is written in the three files upstream's reader opens (`gtex_eqtl.GTEX_EQTL_FILES`), its
notice, and a release committed through format's own `begin_snapshot_write`, as upstream's builder
commits one. The builder itself needs GTEx's full v8 archives, so the rows are a handful at HFE's
C282Y (rs1800562, GRCh38 6:26092913 G>A): what is under test is upstream's real reader and the
three states this tool keeps apart.
"""

import dataclasses
from pathlib import Path
from typing import Any

import httpx
import polars as pl
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.gtex_eqtl import (
    GTEX_EQTL_SIGNIFICANT,
    GTEX_EQTL_TESTED_GENES,
    GTEX_EQTL_TESTED_VARIANTS,
    GTEX_EQTL_TISSUES,
    SNAPSHOT_DATA_DIRNAME,
)
from just_dna_enricher.gtex_eqtl import (
    lookup_eqtl as lookup_eqtl_reader,
)
from just_dna_enricher.gtex_eqtl_build import SNAPSHOT_LICENSE_FILENAME
from just_dna_enricher.locations import GTEX_EQTL_CACHE_VAR
from just_dna_format.snapshot import SnapshotRelease, begin_snapshot_write
from just_dna_registry.client import RegistryError
from just_dna_registry.models.api import EqtlHintReport, HintCost

from just_module_creator.settings import Settings
from just_module_creator.tools import research

_HFE = "ENSG00000010704.18"
_C282Y = {"chrom": "6", "start": 26092913, "ref": "G", "alt": "A"}
#: An allele in no tested-variant row: GTEx never asked about it.
_UNTESTED = {"chrom": "6", "start": 26092914, "ref": "C", "alt": "T"}


@pytest.fixture
def lane(tmp_path: Path) -> Path:
    tissues = sorted(GTEX_EQTL_TISSUES)
    liver = next(t for t in tissues if t == "Liver")
    blood = next(t for t in tissues if t == "Whole_Blood")
    root = tmp_path / "gtex_eqtl"
    data = root / SNAPSHOT_DATA_DIRNAME
    data.mkdir(parents=True)
    frames = {
        GTEX_EQTL_TESTED_VARIANTS: pl.DataFrame(
            {"chrom": ["6"], "start": [26092913], "ref": ["G"], "alt": ["A"]}
        ),
        GTEX_EQTL_TESTED_GENES: pl.DataFrame(
            {
                "chrom": ["6", "6"],
                "tss": [26087281, 26087281],
                "gene_id": [_HFE, _HFE],
                "tissue": [liver, blood],
            }
        ),
        GTEX_EQTL_SIGNIFICANT: pl.DataFrame(
            {
                "chrom": ["6"],
                "start": [26092913],
                "ref": ["G"],
                "alt": ["A"],
                "gene_id": [_HFE],
                "gene_symbol": ["HFE"],
                "tissue": [liver],
                "slope": [-0.21],
                "slope_se": [0.05],
                "pval_nominal": [3.2e-5],
            }
        ),
    }
    for name, frame in frames.items():
        frame.write_parquet(data / name)
    (root / SNAPSHOT_LICENSE_FILENAME).write_text("GTEx v8 test notice\n", encoding="utf-8")
    release = SnapshotRelease.model_validate(
        {
            "dataset": "gtex_v8",
            "source_release": "v8",
            "genome_build": "GRCh38",
            "row_counts": {name: frame.height for name, frame in frames.items()},
        }
    )
    begin_snapshot_write(root).commit(release)
    return root


async def _lookup(make_client, lane: Path, **query: object):
    async with make_client(offline_settings()) as client:
        return (await client.call_tool("lookup_eqtl", {"lane": str(lane), **query})).data


async def test_the_three_states_stay_apart(make_client, lane: Path) -> None:
    found = await _lookup(make_client, lane, **_C282Y)
    assert found.state == "significant" and found.release == "gtex_v8"
    assert [(e.gene_symbol, e.tissue) for e in found.significant] == [("HFE", "Liver")]
    assert (found.effect_allele, found.other_allele, found.tested_pairs) == ("A", "G", 2)
    null = await _lookup(make_client, lane, **_C282Y, tissue="Whole_Blood")
    assert null.state == "tested_null" and null.significant == [] and null.tested_pairs == 1
    assert "tested null" in null.next_step
    never = await _lookup(make_client, lane, **_UNTESTED)
    assert never.state == "untested" and never.tested_pairs == 0
    assert "says nothing either way" in never.next_step


async def test_no_lane_and_an_unreadable_lane_are_refusals_not_untested(
    make_client, tmp_path: Path, monkeypatch
) -> None:
    empty = tmp_path / "no_cache"
    empty.mkdir()
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(empty))
    monkeypatch.setenv(GTEX_EQTL_CACHE_VAR, str(empty / "gtex_eqtl"))
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="provision_caches") as missing:
            await client.call_tool("lookup_eqtl", _C282Y)
        assert "not" in str(missing.value) and "untested" in str(missing.value)
        broken = tmp_path / "broken"
        (broken / SNAPSHOT_DATA_DIRNAME).mkdir(parents=True)
        with pytest.raises(ToolError, match="could not be read"):
            await client.call_tool("lookup_eqtl", {"lane": str(broken), **_C282Y})


class _EqtlRegistry:
    """The registry's side of `GET /hint/eqtl`, built as registry 0.45's `run_eqtl` builds it:
    upstream's `lookup_eqtl` over the deployment's copy, `asdict` into `EqtlHintReport` with
    its cost. The producer, not our reading of it, so a route that misread a field shows here."""

    def __init__(self, reference: Path | None, refuse: Exception | None = None) -> None:
        self.reference = reference
        self.refuse = refuse
        self.asked: list[dict[str, object]] = []

    def hint_eqtl(self, **query: Any) -> EqtlHintReport:
        self.asked.append(query)
        if self.refuse is not None:
            raise self.refuse
        assert self.reference is not None
        answer = lookup_eqtl_reader(self.reference, **query)
        return EqtlHintReport(
            **dataclasses.asdict(answer),
            terms=None,
            licence=None,
            licence_reason=None,
            unpublished=None,
            cost=HintCost(served_from=["gtex_eqtl"]),
        )


def _routed(route: str) -> Settings:
    return Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=False,
        snapshot_route=route,
        proxy_target="test",
    )


def _no_local_lane(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    empty = tmp_path / "no_cache"
    empty.mkdir()
    monkeypatch.setenv("JUST_DNA_PIPELINES_CACHE_DIR", str(empty))
    monkeypatch.setenv(GTEX_EQTL_CACHE_VAR, str(empty / "gtex_eqtl"))


async def test_with_no_lane_here_the_registrys_copy_answers_and_says_so(
    make_client, lane: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Registry 0.45's `hint_eqtl`: a machine without the lane gets the deployment's answer,
    the three states kept apart, and `route` names the registry."""
    _no_local_lane(tmp_path, monkeypatch)
    stub = _EqtlRegistry(lane)
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    async with make_client(_routed("auto")) as client:
        found = (await client.call_tool("lookup_eqtl", _C282Y)).data
        null = (await client.call_tool("lookup_eqtl", {**_C282Y, "tissue": "Whole_Blood"})).data
        never = (await client.call_tool("lookup_eqtl", _UNTESTED)).data
    assert stub.asked[0] == {**_C282Y, "gene_id": None, "tissue": None}
    assert found.route.answered_by == "registry"
    assert found.state == "significant"
    assert [(e.gene_symbol, e.slope) for e in found.significant] == [("HFE", -0.21)]
    assert (found.effect_allele, found.tested_pairs) == ("A", 2)
    assert null.state == "tested_null" and null.tested_pairs == 1
    assert never.state == "untested" and "says nothing either way" in never.next_step


async def test_a_lane_here_is_read_here_unless_the_route_says_registry(
    make_client, lane: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv(GTEX_EQTL_CACHE_VAR, str(lane))
    stub = _EqtlRegistry(lane)
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    async with make_client(_routed("auto")) as client:
        here = (await client.call_tool("lookup_eqtl", _C282Y)).data
    assert here.route.answered_by == "local" and here.state == "significant"
    assert stub.asked == []
    async with make_client(_routed("registry")) as client:
        out = (await client.call_tool("lookup_eqtl", _C282Y)).data
    assert out.route.answered_by == "registry" and len(stub.asked) == 1


@pytest.mark.parametrize(
    ("refusal", "says"),
    [
        (RegistryError(503, "snapshot_unavailable"), "holds no GTEx eQTL snapshot"),
        (RegistryError(404, "Not Found"), "arrived in registry 0.45"),
        (httpx.ConnectError("name resolution failed"), "did not answer"),
    ],
)
async def test_a_registry_that_cannot_answer_is_a_refusal_never_untested(
    make_client, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, refusal, says
) -> None:
    _no_local_lane(tmp_path, monkeypatch)
    stub = _EqtlRegistry(None, refuse=refusal)
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    async with make_client(_routed("auto")) as client:
        with pytest.raises(ToolError, match="Nothing was looked up") as refused:
            await client.call_tool("lookup_eqtl", _C282Y)
    assert says in str(refused.value)
    assert "untested" in str(refused.value) and "provision_caches" in str(refused.value)


async def test_offline_never_routes_out(
    make_client, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _no_local_lane(tmp_path, monkeypatch)
    stub = _EqtlRegistry(None)
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    async with make_client(offline_settings()) as client:
        with pytest.raises(ToolError, match="No GTEx eQTL lane"):
            await client.call_tool("lookup_eqtl", _C282Y)
    assert stub.asked == []
