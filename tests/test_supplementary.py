"""The supplementary ladder, and the distinction it exists to keep.

Real identifiers throughout — the DOIs are the four articles the ladder was
measured against, and the JATS fixture is the shape Europe PMC actually returns,
double-listing included.
"""

from __future__ import annotations

import csv
import gzip
import shutil
import zipfile
from collections.abc import Mapping, Sequence
from pathlib import Path

import httpx
import pytest
from conftest import REFERENCE_EXAMPLES, offline_settings
from fastmcp.exceptions import ToolError
from just_dna_enricher.prs_supplement_draft import (
    PRS_SUPPLEMENT_STUB_REASONS,
    SupplementDraftResult,
)
from openpyxl import Workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont

from just_module_creator import net
from just_module_creator import supplementary as S
from just_module_creator.net import HttpService, ServiceGate, ServiceUnavailable, build_services
from just_module_creator.tools import passes, research


@pytest.mark.parametrize(
    ("doi", "expected"),
    [
        ("10.1007/s11357-025-02044-3", "11357_2025_2044"),
        ("10.1186/s40246-025-00772-3", "40246_2025_772"),
        ("10.1038/s41598-025-24018-3", "41598_2025_24018"),
        ("10.1038/s41467-018-03242-8", "41467_2018_3242"),
        # F274: the journal number loses its zeros too, and the check character may be a letter.
        # The first and third answer 200 on the host under these stems.
        ("10.1007/s00439-020-02213-8", "439_2020_2213"),
        ("10.1007/s00125-019-4880-7", "125_2019_4880"),
        ("10.1038/s41588-018-0183-z", "41588_2018_183"),
    ],
)
def test_the_stem_strips_leading_zeros_and_expands_the_year(doi: str, expected: str) -> None:
    """Both transformations are load-bearing and neither is guessable from one case.

    `02044` becomes `2044` and `018` becomes `2018`; a stem that keeps either
    literal addresses a key that does not exist, and on this host that reads as a
    403, which is indistinguishable from a file the publisher never posted.
    """
    assert S.esm_stem(doi) == expected


def test_an_unparseable_doi_yields_no_stem_rather_than_a_wrong_one() -> None:
    assert S.esm_stem("10.5281/zenodo.1234567") is None
    # BMC's older form is an ISSN, a volume and an article; it once parsed as `1471_2350_14`.
    assert S.esm_stem("10.1186/1471-2350-14-75") is None


def test_the_path_keeps_the_doi_encoded_inside_the_art_segment() -> None:
    """The `art%3A` prefix and the encoded slash are the whole addressing scheme."""
    path = S.esm_path("10.1007/s11357-025-02044-3", "11357_2025_2044", 2, "xlsx")
    assert path.startswith("/esm/art%3A10.1007%2Fs11357-025-02044-3/MediaObjects/")
    assert path.endswith("/11357_2025_2044_MOESM2_ESM.xlsx")


def test_the_jats_inventory_deduplicates_the_double_listing() -> None:
    """Europe PMC lists every file twice — body and back matter.

    A naive parse doubles the inventory, which is a wrong count reported
    confidently. Built from the real element shape rather than a simplified one.
    """
    xml = """
    <body><sec><supplementary-material id="MOESM1">
      <media xlink:href="41467_2018_3242_MOESM5_ESM.xlsx"/>
      <caption><p>Supplementary Data 1</p></caption>
    </supplementary-material></sec></body>
    <back><supplementary-material id="MOESM1">
      <media xlink:href="41467_2018_3242_MOESM5_ESM.xlsx"/>
      <caption><p>Supplementary Data 1</p></caption>
    </supplementary-material>
    <supplementary-material><media xlink:href="41467_2018_3242_MOESM3_ESM.pdf"/>
      <caption><p>Peer Review File</p></caption></supplementary-material></back>
    """
    files = S.parse_jats_supplementary(xml, "https://europepmc.org/articles/PMC5834468/bin")
    assert [f.name for f in files] == [
        "41467_2018_3242_MOESM5_ESM.xlsx",
        "41467_2018_3242_MOESM3_ESM.pdf",
    ]
    assert [f.extension for f in files] == ["xlsx", "pdf"]
    assert "Supplementary Data 1" in (files[0].caption or "")


def test_an_unknown_publisher_is_not_determinable_and_never_none_published() -> None:
    """The distinction the whole module exists for.

    Two agents recorded a surface limit as a fact about the world; collapsing these
    two verdicts is how that happens. A DOI under a prefix with no pattern (Oxford's
    Human Molecular Genetics here) must come back as a gap in our coverage, naming the
    prefix, not as an article without supplements.
    """
    result = S.inventory(doi="10.1093/hmg/ddy271", xml=None, xml_base_url=None, probe=None)
    assert result.verdict == "not_determinable"
    assert result.verdict != "none_published"
    assert "10.1093" in (result.why_not or "")
    assert result.files == []


def test_offline_cannot_answer_the_pattern_rung_and_says_so() -> None:
    """A rung that could not run is not a rung that found nothing."""
    result = S.inventory(doi="10.1007/s11357-025-02044-3", xml=None, xml_base_url=None, probe=None)
    assert result.verdict == "not_determinable"
    assert "Offline" in (result.why_not or "")


def test_the_xml_rung_wins_and_says_the_names_were_not_guessed() -> None:
    xml = (
        '<supplementary-material><media xlink:href="40246_2025_772_MOESM1_ESM.txt"/>'
        "<caption><p>Additional file 1.</p></caption></supplementary-material>"
    )
    result = S.inventory(
        doi="10.1186/s40246-025-00772-3",
        xml=xml,
        xml_base_url="https://europepmc.org/articles/PMC12506250/bin",
        probe=None,
    )
    assert result.verdict == "found"
    assert result.rung == "europepmc_xml"
    # `.txt` is exactly the extension a probe list would have missed.
    assert result.files[0].extension == "txt"


def test_a_workbook_is_described_by_sheets_and_titles_without_openpyxl(tmp_path: Path) -> None:
    """Built as a real xlsx container, so the reader is exercised, not mocked.

    The two halves are separate on purpose: a sheet is named `ST8` while the title
    written inside it reads `Supplementary Table S8: …`, and an author holding only
    one of them cannot say which sheet answers their question.
    """
    book = tmp_path / "esm.xlsx"
    with zipfile.ZipFile(book, "w") as archive:
        archive.writestr(
            "xl/workbook.xml",
            '<workbook><sheets><sheet name="Table of Contents" sheetId="1"/>'
            '<sheet name="ST8" sheetId="2"/></sheets></workbook>',
        )
        archive.writestr(
            "xl/sharedStrings.xml",
            "<sst><si><t>Supplementary Table S8: Number of trait associations of mvARD "
            "lead SNPs in GWAS Catalog</t></si><si><t>rs6547692</t></si></sst>",
        )
    sheets, titles = S.workbook_sheets(book)
    assert sheets == ["Table of Contents", "ST8"]
    assert titles == [
        "Supplementary Table S8: Number of trait associations of mvARD lead SNPs in GWAS Catalog"
    ]


def _book(path: Path, sheets: Mapping[str, Sequence[object]]) -> Path:
    """A workbook written by openpyxl, the way a producer writes one: shared strings,
    the namespace, entities escaped and rich text split into runs."""
    book = Workbook()
    for default in list(book.worksheets):
        book.remove(default)
    for name, cells in sheets.items():
        sheet = book.create_sheet(name)
        for row, value in enumerate(cells, start=1):
            sheet.cell(row=row, column=1, value=value)
    book.save(path)
    return path


def test_supplementary_data_titles_are_found_and_footnote_tails_are_not(tmp_path: Path) -> None:
    """F233, Bell 2021 (PMID 33536631): its sheets title themselves "SUPPLEMENTARY DATA n:",
    and their footnotes cite "(see Methods and Supplementary Table 2)", a table in the PDF.

    The old reader matched the phrase anywhere in the shared strings, so it returned
    the footnote tails and none of the titles.
    """
    titles = {
        n: f"SUPPLEMENTARY DATA {n}: Variants associated with ferritin, serum iron, TIBC and TSAT"
        for n in (1, 2, 10)
    }
    footnote = (
        "Predicted causal gene based on variant-to-gene mapping algorithm "
        "(see Methods and Supplementary Table 2)"
    )
    book = _book(
        tmp_path / "42003_2020_1575_MOESM4_ESM.xlsx",
        {"Title and authors": ["A genome-wide meta-analysis yields 46 new loci"]}
        | {
            f"Supplementary Data {n}": [title, "rs1800562", footnote] for n, title in titles.items()
        },
    )
    sheets, found = S.workbook_sheets(book)
    assert sheets[0] == "Title and authors"
    assert len(sheets) == 4
    # Numbered order, not text order: 10 after 2.
    assert found == [titles[1], titles[2], titles[10]]


def test_a_title_split_into_rich_text_runs_and_escaped_entities_reads_whole(tmp_path: Path) -> None:
    """F233, Kunkle 2019's workbook: a title cut at a rich-text run ("Significant r"),
    entities left escaped ("FPKM &gt; 10"), and a cross-reference listed as a title."""
    title = CellRichText(
        TextBlock(InlineFont(b=True), "Supplementary Table 14. Significant r"),
        "esults with expressed genes (FPKM > 10) at q<0.05",
    )
    cross = (
        "Genes from the other loci (see Supplementary Table 8) are also reported "
        "but not included in the prioritization."
    )
    book = _book(
        tmp_path / "41588_2019_358_MOESM3_ESM.xlsx",
        {
            "Supplementary Table 14": [title, cross],
            "Supplementary Table 2": ["Supplementary Table 2. Sample description", "rs429358"],
            "MAF <0.01": ["rs429358"],
        },
    )
    sheets, found = S.workbook_sheets(book)
    assert "MAF <0.01" in sheets  # an escaped name (`&lt;`) is decoded too
    assert found == [
        "Supplementary Table 2. Sample description",
        "Supplementary Table 14. Significant results with expressed genes (FPKM > 10) at q<0.05",
    ]


