"""Reaching the supplementary tables a paper's per-variant numbers actually live in.

A GWAS paper's body says *"263 independent variants across 180 genomic loci"*. It
does not list them. The rsIDs, positions, effect alleles and per-trait p-values —
every column ``studies.csv`` and ``gwas_effects.csv`` want — are in the
supplementary workbook, and ``fetch_fulltext`` returns the JATS body without it.

Two agents given the same task independently concluded "no plugin tool fetches
supplementary material" and dropped a paper's entire contribution; one of them
then reconstructed the publisher URL pattern over twelve blind probes. This module
is that ladder, run through :mod:`~just_module_creator.net` so it is paced,
retried and attributed like every other outbound call.

**The three-valued result is the point.** ``not_determinable`` — we hold no
pattern for this publisher — is a different answer from ``none_published``, and
collapsing them is exactly how a surface limit gets recorded as a fact about the
world. Every function here keeps them apart and says which rung answered.
"""

from __future__ import annotations

import csv
import gzip
import re
import zipfile
from collections import Counter
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field
from datetime import date, datetime
from html import unescape
from pathlib import Path
from typing import IO, Literal
from urllib.parse import quote
from xml.etree import ElementTree

from openpyxl import load_workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock

from just_module_creator.net import HttpService, ServiceUnavailable

#: Springer Nature hosts every ESM for its imprints on one open object store, and
#: it is open — no bot challenge, unlike ``link.springer.com``, which answers a
#: plain GET with a 3 KB JavaScript "Client Challenge" under HTTP 200.
ESM_HOST = "https://static-content.springer.com"

#: DOI prefix → the publisher family we can address by pattern. **Measured, not
#: assumed**: 2026-08-30/31 against four real articles across the three prefixes.
#: A prefix absent from here is why a result says `not_determinable` rather than
#: `none_published` — it is a gap in our coverage, never a fact about the paper.
PATTERNED_PREFIXES: dict[str, str] = {
    "10.1007": "Springer",
    "10.1186": "BMC",
    "10.1038": "Nature Portfolio",
    "10.1371": "PLOS",
    "10.1016": "Elsevier",
}

#: Elsevier (Cell Press and The Lancet included) serves supplements by the article's PII, not
#: its DOI: ``1-s2.0-<PII>-mmc<N>.<ext>`` on its open CDN, which answers an absent key with
#: 404. The PII is Crossref's ``alternative-id``. Measured 2026-12-23 on
#: 10.1016/j.xcrm.2022.100776 (PII S2666379122003317: mmc1.pdf, mmc2.xlsx and mmc3.pdf
#: answer, mmc4 under no extension), after a curator reached two papers' tables this way
#: that every other route had failed on.
ELSEVIER_HOST = "https://ars.els-cdn.com/content/image"

#: A PII as Crossref lists it: ``S`` and sixteen characters, the last a check digit or X.
_PII = re.compile(r"^S[0-9X]{16}$", re.IGNORECASE)

#: The prefixes whose files sit on Springer's ESM host. PLOS has its own.
_SPRINGER_FAMILY = frozenset({"10.1007", "10.1186", "10.1038"})

#: PLOS serves every supplement through one endpoint keyed on `<doi>.sNNN`, and it
#: redirects to a storage URL whose last segment is the real filename. The journal
#: slug in the path is not checked: a `pgen` DOI answers under `plosone`, measured
#: 2026-09-25. A missing index is a 404.
PLOS_FILE_ENDPOINT = "https://journals.plos.org/plosone/article/file"

#: `pgen.1006528.s002.docx` → `s002`: the index a PLOS JATS name carries.
_PLOS_INDEX = re.compile(r"\.(s\d{3})(?:\.|$)")

#: Probed in this order when no inventory named the extension. Ordered by what
#: actually carries tables. Guessing is the fallback rung and its misses mean
#: *unknown*: ``MOESM1`` has been observed as `.txt` on one article and `.pdf` on
#: another, and a peer-review file sits at `MOESM3` on a third.
CANDIDATE_EXTENSIONS = ("xlsx", "pdf", "docx", "csv", "txt", "zip", "xls", "doc")

#: How far a pattern walk looks for the first file before it calls the article empty. A
#: publisher's numbering can start above one (issue #20: an Elsevier article whose files are
#: ``mmc4`` to ``mmc7``, with ``mmc1``–``mmc3`` answering nothing), so a miss before the first
#: hit is a gap, not the end. Once a file is found, two consecutive misses end the walk, still
#: a guess and named as one.
LEADING_WINDOW = 10


def _walk_ends(index: int, misses: int, found_any: bool) -> bool:
    """Whether a numbered walk stops after a miss at ``index`` (``misses`` in a row)."""
    if found_any:
        return misses >= 2
    return index >= LEADING_WINDOW


#: Springer's suffix: ``s00439-020-02213-x`` → journal 439, year 2020, article 2213, and a
#: check character that may be a letter. Leading zeros go from the journal and the article
#: (F274: Human Genetics is ``439_…`` on the host). The ``s`` is required: the older BMC form
#: ``1471-2350-14-75`` is an ISSN, a volume and an article, and parsed here by accident.
_SUFFIX = re.compile(r"^s(\d+)-(\d{3})-(\d+)(?:-[0-9a-z])?$", re.IGNORECASE)

#: An author manuscript deposited with the NIH names its files after the deposit
#: (``NIHMS977254-supplement-1.pdf``), not after the publisher's ESM. No publisher
#: host serves that name, so it is never addressed there; the publisher's own files,
#: when its pattern answers, are a separate set (10.1038/s41588-018-0183-z,
#: 2026-12-19: two NIHMS files, a pdf and a docx, beside Springer's MOESM1 and
#: MOESM2, both pdf, so no index pairs one with the other).
_NIHMS = re.compile(r"^NIHMS\d+", re.IGNORECASE)


class SupplementaryError(RuntimeError):
    """The ladder could not be run at all — never that a paper has no ESM."""


@dataclass
class SupplementaryFile:
    """One supplementary object. ``caption`` is often uninformative, deliberately
    reported as the publisher wrote it rather than improved."""

    name: str
    #: None when the file is listed but no host we can reach serves it.
    url: str | None
    extension: str
    caption: str | None = None
    size_bytes: int | None = None


