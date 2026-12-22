"""Which `studies.csv` rows a located quote is for, and whether it may go in (RM149, F45).

`write_provenance_quote` is the tool; this holds the parts with no network: matching a row by its
variant and PMID, the two refusals a retrieved text can settle, and the rewrite.

**The verbatim test is upstream's**, `just_dna_enricher.literature.quote_matches`: whitespace- and
case-insensitive containment, the very test `quotes_found` applies. A quote this tool accepts is
therefore one that check will find in the same text, which is the honest limit: on that row
`quotes_found` then pairs a citation with a passage, it no longer witnesses that somebody read the
claim (CLAUDE.md §2).

**A title is refused whole or in part.** A title occurs in its own fulltext, so it passes the
verbatim test every time, and 3668 published rows carry one (`S54`). A fragment of the title is the
same metadata, shorter, so the test is containment of the quote in the title, not equality.
"""

from __future__ import annotations

import csv
import io
import re
from collections.abc import Iterable
from dataclasses import dataclass, field

from just_dna_enricher.literature import quote_matches

from just_module_creator import prune
from just_module_creator.models import OURS, LintFinding

STUDIES = prune.STUDIES
QUOTE = "provenance_quote"
CURATOR = "curator"

_NOT_WORD = re.compile(r"[\W_]+")


def _norm_title(text: str) -> str:
    """A title as compared: letters and digits only, case folded.

    PubMed and the article's own text spell one title differently: PubMed ends it with a period,
    and a dash, a quote mark or markup may differ between the two.
    """
    return _NOT_WORD.sub(" ", text.casefold()).strip()


@dataclass
class Table:
    """`studies.csv` as read: its header, rows and line ending, so a rewrite changes cells only."""

    header: list[str]
    rows: list[dict[str, str]]
    newline: str


def read(raw: bytes) -> Table:
    text = raw.decode("utf-8")
    newline = "\r\n" if b"\r\n" in raw.split(b"\n", 1)[0] + b"\n" else "\n"
    reader = csv.DictReader(io.StringIO(text, newline=""))
    return Table(list(reader.fieldnames or []), list(reader), newline)


def render(table: Table) -> str:
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=table.header, lineterminator=table.newline)
    writer.writeheader()
    writer.writerows(table.rows)
    return out.getvalue()


def matching(table: Table, key: str, pmid: str) -> list[int]:
    """Indices of the rows that cite `pmid` for the variant `key` names.

    `key` is read as `prune_rows` reads a keep value: an rsID, `chrom:start:ref`, an allele key
    (matching its position here, since `studies.csv` has no `alts`), or a `variant_key`.
    """
    spellings = prune.forms(key.strip(), table.header)
    wanted = pmid.strip()
    return [
        i
        for i, row in enumerate(table.rows)
        if (row.get("pmid") or "").strip() == wanted and prune.identities(row) & spellings
    ]


_TELLS = ("population", "stratum", "stratum_level", "ancestry")


def match_refusal(
    table: Table, indices: list[int], key: str, pmid: str, all_matching: bool
) -> str | None:
    """Why the rows `matching` found cannot take this quote, or `None`."""
    if not indices:
        return (
            f"No {STUDIES} row cites PMID {pmid} for {key}. Add the row first; this tool writes a "
            "quote into a row and never makes one. Nothing was written."
        )
    if len(indices) > 1 and not all_matching:
        told = sorted(
            {
                ", ".join(
                    f"{c}={table.rows[i].get(c)}"
                    for c in _TELLS
                    if (table.rows[i].get(c) or "").strip()
                )
                or "no population or stratum"
                for i in indices
            }
        )
        return (
            f"{len(indices)} rows cite PMID {pmid} for {key} ({'; '.join(told)}). Whether one "
            "passage supports each is your reading: pass all_matching=true if it does, or make "
            "the rows distinct first. Nothing was written."
        )
    return None