def test_a_title_cut_at_a_dash_by_a_run_reads_whole(tmp_path: Path) -> None:
    """F233, PLOS Genetics `pgen.1006528.s006`: "Supplementary Table 1 - " was all it gave."""
    title = CellRichText(
        "Supplementary Table 1 - ", TextBlock(InlineFont(i=True), "Study information")
    )
    book = _book(tmp_path / "pgen.1006528.s006.xlsx", {"TS1. Study Information": [title]})
    _, found = S.workbook_sheets(book)
    assert found == ["Supplementary Table 1 - Study information"]


def test_excels_shared_strings_are_read_run_by_run_with_entities_decoded(tmp_path: Path) -> None:
    """F233, the form Excel itself writes: shared strings in the main namespace, one
    title split across rich-text runs, an escaped `&gt;`, and a phonetic run (`rPh`)
    that is a reading aid, not text. openpyxl writes inline strings, so this form is
    written by hand, as Excel writes it."""
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    book = tmp_path / "41588_2019_358_MOESM3_ESM.xlsx"
    with zipfile.ZipFile(book, "w") as archive:
        archive.writestr(
            "xl/workbook.xml",
            f'<workbook xmlns="{ns}"><sheets><sheet name="Supplementary Table 14" sheetId="1"/>'
            "</sheets></workbook>",
        )
        archive.writestr(
            "xl/sharedStrings.xml",
            f'<sst xmlns="{ns}" count="6" uniqueCount="6">'
            "<si><r><rPr><b/></rPr><t>Supplementary Table 14. Significant r</t></r>"
            '<r><t xml:space="preserve">esults (FPKM &gt; 10)</t></r>'
            '<rPh sb="0" eb="1"><t>PHONETIC</t></rPh></si>'
            "<si><t>Genes near the loci (see Supplementary Table 8) are also reported.</t></si>"
            "<si><t>rs429358</t></si>"
            "<si><t>SUPPLEMENTARY DATA 10: Variants associated with serum iron</t></si>"
            "<si><t>SUPPLEMENTARY DATA 2: Variants associated with ferritin</t></si>"
            "<si><t>(see Methods and Supplementary Table 2)</t></si></sst>",
        )
    _, found = S.workbook_sheets(book)
    assert found == [
        "SUPPLEMENTARY DATA 2: Variants associated with ferritin",
        "SUPPLEMENTARY DATA 10: Variants associated with serum iron",
        "Supplementary Table 14. Significant results (FPKM > 10)",
    ]


def test_a_non_workbook_reports_empty_rather_than_raising(tmp_path: Path) -> None:
    """A PDF supplement is common and is not an error."""
    pdf = tmp_path / "esm.pdf"
    pdf.write_bytes(b"%PDF-1.4 not a zip")
    assert S.workbook_sheets(pdf) == ([], [])


# --------------------------------------------------------------------------- #
# Reading the rows — the rung four runs hand-rolled, and the two bugs they hit
# --------------------------------------------------------------------------- #
#: A minimal but genuinely valid xlsx container, written as XML rather than with
#: openpyxl, because the cases worth testing are the ones a correct writer never
#: produces: **no `<dimension>` element** (the "missing `ref`" one run lost two
#: bugs to) and a **sparse row** whose middle cells are simply absent (the
#: column-shift the other hand-rolled reader produced). Real identifiers: the two
#: rsIDs and their GRCh38 coordinates are from the ARDS paper's ST9.
_CONTENT_TYPES = (
    '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package'
    '.relationships+xml"/>'
    '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-'
    'officedocument.spreadsheetml.sheet.main+xml"/>'
    '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-'
    'officedocument.spreadsheetml.worksheet+xml"/></Types>'
)
_ROOT_RELS = (
    '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
    'relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
    '2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'
)
_WORKBOOK = (
    '<?xml version="1.0"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    ' xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
    '<sheet name="ST9" sheetId="1" r:id="rId1"/></sheets></workbook>'
)
_WORKBOOK_RELS = (
    '<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
    'relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/'
    '2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'
)
_SHEET = (
    '<?xml version="1.0"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/'
    'main"><sheetData>'
    '<row r="1"><c r="A1" t="inlineStr"><is><t>rsID</t></is></c>'
    '<c r="B1" t="inlineStr"><is><t>CHR</t></is></c>'
    '<c r="C1" t="inlineStr"><is><t>BP</t></is></c>'
    '<c r="D1" t="inlineStr"><is><t>BETA</t></is></c></row>'
    '<row r="2"><c r="A2" t="inlineStr"><is><t>rs1801133</t></is></c>'
    '<c r="D2"><v>-0.0154</v></c></row>'
    '<row r="3"><c r="A3" t="inlineStr"><is><t>rs6859</t></is></c><c r="B3"><v>19</v></c>'
    '<c r="C3"><v>44878777</v></c><c r="D3"><v>0.112</v></c></row>'
    # Trailing cells simply absent — the row ends after B, and the sheet is 4 wide.
    '<row r="4"><c r="A4" t="inlineStr"><is><t>rs429358</t></is></c><c r="B4"><v>19</v></c></row>'
    '<row r="5"/><row r="6"/>'
    "</sheetData></worksheet>"
)


def _degenerate_workbook(tmp_path: Path) -> Path:
    book = tmp_path / "esm.xlsx"
    with zipfile.ZipFile(book, "w") as archive:
        archive.writestr("[Content_Types].xml", _CONTENT_TYPES)
        archive.writestr("_rels/.rels", _ROOT_RELS)
        archive.writestr("xl/workbook.xml", _WORKBOOK)
        archive.writestr("xl/_rels/workbook.xml.rels", _WORKBOOK_RELS)
        archive.writestr("xl/worksheets/sheet1.xml", _SHEET)
    return book


def test_a_sparse_row_keeps_its_columns_instead_of_shifting_left(tmp_path: Path) -> None:
    """The bug that made a hand-rolled reader worse than no reader at all.

    Row 2 writes cells `A2` and `D2` and nothing between them. A reader that takes
    the cells in order puts `-0.0154` in the second column, so an author zipping
    against the header records the BETA as the chromosome — well-formed, plausible
    and wrong. Every row comes back padded to the sheet's width, in position.
    """
    window = S.workbook_rows(_degenerate_workbook(tmp_path), "ST9")
    assert window.rows[0] == ["rsID", "CHR", "BP", "BETA"]
    assert window.rows[1] == ["rs1801133", None, None, -0.0154]
    assert window.rows[2] == ["rs6859", 19, 44878777, 0.112]
    # And the other half of the same shape, which is OURS rather than the reader's:
    # a row whose TRAILING cells are absent arrives short, and a caller zipping it
    # against the header gets a row two columns wide with no indication why.
    assert window.rows[3] == ["rs429358", 19, None, None]
    assert all(len(row) == window.width for row in window.rows)


def test_the_counts_are_streamed_rather_than_read_off_the_dimension_record(
    tmp_path: Path,
) -> None:
    """This fixture has **no** `<dimension>` element, which is legal and common.

    `max_row` and `max_column` are read from that record, so a reader trusting them
    gets `1` or `None` here and truncates the sheet without saying so. Both counts
    are taken while streaming instead.

    `last_populated_row` is the other half: rows 5 and 6 exist and are empty, so the
    sheet spans six rows and holds four. A caller paging on the span alone spends
    the difference on nothing — measured at 734 wasted rows on one real workbook.
    """
    window = S.workbook_rows(_degenerate_workbook(tmp_path), "ST9")
    assert window.width == 4
    assert window.total_rows == 6
    assert window.last_populated_row == 3


def test_the_window_pages_and_the_offset_is_not_reindexed(tmp_path: Path) -> None:
    """An offset returns the sheet's own rows, never a renumbered view of them."""
    window = S.workbook_rows(_degenerate_workbook(tmp_path), "ST9", offset=2, limit=1)
    assert window.rows == [["rs6859", 19, 44878777, 0.112]]
    assert window.total_rows == 6, "the counts describe the sheet, not the window"


def test_a_wrong_sheet_name_lists_the_real_ones_rather_than_guessing(tmp_path: Path) -> None:
    """`ST9` and `Supplementary Table S9` are both plausible and only one is a sheet."""
    with pytest.raises(S.SupplementaryError) as raised:
        S.workbook_rows(_degenerate_workbook(tmp_path), "Supplementary Table S9")
    assert "ST9" in str(raised.value)


def test_a_pdf_supplement_is_this_readers_limit_and_says_so(tmp_path: Path) -> None:
    """The distinction the whole module exists for, one rung further down.

    A PDF has rows a person can read. Reporting "no rows" would record our own
    limit as a fact about the file, which is what `not_determinable` versus
    `none_published` keeps apart at the inventory rung.
    """
    pdf = tmp_path / "esm.pdf"
    pdf.write_bytes(b"%PDF-1.4 not a zip")
    with pytest.raises(S.SupplementaryError) as raised:
        S.workbook_rows(pdf, "ST9")
    message = str(raised.value)
    assert "not a statement that the file has no rows" in message


async def test_the_tool_reports_truncation_against_populated_rows(make_client, tmp_path) -> None:
    """Trailing blank rows must not make every sheet report as truncated.

    Four populated rows and two blank ones: a window of two is genuinely short, and
    a window of four is complete even though the sheet spans six.
    """
    book = _degenerate_workbook(tmp_path)
    async with make_client(offline_settings()) as client:
        short = await client.call_tool(
            "read_supplementary", {"path": str(book), "sheet": "ST9", "limit": 2}
        )
        whole = await client.call_tool(
            "read_supplementary", {"path": str(book), "sheet": "ST9", "limit": 4}
        )
    assert short.data.truncated is True
    assert whole.data.truncated is False, (
        "rows 5 and 6 are blank; counting them as outstanding would report every "
        "sheet with trailing padding as incomplete forever"
    )
    assert whole.data.sheets_available == ["ST9"]