@dataclass
class Inventory:
    """What is published, and — as much as it matters — how we found out."""

    #: ``found`` | ``none_published`` | ``not_determinable``
    verdict: str
    #: ``europepmc_xml`` | ``publisher_pattern`` | ``none``
    rung: str
    files: list[SupplementaryFile] = field(default_factory=list)
    why_not: str | None = None
    publisher: str | None = None
    doi: str | None = None
    notes: list[str] = field(default_factory=list)


def esm_stem(doi: str) -> str | None:
    """``10.1038/s41467-018-03242-8`` → ``41467_2018_3242``. None when unparseable."""
    _, _, suffix = doi.partition("/")
    match = _SUFFIX.match(suffix.strip())
    if not match:
        return None
    journal, year, article = match.groups()
    return f"{int(journal)}_{2000 + int(year)}_{int(article)}"


def esm_path(doi: str, stem: str, index: int, extension: str) -> str:
    """Path only. The DOI is url-encoded *inside* an ``art:`` segment."""
    return f"/esm/art%3A{quote(doi, safe='')}/MediaObjects/{stem}_MOESM{index}_ESM.{extension}"


def esm_url(doi: str, stem: str, index: int, extension: str) -> str:
    """The full addressable form, for reporting back to a caller."""
    return f"{ESM_HOST}{esm_path(doi, stem, index, extension)}"


def plos_url(doi: str, index: str) -> str:
    """``index`` is ``s002``. The DOI goes into the query as it is, slash included."""
    return f"{PLOS_FILE_ENDPOINT}?type=supplementary&id={doi}.{index}"


def elsevier_url(pii: str, index: int, extension: str) -> str:
    """``S2666379122003317``, 2, ``xlsx`` → the CDN object for supplement ``mmc2``."""
    return f"{ELSEVIER_HOST}/1-s2.0-{pii}-mmc{index}.{extension}"


def pii_from_alternative_ids(alternative_ids: Sequence[str]) -> str | None:
    """The PII among Crossref's ``alternative-id`` values, upper-cased; None when none is one."""
    for value in alternative_ids:
        if _PII.match(value.strip()):
            return value.strip().upper()
    return None


def resolve_url(doi: str | None, name: str) -> str | None:
    """Where a file named in the article's JATS can actually be downloaded, or None.

    Europe PMC's ``/articles/<pmcid>/bin/<name>`` looks like a download URL and is
    not one: it answered 404 or 403 for every file tried, and PMC's own ``/bin/``
    serves a bot-challenge page. The JATS *names* are the publisher's, so the file
    is addressed on the publisher's host instead (`F114`).
    """
    if not doi or _NIHMS.match(name):
        return None
    prefix = doi.split("/", 1)[0]
    if prefix in _SPRINGER_FAMILY:
        return f"{ESM_HOST}/esm/art%3A{quote(doi, safe='')}/MediaObjects/{name}"
    if prefix == "10.1371" and (match := _PLOS_INDEX.search(name)):
        return plos_url(doi, match.group(1))
    return None


def _size(response: object) -> int | None:
    length = getattr(response, "headers", {}).get("content-length")
    return int(length) if length and length.isdigit() else None


def _verify(probe: HttpService, files: list[SupplementaryFile]) -> None:
    """HEAD every URL and keep only the ones that answer. Fills ``size_bytes``.

    An outage leaves the URL in place: the host did not say no, so dropping it would
    turn *unknown* into *absent*.
    """
    for f in files:
        if f.url is None:
            continue
        try:
            response = probe.head(f.url)
        except ServiceUnavailable:
            continue
        if response.status_code >= 400:
            f.url = None
        else:
            f.size_bytes = _size(response)


def parse_jats_supplementary(xml: str, base_url: str) -> list[SupplementaryFile]:
    """Every ``<supplementary-material>``, deduplicated.

    Europe PMC lists each file **twice** — once in the body, once in the back
    matter — so a naive parse doubles the inventory. Keyed by filename, first
    caption wins.
    """
    found: dict[str, SupplementaryFile] = {}
    for block in re.findall(r"<supplementary-material.*?</supplementary-material>", xml, re.S):
        href = re.search(r'xlink:href="([^"]+)"', block)
        if not href:
            continue
        name = href.group(1)
        if name in found:
            continue
        caption = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", block)).strip() or None
        found[name] = SupplementaryFile(
            name=name,
            url=f"{base_url.rstrip('/')}/{name}",
            extension=name.rsplit(".", 1)[-1].lower() if "." in name else "",
            caption=caption,
        )
    return list(found.values())


# Europe PMC can answer a rate limit with HTTP 200 and an `errorBean` body instead of
# the article (the curator's 2026-12-23 report on PMC4884152: `errMsg` "Failed: HTTP
# error code: 429"). Parsed as an article it lists no file, which read as "published
# none". A body with no JATS `<article` element is no answer about the article at all.
_ERR_MSG = re.compile(r"<(?:\w+:)?errMsg>(.*?)</(?:\w+:)?errMsg>", re.S)


def europepmc_refusal(xml: str) -> str | None:
    """Why a ``fullTextXML`` body is not the article, or None when it is one.

    An ``errorBean`` gives its ``errMsg`` (which carries the real status, 429 among
    them); any other body without an ``<article`` element is named as such.
    """
    if re.search(r"<article[\s>]", xml):
        return None
    message = _ERR_MSG.search(xml)
    if message:
        why = message.group(1).strip()
        return f"Europe PMC answered with an error instead of the article: {why}"
    return f"Europe PMC's answer is not an article ({len(xml)} bytes, no <article> element)"


