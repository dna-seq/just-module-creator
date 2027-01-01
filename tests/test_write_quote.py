"""RM149 / F45: `write_provenance_quote` checks a located passage, then writes and logs it.

Fixtures, both fetched through `fulltext` on 2026-12-19, beside a copy of the HFE reference
example's `studies.csv`:

- `europepmc_abstract_27518069.txt`: the abstract Europe PMC returned for PMID 27518069 (rare HFE
  variants in non-C282Y homozygotes; no fulltext came back). Four HFE rows cite it.
- `europepmc_fulltext_28492532_excerpt.txt`: two verbatim segments of Europe PMC's fulltext of PMID
  28492532 (Sherloc, Genetics in Medicine, CC BY-NC-ND): the head through the title as the article
  prints it, with an en dash, and one sentence of the body. Three HFE rows cite it.

The titles are PubMed's, as `lookup_citation` read them that day; PubMed spells Sherloc's with a
hyphen and a closing period. Only the network is stubbed: `fulltext` and `lookup_citation` answer
what those services answered.
"""

from __future__ import annotations

import csv
import shutil
from pathlib import Path
from typing import cast

import pytest
from conftest import offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher import lookup as upstream_lookup
from just_dna_enricher.clients import LookupClients
from just_dna_enricher.eutils import EutilsClient
from just_dna_enricher.literature import EuropePmcClient
from just_dna_enricher.lookup import CitationHint

from just_module_creator import quotes
from just_module_creator.models import FullTextResult
from just_module_creator.tools import provenance

ROOT = Path(__file__).resolve().parent.parent
HFE = ROOT / "assets" / "reference_examples" / "hfe_hemochromatosis"
LITERATURE = ROOT / "assets" / "literature"
ABSTRACT = (LITERATURE / "europepmc_abstract_27518069.txt").read_text()
SHERLOC = (LITERATURE / "europepmc_fulltext_28492532_excerpt.txt").read_text()
PMID = "27518069"
TITLE = (
    "Rare HFE variants are the most frequent cause of hemochromatosis in non-c282y homozygous "
    "patients with hemochromatosis."
)
SHERLOC_PMID = "28492532"
SHERLOC_TITLE = (
    "Sherloc: a comprehensive refinement of the ACMG-AMP variant classification criteria."
)
SHERLOC_PASSAGE = (
    "While it is clear that a variant present in 5% of the population cannot be a cause of a rare, "
    "monogenic disease, this is also true for variants at much lower frequencies."
)
#: A sentence of the abstract that states what these rows cite the paper for.
PASSAGE = (
    "Rare HFE variants are therefore the most frequent cause of hemochromatosis in non-C282Y "
    "homozygote HFE patients."
)
RSID = "rs776994377"
CURATOR = "claude-opus-5-5 (agent)"
SECOND = "a human reviewer"


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _row(spec: Path, rsid: str = RSID, pmid: str = PMID) -> dict[str, str]:
    return next(r for r in _rows(spec / "studies.csv") if r["rsid"] == rsid and r["pmid"] == pmid)


@pytest.fixture
def spec(tmp_path: Path) -> Path:
    target = tmp_path / "hfe"
    shutil.copytree(HFE, target)
    return target


def _paper(
    monkeypatch,
    text: str | None = ABSTRACT,
    title: str | None = TITLE,
    source: str = "abstract",
    meanwhile=None,
) -> list[str]:
    asked: list[str] = []

    def fulltext(services, *, pmid, pmcid, doi, max_chars):
        asked.append(f"fulltext:{pmid}")
        if meanwhile:
            meanwhile()
        return FullTextResult(
            pmid=pmid, retrieved=bool(text), text=text, text_source=source if text else None
        )

    def lookup_citation(*, pmid, doi, offline, clients, pmcid=None):
        asked.append(f"citation:{pmid}")
        return CitationHint(pmid=pmid, pmid_exists=True, title=title)

    monkeypatch.setattr(provenance, "fulltext", fulltext)
    monkeypatch.setattr(provenance.enricher_lookup, "lookup_citation", lookup_citation)
    return asked


def _sherloc(monkeypatch) -> list[str]:
    return _paper(monkeypatch, text=SHERLOC, title=SHERLOC_TITLE, source="fulltext")