# --------------------------------------------------------------------------- #
# F114: every URL handed out is one a host serves
# --------------------------------------------------------------------------- #
#: The real PLOS article F114 was re-probed on, and the Nature Genetics one whose
#: MOESM names Springer's store serves.
_PLOS_DOI = "10.1371/journal.pgen.1006528"
_NATURE_DOI = "10.1038/s41588-019-0358-2"
_PLOS_STORE = "https://storage.googleapis.com/plos-corpus-prod/10.1371/journal.pgen.1006528/1"


def _host(routes: dict[str, httpx.Response], monkeypatch) -> HttpService:
    """A paced service whose transport answers from ``routes`` (full URL → response),
    404 for anything else, and records what it was asked."""
    monkeypatch.setattr(net, "_JITTER", lambda _state: 0.0)

    def handler(request: httpx.Request) -> httpx.Response:
        asked.append((request.method, str(request.url)))
        return routes.get(str(request.url), httpx.Response(404))

    asked: list[tuple[str, str]] = []
    service = HttpService(name="fake", base_url=S.ESM_HOST, gate=ServiceGate(interval=0.0))
    service._client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True)
    service.asked = asked  # type: ignore[attr-defined]
    return service


def _plos_redirect(index: str, extension: str) -> dict[str, httpx.Response]:
    target = f"{_PLOS_STORE}/pgen.1006528.{index}.{extension}"
    return {
        S.plos_url(_PLOS_DOI, index): httpx.Response(302, headers={"location": target}),
        target: httpx.Response(200, headers={"content-length": "37084"}),
    }


def test_a_jats_name_is_addressed_on_the_publishers_host_never_europe_pmcs() -> None:
    springer = S.resolve_url(_NATURE_DOI, "41588_2019_358_MOESM3_ESM.xlsx")
    plos = S.resolve_url(_PLOS_DOI, "pgen.1006528.s002.docx")
    assert springer == (
        f"{S.ESM_HOST}/esm/art%3A10.1038%2Fs41588-019-0358-2/MediaObjects/"
        "41588_2019_358_MOESM3_ESM.xlsx"
    )
    assert plos == S.plos_url(_PLOS_DOI, "s002")
    # Elsevier: its host is keyed on the PII, which a JATS name does not carry, so no URL.
    assert S.resolve_url("10.1016/j.ajhg.2018.11.008", "mmc2.xlsx") is None


def test_the_xml_rung_keeps_a_file_no_host_serves_but_hands_out_no_url_for_it(
    monkeypatch,
) -> None:
    """Listed-but-unservable is still `found`: dropping the file would turn *we
    cannot fetch it* into *the paper has none*, which this module exists to refuse."""
    xml = "".join(
        f'<supplementary-material><media xlink:href="pgen.1006528.{i}.docx"/>'
        "</supplementary-material>"
        for i in ("s001", "s002")
    )
    served = _plos_redirect("s002", "docx")
    probe = _host(served, monkeypatch)
    result = S.inventory(
        doi=_PLOS_DOI,
        xml=xml,
        xml_base_url="https://europepmc.org/articles/PMC5407576/bin",
        probe=probe,
    )
    assert result.verdict == "found"
    assert [f.name for f in result.files] == ["pgen.1006528.s001.docx", "pgen.1006528.s002.docx"]
    assert [f.url for f in result.files] == [None, S.plos_url(_PLOS_DOI, "s002")]
    assert result.files[1].size_bytes == 37084
    assert any("1 of 2" in n for n in result.notes)
    # Checked by HEAD, and nothing was asked of Europe PMC's file links.
    assert {m for m, _ in probe.asked} == {"HEAD"}  # type: ignore[attr-defined]
    assert not any("europepmc.org" in u for _, u in probe.asked)  # type: ignore[attr-defined]


def test_the_plos_pattern_rung_names_files_from_where_plos_redirects(monkeypatch) -> None:
    routes = {**_plos_redirect("s001", "xlsx"), **_plos_redirect("s002", "docx")}
    result = S.inventory(
        doi=_PLOS_DOI, xml=None, xml_base_url=None, probe=_host(routes, monkeypatch)
    )
    assert result.verdict == "found"
    assert result.rung == "publisher_pattern"
    assert result.publisher == "PLOS"
    assert [(f.name, f.extension) for f in result.files] == [
        ("pgen.1006528.s001.xlsx", "xlsx"),
        ("pgen.1006528.s002.docx", "docx"),
    ]


def test_an_unreachable_plos_is_not_determinable_never_none_published(monkeypatch) -> None:
    monkeypatch.setattr(net, "_JITTER", lambda _state: 0.0)

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    probe = HttpService(name="fake", base_url=S.ESM_HOST, gate=ServiceGate(interval=0.0))
    probe._client = httpx.Client(transport=httpx.MockTransport(down))
    result = S.inventory(doi=_PLOS_DOI, xml=None, xml_base_url=None, probe=probe)
    assert result.verdict == "not_determinable"
    assert result.files == []


_HUMAN_GENETICS = "10.1007/s00439-020-02213-8"


def test_a_springer_paper_is_found_under_the_journal_number_without_zeros(monkeypatch) -> None:
    """F274: the host's key is `439_…`; asked for `00439_…` it read as a paper with no files."""
    url = S.esm_url(_HUMAN_GENETICS, "439_2020_2213", 1, "xlsx")
    probe = _host({url: httpx.Response(200)}, monkeypatch)
    result = S.inventory(doi=_HUMAN_GENETICS, xml=None, xml_base_url=None, probe=probe)
    assert [f.name for f in result.files] == ["439_2020_2213_MOESM1_ESM.xlsx"]


def test_guessed_names_that_miss_say_nothing_about_the_paper(monkeypatch) -> None:
    """Only the article's own text, read and listing none, makes it `none_published`."""
    probe = _host({}, monkeypatch)
    guessed = S.inventory(doi=_HUMAN_GENETICS, xml=None, xml_base_url=None, probe=probe)
    assert probe.asked, "nothing was asked, so the verdict below rests on nothing"  # type: ignore[attr-defined]
    assert guessed.verdict == "not_determinable"
    assert "439_2020_2213" in (guessed.why_not or "")

    read = S.inventory(
        doi=_HUMAN_GENETICS, xml="<article/>", xml_base_url="https://europepmc.org/x", probe=probe
    )
    assert (read.verdict, read.rung) == ("none_published", "europepmc_xml")


def test_an_unreachable_springer_is_not_an_absent_file(monkeypatch) -> None:
    monkeypatch.setattr(net, "_JITTER", lambda _state: 0.0)

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    probe = HttpService(name="fake", base_url=S.ESM_HOST, gate=ServiceGate(interval=0.0))
    probe._client = httpx.Client(transport=httpx.MockTransport(down))
    for xml in (None, "<article/>"):
        result = S.inventory(
            doi=_HUMAN_GENETICS, xml=xml, xml_base_url="https://europepmc.org/x", probe=probe
        )
        assert result.verdict == "not_determinable"
        assert "could not be reached" in (result.why_not or "")


#: The Nature Genetics paper whose PMC copy is the NIH author manuscript (PMC6128408):
#: its XML lists the deposit's two files, and Springer's store serves MOESM1 and MOESM2,
#: both pdf (both measured 2026-12-19).
_AUTHOR_MS_DOI = "10.1038/s41588-018-0183-z"
_DEPOSIT_XML = "".join(
    f"<supplementary-material><caption>Supplementary {kind}</caption>"
    f'<media xlink:href="NIHMS977254-supplement-{i}.{ext}"/></supplementary-material>'
    for i, ext, kind in ((1, "pdf", "Information"), (2, "docx", "Tables"))
)
_DEPOSIT_BASE = "https://europepmc.org/articles/PMC6128408/bin"


def _moesm(index: int) -> str:
    return S.esm_url(_AUTHOR_MS_DOI, "41588_2018_183", index, "pdf")


def test_a_deposit_name_is_never_addressed_on_the_publishers_host() -> None:
    assert S.resolve_url(_AUTHOR_MS_DOI, "NIHMS977254-supplement-1.pdf") is None
    assert S.resolve_url(_AUTHOR_MS_DOI, "41588_2018_183_MOESM1_ESM.pdf") == _moesm(1)


def test_an_author_manuscript_reaches_the_publishers_own_files(monkeypatch) -> None:
    """The XML listed two deposit files no host serves, and the rung stopped there,
    while Springer's store served the paper's own two."""
    probe = _host({_moesm(1): httpx.Response(200), _moesm(2): httpx.Response(200)}, monkeypatch)
    result = S.inventory(
        doi=_AUTHOR_MS_DOI, xml=_DEPOSIT_XML, xml_base_url=_DEPOSIT_BASE, probe=probe
    )
    assert (result.verdict, result.rung, result.publisher) == (
        "found",
        "publisher_pattern",
        "Nature Portfolio",
    )
    assert [(f.name, f.url) for f in result.files] == [
        ("41588_2018_183_MOESM1_ESM.pdf", _moesm(1)),
        ("41588_2018_183_MOESM2_ESM.pdf", _moesm(2)),
    ]
    listed = next(n for n in result.notes if "NIHMS977254-supplement-2.docx" in n)
    assert "NIHMS977254-supplement-1.pdf (Supplementary Information)" in listed
    assert any("author manuscript" in n for n in result.notes)
    # Neither the publisher's-own-names claim nor the advice to prefer the rung that failed.
    assert S._OWN_NAMES not in result.notes
    assert not any("Prefer the Europe PMC" in n for n in result.notes)