def workbook_sheets(path: Path) -> tuple[list[str], list[str]]:
    """Sheet names and the supplementary titles written inside the cells.

    Read straight out of the xlsx zip so this needs **no spreadsheet dependency** —
    the runs that met this wall had no ``openpyxl`` and one hand-rolled a reader
    with a column-alignment bug. Sheets are commonly ``ST1``…``ST14`` while the
    in-cell titles read *"Supplementary Table S8: …"*, and neither alone tells you
    which sheet answers your question.

    Returns names and titles, never rows: which sheet supports a row's claim is a
    judgement about that row, the same reason ``fetch_fulltext`` returns no
    best-matching passage.
    """
    if not zipfile.is_zipfile(path):
        return [], []
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        sheets: list[str] = []
        if "xl/workbook.xml" in names:
            book = archive.read("xl/workbook.xml").decode("utf-8", "replace")
            # An attribute's entities decoded: `1kgen &lt;0.01` is the sheet `1kgen <0.01`.
            sheets = [unescape(name) for name in re.findall(r'<sheet [^>]*name="([^"]*)"', book)]
        # F233: a title is a whole cell string that *opens* with a supplementary label.
        # Matching the phrase anywhere returned footnote tails ("(see Methods and
        # Supplementary Table 2)") as titles, and reading the raw XML cut a title at
        # every rich-text run and left `&gt;` escaped. Excel writes cell text to the
        # shared-strings part; openpyxl (and pandas through it) writes it inline in
        # each sheet, so both are read.
        strings: set[str] = set()
        if "xl/sharedStrings.xml" in names:
            with archive.open("xl/sharedStrings.xml") as part:
                strings.update(_cell_strings(part, "si"))
        for name in names:
            if name.startswith("xl/worksheets/") and name.endswith(".xml"):
                with archive.open(name) as part:
                    strings.update(_cell_strings(part, "is", rows=_TITLE_ROWS))
    titles = {_clip(text) for text in strings if _TITLE.match(text)}
    return sheets, sorted(titles, key=_numbered)


#: A cell that *opens* with a supplementary label and its number names a table:
#: "Supplementary Table S8: …", "SUPPLEMENTARY DATA 2: …", "Additional file 3 - …",
#: "Table S1. …". A number closed by ")" is a citation's tail, not a title.
_TITLE = re.compile(
    r"(?:(?:supplementa(?:ry|l)|suppl\.?|additional|esm|electronic\s+supplementary\s+material)\s+(?:tables?|data(?:sets?)?|files?)"
    r"|table)\s*S?\d+[a-z]?\b(?!\s*\))",
    re.IGNORECASE,
)

#: A title longer than this is a legend pasted into the title cell; it is cut, and
#: the cut is marked, so nothing reads it as the whole.
_TITLE_LIMIT = 300


#: How far down a sheet inline strings are read for titles. A title or a contents list sits
#: at the top; a sheet's data rows can run to hundreds of megabytes of XML, and the shared
#: strings part (Excel's form) is read whole anyway.
_TITLE_ROWS = 200


def _cell_strings(part: IO[bytes], container: str, rows: int | None = None) -> Iterator[str]:
    """Each cell string under ``container`` (``si`` shared, ``is`` inline), its rich-text
    runs joined and entities decoded, over the first ``rows`` rows when given. Phonetic
    runs (``rPh``) are a reading aid, not text."""
    seen = 0
    for _, element in ElementTree.iterparse(part, events=("end",)):
        tag = element.tag.rsplit("}", 1)[-1]
        if tag == container:
            phonetic = _phonetic(element)
            text = "".join(
                node.text or ""
                for node in element.iter()
                if node.tag.rsplit("}", 1)[-1] == "t" and node not in phonetic
            )
            yield re.sub(r"\s+", " ", text).strip()
            element.clear()
        elif tag == "row":
            element.clear()
            seen += 1
            if rows is not None and seen >= rows:
                return


def _phonetic(element: ElementTree.Element) -> set[ElementTree.Element]:
    return {node for run in element if run.tag.rsplit("}", 1)[-1] == "rPh" for node in run.iter()}


def _clip(text: str) -> str:
    return text if len(text) <= _TITLE_LIMIT else text[:_TITLE_LIMIT].rstrip() + " …"


def _numbered(title: str) -> list[tuple[int, str]]:
    """Sort key that puts table 2 before table 10."""
    return [
        (int(part), "") if part.isdigit() else (-1, part.casefold())
        for part in re.split(r"(\d+)", title)
    ]


#: What a cell can be on the wire. `datetime` is rendered ISO-8601 rather than
#: passed through: a supplementary table's date column is metadata an author
#: transcribes, and a naive `YYYY-MM-DD HH:MM:SS` is misparsed as local time.
Cell = str | int | float | bool | None


@dataclass(frozen=True)
class SheetWindow:
    """A window onto one sheet, plus the two counts that make paging honest."""

    rows: list[list[Cell]]
    total_rows: int
    last_populated_row: int | None
    width: int
    sheet_names: list[str]


def workbook_rows(path: Path, sheet: str, offset: int = 0, limit: int = 200) -> SheetWindow:
    """One sheet's cells, as rows of equal width. The rung after ``workbook_sheets``.

    ``rows`` is the window ``offset..offset+limit``. ``total_rows`` is the sheet's
    whole span and ``last_populated_row`` is the 0-based index of the last row with
    anything in it — **both, because they disagree and the difference is trailing
    blank rows a producer left behind**. Measured on the ARDS paper's ST9: 1000 rows
    spanned, 265 last populated, so a caller paging on ``total_rows`` alone spends
    three quarters of its calls on nothing. ``None`` means the sheet is empty.

    **Three things this does that a hand-rolled reader keeps getting wrong**, each
    measured on a real run rather than imagined:

    * ``max_row``/``max_column`` come from the workbook's *dimension record*, which
      is optional and is written wrong by plenty of producers — the "missing ``ref``
      attribute" one run spent two bugs on. Both are counted while streaming.
    * Every row is **padded to the sheet's width**. openpyxl yields a short tuple
      for a row whose trailing cells are empty, and a caller zipping that against a
      header silently shifts columns — the other bug from the same run.
    * A ``datetime`` becomes an ISO-8601 string rather than crossing the wire as an
      object with a repr that is not what the cell said.

    Rows come back exactly as the sheet has them, including its title and blank
    lines: which row is the header, and which sheet answers a claim, are judgements
    about the row being authored. This hands over the cells and stops.
    """
    if not zipfile.is_zipfile(path):
        raise SupplementaryError(
            f"{path.name} is not an xlsx workbook. A legacy .xls, a PDF or a CSV is not read "
            "here — that is a limit of this reader, not a statement that the file has no rows."
        )
    book = load_workbook(path, read_only=True, data_only=True, rich_text=True)
    try:
        names = list(book.sheetnames)
        if sheet not in names:
            raise SupplementaryError(
                f"No sheet named {sheet!r}. This workbook has: {', '.join(names)}"
            )
        worksheet = book[sheet]
        rows: list[list[Cell]] = []
        total = 0
        width = 0
        last_populated: int | None = None
        stop = offset + limit
        for index, row in enumerate(worksheet.iter_rows(values_only=True)):
            total += 1
            if any(value is not None for value in row):
                last_populated = index
                # Width is taken over POPULATED rows only. A trailing blank row can
                # be yielded at the dimension record's width and would otherwise pad
                # every real row out to a column nothing ever wrote in.
                width = max(width, len(row))
            if offset <= index < stop:
                rows.append([_cell(value) for value in row])
        # Padded AFTER the whole sheet is seen: the widest row may sit below the
        # window, and a window narrower than the sheet is the shift this prevents.
        return SheetWindow(
            rows=[row + [None] * (width - len(row)) for row in rows][:limit],
            total_rows=total,
            last_populated_row=last_populated,
            width=width,
            sheet_names=names,
        )
    finally:
        book.close()


