"""RM148 (issue #7): `variants_in_region` lists the Ensembl snapshot's records in a gene or window.

The core here is a real DuckDB `ensembl_variations` table the enricher's own reader opens, so
the reader runs as it does on a provisioned machine; only its size is small. The rows are real
CFTR records around F508del (rs113993960), spelled as the split lane stores them (one row per
ALT, a site's ALTs padded to one shared ref), and their trimmed spelling below is what
`lookup_variant` printed for rs113993960 on the real lane (2026-12-21).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import duckdb
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError

from just_module_creator.settings import Settings
from just_module_creator.tools import research

#: (chrom, start, id, ref, alt) exactly as the real split lane stores them (read 2026-12-21 off
#: `/just-dna-cache/ensembl_variations`): one row per ALT, a site's ALTs padded to one shared ref.
CORE_ROWS = [
    ("7", 117559590, "rs113993960", "ATCT", "A"),
    ("7", 117559590, "rs113993960", "ATCT", "ATCTTCT"),
    ("7", 117559590, "rs1801178", "A", "G"),
    ("7", 117559590, "rs1801178", "A", "T"),
    ("7", 117559593, "rs753920616", "T", "A"),
    # Inside CFTR's span, outside the window below.
    ("7", 117592169, "rs1800100", "C", "T"),
    # Another contig (MTHFR).
    ("1", 11796321, "rs1801133", "G", "A"),
]

#: MANE's CFTR row (Select), as the real lane gave `gene_span("CFTR")` on 2026-12-21.
CFTR_SPAN = ("CFTR", "7", 117480025, 117668665)


@pytest.fixture
def ensembl_core(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    db = tmp_path / "ensembl" / "ensembl_variations.duckdb"
    db.parent.mkdir()
    con = duckdb.connect(str(db))
    con.execute(
        "CREATE TABLE ensembl_variations "
        "(chrom VARCHAR, start BIGINT, id VARCHAR, ref VARCHAR, alt VARCHAR)"
    )
    con.executemany("INSERT INTO ensembl_variations VALUES (?, ?, ?, ?, ?)", CORE_ROWS)
    con.close()
    monkeypatch.setenv("JUST_DNA_ENSEMBL_CACHE", str(db))
    return db


@pytest.fixture
def mane_lane(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    lane = tmp_path / "mane"
    (lane / "data").mkdir(parents=True)
    con = duckdb.connect(":memory:")
    con.execute(
        "CREATE TABLE mane (symbol VARCHAR, grch38_chr VARCHAR, chr_start BIGINT, "
        "chr_end BIGINT, mane_status VARCHAR)"
    )
    con.execute("INSERT INTO mane VALUES (?, ?, ?, ?, 'MANE Select')", list(CFTR_SPAN))
    target = str(lane / "data" / "summary.parquet").replace("'", "''")
    con.execute(f"COPY mane TO '{target}' (FORMAT PARQUET)")
    con.close()
    monkeypatch.setenv("JUST_DNA_MANE_CACHE", str(lane))
    return lane


@pytest.fixture
def no_ensembl(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    empty = tmp_path / "no_ensembl"
    empty.mkdir()
    monkeypatch.setenv("JUST_DNA_ENSEMBL_CACHE", str(empty))


async def _call(make_client, args: dict[str, Any], settings: Settings | None = None) -> Any:
    async with make_client(settings or offline_settings()) as client:
        return (await client.call_tool("variants_in_region", args)).data


async def test_a_window_lists_each_alt_in_position_order_spelled_as_lookup_variant(
    make_client, ensembl_core
) -> None:
    data = await _call(make_client, {"chrom": "7", "start": 117559588, "end": 117559596})

    got = [(r.rsid, r.chrom, r.start, r.ref, r.alt) for r in data.rows]
    assert got == [
        # Trimmed: the insertion stored padded to the site's shared ref, ATCT>ATCTTCT, reads
        # A>ATCT, as `lookup_variant` gives rs113993960's loci.
        ("rs113993960", "7", 117559590, "ATCT", "A"),
        ("rs113993960", "7", 117559590, "A", "ATCT"),
        ("rs1801178", "7", 117559590, "A", "G"),
        ("rs1801178", "7", 117559590, "A", "T"),
        ("rs753920616", "7", 117559593, "T", "A"),
    ]
    assert data.truncated is False and data.next_step is None
    assert (data.chrom, data.start, data.end, data.gene) == ("7", 117559588, 117559596, None)
    assert data.route.answered_by == "local"
    assert data.route.lanes_local == ["ensembl"]


async def test_a_cut_list_says_so_and_where_to_resume(make_client, ensembl_core) -> None:
    data = await _call(
        make_client, {"chrom": "7", "start": 117559588, "end": 117559596, "limit": 3}
    )

    assert data.truncated is True
    assert len(data.rows) == 3
    assert data.next_step is not None and f"start={data.rows[-1].start}" in data.next_step


async def test_a_gene_is_searched_over_its_mane_span(make_client, ensembl_core, mane_lane) -> None:
    data = await _call(make_client, {"gene": "CFTR"})

    assert (data.gene, data.chrom, data.start, data.end) == CFTR_SPAN
    assert data.mane_status == ["MANE Select"]
    ids = {r.rsid for r in data.rows}
    assert "rs1800100" in ids, "the instrument: a record inside the span but outside the window"
    assert "rs1801133" not in ids, "a record on chromosome 1 is not in CFTR"
    assert ids == {"rs113993960", "rs1801178", "rs753920616", "rs1800100"}


async def test_a_gene_mane_does_not_list_is_refused_with_its_reason(
    make_client, ensembl_core, mane_lane
) -> None:
    with pytest.raises(ToolError, match="MANE lists no transcript"):
        await _call(make_client, {"gene": "NOTAGENE1"})


@pytest.mark.parametrize("offline", [True, False])
async def test_no_lane_refuses_rather_than_answering_an_empty_window(
    make_client, no_ensembl, monkeypatch, offline
) -> None:
    def no_registry(*_a: Any, **_k: Any) -> Any:  # pragma: no cover — the refusal is the path
        raise AssertionError("no registry lists a window yet; nothing may be sent")

    monkeypatch.setattr(research, "client_for", no_registry)
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=offline,
        snapshot_route="auto",
        proxy_target="test",
    )
    with pytest.raises(ToolError, match="Nothing was searched") as refused:
        await _call(make_client, {"chrom": "7", "start": 117559588, "end": 117559596}, settings)
    assert "provision_caches" in str(refused.value)


@pytest.mark.parametrize(
    ("args", "says"),
    [
        ({"gene": "CFTR", "chrom": "7", "start": 1, "end": 2}, "not both"),
        ({"chrom": "7", "start": 1}, "Give a gene symbol"),
        ({"chrom": "7", "start": 1, "end": 2, "limit": 0}, "between 1 and"),
        ({"chrom": "7", "start": 1, "end": 2, "limit": research.REGION_LIMIT_MAX + 1}, "between 1"),
        ({"chrom": "7", "start": 9, "end": 2}, "start exceeds end"),
    ],
)
async def test_a_malformed_ask_is_refused(make_client, ensembl_core, args, says) -> None:
    with pytest.raises(ToolError, match=says):
        await _call(make_client, args)