def test_listed_files_stay_the_answer_when_the_pattern_cannot_help(monkeypatch) -> None:
    """No pattern for the prefix, no DOI, a suffix that does not parse, nothing answering:
    each keeps the XML's `found` with its unserved names, never `not_determinable`."""
    elsevier = '<supplementary-material><media xlink:href="mmc2.xlsx"/></supplementary-material>'
    bmc = (
        '<supplementary-material><media xlink:href="1471-2350-14-75-S1.xls"/>'
        "</supplementary-material>"
    )
    cases = [
        ("10.1016/j.ajhg.2018.11.008", elsevier),
        (None, _DEPOSIT_XML),
        ("10.1186/1471-2350-14-75", bmc),
        (_AUTHOR_MS_DOI, _DEPOSIT_XML),
    ]
    for doi, xml in cases:
        probe = _host({}, monkeypatch)
        result = S.inventory(doi=doi, xml=xml, xml_base_url=_DEPOSIT_BASE, probe=probe)
        assert (result.verdict, result.rung) == ("found", "europepmc_xml"), doi
        assert result.files and all(f.url is None for f in result.files), doi
    # The last case asked Springer and heard nothing, and says it asked.
    assert probe.asked  # type: ignore[attr-defined]
    assert any("nothing answered under the names we guess" in n for n in result.notes)


def test_a_publisher_that_stops_answering_leaves_the_listed_files(monkeypatch) -> None:
    monkeypatch.setattr(net, "_JITTER", lambda _state: 0.0)

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    probe = HttpService(name="fake", base_url=S.ESM_HOST, gate=ServiceGate(interval=0.0))
    probe._client = httpx.Client(transport=httpx.MockTransport(down))
    result = S.inventory(
        doi=_AUTHOR_MS_DOI, xml=_DEPOSIT_XML, xml_base_url=_DEPOSIT_BASE, probe=probe
    )
    assert (result.verdict, result.rung) == ("found", "europepmc_xml")
    assert [f.name for f in result.files] == [
        "NIHMS977254-supplement-1.pdf",
        "NIHMS977254-supplement-2.docx",
    ]
    assert any("stopped answering before it could say" in n for n in result.notes)


def test_a_doi_alone_reaches_the_articles_own_file_list(monkeypatch, tmp_path) -> None:
    """F274: a DOI-only call never looked up the PMCID, so one paper had two answers."""
    doi, pmcid = "10.1007/s00125-019-4880-7", "PMC6560001"
    name = "125_2019_4880_MOESM2_ESM.xlsx"
    xml = (
        f'<article><supplementary-material><media xlink:href="{name}"/>'
        "</supplementary-material></article>"
    )
    services = build_services(offline_settings(workspace=str(tmp_path)))
    host = _host(
        {
            f"{S.ESM_HOST}/{pmcid}/fullTextXML": httpx.Response(200, text=xml),
            S.resolve_url(doi, name) or "": httpx.Response(200),
        },
        monkeypatch,
    )
    monkeypatch.setattr(research, "doi_ids", lambda _services, asked, _f: ("31049640", pmcid))
    monkeypatch.setattr(services, "register", lambda _service: host)
    result = research._supplementary_list(services, doi, None, None)
    assert (result.verdict, result.rung, result.pmcid) == ("found", "europepmc_xml", pmcid)
    assert [f.name for f in result.files] == [name]


# The body Europe PMC sent for PMC4884152 under a rate limit, with HTTP 200 (just-dna-curation's
# curator, 2026-12-23); the namespace attributes are left out.
_RATE_LIMITED = (
    "<ns4:errorBean><errCode>0</errCode>"
    "<errMsg>Failed: HTTP error code: 429</errMsg></ns4:errorBean>"
)


def test_a_rate_limit_sent_as_200_is_no_answer_never_published_none(monkeypatch, tmp_path) -> None:
    """Parsed as an article, the error body listed no file, and with no publisher pattern the
    answer was `none_published`: a rate limit read as "this paper has no supplement"."""
    doi, pmcid = "10.1093/hmg/ddy271", "PMC4884152"
    assert S.europepmc_refusal(_RATE_LIMITED) == (
        "Europe PMC answered with an error instead of the article: Failed: HTTP error code: 429"
    )
    assert S.europepmc_refusal("<article><body/></article>") is None, "the instrument"
    services = build_services(offline_settings(workspace=str(tmp_path)))
    host = _host(
        {f"{S.ESM_HOST}/{pmcid}/fullTextXML": httpx.Response(200, text=_RATE_LIMITED)},
        monkeypatch,
    )
    monkeypatch.setattr(services, "register", lambda _service: host)
    result = research._supplementary_list(services, doi, None, pmcid)
    assert result.verdict == "not_determinable"
    assert any("HTTP error code: 429" in note and "retry" in note for note in result.notes)
    assert not any("lists no supplementary file" in note for note in result.notes)


def _fetch_with(routes: dict[str, httpx.Response], url: str, monkeypatch, tmp_path: Path):
    services = build_services(offline_settings(workspace=str(tmp_path)))
    service = _host(routes, monkeypatch)
    service.name = (
        "publisher_esm" if url.startswith(S.ESM_HOST) else (f"supplementary:{httpx.URL(url).host}")
    )
    services.register(service)
    return research._supplementary_fetch(services, url)


def test_a_404_off_springers_store_is_not_explained_as_a_403(monkeypatch, tmp_path) -> None:
    """F114: the fetch note said *"HTTP 404. On this host a 403 means no such object"*."""
    url = "https://europepmc.org/articles/PMC5407576/bin/pgen.1006528.s002.docx"
    got = _fetch_with({}, url, monkeypatch, tmp_path)
    assert got.retrieved is False
    assert "HTTP 404 from europepmc.org" in (got.note or "")
    assert "403" not in (got.note or "")


def test_a_plos_file_is_fetched_under_its_real_name(monkeypatch, tmp_path) -> None:
    got = _fetch_with(
        _plos_redirect("s002", "docx"), S.plos_url(_PLOS_DOI, "s002"), monkeypatch, tmp_path
    )
    assert got.retrieved is True
    assert got.path is not None and got.path.endswith("pgen.1006528.s002.docx")


def test_a_bot_challenge_page_is_not_saved_as_the_file(monkeypatch, tmp_path) -> None:
    url = "https://pmc.ncbi.nlm.nih.gov/articles/instance/5407576/bin/pgen.1006528.s002.docx"
    page = httpx.Response(200, headers={"content-type": "text/html; charset=utf-8"}, text="<html/>")
    got = _fetch_with({url: page}, url, monkeypatch, tmp_path)
    assert got.retrieved is False
    assert got.path is None
    assert "web page" in (got.note or "")


def test_a_superscript_footnote_mark_stays_apart_from_the_gene() -> None:
    """F275: Chen 2019 shows INS with a superscript b, and the reader returned `INSb`.

    On the cell as openpyxl hands it over: the files openpyxl writes keep text inline, where its
    read-only reader joins the runs itself, so a round trip would not test this.
    """
    up, down = InlineFont(vertAlign="superscript"), InlineFont(vertAlign="subscript")
    assert S._cell(CellRichText("INS", TextBlock(up, "b"))) == "INS^b"
    assert S._cell(CellRichText("10", TextBlock(up, "-"), TextBlock(up, "7"))) == "10^-7"
    assert S._cell(CellRichText("H", TextBlock(down, "2"), "O")) == "H2O"


def test_esm_table_is_a_title(tmp_path: Path) -> None:
    """F276: "ESM" is a label too."""
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet["A1"] = "ESM Table 3: T2D susceptibility loci"
    path = tmp_path / "esm.xlsx"
    book.save(path)
    assert S.workbook_sheets(path)[1] == ["ESM Table 3: T2D susceptibility loci"]


# --------------------------------------------------------------------------- #
# F295: the ladder ends in workbooks, and the drafter reads text tables
# --------------------------------------------------------------------------- #
#: A sheet shaped as Bell 2021's Supplementary Data 2 is: a title, a blank, the header, data
#: with a blank between, a footnote, then trailing blanks. The header carries a comma inside a
#: cell and a line break inside another, the two things that cut a table on the far side.
_SCORE_SHEET: list[list[str | int | float | None]] = [
    ["Supplementary Table 2: Variants in the score"],
    [],
    ["rsid", "Effect allele", "Other\nallele", "Effect (SD, minor allele)", "Notes"],
    ["rs4988235", "A", "G", 0.12, "LCT, -13910"],
    [],
    ["rs1801133", "A", "G", 0.05, None],
    ["Effects are per minor allele."],
    [],
    [],
]
_COLUMNS = [
    "effect_allele=Effect allele",
    "other_allele=Other allele",
    "coefficient=Effect (SD, minor allele)",
]


def _score_book(path: Path) -> Path:
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "ST2"
    for row, cells in enumerate(_SCORE_SHEET, start=1):
        for column, value in enumerate(cells, start=1):
            sheet.cell(row=row, column=column, value=value)
    book.save(path)
    return path


def _drafting_spec(tmp_path: Path) -> Path:
    spec = tmp_path / "spec"
    spec.mkdir()
    shutil.copy(REFERENCE_EXAMPLES.parent / "fto_bmi" / "module_spec.yaml", spec)
    return spec


def _draft_args(spec: Path, file: Path) -> dict[str, object]:
    return {
        "spec_dir": str(spec),
        "file": str(file),
        "model": "lct_mthfr_local",
        "source": "a supplement",
        "use": "unstated",
        "columns": _COLUMNS,
        "dry_run": True,
    }