#: The first bytes of a zip container (xlsx, xlsm, ods, any archive) and of an OLE2 one (a
#: legacy .xls). Content decides before the name does: `fetch_supplementary` saves a file
#: under whatever its URL ends in, which can be `download`.
_ZIP_MAGIC = b"PK\x03\x04"
_OLE2_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
_XLSX_SUFFIXES = frozenset({".xlsx", ".xlsm"})
_OTHER_WORKBOOK_SUFFIXES = frozenset({".xls", ".ods"})

#: What `spreadsheet_kind` answers: an xlsx this module reads, a spreadsheet it does not
#: (legacy .xls, OpenDocument .ods), or a zip that is no workbook at all.
SpreadsheetKind = Literal["xlsx", "other_workbook", "archive"]


def spreadsheet_kind(path: Path) -> SpreadsheetKind | None:
    """Whether a file is a spreadsheet rather than a text table, read off its bytes first.

    ``None`` means neither a workbook nor an archive: a CSV, a TSV, a gzipped one, a PDF.
    A suffix alone decides only for a file whose bytes say nothing (a truncated ``.xlsx``
    is still a workbook to refuse, not a table to decode).
    """
    with path.open("rb") as handle:
        head = handle.read(len(_OLE2_MAGIC))
    suffix = path.suffix.lower()
    if head.startswith(_ZIP_MAGIC):
        with zipfile.ZipFile(path) as archive:
            names = set(archive.namelist())
        if "xl/workbook.xml" in names:
            return "xlsx"
        if "content.xml" in names or suffix in _OTHER_WORKBOOK_SUFFIXES:
            return "other_workbook"
        return "archive"
    if head == _OLE2_MAGIC or suffix in _OTHER_WORKBOOK_SUFFIXES:
        return "other_workbook"
    if suffix in _XLSX_SUFFIXES:
        return "xlsx"
    return None


#: A tab or a line break inside a cell. Upstream's drafter reads the header as one physical
#: line, so a break there would cut it; flattened to one space everywhere, never dropped.
_CELL_BREAK = re.compile(r"[\t\r\n]+")


@dataclass(frozen=True)
class SavedSheet:
    """A sheet range written out as a CSV table: where, and what went in."""

    path: Path
    header_row: int
    last_row: int
    data_rows: int
    blank_rows_skipped: int
    renamed_headers: list[str] = field(default_factory=list)
    # F308: a column written with no name, which nothing downstream can bind.
    blank_headers: list[str] = field(default_factory=list)
    # RM167. Each counter is None when its option was not given: 0 is an answer.
    filtered_out: int | None = None
    estimate_columns: list[str] = field(default_factory=list)
    estimates_split: int | None = None
    estimates_plain: int | None = None
    estimates_empty: int | None = None
    estimates_unread: int | None = None
    unread_examples: list[str] = field(default_factory=list)


