"""RM148 (issue #7): `variants_in_region` lists the Ensembl snapshot's records in a gene or window.

The core here is a real DuckDB `ensembl_variations` table the enricher's own reader opens, so
the reader runs as it does on a provisioned machine; only its size is small. The rows are real
CFTR records around F508del (rs113993960), spelled as the split lane stores them (one row per
ALT, a site's ALTs padded to one shared ref), and their trimmed spelling below is what
`lookup_variant` printed for rs113993960 on the real lane (2026-12-21).
"""

from __future__ import annotations

import dataclasses
import re
from pathlib import Path
from typing import Any

import duckdb
import httpx
import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.locations import resolve_ensembl_reference
from just_dna_enricher.resolver import variants_in_region as variants_in_region_reader
from just_dna_format.vrs import normalize_chrom
from just_dna_registry import RegistryError
from just_dna_registry.services.lanes import RANGE_LANE, RANGE_ORDER, RANGE_TABLE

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


#: The call a `next_step` names, read back out of its words.
_RESUME = re.compile(r"chrom='(?P<chrom>\w+)', start=(?P<start>\d+), end=(?P<end>\d+) \(no gene\)")


async def _walk(
    make_client, args: dict[str, Any], settings: Settings | None = None
) -> list[tuple[Any, ...]]:
    """Every row of a window, page by page, each next call built only from `next_step`'s words."""
    seen: list[tuple[Any, ...]] = []
    for _ in range(10):
        data = await _call(make_client, args, settings)
        seen += [(r.rsid, r.chrom, r.start, r.ref, r.alt) for r in data.rows]
        if not data.truncated:
            return seen
        resume = _RESUME.search(data.next_step or "")
        assert resume, f"a cut page must name the call for the rest: {data.next_step!r}"
        args = {
            "chrom": resume["chrom"],
            "start": int(resume["start"]),
            "end": int(resume["end"]),
            "limit": args["limit"],
        }
    raise AssertionError("ten pages and still cut: the resume does not advance")


@pytest.mark.parametrize(
    "first",
    [
        {"chrom": "7", "start": 117559588, "end": 117592200, "limit": 5},
        # A gene's next page is a window: resuming with the gene too is refused as "not both".
        {"gene": "CFTR", "limit": 5},
    ],
)
async def test_following_next_step_gives_the_whole_window_once(
    make_client, ensembl_core, mane_lane, first
) -> None:
    whole = await _call(make_client, {**{k: v for k, v in first.items() if k != "limit"}})
    assert whole.truncated is False
    expected = [(r.rsid, r.chrom, r.start, r.ref, r.alt) for r in whole.rows]
    assert len({r[2] for r in expected}) >= 2, "the instrument: the cut must fall between positions"

    assert await _walk(make_client, first) == expected


async def test_a_cut_page_ends_before_the_position_it_reached(make_client, ensembl_core) -> None:
    data = await _call(
        make_client, {"chrom": "7", "start": 117559588, "end": 117592200, "limit": 5}
    )

    # The first five records are 117559590's four ALTs and 117559593's one; the cut could have
    # split 117559593, so it is left whole for the next page.
    assert data.truncated is True
    assert {r.start for r in data.rows} == {117559590}
    assert len(data.rows) == 4
    assert data.next_step is not None and "start=117559593" in data.next_step


async def test_a_position_fuller_than_the_limit_asks_for_a_larger_limit_not_a_resume(
    make_client, ensembl_core
) -> None:
    # 117559590 holds four ALTs; a resume at it with limit 3 would return the same page forever.
    data = await _call(
        make_client, {"chrom": "7", "start": 117559588, "end": 117559596, "limit": 3}
    )

    assert data.truncated is True
    assert {r.start for r in data.rows} == {117559590}
    assert data.next_step is not None and "larger limit" in data.next_step
    assert not _RESUME.search(data.next_step)


async def test_a_chr_prefixed_contig_is_searched_and_echoed_as_the_rows_spell_it(
    make_client, ensembl_core
) -> None:
    data = await _call(make_client, {"chrom": "chr7", "start": 117559588, "end": 117559596})

    assert data.chrom == "7"
    assert {r.chrom for r in data.rows} == {"7"}
    assert len(data.rows) == 5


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
    with pytest.raises(ToolError, match="names no such gene symbol"):
        await _call(make_client, {"gene": "NOTAGENE1"})


async def test_a_gene_without_the_mane_lane_is_refused_with_how_to_build_it(
    make_client, ensembl_core, tmp_path, monkeypatch
) -> None:
    empty = tmp_path / "no_mane"
    empty.mkdir()
    monkeypatch.setenv("JUST_DNA_MANE_CACHE", str(empty))

    with pytest.raises(ToolError, match="No window for 'CFTR'") as refused:
        await _call(make_client, {"gene": "CFTR"})
    said = str(refused.value)
    assert "mane build" in said, "upstream's reason names how the lane is made"
    assert "`chrom`, `start` and `end`" in said, "and ours names this tool's arguments"