def title_refusal(quote: str, title: str | None) -> str | None:
    """Why `quote` is the article's title, or a piece of it; `None` when it is neither.

    An unknown title refuses too: the check could not run, and a check that could not run is not
    one that passed.
    """
    if not title:
        return (
            "The article's title could not be read from PubMed, so whether this quote is the "
            "title is unchecked. Nothing was written; call again."
        )
    folded = _norm_title(quote)
    if folded and folded in _norm_title(title):
        return (
            "This is the article's title, or a piece of it. A title is in its own fulltext, so "
            "`quotes_found` would pass it while it witnesses nothing about the row. Quote the "
            "passage that states this row's claim. Nothing was written."
        )
    return None


#: Upstream's note when Europe PMC lists the paper as not open access and has its abstract
#: (`just_dna_enricher.lookup`, the availability check). It says the caller's options before the
#: caller chose one, so it is true of an abstract-only check and false once this call checked a
#: fuller text (F290). Matched whole, because upstream's finding carries no code and another note
#: under the same opening words must not vanish with it; `tests/test_write_quote.py` produces it
#: with upstream's own `lookup_citation`, so a reworded note fails there rather than slipping by.
NOT_OPEN_ACCESS = (
    "not open access: a quote can only be checked against the abstract, where a miss is not a "
    "verdict"
)

#: How the answer names each fuller text `fetch_fulltext` can return.
_TEXT_NAMES = {"fulltext": "Europe PMC's full text", "pmc_bioc": "PMC's BioC copy of the article"}


def availability_findings(
    findings: list[LintFinding], pmid: str, text_source: str | None
) -> list[LintFinding]:
    """The citation lookup's findings, its open-access note restated for the text this call read.

    Unchanged when the check read only the abstract (or nothing), where upstream's note is the
    honest one. Otherwise the note goes and one line of ours says what it meant here: Europe PMC
    does not list the paper as open access, and the quote was checked against the text named.
    """
    if text_source in (None, "abstract"):
        return findings
    kept = [f for f in findings if f.message != NOT_OPEN_ACCESS]
    if len(kept) == len(findings):
        return findings
    kept.append(
        LintFinding(
            source=OURS,
            level="info",
            message=(
                f"Europe PMC does not list PMID {pmid} as open access, but this call retrieved "
                f"{_TEXT_NAMES.get(text_source, f'its {text_source} text')} (`{text_source}`) "
                "and checked the quote against that, not against the abstract alone."
            ),
        )
    )
    return kept


def verbatim(quote: str, text: str) -> bool:
    return quote_matches(quote, text)


@dataclass
class Write:
    """What one rewrite changed."""

    written: int = 0
    previous: list[str] = field(default_factory=list)
    curator: str | None = None


def merged_curator(existing: str, curator: str) -> str:
    """The `curator` cell after this move: the new name added, nobody's removed.

    Work on a row is mixed (a scientist read the review, an agent located the passage), so a
    name already there stays and the new one joins it.
    """
    existing, curator = existing.strip(), curator.strip()
    if not existing:
        return curator
    if curator.casefold() in (part.strip().casefold() for part in existing.split(";")):
        return existing
    return f"{existing}; {curator}"


def apply(table: Table, indices: Iterable[int], quote: str | None, curator: str) -> Write:
    """Set the quote (or clear it) and the curator on the named rows.

    Either column is added when the table lacks it.
    """
    for column in (QUOTE, CURATOR):
        if column not in table.header:
            table.header.append(column)
            for row in table.rows:
                row[column] = ""
    out = Write()
    previous: set[str] = set()
    curators: set[str] = set()
    for i in indices:
        row = table.rows[i]
        before = row.get(QUOTE) or ""
        had = row.get(CURATOR) or ""
        # A clear leaves `curator` alone: who located the old passage is still history.
        named = had if quote is None else merged_curator(had, curator)
        if before == (quote or "") and named == had:
            curators.add(had)
            continue
        if before.strip():
            previous.add(before)
        row[QUOTE] = quote or ""
        row[CURATOR] = named
        curators.add(named)
        out.written += 1
    out.previous = sorted(previous)
    names = sorted(c for c in curators if c)
    out.curator = "; ".join(names) if names else None
    return out