def sheet_to_csv(
    path: Path,
    sheet: str,
    first: int,
    last: int | None,
    destination: Path,
    *,
    estimate_column: str | None = None,
    keep_column: str | None = None,
    keep_values: Sequence[str] | None = None,
    header_rows: int = 1,
) -> SavedSheet:
    """Rows ``first..last`` of one sheet as a CSV file, ``first`` taken as the header.

    ``last`` defaults to the sheet's last populated row. CSV rather than TSV because the
    reader on the far side sniffs the header line for ``,`` or a tab: a tab-separated header
    with a comma inside a cell (``Effect (SD, minor allele)``) sniffs as comma-separated,
    while a quoted CSV cell round-trips. Fully blank rows are not written (that reader counts
    one as a row with no locus); a cell's tabs and line breaks become one space.

    Two options execute what the caller decided (RM167), and neither is guessed. ``keep_column``
    with ``keep_values`` writes only the rows whose cell in that column equals one of the values
    (case and outer spaces ignored): a long table, one row per trait per variant, becomes one
    trait's table. ``estimate_column`` adds three columns after the last, ``<name> estimate``,
    ``<name> lower`` and ``<name> upper``, read from cells that pack an estimate with its interval
    (``-0.12 (-0.14, -0.097)``, ``1.05 [0.98-1.12]``), the bounds holding the estimate between them;
    the packed column stays as it was. Both name a column as the saved header spells it, after
    repeated names are numbered. A cell that is not one of those shapes is left blank in the new
    columns and counted, never read for a number it might contain; a filter that matches no row is
    refused, listing what the column holds, rather than writing an empty table.

    ``header_rows`` is how many rows deep the header is, from ``first`` (F308: a supplement
    that reports the same statistics once per cohort names the keys on one row and the
    statistics on the next). Each column's name is its non-blank header cells, top to bottom,
    joined by a space; a blank is never filled from a neighbour, because a read-only workbook
    shows a merged cell's span as blanks and a blank may as well be a blank. Columns still
    written with no name are listed in ``blank_headers`` when any written row holds a value
    there.

    Which row is the header is the caller's: this writes the range it is given and stops.
    """
    if header_rows < 1:
        raise SupplementaryError("`header_rows` counts the header's rows: at least 1.")
    if first < 0 or (last is not None and last < first + header_rows - 1):
        raise SupplementaryError(
            "The header row is 0-based, and the last row comes before the header ends."
        )
    if (keep_column is None) != (not keep_values):
        raise SupplementaryError(
            "A row filter needs both the column and at least one value to keep."
        )
    populated = workbook_rows(path, sheet, offset=first, limit=1).last_populated_row
    if populated is None or first > populated:
        raise SupplementaryError(
            f"Row {first} is past the last populated row of {sheet!r} ({populated}); "
            "nothing would be written."
        )
    end = populated if last is None else last
    if end < first + header_rows - 1:
        raise SupplementaryError(
            f"A {header_rows}-row header from row {first} runs past the last populated row of "
            f"{sheet!r} ({populated})."
        )
    window = workbook_rows(path, sheet, offset=first, limit=end - first + 1)
    block, data = window.rows[:header_rows], window.rows[header_rows:]
    joined = [
        " ".join(_text(row[column]).strip() for row in block if _text(row[column]).strip())
        for column in range(window.width)
    ]
    if not any(joined):
        named = (
            f"Row {first} is"
            if header_rows == 1
            else (f"Rows {first} to {first + header_rows - 1} are")
        )
        raise SupplementaryError(
            f"{named} blank in {sheet!r}. The header is the row naming the columns; read the "
            "first rows with read_supplementary to find it."
        )
    kept = [row for row in data if any(v is not None and str(v).strip() for v in row)]
    names, renamed = _distinct_headers(joined)
    rows = [[_text(value) for value in row] for row in kept]

    filtered_out: int | None = None
    if keep_column is not None and keep_values:
        at = _column_index(names, keep_column, "keep_column")
        wanted = {value.strip().casefold() for value in keep_values}
        matching = [row for row in rows if row[at].strip().casefold() in wanted]
        if not matching:
            held = Counter(row[at].strip() for row in rows)
            listed = ", ".join(f"{value!r} ({count})" for value, count in held.most_common(15))
            more = f", and {len(held) - 15} more" if len(held) > 15 else ""
            raise SupplementaryError(
                f"No row has {', '.join(repr(v) for v in keep_values)} in {names[at]!r}; "
                f"nothing was written. The column holds {listed}{more}."
            )
        filtered_out = len(rows) - len(matching)
        rows = matching
    # Over the rows written, after the filter: a column that holds a value only in a row the
    # filter dropped is empty in the file (the auditor's finding before 0.48.52).
    blank = [
        f"column {column}: no name, a value in {held} of {len(rows)} row(s)"
        for column, name in enumerate(names)
        if not name.strip() and (held := sum(1 for row in rows if row[column].strip()))
    ]

    split = plain = empty = unread = None
    examples: list[str] = []
    added: list[str] = []
    if estimate_column is not None:
        at = _column_index(names, estimate_column, "estimate_column")
        base = names[at].strip()
        split = plain = empty = unread = 0
        for row in rows:
            cell = row[at].strip()
            reading = _packed_estimate(cell)
            if reading is not None:
                split += 1
                row.extend(reading)
                continue
            number = _plain_number(cell)
            if number is not None:
                plain += 1
                row.extend([number, "", ""])
                continue
            if cell:
                unread += 1
                if len(examples) < 5:
                    examples.append(cell)
            else:
                empty += 1
            row.extend(["", "", ""])
        width = len(names)
        names, more_renamed = _distinct_headers(
            names + [f"{base} estimate", f"{base} lower", f"{base} upper"]
        )
        renamed += more_renamed
        added = names[width:]

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(names)
        writer.writerows(rows)
    return SavedSheet(
        path=destination,
        header_row=first,
        last_row=end,
        data_rows=len(rows),
        blank_rows_skipped=len(data) - len(kept),
        renamed_headers=renamed,
        blank_headers=blank,
        filtered_out=filtered_out,
        estimate_columns=added,
        estimates_split=split,
        estimates_plain=plain,
        estimates_empty=empty,
        estimates_unread=unread,
        unread_examples=examples,
    )


def table_without_columns(table: Path, drop: Sequence[str], destination: Path) -> list[str]:
    """A text table written again as CSV without the named columns; returns them as found.

    For a drafter that binds a column by its header's alias and has no way to leave one unread
    (F303: a ``Position`` on another build matches ``start`` on its own). Read as the drafter
    reads it: utf-8 with or without a BOM, gzipped or not, the header sniffed for a comma or a
    tab. Names match the header case-insensitively; one that matches nothing is refused with
    the header listed, so a typo never drafts with the column still in.
    """
    opener = gzip.open if table.read_bytes()[:2] == b"\x1f\x8b" else open
    with opener(table, "rt", encoding="utf-8-sig", newline="") as handle:
        header = handle.readline()
        try:
            dialect = csv.Sniffer().sniff(header, delimiters=",\t")
        except csv.Error as exc:
            raise SupplementaryError(
                f"{table.name}'s header is neither comma- nor tab-delimited."
            ) from exc
        names = next(csv.reader([header], dialect))
        rows = list(csv.reader(handle, dialect))
    folded = [name.strip().casefold() for name in names]
    unknown = [name for name in drop if name.strip().casefold() not in folded]
    if unknown:
        listed = ", ".join(repr(name.strip()) for name in names if name.strip())
        raise SupplementaryError(
            f"{', '.join(repr(n) for n in unknown)} names no column of {table.name}; "
            f"its header is {listed}."
        )
    gone = {name.strip().casefold() for name in drop}
    keep = [i for i, name in enumerate(folded) if name not in gone]
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([names[i] for i in keep])
        writer.writerows([row[i] if i < len(row) else "" for i in keep] for row in rows)
    return [names[i].strip() for i, name in enumerate(folded) if name in gone]


# One signed decimal, exponent allowed. U+2212 MINUS SIGN is folded to "-" before matching,
# because typeset tables use it and the drafter's float parse refuses it.
_NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
# An estimate followed by its interval in round or square brackets, the bounds separated by
# a comma, a semicolon, "to", an en or em dash, or a hyphen (``0.98-1.12``, ``-0.14--0.097``),
# optionally labelled "95% CI". Deliberately not read: ``±`` (a spread, not an interval) and
# anything else, which stays for the author to see.
_PACKED = re.compile(
    rf"^({_NUMBER})\s*[(\[]\s*(?:95\s*%\s*CI\s*[:=]?\s*)?({_NUMBER})\s*"
    rf"(?:,|;|to|\u2013|\u2014|-)\s*({_NUMBER})\s*[)\]]$",
    re.IGNORECASE,
)
_PLAIN = re.compile(rf"^{_NUMBER}$")