def test_a_text_table_is_no_spreadsheet_and_a_workbook_is_one_by_its_bytes(
    tmp_path: Path,
) -> None:
    table = tmp_path / "terms.tsv"
    table.write_text("rsid\tbeta\nrs4988235\t0.1\n", encoding="utf-8")
    renamed = tmp_path / "download"
    renamed.write_bytes(_score_book(tmp_path / "esm.xlsx").read_bytes())
    legacy = tmp_path / "old.xls"
    legacy.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64)
    bundle = tmp_path / "bundle.zip"
    with zipfile.ZipFile(bundle, "w") as archive:
        archive.writestr("terms.csv", "rsid,beta\n")
    assert S.spreadsheet_kind(tmp_path / "esm.xlsx") == "xlsx"
    assert S.spreadsheet_kind(renamed) == "xlsx", "the bytes decide, not the name"
    assert S.spreadsheet_kind(legacy) == "other_workbook"
    assert S.spreadsheet_kind(bundle) == "archive"
    assert S.spreadsheet_kind(table) is None


def test_a_sheet_range_is_written_as_csv_without_blank_rows(tmp_path: Path) -> None:
    book = _score_book(tmp_path / "esm.xlsx")
    saved = S.sheet_to_csv(book, "ST2", 2, 5, tmp_path / "out" / "st2.csv")
    lines = saved.path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == 'rsid,Effect allele,Other allele,"Effect (SD, minor allele)",Notes'
    assert lines[1:] == ['rs4988235,A,G,0.12,"LCT, -13910"', "rs1801133,A,G,0.05,"]
    assert (saved.data_rows, saved.blank_rows_skipped, saved.last_row) == (2, 1, 5)
    to_the_end = S.sheet_to_csv(book, "ST2", 2, None, tmp_path / "out" / "all.csv")
    assert to_the_end.last_row == 6, "the default end is the last POPULATED row"
    assert to_the_end.data_rows == 3, "the footnote is a populated row; the caller bounds it"


def test_a_blank_header_row_or_one_past_the_sheet_is_refused(tmp_path: Path) -> None:
    book = _score_book(tmp_path / "esm.xlsx")
    with pytest.raises(S.SupplementaryError, match="is blank"):
        S.sheet_to_csv(book, "ST2", 1, None, tmp_path / "blank.csv")
    with pytest.raises(S.SupplementaryError, match="past the last populated row"):
        S.sheet_to_csv(book, "ST2", 7, None, tmp_path / "past.csv")
    assert not (tmp_path / "blank.csv").exists() and not (tmp_path / "past.csv").exists()


async def test_a_saved_sheet_is_a_file_the_drafter_reads(make_client, tmp_path) -> None:
    """The whole ladder in one pass: workbook → named range → drafter. Offline, so both terms
    come back as stubs to decide; what is asserted is that the drafter READ both rows, which a
    workbook handed straight across never got to (a utf-8 codec error, F295)."""
    book = _score_book(tmp_path / "esm.xlsx")
    spec = _drafting_spec(tmp_path)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        rows = (
            await client.call_tool(
                "read_supplementary",
                {
                    "path": str(book),
                    "sheet": "ST2",
                    "limit": 3,
                    "save_from_row": 2,
                    "save_to_row": 5,
                },
            )
        ).data
        assert rows.saved_path is not None
        saved = Path(rows.saved_path)
        assert saved.parent == tmp_path / "supplementary", "the cache, never a spec directory"
        assert rows.saved_data_rows == 2 and rows.saved_blank_rows_skipped == 1
        assert len(rows.rows) == 3, "the window asked for comes back as before"
        drafted = (await client.call_tool("draft_from_supplement", _draft_args(spec, saved))).data
    assert drafted.candidates == 2
    assert drafted.source_findings[0].startswith("2 rows read")
    assert not (spec / "model_terms.csv").exists()


async def test_a_save_end_without_a_start_is_refused(make_client, tmp_path) -> None:
    book = _score_book(tmp_path / "esm.xlsx")
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        with pytest.raises(ToolError, match="give both or neither"):
            await client.call_tool(
                "read_supplementary", {"path": str(book), "sheet": "ST2", "save_to_row": 5}
            )
    assert not (tmp_path / "supplementary").exists()


@pytest.mark.parametrize(
    ("name", "says"),
    [
        ("esm.xlsx", "save_from_row=<that row>"),
        ("download", "save_from_row=<that row>"),
        ("old.xls", "no tool here reads"),
        ("bundle.zip", "zip archive"),
    ],
)
async def test_a_workbook_is_refused_by_name_before_upstreams_decoder(
    make_client, tmp_path, name: str, says: str
) -> None:
    """F295: handed the xlsx `fetch_supplementary` saved, the drafter answered with a utf-8
    codec error from a layer the author never called. Each kind is now refused by what its
    bytes are, and told the step that does reach a table."""
    target = tmp_path / name
    if name in {"esm.xlsx", "download"}:
        target.write_bytes(_score_book(tmp_path / "book.xlsx").read_bytes())
    elif name == "old.xls":
        target.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64)
    else:
        with zipfile.ZipFile(target, "w") as archive:
            archive.writestr("terms.csv", "rsid,beta\n")
    spec = _drafting_spec(tmp_path)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        with pytest.raises(ToolError) as raised:
            await client.call_tool("draft_from_supplement", _draft_args(spec, target))
    message = str(raised.value)
    assert says in message
    assert "codec" not in message


async def test_a_gzipped_text_table_still_reaches_the_drafter(make_client, tmp_path) -> None:
    """The refusal reads bytes, and a gzip's are neither a zip's nor an OLE2's."""
    table = tmp_path / "terms.csv.gz"
    with gzip.open(table, "wt", encoding="utf-8") as handle:
        handle.write(
            'rsid,Effect allele,Other allele,"Effect (SD, minor allele)"\n'
            "rs4988235,A,G,0.12\nrs1801133,A,G,0.05\n"
        )
    spec = _drafting_spec(tmp_path)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        drafted = (await client.call_tool("draft_from_supplement", _draft_args(spec, table))).data
    assert drafted.candidates == 2


async def test_a_repeated_header_is_numbered_so_the_drafter_can_bind_it(
    make_client, tmp_path
) -> None:
    """Bell 2021's Supplementary Data 2 repeats `Effect in SD (95% CI)` once per cohort. The
    drafter binds by name and refuses a name that matches twice ("ambiguous coefficient"), so
    the saved header numbers each repeat and the caller binds the cohort it means."""
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "ST2"
    rows = [
        ["rsid", "Effect allele", "Other allele", "Effect", "P", "", "Effect", "P", ""],
        ["rs4988235", "A", "G", 0.5, 0.01, None, 0.12, 0.001, None],
        ["rs1801133", "A", "G", 0.4, 0.02, None, 0.05, 0.002, None],
    ]
    for r, cells in enumerate(rows, start=1):
        for c, value in enumerate(cells, start=1):
            sheet.cell(row=r, column=c, value=value)
    path = tmp_path / "esm.xlsx"
    book.save(path)
    spec = _drafting_spec(tmp_path)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        saved = (
            await client.call_tool(
                "read_supplementary",
                {"path": str(path), "sheet": "ST2", "limit": 1, "save_from_row": 0},
            )
        ).data
        header = Path(saved.saved_path).read_text(encoding="utf-8").splitlines()[0]
        assert header == "rsid,Effect allele,Other allele,Effect,P,,Effect #2,P #2,"
        assert saved.saved_renamed_headers == [
            "column 6: 'Effect' saved as 'Effect #2'",
            "column 7: 'P' saved as 'P #2'",
        ]
        args = _draft_args(spec, Path(saved.saved_path))
        args["columns"] = [*_COLUMNS[:2], "coefficient=Effect #2"]
        drafted = (await client.call_tool("draft_from_supplement", args)).data
    assert drafted.candidates == 2


# --------------------------------------------------------------------------- #
# RM167: a long table with packed estimates, shaped by the save step
# --------------------------------------------------------------------------- #
#: Shaped as Bell 2021's Supplementary Data 2 is: one row per trait per variant (a `Phenotype`
#: column), each effect cell packing the estimate with its interval, a typeset minus included.
_LONG_SHEET: list[list[str | int | float | None]] = [
    ["Supplementary Data 2"],
    ["rsid", "Phenotype", "Effect allele", "Other allele", "Effect in SD (95% CI)"],
    ["rs4988235", "BMI", "A", "G", "-0.12 (-0.14, -0.097)"],
    ["rs4988235", "Height", "A", "G", "0.03 (0.01, 0.05)"],
    ["rs1801133", "BMI", "A", "G", "\u22120.05 [\u22120.07\u2013\u22120.03]"],
    ["rs1801133", "Height", "A", "G", "n/a"],
    ["rs9939609", "BMI", "A", "T", 0.08],
    ["rs9939609", "Height", "A", "T", "0.4 \u00b1 0.1"],
]
_LONG_COLUMNS = [
    "effect_allele=Effect allele",
    "other_allele=Other allele",
    "coefficient=Effect in SD (95% CI) estimate",
]


def _long_book(path: Path) -> Path:
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "SD2"
    for row, cells in enumerate(_LONG_SHEET, start=1):
        for column, value in enumerate(cells, start=1):
            sheet.cell(row=row, column=column, value=value)
    book.save(path)
    return path


def test_one_trait_is_kept_and_its_packed_estimates_are_split(tmp_path: Path) -> None:
    book = _long_book(tmp_path / "sd2.xlsx")
    saved = S.sheet_to_csv(
        book,
        "SD2",
        1,
        None,
        tmp_path / "bmi.csv",
        keep_column="phenotype",
        keep_values=[" bmi "],
        estimate_column="Effect in SD (95% CI)",
    )
    with saved.path.open(encoding="utf-8", newline="") as handle:
        table = list(csv.reader(handle))
    assert (
        table[0][-3:]
        == saved.estimate_columns
        == [
            "Effect in SD (95% CI) estimate",
            "Effect in SD (95% CI) lower",
            "Effect in SD (95% CI) upper",
        ]
    )
    assert [row[0] for row in table[1:]] == ["rs4988235", "rs1801133", "rs9939609"]
    assert [row[-3:] for row in table[1:]] == [
        ["-0.12", "-0.14", "-0.097"],
        ["-0.05", "-0.07", "-0.03"],
        ["0.08", "", ""],
    ], "a typeset minus folds to '-'; a bare number is an estimate with no interval"
    assert table[1][4] == "-0.12 (-0.14, -0.097)", "the packed column stays as it was"
    assert (saved.data_rows, saved.filtered_out) == (3, 3)
    assert (saved.estimates_split, saved.estimates_plain) == (2, 1)
    assert (saved.estimates_unread, saved.estimates_empty) == (0, 0)