def _args(spec: Path, **extra) -> dict:
    return {
        "spec_dir": str(spec),
        "pmid": PMID,
        "key": RSID,
        "quote": PASSAGE,
        "curator": CURATOR,
        "reason": "located in the abstract; states the cohort finding the row cites",
        **extra,
    }


async def test_a_verbatim_passage_lands_on_the_one_row_and_its_line_names_it(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    assert PASSAGE in ABSTRACT, "the fixture's passage is the abstract's own sentence"
    before = _rows(spec / "studies.csv")
    asked = _paper(monkeypatch)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (await client.call_tool("write_provenance_quote", _args(spec))).data

    assert out.refused is None
    assert (out.rows_matched, out.rows_written) == (1, 1)
    assert (out.verbatim, out.text_source, out.title) == (True, "abstract", TITLE)
    assert asked == [f"fulltext:{PMID}", f"citation:{PMID}"]
    after = _rows(spec / "studies.csv")
    assert len(after) == len(before)
    assert "provenance_quote" not in before[0], "the columns are added, so the add is exercised"
    changed = [
        a
        for b, a in zip(before, after, strict=True)
        if any(a[k] != b[k] for k in b) or a["provenance_quote"] or a["curator"]
    ]
    assert [(r["rsid"], r["pmid"]) for r in changed] == [(RSID, PMID)], "no other row moved"
    assert changed[0]["provenance_quote"] == PASSAGE, "stored as given, not normalised"
    assert changed[0]["curator"] == CURATOR
    assert sum(1 for r in after if r["pmid"] == PMID) == 4, "three more rows cite it, untouched"

    log = (spec / "logs" / "authoring.log").read_text().splitlines()
    assert len(log) == 1
    line = log[0]
    assert f"quote {RSID} pmid={PMID} provenance_quote sha256=" in line
    assert "verbatim in abstract" in line and f"by={CURATOR}" in line
    assert "replaced" not in line, "the cell was empty"
    assert str(tmp_path) not in line, "the published log carries no path"
    capture = Path(out.capture)
    assert spec not in capture.parents, "the capture is outside the spec directory"
    assert _rows(capture) == before
    assert "citation-pairing" in out.note


async def test_a_paraphrase_of_a_fulltext_passage_is_refused_and_nothing_moves(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    assert SHERLOC_PASSAGE in SHERLOC
    raw = (spec / "studies.csv").read_bytes()
    _sherloc(monkeypatch)
    paraphrase = (
        "A variant at 5% frequency cannot cause a rare monogenic disease, and neither can many "
        "rarer ones."
    )
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (
            await client.call_tool(
                "write_provenance_quote", _args(spec, pmid=SHERLOC_PMID, quote=paraphrase)
            )
        ).data
        real = (
            await client.call_tool(
                "write_provenance_quote", _args(spec, pmid=SHERLOC_PMID, quote=SHERLOC_PASSAGE)
            )
        ).data

    assert out.verbatim is False, "a miss in a fulltext is a verdict"
    assert out.refused and "not verbatim" in out.refused
    assert real.refused is None and real.rows_written == 1, "the same call with the real passage"
    assert (spec / "studies.csv").read_bytes() != raw


async def test_a_miss_in_an_abstract_is_unchecked_not_a_paraphrase(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    """`fulltext` says an abstract miss is not a verdict; the refusal must say the same."""
    raw = (spec / "studies.csv").read_bytes()
    _paper(monkeypatch)
    body_only = "Sequencing was performed for the coding region and the flanking introns."
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (await client.call_tool("write_provenance_quote", _args(spec, quote=body_only))).data

    assert out.verbatim is None
    assert out.refused and "unchecked" in out.refused and "abstract" in out.refused
    assert (spec / "studies.csv").read_bytes() == raw


class _PubMed:
    """PubMed's esummary for one PMID: the title only, as `bibliographic` reads it."""

    def __init__(self, title: str) -> None:
        self.title = title

    def esummary(self, db, ids):
        return {ids[0]: {"title": self.title, "articleids": []}}

    def close(self) -> None:
        pass


class _NotOpenAccess:
    """Europe PMC's record for a paper it lists as not open access, with an abstract."""

    def lookup(self, ids):
        return {ids[0]: {"is_open_access": False, "abstract": "an abstract"}}

    def close(self) -> None:
        pass


@pytest.mark.parametrize(
    ("source", "pmid", "text", "quote", "title", "kept"),
    [
        ("pmc_bioc", SHERLOC_PMID, SHERLOC, SHERLOC_PASSAGE, SHERLOC_TITLE, False),
        ("abstract", PMID, ABSTRACT, PASSAGE, TITLE, True),
    ],
)
async def test_the_open_access_note_speaks_of_the_text_this_call_checked(
    make_client, monkeypatch, spec: Path, tmp_path: Path, source, pmid, text, quote, title, kept
) -> None:
    """F290: upstream's citation lookup says a paper Europe PMC lists as not open access can only
    be checked against its abstract. True when the abstract is what came back; false beside a
    quote this call checked in PMC's copy of the whole article. The note is produced here by
    upstream's own `lookup_citation`, only its two clients stubbed, so a reworded note fails this
    test instead of slipping past `quotes.NOT_OPEN_ACCESS`, the code it carries since
    enricher 0.13 (RM634)."""

    def fulltext(services, *, pmid, pmcid, doi, max_chars):
        return FullTextResult(pmid=pmid, retrieved=True, text=text, text_source=source)

    real = upstream_lookup.lookup_citation

    def lookup_citation(*, pmid, doi, offline, clients, pmcid=None):
        # Stand-ins for the two clients, shaped as the lookup calls them, not subclasses.
        stubs = LookupClients(
            eutils=cast(EutilsClient, _PubMed(title)),
            europepmc=cast(EuropePmcClient, _NotOpenAccess()),
        )
        return real(pmid=pmid, doi=doi, offline=offline, clients=stubs)

    monkeypatch.setattr(provenance, "fulltext", fulltext)
    monkeypatch.setattr(provenance.enricher_lookup, "lookup_citation", lookup_citation)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (
            await client.call_tool("write_provenance_quote", _args(spec, pmid=pmid, quote=quote))
        ).data

    assert out.refused is None and out.rows_written >= 1 and out.text_source == source
    messages = [f.message for f in out.findings]
    assert any("existence is not identity" in m for m in messages), "upstream's lookup ran"
    upstreams = [f for f in out.findings if f.code == quotes.NOT_OPEN_ACCESS]
    assert all(f.source == "upstream" for f in upstreams)
    ours = [
        f for f in out.findings if f.source == "just-module-creator" and "open access" in f.message
    ]
    if kept:
        assert len(upstreams) == 1 and not ours, "an abstract-only check keeps upstream's note"
    else:
        assert not upstreams, "the note said the check could only reach the abstract"
        assert len(ours) == 1 and source in ours[0].message and pmid in ours[0].message


async def test_the_title_as_the_article_prints_it_is_refused(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    """The article prints an en dash and PubMed a hyphen and a period; it is the same title."""
    printed = "Sherloc: a comprehensive refinement of the ACMG–AMP variant classification criteria"
    assert printed in SHERLOC and printed not in SHERLOC_TITLE, "the two spellings differ"
    raw = (spec / "studies.csv").read_bytes()
    _sherloc(monkeypatch)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        whole = (
            await client.call_tool(
                "write_provenance_quote", _args(spec, pmid=SHERLOC_PMID, quote=printed)
            )
        ).data
        piece = (
            await client.call_tool(
                "write_provenance_quote",
                _args(spec, pmid=SHERLOC_PMID, quote="a comprehensive refinement of the ACMG–AMP"),
            )
        ).data

    for out in (whole, piece):
        assert out.verbatim is True, "it is in the text, which is why the verbatim test alone fails"
        assert out.refused and "title" in out.refused
    assert (spec / "studies.csv").read_bytes() == raw


async def test_an_unread_title_refuses_rather_than_passing(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    _paper(monkeypatch, title=None)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (await client.call_tool("write_provenance_quote", _args(spec))).data
    assert out.refused and "unchecked" in out.refused
    assert out.rows_written == 0


async def test_nothing_retrieved_is_unchecked_not_a_verdict(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    _paper(monkeypatch, text=None)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (await client.call_tool("write_provenance_quote", _args(spec))).data
    assert out.verbatim is None
    assert out.refused and "unchecked" in out.refused


async def test_a_variant_with_no_row_for_that_pmid_is_refused(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    asked = _paper(monkeypatch)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (await client.call_tool("write_provenance_quote", _args(spec, key="rs1800562"))).data
    assert out.rows_matched == 0
    assert out.refused and "never makes one" in out.refused
    assert asked == [], "no paper is fetched for a row that is not there"


async def test_several_rows_need_all_matching(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    path = spec / "studies.csv"
    rows = _rows(path)
    header = list(rows[0])
    twin = next(r for r in rows if r["rsid"] == RSID and r["pmid"] == PMID)
    rows.append(dict(twin))
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)
    _paper(monkeypatch)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        refused = (await client.call_tool("write_provenance_quote", _args(spec))).data
        both = (
            await client.call_tool("write_provenance_quote", _args(spec, all_matching=True))
        ).data
    assert refused.rows_matched == 2 and refused.refused and "all_matching" in refused.refused
    assert both.refused is None and both.rows_written == 2


async def test_a_quote_written_while_this_call_waited_on_the_paper_survives(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    """The file is read again after the network, so a write in between is not erased."""
    stale = _rows(spec / "studies.csv")
    assert not any(r.get("provenance_quote") for r in stale)

    def write_between() -> None:
        # What another call would have written meanwhile: the Sherloc row's quote.
        rows = _rows(spec / "studies.csv")
        header = [*rows[0].keys(), "provenance_quote", "curator"]
        for r in rows:
            r.setdefault("provenance_quote", "")
            r.setdefault("curator", "")
            if r["rsid"] == RSID and r["pmid"] == SHERLOC_PMID:
                r["provenance_quote"], r["curator"] = SHERLOC_PASSAGE, SECOND
        with (spec / "studies.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=header)
            writer.writeheader()
            writer.writerows(rows)

    _paper(monkeypatch, meanwhile=write_between)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        out = (await client.call_tool("write_provenance_quote", _args(spec))).data

    assert out.refused is None and out.rows_written == 1
    assert _row(spec)["provenance_quote"] == PASSAGE
    kept = _row(spec, pmid=SHERLOC_PMID)
    assert (kept["provenance_quote"], kept["curator"]) == (SHERLOC_PASSAGE, SECOND)


async def test_replacing_a_quote_says_the_literature_row_keeps_the_old_result(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    """Upstream pins how many quotes an article has, not which, so an edited one inherits the old
    verdict. A first quote and a new curator on the same quote replace nothing."""
    _paper(monkeypatch)
    replacement = " ".join(PASSAGE.split()[:-1])
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        notes = [
            (await client.call_tool("write_provenance_quote", args)).data
            for args in (
                _args(spec),
                _args(spec, curator=SECOND),
                _args(spec, quote=replacement),
            )
        ]
    assert [n.rows_written for n in notes] == [1, 1, 1], [n.refused for n in notes]
    says = ['refresh_sidecar(sidecar="literature")' in n.note for n in notes]
    assert says == [False, False, True]


async def test_a_second_curator_joins_the_first_and_a_clear_runs_offline(
    make_client, monkeypatch, spec: Path, tmp_path: Path
) -> None:
    _paper(monkeypatch)
    async with make_client(routed_settings(workspace=str(tmp_path))) as client:
        await client.call_tool("write_provenance_quote", _args(spec))
        again = (await client.call_tool("write_provenance_quote", _args(spec))).data
        other = (await client.call_tool("write_provenance_quote", _args(spec, curator=SECOND))).data
    assert again.rows_written == 0 and again.logged_to is None, "a repeat writes nothing"
    assert other.curator == f"{CURATOR}; {SECOND}"

    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        cleared = (
            await client.call_tool(
                "write_provenance_quote",
                _args(spec, quote=None, reason="passage supports the cohort, not this variant"),
            )
        ).data
    assert cleared.rows_written == 1 and cleared.previous_quotes == [PASSAGE]
    row = _row(spec)
    assert row["provenance_quote"] == "" and row["curator"] == f"{CURATOR}; {SECOND}"
    log = (spec / "logs" / "authoring.log").read_text().splitlines()
    assert len(log) == 3 and "provenance_quote cleared" in log[-1]
    assert "replaced sha256=" in log[-1], "the published line says a quote was removed"


async def test_checking_a_quote_offline_is_refused_by_name(make_client, spec: Path) -> None:
    async with make_client(offline_settings(workspace=str(spec.parent))) as client:
        with pytest.raises(ToolError, match="offline"):
            await client.call_tool("write_provenance_quote", _args(spec))