def _packed_estimate(cell: str) -> list[str] | None:
    """The estimate and its bounds, or None. Bounds that do not hold the estimate between them
    (``12 (3, 45)`` is a count beside two others as easily as an interval) are not read."""
    match = _PACKED.match(cell.replace("\u2212", "-"))
    if not match:
        return None
    estimate, lower, upper = match.groups()
    if not float(lower) <= float(estimate) <= float(upper):
        return None
    return [estimate, lower, upper]


def _plain_number(cell: str) -> str | None:
    folded = cell.replace("\u2212", "-")
    return folded if _PLAIN.match(folded) else None


def _column_index(names: list[str], wanted: str, option: str) -> int:
    key = wanted.strip().casefold()
    hits = [i for i, name in enumerate(names) if name.strip().casefold() == key]
    if len(hits) != 1:
        listed = ", ".join(repr(name) for name in names if name.strip())
        raise SupplementaryError(
            f"`{option}` {wanted!r} names no saved column. The saved header is {listed}; "
            "a repeated name is numbered from its second use."
        )
    return hits[0]


def _text(value: Cell) -> str:
    return "" if value is None else _CELL_BREAK.sub(" ", str(value))


def _distinct_headers(names: list[str]) -> tuple[list[str], list[str]]:
    """Each repeated header name numbered from its second use: ``P``, ``P #2``, ``P #3``.

    The drafter binds a column by its header's name and refuses a name that matches twice,
    so a sheet with one ``Effect`` column per cohort could not be bound at all. Blank names are
    left blank; nothing binds them. Returns the names and one line per rename, by column.
    """
    seen: Counter[str] = Counter()
    taken = {name.strip().casefold() for name in names}
    out: list[str] = []
    renamed: list[str] = []
    for column, name in enumerate(names):
        key = name.strip().casefold()
        seen[key] += 1
        if not key or seen[key] == 1:
            out.append(name)
            continue
        number = seen[key]
        while f"{key} #{number}" in taken:
            number += 1
        fresh = f"{name.strip()} #{number}"
        taken.add(fresh.casefold())
        out.append(fresh)
        renamed.append(f"column {column}: {name.strip()!r} saved as {fresh!r}")
    return out, renamed


def _cell(value: object) -> Cell:
    if isinstance(value, CellRichText):
        return _rich_text(value)
    if isinstance(value, datetime | date):
        return value.isoformat()
    if isinstance(value, str | int | float | bool) or value is None:
        return value
    return str(value)


def _rich_text(value: CellRichText) -> str:
    """The cell's text with each superscript opened by ``^``: ``INS^b``, ``1.8×10^-7``.

    Joined without it, a footnote mark became part of the gene symbol beside it (F275). Runs
    of one superscript share one mark; a subscript reads on as plain text. Excel's files only:
    in text stored inline, openpyxl's read-only reader joins the runs before we see them.
    """
    text, raised = "", False
    for run in value:
        up = isinstance(run, TextBlock) and run.font.vertAlign == "superscript"
        part = run.text if isinstance(run, TextBlock) else str(run)
        text += f"^{part}" if up and not raised and part.strip() else part
        raised = up
    return text


def inventory(
    *,
    doi: str | None,
    xml: str | None,
    xml_base_url: str | None,
    probe: HttpService | None,
    max_index: int = 60,
    elsevier_pii: Callable[[str], str | None] | None = None,
) -> Inventory:
    """Run the ladder: the article's own XML first, the publisher pattern second.

    ``xml`` is Europe PMC's ``fullTextXML`` when the article is in PMC — the
    authoritative rung, since it carries each file's real name *and extension*
    rather than a guess. The pattern rung exists because the common case for a
    paper published this month is that it is not in PMC at all, which is exactly
    when somebody is writing a module about it.

    ``elsevier_pii`` maps a DOI to its Elsevier PII (Crossref's ``alternative-id``), None when
    the record names none; it raises ``ServiceUnavailable`` when Crossref cannot be asked.
    Without it an Elsevier DOI is ``not_determinable``.
    """
    notes: list[str] = []
    xml_lists_none = False
    if xml and xml_base_url:
        files = parse_jats_supplementary(xml, xml_base_url)
        if files:
            for f in files:
                f.url = resolve_url(doi, f.name)
            deposit = [f.name for f in files if _NIHMS.match(f.name)]
            if deposit:
                notes.append(
                    "This is the author manuscript deposited with the NIH: its files carry "
                    "the deposit's names (NIHMS…), which no publisher host serves."
                )
            else:
                notes.append(_OWN_NAMES)
            if probe is not None:
                _verify(probe, files)
            else:
                notes.append("Offline: no URL was checked.")
            unserved = sum(f.url is None for f in files)
            if probe is not None and files and unserved == len(files):
                fallback = _pattern_fallback(doi, probe, max_index, files, notes, elsevier_pii)
                if fallback is not None:
                    return fallback
            if unserved:
                notes.append(
                    f"{unserved} of {len(files)} file(s) are listed in the article but have no "
                    "URL: no host we can reach serves them. Europe PMC's and PMC's own file "
                    "links do not serve downloads to a script. The files exist, so fetch "
                    "them from the article page by hand."
                )
            return Inventory(
                verdict="found",
                rung="europepmc_xml",
                files=files,
                doi=doi,
                notes=notes,
            )
        xml_lists_none = True
        notes.append(
            "The article is in Europe PMC and its fulltext XML lists no supplementary file."
        )

    if not doi:
        return Inventory(
            verdict="not_determinable",
            rung="none",
            doi=doi,
            notes=notes,
            why_not="No DOI, so the publisher pattern cannot be addressed.",
        )

    prefix = doi.split("/", 1)[0]
    publisher = PATTERNED_PREFIXES.get(prefix)
    if publisher is None:
        return Inventory(
            verdict="not_determinable",
            rung="none",
            doi=doi,
            notes=notes,
            why_not=(
                f"No ESM URL pattern is known for DOI prefix {prefix}. This is a gap in "
                f"our coverage, not evidence the article has no supplementary material — "
                f"patterns exist for {', '.join(sorted(PATTERNED_PREFIXES))}."
            ),
        )

    if publisher == "PLOS":
        if probe is None:
            return Inventory(
                verdict="not_determinable",
                rung="none",
                doi=doi,
                publisher=publisher,
                notes=notes,
                why_not="Offline: the publisher pattern can only be answered by asking the host.",
            )
        files, cut_short = _probe_plos(probe, doi, max_index)
        if cut_short:
            notes.append("PLOS stopped answering part-way, so the list may be incomplete.")
            if not files:
                return Inventory(
                    verdict="not_determinable",
                    rung="none",
                    doi=doi,
                    publisher=publisher,
                    notes=notes,
                    why_not="PLOS could not be reached.",
                )
        if files:
            notes.append(
                "Found by probing PLOS's numbered supplement endpoint; enumeration stops "
                f"after two consecutive absent indices once a file answered (the first "
                f"{LEADING_WINDOW} are all asked)."
            )
            return Inventory(
                verdict="found",
                rung="publisher_pattern",
                files=files,
                doi=doi,
                publisher=publisher,
                notes=notes,
            )
        return Inventory(
            verdict="none_published",
            rung="publisher_pattern",
            doi=doi,
            publisher=publisher,
            notes=notes,
        )

    if publisher == "Elsevier":
        return _elsevier_inventory(doi, probe, max_index, elsevier_pii, xml_lists_none, notes)

    stem = esm_stem(doi)
    if stem is None:
        return Inventory(
            verdict="not_determinable",
            rung="none",
            doi=doi,
            publisher=publisher,
            notes=notes,
            why_not=f"The DOI suffix does not parse into a {publisher} ESM stem.",
        )
    if probe is None:
        return Inventory(
            verdict="not_determinable",
            rung="none",
            doi=doi,
            publisher=publisher,
            notes=notes,
            why_not="Offline: the publisher pattern can only be answered by asking the host.",
        )

    files, cut_short = _probe_springer(probe, doi, stem, max_index)
    if cut_short:
        notes.append(f"{publisher} stopped answering, so the list may be incomplete.")

    if files:
        notes.append(_PATTERN_BOUND + " Prefer the Europe PMC inventory where it exists.")
        return Inventory(
            verdict="found",
            rung="publisher_pattern",
            files=files,
            doi=doi,
            publisher=publisher,
            notes=notes,
        )
    if xml_lists_none and not cut_short:
        return Inventory(
            verdict="none_published",
            rung="europepmc_xml",
            doi=doi,
            publisher=publisher,
            notes=notes,
        )
    # Every URL asked was one we built, so silence is as much about our guess as about the paper.
    return Inventory(
        verdict="not_determinable",
        rung="none",
        doi=doi,
        publisher=publisher,
        notes=notes,
        why_not=(
            f"{publisher}'s file host could not be reached."
            if cut_short
            else f"No file answered under the names we guess for {publisher} "
            f"({stem}_MOESM1_ESM to {stem}_MOESM{LEADING_WINDOW}_ESM, each under "
            f"{len(CANDIDATE_EXTENSIONS)} extensions). That is not evidence the paper has none: "
            "look at "
            "the article page."
        ),
    )