def test_a_cell_in_neither_shape_is_left_blank_and_shown(tmp_path: Path) -> None:
    book = _long_book(tmp_path / "sd2.xlsx")
    saved = S.sheet_to_csv(
        book, "SD2", 1, None, tmp_path / "all.csv", estimate_column="effect in sd (95% ci)"
    )
    assert saved.filtered_out is None, "no filter asked is not zero rows left out"
    assert (saved.estimates_split, saved.estimates_plain, saved.estimates_unread) == (3, 1, 2)
    assert saved.unread_examples == ["n/a", "0.4 \u00b1 0.1"], "± is a spread, never read"
    rows = {
        (row[0], row[1]): row[-3:]
        for row in csv.reader(saved.path.open(encoding="utf-8", newline=""))
    }
    assert rows[("rs9939609", "Height")] == ["", "", ""]


def test_a_filter_matching_nothing_or_an_unknown_column_writes_nothing(tmp_path: Path) -> None:
    book = _long_book(tmp_path / "sd2.xlsx")
    out = tmp_path / "none.csv"
    with pytest.raises(S.SupplementaryError, match=r"'BMI' \(3\), 'Height' \(3\)"):
        S.sheet_to_csv(book, "SD2", 1, None, out, keep_column="Phenotype", keep_values=["WHR"])
    with pytest.raises(S.SupplementaryError, match="names no saved column"):
        S.sheet_to_csv(book, "SD2", 1, None, out, estimate_column="Beta")
    with pytest.raises(S.SupplementaryError, match="both the column and at least one value"):
        S.sheet_to_csv(book, "SD2", 1, None, out, keep_column="Phenotype")
    assert not out.exists()


async def test_a_shaped_save_is_a_table_the_drafter_writes_terms_from(
    make_client, tmp_path
) -> None:
    """RM167, end to end: unshaped, the drafter refuses every packed coefficient; with one trait
    kept and the estimate split, it reads all three terms. Two traits saved from one sheet get
    two files, so a `saved_path` already handed on never changes under it."""
    book = _long_book(tmp_path / "sd2.xlsx")
    spec = _drafting_spec(tmp_path)
    base = {"path": str(book), "sheet": "SD2", "limit": 2, "save_from_row": 1}
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        bmi = (
            await client.call_tool(
                "read_supplementary",
                {
                    **base,
                    "save_keep_column": "Phenotype",
                    "save_keep_values": ["BMI"],
                    "save_estimate_column": "Effect in SD (95% CI)",
                },
            )
        ).data
        height = (
            await client.call_tool(
                "read_supplementary",
                {
                    **base,
                    "save_keep_column": "Phenotype",
                    "save_keep_values": ["Height"],
                    "save_estimate_column": "Effect in SD (95% CI)",
                },
            )
        ).data
        assert bmi.saved_path != height.saved_path
        assert (bmi.saved_data_rows, bmi.saved_filtered_out, bmi.saved_estimates_split) == (
            3,
            3,
            2,
        )
        drafted = (
            await client.call_tool(
                "draft_from_supplement",
                {**_draft_args(spec, Path(bmi.saved_path)), "columns": _LONG_COLUMNS},
            )
        ).data
    assert drafted.candidates == 3
    assert drafted.source_findings[0].startswith("3 rows read")
    assert not any(
        "invalid coefficient" in f or "repeated locus" in f for f in drafted.source_findings
    )


async def test_shaping_without_a_save_or_half_a_filter_is_refused(make_client, tmp_path) -> None:
    book = _long_book(tmp_path / "sd2.xlsx")
    base = {"path": str(book), "sheet": "SD2"}
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        with pytest.raises(ToolError, match="give `save_from_row` with them"):
            await client.call_tool(
                "read_supplementary", {**base, "save_estimate_column": "Effect in SD (95% CI)"}
            )
        with pytest.raises(ToolError, match="go together"):
            await client.call_tool(
                "read_supplementary",
                {**base, "save_from_row": 1, "save_keep_values": ["BMI"]},
            )


# --------------------------------------------------------------------------- #
# F308: a header two rows deep
# --------------------------------------------------------------------------- #
# Chen et al. 2019, Diabetologia, doi:10.1007/s00125-019-4880-7, ESM Table 3: its title row, a
# blank, the two header rows and three data rows as the workbook has them (the cohorts' names
# sit on the first header row over the first of their three columns, the rest blank).
_CHEN_ESM3: list[list[str | int | float | None]] = [
    ["ESM Table 3: T2D susceptibility loci with combined Zulu and AADM meta-analysis"],
    [],
    [
        "SNP",
        "Chr.",
        "Position\n(bp, build 37)",
        "Alleles^a",
        None,
        "Locus/nearest gene(s)",
        "Zulu GWAS",
        None,
        None,
        "AADM GWAS",
        None,
        None,
        "Meta-analysis",
        None,
        None,
        None,
    ],
    [
        None,
        None,
        None,
        "Risk",
        "Other",
        None,
        "Risk allele frequency",
        "p-value",
        "OR (95% CI)",
        "Risk allele frequency",
        "p-value",
        "OR (95% CI)",
        "Weighted mean risk allele frequency",
        "p-value",
        "OR (95% CI)",
        "Q p-value Zulu vs AADM",
    ],
    [
        "rs76859863",
        13,
        30756207,
        "G",
        "A",
        "LINC00544, KATNAL1",
        0.823,
        0.0002,
        "1.24 (1.11, 1.39)",
        0.845,
        0.00014,
        "1.45 (1.20, 1.76)",
        0.832,
        "1.8×10^-7",
        "1.29 (1.17, 1.42)",
        0.62,
    ],
    [
        "rs12277475",
        11,
        2206933,
        "T",
        "C",
        "INS^b",
        0.262,
        "3.5×10^-6",
        "1.27 (1.15, 1.40)",
        0.16,
        0.0071,
        "1.32 (1.09, 1.59)",
        0.219,
        "2.0×10^-7",
        "1.28 (1.17, 1.40)",
        0.35,
    ],
    [
        "rs141311255",
        3,
        147874634,
        "C",
        "T",
        "LOC440982, AGTR1",
        0.92,
        0.00022,
        "1.38 (1.16, 1.63)",
        0.964,
        0.00072,
        "1.93 (1.31, 2.84)",
        0.938,
        "7.5×10^-7",
        "1.45 (1.24, 1.70)",
        0.85,
    ],
]


def _chen_book(path: Path) -> Path:
    book = Workbook()
    sheet = book.active
    assert sheet is not None
    sheet.title = "ESM Table 3"
    for row, cells in enumerate(_CHEN_ESM3, start=1):
        for column, value in enumerate(cells, start=1):
            if value is not None:
                sheet.cell(row=row, column=column, value=value)
    book.save(path)
    return path


async def test_a_two_row_header_is_saved_with_every_column_named(make_client, tmp_path) -> None:
    """F308: one header row names the keys, the next the per-cohort statistics, so a save from
    either left one half unnamed, and the answer said nothing of it. `save_header_rows` joins a
    column's header cells top to bottom; a blank is never filled from its neighbour, so the
    cohort's name reaches only the column it sits over and the numbering tells the rest apart."""
    book = _chen_book(tmp_path / "esm.xlsx")
    base = {"path": str(book), "sheet": "ESM Table 3", "limit": 1}
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        one = (await client.call_tool("read_supplementary", {**base, "save_from_row": 3})).data
        two = (
            await client.call_tool(
                "read_supplementary",
                {
                    **base,
                    "save_from_row": 2,
                    "save_header_rows": 2,
                    "save_estimate_column": "OR (95% CI)",
                },
            )
        ).data
        with pytest.raises(ToolError, match="give `save_from_row` with them"):
            await client.call_tool("read_supplementary", {**base, "save_header_rows": 2})
        with pytest.raises(ToolError, match="at least 1"):
            await client.call_tool(
                "read_supplementary", {**base, "save_from_row": 2, "save_header_rows": 0}
            )

    assert one.saved_blank_headers == [
        "column 0: no name, a value in 3 of 3 row(s)",
        "column 1: no name, a value in 3 of 3 row(s)",
        "column 2: no name, a value in 3 of 3 row(s)",
        "column 5: no name, a value in 3 of 3 row(s)",
    ]
    assert two.saved_path is not None and two.saved_path != one.saved_path
    assert two.saved_blank_headers == []
    assert two.saved_data_rows == 3 and two.saved_estimates_split == 3
    with Path(two.saved_path).open(encoding="utf-8", newline="") as handle:
        header, first, *_ = csv.reader(handle)
    assert header[:9] == [
        "SNP",
        "Chr.",
        "Position (bp, build 37)",
        "Alleles^a Risk",
        "Other",
        "Locus/nearest gene(s)",
        "Zulu GWAS Risk allele frequency",
        "p-value",
        "OR (95% CI)",
    ]
    assert header[9:12] == ["AADM GWAS Risk allele frequency", "p-value #2", "OR (95% CI) #2"]
    assert all(name for name in header), "no column is saved unnamed"
    assert first[0] == "rs76859863" and first[header.index("OR (95% CI) estimate")] == "1.24"