async def test_no_lane_offline_refuses_rather_than_answering_an_empty_window(
    make_client, no_ensembl
) -> None:
    settings = Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=True,
        snapshot_route="registry",
        proxy_target="test",
    )
    with pytest.raises(ToolError, match="Nothing was searched") as refused:
        await _call(make_client, {"chrom": "7", "start": 117559588, "end": 117559596}, settings)
    assert "provision_caches" in str(refused.value)


class _RangeRegistry:
    """The registry's side of `lane_range`, built as registry 0.39's `range_rows` builds it.

    Upstream's reader over the deployment's own copy at the limit asked, each row
    `dataclasses.asdict`, `truncated` passed through: the producer, not our reading of it,
    so a page cut that differed between the routes would show here.
    """

    def __init__(self, refuse: Exception | None = None, reference: Path | None = None) -> None:
        self.refuse = refuse
        self.reference = reference
        self.asked: list[tuple[Any, ...]] = []

    def lane_range(
        self, lane: str, table: str, chrom: str, start: int, end: int, *, limit: int | None = None
    ) -> dict[str, Any]:
        self.asked.append((lane, table, chrom, start, end, limit))
        if self.refuse is not None:
            raise self.refuse
        assert (lane, table) == (RANGE_LANE, RANGE_TABLE), "the one lane the server ranges"
        reference = self.reference or resolve_ensembl_reference()
        assert reference is not None
        # `limit=None` asks for the reader's own default.
        cut = {} if limit is None else {"limit": limit}
        window = variants_in_region_reader(
            reference, normalize_chrom(chrom) or chrom, start, end, **cut
        )
        return {
            "lane": lane,
            "table": table,
            "served_from": "local",
            "chrom": chrom,
            "start": start,
            "end": end,
            "rows": [dataclasses.asdict(row) for row in window.rows],
            "order": RANGE_ORDER,
            "limit": limit,
            "truncated": window.truncated,
        }


def _routed(route: str) -> Settings:
    return Settings(
        _env_file=None,  # type: ignore[call-arg]
        offline=False,
        snapshot_route=route,
        proxy_target="test",
    )


@pytest.fixture
def registry(monkeypatch: pytest.MonkeyPatch) -> _RangeRegistry:
    stub = _RangeRegistry()
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    return stub


@pytest.mark.parametrize("route", ["local", "auto"])
async def test_a_route_that_stays_here_reads_the_local_lane(
    make_client, ensembl_core, registry, route
) -> None:
    data = await _call(
        make_client, {"chrom": "7", "start": 117559588, "end": 117559596}, _routed(route)
    )
    assert data.route.answered_by == "local" and len(data.rows) == 5
    assert registry.asked == [], "a local answer asks no registry"


async def test_a_registry_route_lists_the_window_as_the_local_lane_does(
    make_client, ensembl_core, registry
) -> None:
    args = {"chrom": "chr7", "start": 117559588, "end": 117559596}
    here = await _call(make_client, args)
    there = await _call(make_client, args, _routed("registry"))

    assert here.route.answered_by == "local"
    assert there.route.answered_by == "registry" and there.route.target == "test"
    assert len(here.rows) == 5, "the instrument: the window is not empty"
    assert there.rows == here.rows
    assert (there.chrom, there.start, there.end) == (here.chrom, here.start, here.end)
    assert registry.asked == [("ensembl", "homo_sapiens", "7", 117559588, 117559596, 200)]


@pytest.mark.parametrize(
    "first",
    [
        {"chrom": "7", "start": 117559588, "end": 117592200, "limit": 5},
        {"chrom": "7", "start": 117559588, "end": 117559596, "limit": 3},
        {"gene": "CFTR", "limit": 5},
    ],
)
async def test_the_registry_route_cuts_pages_where_the_local_one_does(
    make_client, ensembl_core, mane_lane, registry, first
) -> None:
    here = await _call(make_client, first)
    there = await _call(make_client, first, _routed("registry"))
    assert here.truncated is True, "the instrument: the first page must be cut"
    assert (there.rows, there.truncated, there.next_step) == (
        here.rows,
        here.truncated,
        here.next_step,
    )
    if "larger limit" not in (here.next_step or ""):
        assert await _walk(make_client, first, _routed("registry")) == await _walk(
            make_client, first
        )