#: Said of an XML list whose names are the publisher's.
_OWN_NAMES = "Names and extensions are the publisher's own, not guessed."

#: What a file list found by the pattern rung is bounded by.
_PATTERN_BOUND = (
    "Found by probing the publisher pattern, so the set is bounded by a guess: "
    f"the first {LEADING_WINDOW} indices are all asked, enumeration stops after two "
    "consecutive absent indices once a file answered, and an extension we did not try "
    "reads as absent."
)


def _pattern_fallback(
    doi: str | None,
    probe: HttpService,
    max_index: int,
    listed: list[SupplementaryFile],
    notes: list[str],
    elsevier_pii: Callable[[str], str | None] | None = None,
) -> Inventory | None:
    """The article's XML lists files and no host serves one: ask the publisher's pattern.

    The common case is an author manuscript in PMC (its files named after the NIH
    deposit) of a paper whose publisher serves its own files by pattern. Returns the
    pattern's answer when it found files, with the listed names kept in a note
    rather than in ``files``: the two sets are the same paper's, not known to be the
    same files, and listing both would count one paper twice. Returns None when the
    pattern cannot help (no DOI, no pattern for the prefix, an unparsed suffix,
    nothing answered); then the caller keeps the XML's answer, and ``notes`` says
    the pattern was tried.
    """
    publisher = PATTERNED_PREFIXES.get(doi.split("/", 1)[0]) if doi else None
    if doi is None or publisher is None:
        return None
    if publisher == "PLOS":
        files, cut_short = _probe_plos(probe, doi, max_index)
    elif publisher == "Elsevier":
        pii, _ = _ask_pii(doi, elsevier_pii)
        if pii is None:
            return None
        files, cut_short = _probe_elsevier(probe, pii, max_index)
    elif (stem := esm_stem(doi)) is not None:
        files, cut_short = _probe_springer(probe, doi, stem, max_index)
    else:
        return None
    if not files:
        notes.append(
            f"No listed file is served, so {publisher}'s own file pattern was asked too, and "
            + (
                "it stopped answering before it could say."
                if cut_short
                else "nothing answered under the names we guess."
            )
        )
        return None
    listed_names = ", ".join(
        f"{f.name} ({_clip(f.caption)})" if f.caption else f.name for f in listed
    )
    pattern_notes = [
        f"The article's own XML lists {len(listed)} file(s) no host we can reach serves: "
        f"{listed_names}. So {publisher}'s own files were found by its pattern instead. "
        "They are the same paper's supplementary material, not known to be the same files: "
        "no index pairs one list with the other.",
        _PATTERN_BOUND,
    ]
    if cut_short:
        pattern_notes.append(f"{publisher} stopped answering, so the list may be incomplete.")
    return Inventory(
        verdict="found",
        rung="publisher_pattern",
        files=files,
        doi=doi,
        publisher=publisher,
        # The listed names are in a note now; the files below are the pattern's guesses.
        notes=[n for n in notes if n != _OWN_NAMES] + pattern_notes,
    )


def _ask_pii(doi: str, elsevier_pii: Callable[[str], str | None] | None) -> tuple[str | None, str]:
    """The article's PII, or None and the reason there is none."""
    if elsevier_pii is None:
        return None, "Offline: Crossref, which names the article's PII, was not asked."
    try:
        pii = elsevier_pii(doi)
    except ServiceUnavailable as exc:
        return None, f"Crossref, which names the article's PII, could not be asked ({exc.reason})."
    if pii is None:
        return None, (
            "Crossref's record names no PII for this DOI, and Elsevier's file host is keyed on it."
        )
    return pii, ""