def test_a_blank_header_is_counted_over_the_rows_the_filter_kept(tmp_path: Path) -> None:
    """A column whose only value sits in a row the filter dropped is empty in the file, so it is
    not listed, and the count's denominator is the rows written."""
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "T1"
    for cells in [
        ("SNP", "Trait", None, "Beta"),
        ("rs4988235", "height", "x", "0.1"),
        ("rs1421085", "bmi", None, "0.2"),
    ]:
        sheet.append(cells)
    book = tmp_path / "long.xlsx"
    workbook.save(book)
    saved = S.sheet_to_csv(
        book, "T1", 0, None, tmp_path / "out.csv", keep_column="Trait", keep_values=["bmi"]
    )
    assert saved.data_rows == 1 and saved.filtered_out == 1
    assert saved.blank_headers == []
    whole = S.sheet_to_csv(book, "T1", 0, None, tmp_path / "all.csv")
    assert whole.blank_headers == ["column 2: no name, a value in 1 of 2 row(s)"]


# --------------------------------------------------------------------------- #
# F302, F303: a table on another build, and a column the author leaves unread
# --------------------------------------------------------------------------- #
def test_the_locus_mismatch_name_is_upstreams_stub_reason() -> None:
    """The constant is private upstream, so its value is spelled here; this holds it."""
    assert passes._LOCUS_MISMATCH in PRS_SUPPLEMENT_STUB_REASONS


def test_a_table_mostly_off_its_rsids_is_named_once_as_a_build() -> None:
    rows = [f"rs{n}" for n in range(267)]
    hint = passes._build_mismatch_hint({passes._LOCUS_MISMATCH: rows}, 270)
    assert hint is not None
    assert hint.startswith("267 of 270 rows")
    assert "lookup_old_assembly" in hint and "ignore_columns" in hint
    assert passes._build_mismatch_hint({passes._LOCUS_MISMATCH: rows[:2]}, 2) is None, "too few"
    assert passes._build_mismatch_hint({passes._LOCUS_MISMATCH: rows[:135]}, 270) is None
    assert passes._build_mismatch_hint({}, 270) is None


def test_named_columns_are_left_out_of_a_tab_or_gzipped_table(tmp_path: Path) -> None:
    text = "SNP\tChromosome\tPosition\tEffect allele\tEffect\nrs738408\t22\t44324730\tT\t0.05\n"
    plain = tmp_path / "st3.tsv"
    plain.write_text(text, encoding="utf-8")
    packed = tmp_path / "st3.tsv.gz"
    packed.write_bytes(gzip.compress(("\ufeff" + text).encode("utf-8")))
    for source in (plain, packed):
        out = tmp_path / f"{source.name}.csv"
        dropped = S.table_without_columns(source, ["position", " CHROMOSOME "], out)
        assert dropped == ["Chromosome", "Position"]
        assert out.read_text(encoding="utf-8").splitlines() == [
            "SNP,Effect allele,Effect",
            "rs738408,T,0.05",
        ]
    with pytest.raises(S.SupplementaryError, match="'Pos' names no column"):
        S.table_without_columns(plain, ["Pos"], tmp_path / "never.csv")
    assert not (tmp_path / "never.csv").exists()


async def test_the_drafter_reads_a_copy_without_the_ignored_columns(make_client, tmp_path) -> None:
    table = tmp_path / "st3.csv"
    table.write_text(
        'rsid,Chromosome,Position,Effect allele,Other allele,"Effect (SD, minor allele)"\n'
        "rs4988235,2,136608646,A,G,0.12\n"
        "rs1801133,1,11856378,A,G,0.05\n",
        encoding="utf-8",
    )
    spec = _drafting_spec(tmp_path)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        drafted = (
            await client.call_tool(
                "draft_from_supplement",
                {**_draft_args(spec, table), "ignore_columns": ["Position", "Chromosome"]},
            )
        ).data
        with pytest.raises(ToolError, match="names no column"):
            await client.call_tool(
                "draft_from_supplement", {**_draft_args(spec, table), "ignore_columns": ["bp"]}
            )
    assert drafted.candidates == 2
    note = next(f for f in drafted.source_findings if "read without" in f)
    assert "Chromosome, Position" in note and str(tmp_path / "supplementary") in note
    assert not any(f.startswith("columns dropped") for f in drafted.source_findings), (
        "the drafter never saw the two columns, so it had nothing left over to drop"
    )
    assert table.read_text(encoding="utf-8").startswith("rsid,Chromosome,Position"), "untouched"


def test_bounds_that_do_not_hold_the_estimate_are_not_an_interval() -> None:
    assert S._packed_estimate("12 (13, 45)") is None, "an estimate outside its bounds"
    assert S._packed_estimate("0.3 (0.5, 0.1)") is None, "bounds the wrong way round"
    assert S._packed_estimate("-0.12 (-0.14, -0.097)") == ["-0.12", "-0.14", "-0.097"]


async def test_the_build_reading_reaches_next_step_in_both_modes(
    make_client, tmp_path, monkeypatch
) -> None:
    """RM169: the drafter's own placement needs Ensembl, so its result is stood in for here (the
    shape upstream returns, its group names held by the stub-reason test above); what is under
    test is the answer this tool composes from it, preview and applied."""
    mismatched = [f"rs{n}" for n in range(267)]

    def stand_in(*_args: object, **kwargs: object) -> SupplementDraftResult:
        result = SupplementDraftResult(rows_read=270, added=0 if kwargs["dry_run"] else 269)
        result.groups[passes._LOCUS_MISMATCH].extend(mismatched)
        result.groups["forward"].extend(["rs62107261", "rs553653"])
        result._refuse("empty effect_allele", "footnote")
        return result

    monkeypatch.setattr(passes, "draft_model_terms", stand_in)
    table = tmp_path / "st3.csv"
    table.write_text("rsid,Effect allele,beta\nrs738408,T,0.05\n", encoding="utf-8")
    spec = _drafting_spec(tmp_path)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        preview = (await client.call_tool("draft_from_supplement", _draft_args(spec, table))).data
        applied = (
            await client.call_tool(
                "draft_from_supplement", {**_draft_args(spec, table), "dry_run": False}
            )
        ).data
    assert preview.next_step.startswith("Preview only, nothing written. 267 of 270 rows")
    assert applied.next_step.startswith(
        "269 term(s) written to model_terms.csv, 267 of them stubs at the table's own coordinates."
    )
    assert "take this model's rows out of model_terms.csv first" in applied.next_step
    for answer in (preview, applied):
        assert "lookup_old_assembly" in answer.next_step
        assert any(f.startswith("just-module-creator: 267 of 270") for f in answer.source_findings)


async def test_a_multinomial_model_reaches_the_drafter_and_its_classes_come_back(
    make_client, tmp_path, monkeypatch
) -> None:
    """0.14 (RM626, RM620): the five arguments reach upstream's drafter as it names them, and
    `class_counts` and `packed_cells` come back; an additive draft reports no classes."""
    seen: list[dict] = []

    def stand_in(*_args: object, **kwargs: object) -> SupplementDraftResult:
        seen.append(kwargs)
        result = SupplementDraftResult(rows_read=3, added=4)
        if kwargs["class_column"]:
            result.class_counts = {"CAD": {"added": 2}, "T2D": {"added": 2}}
            result.packed_cells = 4
        return result

    monkeypatch.setattr(passes, "draft_model_terms", stand_in)
    table = tmp_path / "st3.csv"
    table.write_text("rsid,Effect allele,beta\nrs738408,T,0.05\n", encoding="utf-8")
    spec = _drafting_spec(tmp_path)
    multinomial = {
        "class_columns": ["CAD=beta_cad", "T2D=beta_t2d"],
        "reference_class": "control",
        "class_sign": "class-vs-reference",
        "intercept_row": "(Intercept)",
        "packed": ["coefficient"],
    }
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        args = {**_draft_args(spec, table), **multinomial}
        drafted = (await client.call_tool("draft_from_supplement", args)).data
        additive = (await client.call_tool("draft_from_supplement", _draft_args(spec, table))).data
    assert seen[0]["class_column"] == ("CAD=beta_cad", "T2D=beta_t2d")
    assert (seen[0]["reference_class"], seen[0]["class_sign"]) == ("control", "class-vs-reference")
    assert (seen[0]["intercept_row"], seen[0]["packed"]) == ("(Intercept)", ("coefficient",))
    assert drafted.class_counts == {"CAD": {"added": 2}, "T2D": {"added": 2}}
    assert drafted.packed_cells == 4
    assert (additive.class_counts, additive.packed_cells) == (None, 0)
    assert seen[1]["class_column"] == () and seen[1]["packed"] == ()


async def test_a_preview_that_would_add_nothing_does_not_invite_the_apply(
    make_client, tmp_path, monkeypatch
) -> None:
    """F309: Chen 2019's ESM Table 3 saved from its second header row read 40 rows and refused
    all 40, and the preview still ended "Re-run with dry_run=false to apply". Upstream's `added`
    counts what a preview would add, so 0 means the apply writes nothing; the stand-in has the
    shape upstream returned there. A preview that would add a term keeps its invitation."""

    def refuses_all(*_args: object, **_kwargs: object) -> SupplementDraftResult:
        result = SupplementDraftResult(rows_read=40, added=0)
        for line in range(2, 39):
            result._refuse("missing locus", f"line {line} ''")
        for line in (39, 40, 41):
            result._refuse("empty effect_allele", f"line {line}")
        return result

    table = tmp_path / "esm3.csv"
    table.write_text("rsid,Risk,beta\nrs7903146,T,0.3\n", encoding="utf-8")
    spec = _drafting_spec(tmp_path)
    monkeypatch.setattr(passes, "draft_model_terms", refuses_all)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        nothing = (await client.call_tool("draft_from_supplement", _draft_args(spec, table))).data
        monkeypatch.setattr(
            passes,
            "draft_model_terms",
            lambda *_a, **_k: SupplementDraftResult(rows_read=1, added=1),
        )
        some = (await client.call_tool("draft_from_supplement", _draft_args(spec, table))).data
    assert sum(nothing.withheld.values()) == 40, "the stand-in's refusals reach the answer"
    assert nothing.next_step.startswith("Preview only: no new term would be drafted")
    assert "dry_run=false" not in nothing.next_step and "meta.csv" not in nothing.next_step
    assert some.next_step == "Preview only, nothing written. Re-run with dry_run=false to apply."