async def test_with_no_lane_here_the_registry_lists_the_window(
    make_client, ensembl_core, tmp_path, monkeypatch
) -> None:
    # The case RM156 exists for: `auto`, no `ensembl` lane on this machine, a registry that
    # holds one. The registry's copy is the core built above; this machine's is then empty.
    here = await _call(make_client, {"chrom": "7", "start": 117559588, "end": 117559596})
    reference = resolve_ensembl_reference()
    assert reference is not None and len(here.rows) == 5
    empty = tmp_path / "no_ensembl_here"
    empty.mkdir()
    monkeypatch.setenv("JUST_DNA_ENSEMBL_CACHE", str(empty))
    stub = _RangeRegistry(reference=reference)
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)

    there = await _call(
        make_client, {"chrom": "7", "start": 117559588, "end": 117559596}, _routed("auto")
    )
    assert there.route.answered_by == "registry" and there.route.lanes_local == []
    assert "missing ensembl" in there.route.why
    assert there.rows == here.rows and len(stub.asked) == 1


@pytest.mark.parametrize(
    ("answer", "says"),
    [
        ({"rows": [], "order": RANGE_ORDER}, "without `rows` and `truncated`"),
        ({"rows": [{"id": "rs113993960", "chrom": "7"}], "truncated": False}, "lacks a field"),
    ],
)
async def test_a_registry_answer_in_another_shape_is_refused_not_misread(
    make_client, ensembl_core, monkeypatch, answer, says
) -> None:
    class _Odd(_RangeRegistry):
        def lane_range(self, *a: Any, **kw: Any) -> dict[str, Any]:
            return answer

    monkeypatch.setattr(research, "client_for", lambda *a, **kw: _Odd())
    with pytest.raises(ToolError, match="Nothing was listed") as refused:
        await _call(
            make_client, {"chrom": "7", "start": 117559588, "end": 117559596}, _routed("registry")
        )
    assert says in str(refused.value)


async def test_an_unreachable_registry_is_said_with_the_route_and_the_remedy(
    make_client, ensembl_core, monkeypatch
) -> None:
    stub = _RangeRegistry(refuse=httpx.ConnectError("name resolution failed"))
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)
    with pytest.raises(ToolError, match="Nothing was searched") as refused:
        await _call(
            make_client, {"chrom": "7", "start": 117559588, "end": 117559596}, _routed("registry")
        )
    said = str(refused.value)
    assert "name resolution failed" in said and "JMC_SNAPSHOT_ROUTE=registry" in said
    assert "does hold the `ensembl` lane" in said


@pytest.mark.parametrize(
    ("held", "says", "never"),
    [
        (True, "does hold the `ensembl` lane", "provision_caches"),
        (False, "provision_caches", "does hold"),
    ],
)
async def test_a_registry_that_cannot_list_the_window_is_refused_never_an_empty_list(
    make_client, request, monkeypatch, held, says, never
) -> None:
    request.getfixturevalue("ensembl_core" if held else "no_ensembl")
    stub = _RangeRegistry(refuse=RegistryError(404, "lane_not_available"))
    monkeypatch.setattr(research, "client_for", lambda *a, **kw: stub)

    with pytest.raises(ToolError, match="Nothing was searched") as refused:
        await _call(
            make_client,
            {"chrom": "7", "start": 117559588, "end": 117559596},
            _routed("registry" if held else "auto"),
        )
    said = str(refused.value)
    assert "did not list the window" in said and "lane_not_available" in said
    assert says in said and never not in said
    assert len(stub.asked) == 1, "the registry was asked, once"


async def test_a_core_without_the_table_is_named_as_unreadable(
    make_client, tmp_path, monkeypatch
) -> None:
    db = tmp_path / "ensembl" / "ensembl_variations.duckdb"
    db.parent.mkdir()
    duckdb.connect(str(db)).close()
    monkeypatch.setenv("JUST_DNA_ENSEMBL_CACHE", str(db))

    with pytest.raises(ToolError, match="Ensembl snapshot could not be read"):
        await _call(make_client, {"chrom": "7", "start": 117559588, "end": 117559596})


@pytest.mark.parametrize(
    ("args", "says"),
    [
        ({"gene": "CFTR", "chrom": "7", "start": 1, "end": 2}, "not both"),
        ({"chrom": "7", "start": 1}, "Give a gene symbol"),
        ({"chrom": "7", "start": 1, "end": 2, "limit": 0}, "between 1 and"),
        ({"chrom": "7", "start": 1, "end": 2, "limit": research.REGION_LIMIT_MAX + 1}, "between 1"),
        ({"chrom": "7", "start": 9, "end": 2}, "start exceeds end"),
        ({"chrom": "7", "start": 0, "end": 2}, "1-based"),
        ({"chrom": "chr23", "start": 1, "end": 2}, "not a primary GRCh38 contig"),
        ({"chrom": "7p", "start": 1, "end": 2}, "not a primary GRCh38 contig"),
    ],
)
async def test_a_malformed_ask_is_refused(make_client, ensembl_core, args, says) -> None:
    with pytest.raises(ToolError, match=says):
        await _call(make_client, args)