def _elsevier_inventory(
    doi: str,
    probe: HttpService | None,
    max_index: int,
    elsevier_pii: Callable[[str], str | None] | None,
    xml_lists_none: bool,
    notes: list[str],
) -> Inventory:
    """Elsevier's rung: the PII from Crossref, then ``mmc1``, ``mmc2``… on its CDN."""
    publisher = "Elsevier"
    if probe is None:
        return Inventory(
            verdict="not_determinable",
            rung="none",
            doi=doi,
            publisher=publisher,
            notes=notes,
            why_not="Offline: the publisher pattern can only be answered by asking the host.",
        )
    pii, why = _ask_pii(doi, elsevier_pii)
    if pii is None:
        return Inventory(
            verdict="not_determinable",
            rung="none",
            doi=doi,
            publisher=publisher,
            notes=notes,
            why_not=why,
        )
    files, cut_short = _probe_elsevier(probe, pii, max_index)
    if cut_short:
        notes.append(f"{publisher} stopped answering, so the list may be incomplete.")
    if files:
        notes.append(_PATTERN_BOUND + " Prefer the Europe PMC inventory where it exists.")
        return Inventory(
            verdict="found",
            rung="publisher_pattern",
            files=files,
            doi=doi,
            publisher=publisher,
            notes=notes,
        )
    if xml_lists_none and not cut_short:
        return Inventory(
            verdict="none_published",
            rung="europepmc_xml",
            doi=doi,
            publisher=publisher,
            notes=notes,
        )
    return Inventory(
        verdict="not_determinable",
        rung="none",
        doi=doi,
        publisher=publisher,
        notes=notes,
        why_not=(
            f"{publisher}'s file host could not be reached."
            if cut_short
            else f"No file answered under the names we guess for {publisher} "
            f"(1-s2.0-{pii}-mmc1 to 1-s2.0-{pii}-mmc{LEADING_WINDOW}, each under "
            f"{len(CANDIDATE_EXTENSIONS)} extensions). That is not evidence the paper has none: "
            "look at "
            "the article page."
        ),
    )


def _probe_elsevier(
    probe: HttpService, pii: str, max_index: int
) -> tuple[list[SupplementaryFile], bool]:
    """``mmc1``, ``mmc2``… until the walk ends (``_walk_ends``).

    The flag is True when the host stopped answering, which is unknown, not absent.
    """
    return _probe_indexed(
        probe,
        lambda index, extension: (
            f"1-s2.0-{pii}-mmc{index}.{extension}",
            elsevier_url(pii, index, extension),
        ),
        max_index,
    )


def _probe_indexed(
    probe: HttpService,
    address: Callable[[int, str], tuple[str, str]],
    max_index: int,
) -> tuple[list[SupplementaryFile], bool]:
    """Indices 1, 2… each across the candidate extensions, until the walk ends.

    ``address`` gives a file's name and URL for an index and an extension. The first
    ``LEADING_WINDOW`` indices are all asked until one answers; after a hit, two consecutive
    absent indices end it: a guess, named as one, since no host can be asked how many there
    are. The flag is True when the host stopped answering, which is unknown, not absent.
    """
    files: list[SupplementaryFile] = []
    misses = 0
    for index in range(1, max_index + 1):
        hit: SupplementaryFile | None = None
        try:
            for extension in CANDIDATE_EXTENSIONS:
                name, url = address(index, extension)
                response = probe.head(url)
                if response.status_code < 400:
                    hit = SupplementaryFile(
                        name=name, url=url, extension=extension, size_bytes=_size(response)
                    )
                    break
        except ServiceUnavailable:
            return files, True
        if hit is None:
            misses += 1
            if _walk_ends(index, misses, bool(files)):
                break
            continue
        misses = 0
        files.append(hit)
    return files, False


def _probe_springer(
    probe: HttpService, doi: str, stem: str, max_index: int
) -> tuple[list[SupplementaryFile], bool]:
    """``MOESM1``, ``MOESM2``… until the walk ends (``_walk_ends``).

    The flag is True when the host stopped answering, which is unknown, not absent.
    """
    files: list[SupplementaryFile] = []
    misses = 0
    for index in range(1, max_index + 1):
        try:
            hit = _probe_one(probe, doi, stem, index)
        except ServiceUnavailable:
            return files, True
        if hit is None:
            misses += 1
            # A guess, and named as one: the host cannot be asked "how many are there".
            if _walk_ends(index, misses, bool(files)):
                break
            continue
        misses = 0
        files.append(hit)
    return files, False


def _probe_one(probe: HttpService, doi: str, stem: str, index: int) -> SupplementaryFile | None:
    """One index across the candidate extensions. 403 on this host means no key.

    An unreachable host raises: unknown for this index, never absent. Throttling and outages
    were already retried in net.py.
    """
    for extension in CANDIDATE_EXTENSIONS:
        url = esm_url(doi, stem, index, extension)
        response = probe.head(url)
        if response.status_code < 400:
            return SupplementaryFile(
                name=f"{stem}_MOESM{index}_ESM.{extension}",
                url=url,
                extension=extension,
                size_bytes=_size(response),
            )
    return None


def _probe_plos(
    probe: HttpService, doi: str, max_index: int
) -> tuple[list[SupplementaryFile], bool]:
    """``.s001``, ``.s002``… until the walk ends (``_walk_ends``). The name comes from the
    storage URL PLOS redirects to, so the extension is the publisher's own.

    The flag is True when the host stopped answering, which is unknown, not absent.
    """
    files: list[SupplementaryFile] = []
    misses = 0
    for index in range(1, max_index + 1):
        url = plos_url(doi, f"s{index:03d}")
        try:
            response = probe.head(url)
        except ServiceUnavailable:
            return files, True
        if response.status_code >= 400:
            misses += 1
            if _walk_ends(index, misses, bool(files)):
                break
            continue
        misses = 0
        name = str(response.url).split("?", 1)[0].rsplit("/", 1)[-1]
        files.append(
            SupplementaryFile(
                name=name,
                url=url,
                extension=name.rsplit(".", 1)[-1].lower() if "." in name else "",
                size_bytes=_size(response),
            )
        )
    return files, False