async def test_a_preview_adding_no_term_still_says_the_outcome_row_it_would_add(
    make_client, tmp_path, monkeypatch
) -> None:
    """Zero terms added is not "the apply writes nothing": with every term already in
    model_terms.csv, upstream still appends the absent outcome row to meta.csv."""
    monkeypatch.setattr(
        passes,
        "draft_model_terms",
        lambda *_a, **_k: SupplementDraftResult(
            rows_read=1, added=0, outcome="outcome would be added"
        ),
    )
    table = tmp_path / "esm3.csv"
    table.write_text("rsid,Risk,beta\nrs7903146,T,0.3\n", encoding="utf-8")
    spec = _drafting_spec(tmp_path)
    async with make_client(offline_settings(workspace=str(tmp_path))) as client:
        answer = (await client.call_tool("draft_from_supplement", _draft_args(spec, table))).data
    assert answer.next_step.startswith("Preview only: no new term would be drafted")
    assert "outcome row to meta.csv" in answer.next_step


@pytest.mark.parametrize("tool", ["describe_supplementary", "read_supplementary"])
async def test_a_workbook_outside_the_workspace_is_refused(make_client, tmp_path, tool) -> None:
    """RM168: both readers resolve their path like every other tool, so `JMC_WORKSPACE` holds.

    The same workbook is read inside the workspace first, so the refusal is the boundary's and
    not a file the reader could not open.
    """
    inside = tmp_path / "work"
    inside.mkdir()
    outside = tmp_path / "elsewhere"
    outside.mkdir()
    args = {"sheet": "ST2", "limit": 1} if tool == "read_supplementary" else {}
    async with make_client(offline_settings(workspace=str(inside))) as client:
        read = await client.call_tool(tool, {"path": str(_score_book(inside / "esm.xlsx")), **args})
        assert read.data.path == str(inside / "esm.xlsx")
        refused = await client.call_tool(
            tool, {"path": str(_score_book(outside / "esm.xlsx")), **args}, raise_on_error=False
        )
    assert refused.is_error
    assert "outside the configured workspace" in refused.content[0].text


#: Nethander 2022 (Cell Reports Medicine) and the PII Crossref lists for it, read 2026-12-23.
_NETHANDER = "10.1016/j.xcrm.2022.100776"
_NETHANDER_PII = "S2666379122003317"


def test_crossrefs_alternative_ids_give_the_pii_and_nothing_else() -> None:
    assert S.pii_from_alternative_ids([_NETHANDER_PII]) == _NETHANDER_PII
    assert S.pii_from_alternative_ids(["100776", "s0092867419303447"]) == "S0092867419303447"
    assert S.pii_from_alternative_ids(["100776"]) is None
    assert S.pii_from_alternative_ids([]) is None


def test_an_elsevier_paper_is_found_on_its_cdn_by_the_pii_crossref_names(monkeypatch) -> None:
    routes = {
        S.elsevier_url(_NETHANDER_PII, 1, "pdf"): httpx.Response(200),
        S.elsevier_url(_NETHANDER_PII, 2, "xlsx"): httpx.Response(
            200, headers={"content-length": "52311"}
        ),
    }
    probe = _host(routes, monkeypatch)
    asked: list[str] = []
    result = S.inventory(
        doi=_NETHANDER,
        xml=None,
        xml_base_url=None,
        probe=probe,
        elsevier_pii=lambda doi: asked.append(doi) or _NETHANDER_PII,
    )
    assert asked == [_NETHANDER]
    assert (result.verdict, result.rung, result.publisher) == (
        "found",
        "publisher_pattern",
        "Elsevier",
    )
    assert [(f.name, f.extension) for f in result.files] == [
        (f"1-s2.0-{_NETHANDER_PII}-mmc1.pdf", "pdf"),
        (f"1-s2.0-{_NETHANDER_PII}-mmc2.xlsx", "xlsx"),
    ]
    assert result.files[1].url == (
        f"https://ars.els-cdn.com/content/image/1-s2.0-{_NETHANDER_PII}-mmc2.xlsx"
    )
    assert result.files[1].size_bytes == 52311


def test_an_elsevier_numbering_that_starts_above_one_is_still_found(monkeypatch) -> None:
    # Issue #20, measured on the host 2026-12-24: 10.1016/j.fsigen.2013.12.006 serves
    # mmc4 to mmc7 as .xls, and mmc1 to mmc3 answer nothing. A walk that read the first
    # misses as the end returned "not_determinable" with four files on the host.
    pii = "S1872497313002536"
    sizes = {4: 27648, 5: 44032, 6: 67584, 7: 60928}
    routes = {
        S.elsevier_url(pii, index, "xls"): httpx.Response(
            200, headers={"content-length": str(size)}
        )
        for index, size in sizes.items()
    }
    probe = _host(routes, monkeypatch)
    result = S.inventory(
        doi="10.1016/j.fsigen.2013.12.006",
        xml=None,
        xml_base_url=None,
        probe=probe,
        elsevier_pii=lambda _doi: pii,
    )
    assert (result.verdict, result.rung) == ("found", "publisher_pattern")
    assert [(f.name, f.size_bytes) for f in result.files] == [
        (f"1-s2.0-{pii}-mmc{index}.xls", size) for index, size in sizes.items()
    ]
    # Once files answered, two consecutive misses (mmc8, mmc9) end the walk.
    asked = [url for _method, url in probe.asked]  # type: ignore[attr-defined]
    assert any("-mmc9." in url for url in asked)
    assert not any("-mmc10." in url for url in asked)


def test_an_elsevier_paper_with_no_files_asks_only_the_leading_window(monkeypatch) -> None:
    probe = _host({}, monkeypatch)
    result = S.inventory(
        doi=_NETHANDER,
        xml=None,
        xml_base_url=None,
        probe=probe,
        elsevier_pii=lambda _doi: _NETHANDER_PII,
    )
    assert result.verdict == "not_determinable"
    asked = [url for _method, url in probe.asked]  # type: ignore[attr-defined]
    assert any(f"-mmc{S.LEADING_WINDOW}." in url for url in asked)
    assert not any(f"-mmc{S.LEADING_WINDOW + 1}." in url for url in asked)


def test_an_empty_elsevier_walk_says_how_wide_it_looked(monkeypatch) -> None:
    """F329: the empty answer said `mmc1` "and the next" while the walk asked ten indices."""
    probe = _host({}, monkeypatch)
    result = S.inventory(
        doi=_NETHANDER, xml=None, xml_base_url=None, probe=probe,
        elsevier_pii=lambda _d: _NETHANDER_PII,
    )
    assert result.verdict == "not_determinable"
    assert result.why_not is not None
    assert f"-mmc1 to 1-s2.0-{_NETHANDER_PII}-mmc{S.LEADING_WINDOW}" in result.why_not
    assert f"{len(S.CANDIDATE_EXTENSIONS)} extensions" in result.why_not
    assert "and the next" not in result.why_not


def test_an_elsevier_paper_without_a_pii_is_a_gap_never_an_absence(monkeypatch) -> None:
    probe = _host({}, monkeypatch)
    result = S.inventory(
        doi=_NETHANDER, xml=None, xml_base_url=None, probe=probe, elsevier_pii=lambda _doi: None
    )
    assert result.verdict == "not_determinable"
    assert "PII" in (result.why_not or "")
    # Without a PII there is no key to ask the host for.
    assert probe.asked == []  # type: ignore[attr-defined]


def test_an_unreachable_crossref_is_said_as_unreachable(monkeypatch) -> None:
    def down(_doi: str) -> str | None:
        raise ServiceUnavailable("crossref_works", "HTTP 503")

    result = S.inventory(
        doi=_NETHANDER,
        xml=None,
        xml_base_url=None,
        probe=_host({}, monkeypatch),
        elsevier_pii=down,
    )
    assert result.verdict == "not_determinable"
    assert "could not be asked" in (result.why_not or "")
    assert "HTTP 503" in (result.why_not or "")


def test_offline_elsevier_is_not_determinable() -> None:
    result = S.inventory(
        doi=_NETHANDER, xml=None, xml_base_url=None, probe=None, elsevier_pii=lambda _d: "x"
    )
    assert result.verdict == "not_determinable"
    assert "Offline" in (result.why_not or "")


def test_an_elsevier_paper_whose_listed_files_no_host_serves_falls_back_to_the_cdn(
    monkeypatch,
) -> None:
    """The XML lists only deposit names no host serves; Elsevier's own files come from its CDN.

    The deposit list is the suite's real NIH one, borrowed: what is tested is the fallback, which
    reads the listed names only to say they were not served.
    """
    routes = {S.elsevier_url(_NETHANDER_PII, 1, "xlsx"): httpx.Response(200)}
    result = S.inventory(
        doi=_NETHANDER,
        xml=_DEPOSIT_XML,
        xml_base_url=_DEPOSIT_BASE,
        probe=_host(routes, monkeypatch),
        elsevier_pii=lambda _doi: _NETHANDER_PII,
    )
    assert (result.verdict, result.rung) == ("found", "publisher_pattern")
    assert [f.name for f in result.files] == [f"1-s2.0-{_NETHANDER_PII}-mmc1.xlsx"]
    assert any("NIHMS977254-supplement-1.pdf" in n for n in result.notes)
