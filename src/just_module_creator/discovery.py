"""Literature discovery: which papers match a question.

This is the half of the literature story upstream does not own and does not
intend to. `just-dna-enricher` *verifies* — PMID existence, DOI existence, open
access, fulltext retrieval, quote matching — and has no free-text search on any
service. Discovery belongs on the app surface, so the clients live here.

What this module must never do, and the tests enforce all three:

* **Never hand over a DOI as an authored cell.** It is redundancy-bearing:
  `enricher.literature._doi_conflicts` compares the DOI you wrote against the
  registry's, so filling it from the record that gave you the PMID makes the
  check compare PubMed with itself. The DOI is returned as an *addressing key*
  and the refusal rides alongside it.
* **Never extract a passage.** No best-matching sentence, no suggested quote, no
  search-within-text — and the reason is ours rather than inherited. This module
  retrieves; picking *which* passage supports a row is a relevance judgement about
  that row's own claim, which nothing here has read. A tool-picked sentence would
  be pasted unread, which is the failure. Handing the whole document over so the
  caller reads it and locates the passage themselves is not that failure, and
  writing what they located is legitimate — see `tools/research.py::fetch_fulltext`
  and CLAUDE.md §2.
* **Never render a failure as an absence.** A source that timed out reports
  `results=None`, never `0`. "arXiv could not answer" and "there are no preprints"
  are different facts and an author acts differently on each.

The API bases, the DOI grammar and the PMID grammar are imported from upstream
rather than restated, so a change there reaches us on the next release.
"""

from __future__ import annotations

import html
import json
import logging
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Any

from just_dna_enricher.eutils import DEFAULT_EUTILS_BASE, EutilsSettings
from just_dna_enricher.licensing import TERMS_BY_SOURCE
from just_dna_enricher.literature import (
    DEFAULT_EUROPEPMC_BASE,
    EuropePmcClient,
    EuropePmcRecord,
    FulltextUnavailable,
    LiteratureUnavailable,
)
from just_dna_format.spelling import DOI_PATTERN

from just_module_creator.models import (
    OURS,
    CitationGraph,
    FullTextResult,
    LintAlteration,
    LintFinding,
    LiteratureCandidate,
    LiteratureSearchResult,
    OpenAccessLocation,
    OpenAccessResult,
    SourceLicenseNote,
    SourceStatus,
)
from just_module_creator.net import HttpService, NetworkServices, ServiceGate, ServiceUnavailable

log = logging.getLogger(__name__)

# --------------------------------------------------------------------------- #
# The source table
# --------------------------------------------------------------------------- #
# Pacing intervals are world-knowledge and they go stale — `api.pharmgkb.org`
# did. Each carries the page it was read from and the date, so the next person
# can check rather than guess.

PUBMED = "pubmed"
EUROPEPMC = "europepmc"
SEMANTICSCHOLAR = "semanticscholar"
PREPRINTS = "preprints"
UNPAYWALL = "unpaywall"
OPENALEX = "openalex"
CROSSREF = "crossref"
PMC_BIOC = "pmc_bioc"


@dataclass(frozen=True)
class SourceSpec:
    """One discovery source: where it lives, how fast we may ask, what it needs."""

    name: str
    base_url: str
    min_interval: float
    #: Environment variable whose absence makes the source *unavailable* rather
    #: than merely slower. Only Unpaywall has one — it requires a contact address
    #: and we will not invent one.
    requires_contact: bool = False
    terms_url: str | None = None


#: NCBI publishes 3 requests/second unkeyed, 10/second with a key. The real
#: interval is derived from `EutilsSettings`, which reads NCBI_API_KEY — the value
#: here is only the fallback. https://www.ncbi.nlm.nih.gov/books/NBK25497/ (2026-08-11)
SOURCES: dict[str, SourceSpec] = {
    PUBMED: SourceSpec(
        name=PUBMED,
        base_url=DEFAULT_EUTILS_BASE,
        min_interval=0.34,
        terms_url="https://www.ncbi.nlm.nih.gov/home/about/policies/",
    ),
    # Europe PMC asks for "no more than a few requests per second" and publishes
    # no hard number. https://europepmc.org/help (2026-08-11)
    EUROPEPMC: SourceSpec(
        name=EUROPEPMC,
        base_url=DEFAULT_EUROPEPMC_BASE,
        min_interval=0.5,
        terms_url="https://europepmc.org/Copyright",
    ),
    # S2's unauthenticated pool is ~1 request/second shared; a key raises it.
    # https://api.semanticscholar.org/api-docs/graph (2026-08-11)
    SEMANTICSCHOLAR: SourceSpec(
        name=SEMANTICSCHOLAR,
        base_url="https://api.semanticscholar.org/graph/v1",
        min_interval=1.0,
        terms_url="https://api.semanticscholar.org/license/",
    ),
    # arXiv asks for one request every 3 seconds and a descriptive User-Agent.
    # https://info.arxiv.org/help/api/tou.html (2026-08-11)
    PREPRINTS: SourceSpec(
        name=PREPRINTS,
        base_url="https://export.arxiv.org/api",
        min_interval=3.0,
        terms_url="https://info.arxiv.org/help/api/tou.html",
    ),
    # Unpaywall requires an email on every request and asks for ~1/second.
    # https://unpaywall.org/products/api (2026-08-11)
    # OpenAlex asks for the polite pool by contact and publishes 10 req/s with a
    # daily cap; one request per second is well inside it and matches our others.
    # https://docs.openalex.org/how-to-use-the-api/rate-limits-and-authentication
    OPENALEX: SourceSpec(
        name=OPENALEX,
        base_url="https://api.openalex.org",
        min_interval=1.0,
        requires_contact=True,
        terms_url="https://openalex.org/terms",
    ),
    # Crossref's polite pool is entered by sending a contact; without one you are
    # in the shared pool with no guarantee at all.
    # https://api.crossref.org/swagger-ui/index.html
    CROSSREF: SourceSpec(
        name=CROSSREF,
        base_url="https://api.crossref.org",
        min_interval=1.0,
        requires_contact=True,
        terms_url="https://www.crossref.org/documentation/retrieve-metadata/rest-api/",
    ),
    UNPAYWALL: SourceSpec(
        name=UNPAYWALL,
        base_url="https://api.unpaywall.org/v2",
        min_interval=1.0,
        requires_contact=True,
        terms_url="https://unpaywall.org/legal",
    ),
    # PMC's BioC service serves the OA subset and author manuscripts as passages,
    # tables included. Not a search source: it is the fulltext rung after Europe PMC
    # (F108). An NCBI host, so it spends the shared NCBI budget — see
    # `Discovery.service`; `min_interval` here is only the fallback.
    # https://www.ncbi.nlm.nih.gov/research/bionlp/APIs/BioC-PMC/ (2026-09-24)
    PMC_BIOC: SourceSpec(
        name=PMC_BIOC,
        base_url="https://www.ncbi.nlm.nih.gov/research/bionlp/RESTful/pmcoa.cgi",
        min_interval=0.34,
        terms_url="https://www.ncbi.nlm.nih.gov/pmc/tools/openftlist/",
    ),
}

#: Sources that answer "which papers match this?". Unpaywall is not one of them —
#: it maps a DOI to open-access locations, which is a different question, so
#: listing it as a search source would make one `sources` value behave unlike the
#: rest. It is reached through `lookup_open_access` instead.
#: The sources a free-text search asks. Order is the order they are queried, and
#: `merge` interleaves by each source's own rank, so this is not a priority list.
#: `UNPAYWALL` is absent deliberately — it answers about one DOI, not a query.
SEARCHABLE = (PUBMED, EUROPEPMC, SEMANTICSCHOLAR, PREPRINTS, OPENALEX, CROSSREF)

#: Sources on an NCBI host, which spend one budget between them and the enricher.
_NCBI_HOSTED = frozenset({PUBMED, PMC_BIOC})


def known_sources() -> tuple[str, ...]:
    """Every source name, sorted. Deterministic because it reaches an error message."""
    return tuple(sorted(SOURCES))


# --------------------------------------------------------------------------- #
# The refusal
# --------------------------------------------------------------------------- #
_DOI_REFUSAL = (
    "PubMed's DOI for this record. Not written into studies.csv, because `doi` is "
    "redundancy-bearing: enricher.literature._doi_conflicts compares the DOI you "
    "authored against the registry's, and filling it from the record that gave you "
    "the PMID makes that check compare a source with itself. Read the DOI off the "
    "paper, or leave the cell empty — the enricher records the registry's DOI in "
    "literature.csv either way."
)


#: What the second and later rows carry instead of the full paragraph. The reason is
#: one rule, so it is stated once; the row still carries its own `after`, `source` and
#: `refusal` token, which is the part that is genuinely per-row.
_DOI_REFUSAL_REPEAT = "Withheld for the reason given on the first withheld row."


def doi_refusals(candidates: list[LiteratureCandidate]) -> list[LintAlteration]:
    """One withheld `doi` per candidate that has one. Ordered with the candidates.

    **The reason is written once and the rest point at it.** A ten-result search
    emitted ten copies of the same ninety-word paragraph, which is the repeated-warning
    shape this repo's own rule forbids — aggregate by reason, with a count, never one
    per row. What is per-row here is the DOI, its source and the refusal token, and
    those still ride on every row; only the prose is de-duplicated. Measured in the
    2026-08-31 benchmark, where the flood was the run's single loudest complaint about
    output volume (`F75`).
    """
    withheld = [(index, c) for index, c in enumerate(candidates) if c.doi]
    return [
        LintAlteration(
            row=index,
            column="doi",
            before="",
            after=candidate.doi or "",
            kind="advisory",
            applied=False,
            source=candidate.found_in[0] if candidate.found_in else "",
            # Upstream's own token, verbatim, so the refusal reads as one rule
            # across lookup_variant, lookup_citation and here.
            refusal="redundancy_bearing",
            note=(
                f"{_DOI_REFUSAL} ({len(withheld)} DOIs withheld in this result.)"
                if position == 0
                else _DOI_REFUSAL_REPEAT
            ),
        )
        for position, (index, candidate) in enumerate(withheld)
    ]


# --------------------------------------------------------------------------- #
# Normalization helpers
# --------------------------------------------------------------------------- #
def doi_token(raw: str | None) -> str | None:
    """The bare lowercased `10.x/y` token, for comparing DOIs across sources.

    Upstream has this as `literature._doi_token`; it is private and two lines, so
    we write our own rather than tunnel into their module.
    """
    if not raw:
        return None
    match = DOI_PATTERN.search(raw)
    return match.group(0).lower().rstrip(".") if match else None


#: PubMed's esummary spells the `pmcid` idtype as `pmc-id: PMC12624115;` — the label,
#: the id and a semicolon in one field — while Europe PMC and the OA service return the
#: bare accession. Both reached callers verbatim, so one record carried two spellings of
#: one id inside a single session and only one of them addresses anything (`F78`).
PMCID_PATTERN = re.compile(r"PMC\d+", re.IGNORECASE)


def pmcid_token(raw: str | None) -> str | None:
    """The bare `PMC12624115` accession, whatever wrapper the source put around it.

    Same shape as `doi_token` and for the same reason: an identifier is only useful
    normalized, and the caller cannot know which service answered. Returns `None` when
    there is no accession in the string rather than handing back the wrapper — a value
    that is not an id is worse than nothing here, because it looks like one.
    """
    if not raw:
        return None
    match = PMCID_PATTERN.search(raw)
    return match.group(0).upper() if match else None


def _text(value: Any) -> str | None:
    """Coerce to a stripped string, mapping empty to None."""
    if value is None:
        return None
    text = str(value).strip()
    return text or None


_TAG = re.compile(r"<[^>]+>")


def _title(value: Any) -> str | None:
    """A title an agent can read: entities decoded, inline markup dropped.

    Europe PMC returns JATS inline markup and HTML entities in `title`, so a real
    record arrives as ``Frequency ... of the -13910C&gt;T &lt;i&gt;MCM6&lt;/i&gt;``.
    Left raw, the one field that distinguishes two papers is the least legible
    thing in the result. Only presentation is touched — no word is changed.
    """
    text = _text(value)
    if text is None:
        return None
    return _text(_TAG.sub("", html.unescape(text)))


def _year(value: Any) -> int | None:
    """First four-digit year in a free-form date, or None."""
    text = _text(value)
    if not text:
        return None
    for chunk in text.replace("-", " ").replace("/", " ").split():
        if len(chunk) == 4 and chunk.isdigit():
            return int(chunk)
    return None


# --------------------------------------------------------------------------- #
# Per-source parsers — pure, so the suite can test them against real payloads
# --------------------------------------------------------------------------- #
def parse_pubmed_summaries(payload: dict) -> list[LiteratureCandidate]:
    """`esummary` JSON -> candidates, in the order PubMed returned them."""
    result = payload.get("result") or {}
    order = [str(uid) for uid in (result.get("uids") or [])]
    out: list[LiteratureCandidate] = []
    for rank, uid in enumerate(order, start=1):
        record = result.get(uid)
        if not isinstance(record, dict):
            continue
        ids = {
            str(entry.get("idtype", "")).lower(): _text(entry.get("value"))
            for entry in record.get("articleids") or []
            if isinstance(entry, dict)
        }
        out.append(
            LiteratureCandidate(
                pmid=uid,
                pmcid=pmcid_token(ids.get("pmcid")),
                doi=ids.get("doi"),
                title=_title(record.get("title")),
                authors=[
                    name
                    for a in record.get("authors") or []
                    if isinstance(a, dict) and (name := _text(a.get("name")))
                ],
                year=_year(record.get("pubdate") or record.get("sortpubdate")),
                venue=_text(record.get("fulljournalname")) or _text(record.get("source")),
                found_in=[PUBMED],
                rank={PUBMED: rank},
            )
        )
    return out


def parse_europepmc(payload: dict) -> list[LiteratureCandidate]:
    """Europe PMC `search` JSON -> candidates.

    `isOpenAccess` arrives as the strings 'Y'/'N'; anything else stays `None`,
    because "the field was absent" is not "not open access".
    """
    records = (payload.get("resultList") or {}).get("result") or []
    out: list[LiteratureCandidate] = []
    for rank, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            continue
        oa_raw = str(record.get("isOpenAccess") or "").upper()
        source = str(record.get("source") or "").upper()
        out.append(
            LiteratureCandidate(
                # A preprint record has no PMID; keep it None rather than "".
                pmid=_text(record.get("pmid")),
                pmcid=pmcid_token(_text(record.get("pmcid"))),
                doi=_text(record.get("doi")),
                title=_title(record.get("title")),
                authors=[name for name in [_text(record.get("authorString"))] if name is not None],
                year=_year(record.get("firstPublicationDate") or record.get("pubYear")),
                venue=_text(record.get("journalTitle")),
                abstract=_title(record.get("abstractText")),
                citation_count=record.get("citedByCount")
                if isinstance(record.get("citedByCount"), int)
                else None,
                is_open_access=True if oa_raw == "Y" else (False if oa_raw == "N" else None),
                # SRC:PPR is Europe PMC's preprint index.
                preprint=source == "PPR" or None,
                found_in=[EUROPEPMC],
                rank={EUROPEPMC: rank},
            )
        )
    return out


def parse_semantic_scholar(payload: dict) -> list[LiteratureCandidate]:
    """S2 graph `paper/search` JSON -> candidates."""
    out: list[LiteratureCandidate] = []
    for rank, record in enumerate(payload.get("data") or [], start=1):
        if not isinstance(record, dict):
            continue
        external = record.get("externalIds") or {}
        out.append(
            LiteratureCandidate(
                pmid=_text(external.get("PubMed")),
                pmcid=pmcid_token(_text(external.get("PubMedCentral"))),
                doi=_text(external.get("DOI")),
                arxiv_id=_text(external.get("ArXiv")),
                title=_title(record.get("title")),
                authors=[
                    name
                    for a in record.get("authors") or []
                    if isinstance(a, dict) and (name := _text(a.get("name")))
                ],
                year=record.get("year") if isinstance(record.get("year"), int) else None,
                venue=_text(record.get("venue")),
                abstract=_text(record.get("abstract")),
                citation_count=record.get("citationCount")
                if isinstance(record.get("citationCount"), int)
                else None,
                is_open_access=record.get("isOpenAccess")
                if isinstance(record.get("isOpenAccess"), bool)
                else None,
                url=_text((record.get("openAccessPdf") or {}).get("url"))
                if isinstance(record.get("openAccessPdf"), dict)
                else None,
                found_in=[SEMANTICSCHOLAR],
                rank={SEMANTICSCHOLAR: rank},
            )
        )
    return out


_ATOM = {"atom": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def parse_arxiv(xml_text: str) -> list[LiteratureCandidate]:
    """arXiv Atom feed -> candidates. Always `preprint=True`."""
    root = ET.fromstring(xml_text)
    out: list[LiteratureCandidate] = []
    for rank, entry in enumerate(root.findall("atom:entry", _ATOM), start=1):
        identifier = _text(entry.findtext("atom:id", default="", namespaces=_ATOM))
        arxiv_id = identifier.rsplit("/abs/", 1)[-1] if identifier else None
        doi_el = entry.find("arxiv:doi", _ATOM)
        out.append(
            LiteratureCandidate(
                arxiv_id=arxiv_id,
                doi=_text(doi_el.text) if doi_el is not None else None,
                title=_title(entry.findtext("atom:title", default="", namespaces=_ATOM)),
                authors=[
                    name
                    for a in entry.findall("atom:author", _ATOM)
                    if (name := _text(a.findtext("atom:name", default="", namespaces=_ATOM)))
                ],
                year=_year(entry.findtext("atom:published", default="", namespaces=_ATOM)),
                venue="arXiv",
                abstract=_text(entry.findtext("atom:summary", default="", namespaces=_ATOM)),
                url=identifier,
                # Not peer-reviewed, and it has no PMID — so it cannot ground a
                # studies.csv row on its own. The tool says so; this flag is how.
                preprint=True,
                found_in=[PREPRINTS],
                rank={PREPRINTS: rank},
            )
        )
    return out


# --------------------------------------------------------------------------- #
# OpenAlex and Crossref
#
# Ported under `RM23` from `paper-search-mcp` (MIT, https://github.com/openags/
# paper-search-mcp) — its `academic_platforms/openalex.py` and `crossref.py`. What
# was worth taking is the **API knowledge**: endpoints, parameter names, and the
# response shapes below. The code is ours because every one of their calls goes
# out through `requests` with a hardcoded contact, and both of those are rules
# here: sockets belong to `net.py`, and a fabricated contact address
# misattributes the traffic to a stranger. Theirs send `openags@example.com` and
# `paper-search@example.org`; ours send whatever the three-step chain resolves.
#
# We deliberately did **not** take the package as a dependency. Its
# `download_with_fallback` defaults `use_scihub=True`, against its own README, and
# a wheel ships every module whether or not it is imported.
# --------------------------------------------------------------------------- #
def _mapping(value: object) -> dict:
    """A dict, or an empty one. These APIs put `null` where a block is absent."""
    return value if isinstance(value, dict) else {}


def _sequence(value: object) -> list:
    """A list, or an empty one. Crossref returns `title` and `container-title` as lists."""
    return value if isinstance(value, list) else []


def reconstruct_abstract(inverted: dict | None) -> str | None:
    """OpenAlex publishes an inverted index, not prose. Rebuild the sentence.

    ``{"the": [0, 5], "cat": [1]}`` means position 0 is "the", 1 is "cat". A word
    may appear many times, so this is a scatter rather than a join, and a gap in
    the positions leaves a hole rather than shifting everything left.
    """
    if not isinstance(inverted, dict) or not inverted:
        return None
    positions: dict[int, str] = {}
    for word, spots in inverted.items():
        if not isinstance(spots, list):
            continue
        for spot in spots:
            if isinstance(spot, int):
                positions[spot] = word
    if not positions:
        return None
    return " ".join(positions[i] for i in sorted(positions)) or None


def _doi_from_url(value: object) -> str | None:
    """OpenAlex returns a DOI as a resolver URL; every other source returns a bare one."""
    text = _text(value)
    if text is None:
        return None
    return text.removeprefix("https://doi.org/").removeprefix("http://dx.doi.org/") or None


def parse_openalex(payload: dict) -> list[LiteratureCandidate]:
    """OpenAlex `works` JSON -> candidates."""
    out: list[LiteratureCandidate] = []
    for rank, record in enumerate(payload.get("results") or [], start=1):
        if not isinstance(record, dict):
            continue
        ids = _mapping(record.get("ids"))
        location = _mapping(record.get("primary_location"))
        access = _mapping(record.get("open_access"))
        # `pmid` arrives as a resolver URL here too, and downstream wants the bare id.
        pmid = _text(ids.get("pmid"))
        if pmid:
            pmid = pmid.rstrip("/").rsplit("/", 1)[-1]
        out.append(
            LiteratureCandidate(
                pmid=pmid,
                doi=_doi_from_url(record.get("doi")),
                title=_title(record.get("title")),
                authors=[
                    name
                    for a in record.get("authorships") or []
                    if isinstance(a, dict)
                    and isinstance(a.get("author"), dict)
                    and (name := _text(a["author"].get("display_name")))
                ],
                year=record.get("publication_year")
                if isinstance(record.get("publication_year"), int)
                else None,
                venue=_text(_mapping(location.get("source")).get("display_name")),
                abstract=reconstruct_abstract(record.get("abstract_inverted_index")),
                citation_count=record.get("cited_by_count")
                if isinstance(record.get("cited_by_count"), int)
                else None,
                # Three-valued, like every other source here: a missing `is_oa` is
                # unknown, never closed.
                is_open_access=(
                    access.get("is_oa") if isinstance(access.get("is_oa"), bool) else None
                ),
                url=_text(access.get("oa_url"))
                or _text(location.get("pdf_url"))
                or _text(location.get("landing_page_url")),
                found_in=[OPENALEX],
                rank={OPENALEX: rank},
            )
        )
    return out


def parse_crossref(payload: dict) -> list[LiteratureCandidate]:
    """Crossref `works` JSON -> candidates. Metadata only; it indexes no full text."""
    message = _mapping(payload.get("message"))
    out: list[LiteratureCandidate] = []
    for rank, record in enumerate(message.get("items") or [], start=1):
        if not isinstance(record, dict):
            continue
        # `title` and `container-title` are LISTS in this API, and taking [0] of an
        # empty one is the shape that breaks on a real record with no title.
        titles = _sequence(record.get("title"))
        containers = _sequence(record.get("container-title"))
        issued = _mapping(record.get("issued"))
        parts = _sequence(issued.get("date-parts"))
        year = None
        if parts and isinstance(parts[0], list) and parts[0] and isinstance(parts[0][0], int):
            year = parts[0][0]
        out.append(
            LiteratureCandidate(
                doi=_text(record.get("DOI")),
                title=_title(titles[0]) if titles else None,
                authors=[
                    name
                    for a in record.get("author") or []
                    if isinstance(a, dict)
                    and (
                        name := " ".join(
                            part for part in (_text(a.get("given")), _text(a.get("family"))) if part
                        )
                        or _text(a.get("name"))
                    )
                ],
                year=year,
                # `_title` rather than `_text`: Crossref carries HTML entities here
                # too. A real record in the fixture reads `http://isrctn.org/&gt;`,
                # which is the same illegibility the Europe PMC parser already fixes.
                venue=_title(containers[0]) if containers else None,
                abstract=_title(record.get("abstract")),
                citation_count=record.get("is-referenced-by-count")
                if isinstance(record.get("is-referenced-by-count"), int)
                else None,
                # Crossref says nothing about open access, and `False` would be a
                # claim it never made.
                is_open_access=None,
                url=_text(record.get("URL")),
                found_in=[CROSSREF],
                rank={CROSSREF: rank},
            )
        )
    return out


# --------------------------------------------------------------------------- #
# Merge
# --------------------------------------------------------------------------- #
def merge(groups: list[list[LiteratureCandidate]]) -> list[LiteratureCandidate]:
    """One candidate per distinct paper, carrying every source that found it.

    Identity is PMID first, then the normalized DOI token, then the arXiv id. No
    fuzzy title matching: a false merge silently hides a paper, and on a corpus
    this small the cost of a duplicate is far lower than the cost of a
    disappearance.

    Ordering interleaves the sources by their own rank — every source's top hit
    before anyone's second — so a `limit` is spent across them rather than on
    whoever was asked first. Ties break on first appearance, so the result is
    deterministic and never emitted from set or dict iteration.
    """
    merged: list[LiteratureCandidate] = []
    index: dict[str, int] = {}

    for group in groups:
        for candidate in group:
            keys = [
                f"pmid:{candidate.pmid}" if candidate.pmid else None,
                f"doi:{token}" if (token := doi_token(candidate.doi)) else None,
                f"arxiv:{candidate.arxiv_id}" if candidate.arxiv_id else None,
            ]
            hit = next((index[k] for k in keys if k and k in index), None)
            if hit is None:
                merged.append(candidate)
                position = len(merged) - 1
            else:
                merged[position := hit] = _combine(merged[hit], candidate)
            for key in keys:
                if key:
                    index[key] = position

    # Interleave by each source's own best position, so a `limit` spends itself
    # across the sources rather than on whichever one was asked first. Without
    # this, `limit=5` over four sources returns five PubMed hits and the reason
    # to ask anyone else disappears. Ties break on first appearance, so the order
    # stays deterministic and never depends on set or dict iteration.
    order = {id(c): i for i, c in enumerate(merged)}
    return sorted(
        merged,
        key=lambda c: (min(c.rank.values()) if c.rank else 10**6, order[id(c)]),
    )


def _combine(kept: LiteratureCandidate, extra: LiteratureCandidate) -> LiteratureCandidate:
    """Fold a second source's record into the first, filling gaps only.

    The first source to find a paper wins on every field it supplied. Nothing is
    overwritten, so the result stays attributable: `found_in` says who
    contributed, and the caller can go back to any of them.
    """
    data = kept.model_dump()
    for name, value in extra.model_dump().items():
        if name in {"found_in", "rank"}:
            continue
        if data.get(name) in (None, "", []) and value not in (None, "", []):
            data[name] = value
    data["found_in"] = list(dict.fromkeys([*kept.found_in, *extra.found_in]))
    data["rank"] = {**extra.rank, **kept.rank}
    return LiteratureCandidate(**data)


# --------------------------------------------------------------------------- #
# The clients
# --------------------------------------------------------------------------- #
@dataclass
class Discovery:
    """The search clients, sharing the server's gates and connection pools."""

    services: NetworkServices
    _built: dict[str, HttpService] = field(default_factory=dict, repr=False)

    def service(self, name: str) -> HttpService:
        """The `HttpService` for a source, built once and reused.

        PubMed and PMC BioC share the server's NCBI gate rather than getting their
        own: two independently correct 3/s clients against one IP is a 6/s client,
        and the enricher's `EutilsClient` is the other one.
        """
        if name not in self._built:
            spec = SOURCES[name]
            gate = (
                self.services.ncbi_gate
                if name in _NCBI_HOSTED
                else ServiceGate(interval=spec.min_interval)
            )
            headers = {"User-Agent": self._user_agent()}
            if name == SEMANTICSCHOLAR and (key := self.services.settings.semantic_scholar_key()):
                headers["x-api-key"] = key
            self._built[name] = self.services.register(
                HttpService(name=name, base_url=spec.base_url, gate=gate, headers=headers)
            )
        return self._built[name]

    def _user_agent(self) -> str:
        """Descriptive, with a contact. Never invented — see ``contact_email``."""
        return f"just-module-creator (mailto:{self.services.contact_email()})"

    # -- PubMed ---------------------------------------------------------- #
    def pubmed(self, term: str, limit: int) -> list[LiteratureCandidate]:
        """`esearch` for the ids, then `esummary` for the records.

        Two calls because `esearch` returns bare ids — and a bare id is exactly
        what an author must not write down. The title is the point.
        """
        settings: EutilsSettings = self.services.eutils_settings
        service = self.service(PUBMED)
        found = service.get(
            "esearch.fcgi",
            {
                **settings.identity_params(),
                "db": "pubmed",
                "term": term,
                "retmax": str(limit),
                "retmode": "json",
                "sort": "relevance",
            },
        ).json()
        ids = [str(i) for i in (found.get("esearchresult") or {}).get("idlist") or []]
        return self.pubmed_summaries(ids) if ids else []

    def pubmed_summaries(self, pmids: list[str]) -> list[LiteratureCandidate]:
        """`esummary` for known ids — the "does this PMID name the paper I meant" path."""
        if not pmids:
            return []
        settings: EutilsSettings = self.services.eutils_settings
        payload = (
            self.service(PUBMED)
            .get(
                "esummary.fcgi",
                {
                    **settings.identity_params(),
                    "db": "pubmed",
                    "id": ",".join(pmids),
                    "retmode": "json",
                },
            )
            .json()
        )
        return parse_pubmed_summaries(payload)

    # -- Europe PMC ------------------------------------------------------ #
    def europepmc(
        self, query: str, limit: int, *, preprints: bool = False
    ) -> list[LiteratureCandidate]:
        """Free-text search. `preprints=True` restricts to the SRC:PPR index."""
        term = f"({query}) AND SRC:PPR" if preprints else query
        payload = (
            self.service(EUROPEPMC)
            .get(
                "search",
                {"query": term, "resultType": "core", "format": "json", "pageSize": str(limit)},
            )
            .json()
        )
        return parse_europepmc(payload)

    # -- Semantic Scholar ------------------------------------------------ #
    _S2_FIELDS = (
        "title,abstract,year,venue,authors,externalIds,citationCount,isOpenAccess,openAccessPdf"
    )

    def semantic_scholar(self, query: str, limit: int) -> list[LiteratureCandidate]:
        payload = (
            self.service(SEMANTICSCHOLAR)
            .get(
                "paper/search",
                {"query": query, "limit": str(limit), "fields": self._S2_FIELDS},
            )
            .json()
        )
        return parse_semantic_scholar(payload)

    def citations(
        self, paper_id: str, direction: str, limit: int
    ) -> tuple[list[LiteratureCandidate], bool]:
        """Papers citing this one, or cited by it, and whether Semantic Scholar holds more.

        Its answer carries `next` exactly when the list was cut at `limit`.
        """
        edge = "citations" if direction == "citing" else "references"
        wrapper = "citingPaper" if direction == "citing" else "citedPaper"
        payload = (
            self.service(SEMANTICSCHOLAR)
            .get(
                f"paper/{paper_id}/{edge}",
                {"limit": str(limit), "fields": self._S2_FIELDS},
            )
            .json()
        )
        if payload.get("data") is None:
            # Feder 1996's references: `data: null` and a notice that the publisher elided them.
            raise ServiceUnavailable(SEMANTICSCHOLAR, "the publisher withholds this list there")
        unwrapped = {
            "data": [
                item[wrapper]
                for item in payload.get("data") or []
                if isinstance(item, dict) and isinstance(item.get(wrapper), dict)
            ]
        }
        return parse_semantic_scholar(unwrapped), payload.get("next") is not None

    def citation_total(self, paper_id: str, direction: str) -> int | None:
        """How many works the whole list holds, from the paper's own record."""
        field = "citationCount" if direction == "citing" else "referenceCount"
        payload = (
            self.service(SEMANTICSCHOLAR).get(f"paper/{paper_id}", {"fields": field}).json()
        )
        total = payload.get(field)
        return total if isinstance(total, int) else None

    # -- arXiv ----------------------------------------------------------- #
    def preprints(self, query: str, limit: int) -> list[LiteratureCandidate]:
        """Europe PMC's SRC:PPR index plus arXiv, merged.

        Named `preprints` rather than `arxiv` because bioRxiv/medRxiv have no
        free-text search API of their own — `api.biorxiv.org` does date-interval
        listing and per-DOI detail only — and naming a server we do not query
        would be a lie in the argument schema.
        """
        from_epmc: list[LiteratureCandidate] = []
        try:
            from_epmc = self.europepmc(query, limit, preprints=True)
        except ServiceUnavailable as exc:
            # One index failing must not hide the other; the caller still learns
            # the source was degraded through the ServiceStatus if BOTH fail.
            log.info("preprints: Europe PMC leg unavailable (%s)", exc.reason)
        return merge([from_epmc, self._arxiv(query, limit)])

    def _arxiv(self, query: str, limit: int) -> list[LiteratureCandidate]:
        text = (
            self.service(PREPRINTS)
            .get(
                "query",
                {
                    "search_query": arxiv_query(query),
                    "start": "0",
                    "max_results": str(limit),
                },
            )
            .text
        )
        return parse_arxiv(text)

    # -- OpenAlex and Crossref (RM23) ------------------------------------ #
    def openalex(self, query: str, limit: int) -> list[LiteratureCandidate]:
        """OpenAlex works search. The broadest index here — 250M+ works.

        `mailto` is the polite pool. Ours comes from `contact_email()`, never a
        literal: an invented address bills the traffic to a stranger, and the
        upstream this was ported from ships `openags@example.com`.
        """
        payload = (
            self.service(OPENALEX)
            .get(
                "works",
                {
                    "search": query,
                    "per_page": str(min(limit, 200)),
                    "mailto": self.services.contact_email(),
                },
            )
            .json()
        )
        return parse_openalex(payload)

    def crossref(self, query: str, limit: int) -> list[LiteratureCandidate]:
        """Crossref works search. Metadata and DOIs; it indexes no full text.

        Worth asking precisely because it is DOI-first: a DOI is the handle that
        reaches Unpaywall, so a hit here can become a legal open-access copy that
        a PMID-only search would never have found.
        """
        payload = (
            self.service(CROSSREF)
            .get(
                "works",
                {
                    "query": query,
                    "rows": str(min(limit, 1000)),
                    "mailto": self.services.contact_email(),
                },
            )
            .json()
        )
        return parse_crossref(payload)

    # -- Unpaywall ------------------------------------------------------- #
    def unpaywall(self, doi: str) -> dict[str, Any]:
        """DOI -> open-access locations and the *article's* licence.

        The licence is the fact that decides whether a quote may travel inside a
        module you intend to publish, and it is per-article — which is why no
        static table on our side could answer it.
        """
        # No "contact is unset" branch any more: `contact_email` resolves to the
        # project default when nothing is configured, so Unpaywall is always
        # askable. That removed the one source that used to sit out every call on a
        # fresh checkout — and it is why setting JMC_USER_EMAIL matters, since the
        # address is now always somebody's.
        return self.service(UNPAYWALL).get(doi, {"email": self.services.contact_email()}).json()


def resolve_sources(
    requested: list[str] | None,
    allowed: frozenset[str] | None,
    *,
    catalogue: tuple[str, ...] = SEARCHABLE,
) -> tuple[list[str], list[SourceStatus]]:
    """Split a request into (sources to query, statuses for the ones excluded).

    `allowed` is the deployment ceiling (`JMC_LITERATURE_SOURCES`). A per-call
    `requested` can only narrow it: anything the operator excluded comes back as a
    `SourceStatus` with `queried=False` and a reason, **never silently dropped** —
    an author who asked for preprints and got none must be able to tell "policy
    said no" from "there are none".
    """
    wanted = list(requested) if requested else list(catalogue)
    unknown = [s for s in wanted if s not in SOURCES]
    if unknown:
        raise ValueError(
            f"Unknown literature source(s): {', '.join(sorted(unknown))}. "
            f"Known: {', '.join(known_sources())}."
        )

    queried: list[str] = []
    excluded: list[SourceStatus] = []
    for name in wanted:
        if name not in catalogue:
            excluded.append(
                SourceStatus(
                    source=name,
                    queried=False,
                    results=None,
                    reason=f"{name} does not answer free-text search; "
                    f"searchable sources are {', '.join(catalogue)}.",
                )
            )
        elif allowed is not None and name not in allowed:
            excluded.append(
                SourceStatus(
                    source=name,
                    queried=False,
                    results=None,
                    reason="excluded by JMC_LITERATURE_SOURCES",
                )
            )
        else:
            queried.append(name)
    return queried, excluded


# --------------------------------------------------------------------------- #
# Orchestration — one query, several sources, one honest answer
# --------------------------------------------------------------------------- #
def _licensing_notes(sources_used: list[str]) -> list[SourceLicenseNote]:
    """Where the licence of what this search found actually lives — not `licensing.csv`.

    A literature service gets **no** `licensing.csv` row at any layer, and upstream
    will not add a `pubmed` entry to `TERMS_BY_SOURCE` (RM46): its terms are per
    *article*, so they live on `literature.csv` (`license` and the three rights
    columns `enrich_literature_pass` maps from it). This note used to tell the
    author to add the row, which three skills forbid and which changes nothing when
    added (F109) — an agent trusting the tool over the skill wrote a refused row.
    """
    notes: list[SourceLicenseNote] = []
    for name in sorted(set(sources_used)):
        spec = SOURCES[name]
        notes.append(
            SourceLicenseNote(
                source=name,
                layer="literature",
                terms_url=spec.terms_url,
                stateable_upstream=name in TERMS_BY_SOURCE,
                note=(
                    f"No licensing.csv row for {name}, at any layer: a literature service's terms "
                    "are per article, so they live on literature.csv (license and the rights "
                    "columns enrich_literature_pass fills from it). Before copying a passage into "
                    "studies.csv, read that ARTICLE's licence with lookup_open_access."
                ),
            )
        )
    return notes


#: A PubMed date clause, e.g. `2019:3000[dp]`. arXiv's `search_query` has no
#: equivalent field, so it is dropped rather than sent as literal text.
_PUBMED_DATE = re.compile(r"\s*AND\s*\d{4}:\d{4}\[dp\]\s*$")

#: One `(term)` group of the shared query string.
_QUERY_GROUP = re.compile(r"\(([^()]+)\)")


def arxiv_query(query: str) -> str:
    """Translate the shared search string into arXiv's own syntax.

    **Found by running a live search, and it had been wrong since the arXiv leg
    was written.** The shared string is PubMed-flavoured — `(a) AND (b)` plus a
    `2019:3000[dp]` date clause — and it was being sent to arXiv verbatim after a
    bare `all:` prefix. arXiv splits an unquoted `all:` value on whitespace and
    ORs the words, so `all:lactase persistence` returns topology and statistics
    papers about *persistence*: measured, four of four hits, zero about lactase.
    Every multi-word query was returning noise, and a fixture test could not catch
    it because the fixture was captured with a query somebody chose.

    So each term becomes its own quoted phrase, joined with arXiv's `AND`.
    """
    stripped = _PUBMED_DATE.sub("", query.strip())
    groups = [g.strip() for g in _QUERY_GROUP.findall(stripped) if g.strip()]
    terms = groups or ([stripped] if stripped else [])
    # A quote inside a term would close the phrase early and change the search.
    cleaned = [term.replace('"', "").strip() for term in terms]
    return " AND ".join(f'all:"{term}"' for term in cleaned if term)


def _query_string(terms: list[str], year_from: int | None) -> str:
    """One search string. Deterministic, so the same request reads the same way."""
    joined = (
        " AND ".join(f"({t})" for t in terms) if len(terms) > 1 else (terms[0] if terms else "")
    )
    if year_from:
        joined = f"{joined} AND {year_from}:3000[dp]" if joined else f"{year_from}:3000[dp]"
    return joined


def search_literature(
    *,
    services: NetworkServices,
    terms: list[str],
    pmids: list[str] | None,
    year_from: int | None,
    requested: list[str] | None,
    limit: int,
) -> LiteratureSearchResult:
    """Ask each permitted source, merge, and report what every one of them did.

    Blocking: the tool wraps this in ``anyio.to_thread.run_sync``. One source
    failing never fails the call — it becomes a ``SourceStatus`` with
    ``results=None``, because a partial answer that says which part is missing is
    far more useful than an exception.
    """
    discovery = Discovery(services=services)
    query = _query_string(terms, year_from)

    # An explicit `pmids` lookup is its own path: it is the "does this id name the
    # paper I meant" question, and only PubMed can answer it.
    if pmids and not terms:
        return _lookup_by_pmid(discovery, pmids)

    queried, statuses = resolve_sources(requested, services.settings.allowed_literature_sources())
    groups: list[list[LiteratureCandidate]] = []

    for name in queried:
        try:
            found = _run_source(discovery, name, query, limit)
        except ServiceUnavailable as exc:
            # results=None, never 0 — a source that failed is not a source that
            # found nothing, and an author acts differently on each.
            statuses.append(
                SourceStatus(
                    source=name,
                    queried=True,
                    results=None,
                    reason=exc.reason,
                    rate_limited=exc.rate_limited,
                )
            )
            log.info("literature: %s could not answer (%s)", name, exc.reason)
            continue
        statuses.append(SourceStatus(source=name, queried=True, results=len(found), reason=None))
        groups.append(found)

    papers = merge(groups)[:limit] if groups else []
    findings = _search_findings(statuses, papers)
    return LiteratureSearchResult(
        query=query,
        papers=papers,
        sources=sorted(statuses, key=lambda s: s.source),
        withheld=doi_refusals(papers),
        findings=findings,
        licensing=_licensing_notes([s.source for s in statuses if s.queried]),
    )


def _run_source(
    discovery: Discovery, name: str, query: str, limit: int
) -> list[LiteratureCandidate]:
    """Dispatch to one source. Kept explicit rather than a dict of lambdas."""
    if name == PUBMED:
        return discovery.pubmed(query, limit)
    if name == OPENALEX:
        return discovery.openalex(query, limit)
    if name == CROSSREF:
        return discovery.crossref(query, limit)
    if name == EUROPEPMC:
        return discovery.europepmc(query, limit)
    if name == SEMANTICSCHOLAR:
        return discovery.semantic_scholar(query, limit)
    if name == PREPRINTS:
        return discovery.preprints(query, limit)
    raise ValueError(f"{name} is not a searchable source")


def _lookup_by_pmid(discovery: Discovery, pmids: list[str]) -> LiteratureSearchResult:
    """Read back the titles for ids the caller already has.

    This is the anti-fabrication path: `lookup_citation` proves a PMID exists,
    which a wrong-but-real id also does. Only a title settles it.
    """
    try:
        found = discovery.pubmed_summaries(pmids)
    except ServiceUnavailable as exc:
        return LiteratureSearchResult(
            query=f"pmids: {', '.join(pmids)}",
            papers=[],
            sources=[
                SourceStatus(
                    source=PUBMED,
                    queried=True,
                    results=None,
                    reason=exc.reason,
                    rate_limited=exc.rate_limited,
                )
            ],
            findings=[
                LintFinding(
                    source=OURS,
                    level="warning",
                    message=(
                        "PubMed could not answer, so NONE of these ids was checked. An empty "
                        "result here means unchecked, not absent."
                    ),
                )
            ],
        )

    returned = {c.pmid for c in found if c.pmid}
    missing = [p for p in pmids if p not in returned]
    findings = [
        LintFinding(
            source=OURS,
            level="info",
            message=(
                "Compare each title against the paper you meant. A PMID that exists but names a "
                "different paper is the failure mode this call is for."
            ),
        )
    ]
    if missing:
        findings.append(
            LintFinding(
                source=OURS,
                level="error",
                message=(
                    f"PubMed returned no record for: {', '.join(missing)}. Do not write these "
                    "into studies.csv."
                ),
            )
        )
    return LiteratureSearchResult(
        query=f"pmids: {', '.join(pmids)}",
        papers=found,
        sources=[SourceStatus(source=PUBMED, queried=True, results=len(found), reason=None)],
        withheld=doi_refusals(found),
        findings=findings,
        licensing=_licensing_notes([PUBMED]),
    )


def _search_findings(
    statuses: list[SourceStatus], papers: list[LiteratureCandidate]
) -> list[LintFinding]:
    """Say out loud what the status list already implies, once."""
    findings: list[LintFinding] = []
    unanswered = sorted(s.source for s in statuses if s.queried and s.results is None)
    if unanswered:
        findings.append(
            LintFinding(
                source=OURS,
                level="warning",
                message=(
                    f"These sources could not answer: {', '.join(unanswered)}. Their part of the "
                    "literature is UNCHECKED, not empty — do not read this result as 'nothing "
                    "was published'."
                ),
            )
        )
    preprints = [p for p in papers if p.preprint]
    if preprints:
        # "Preprints carry no PMID" was false and cost a real citation (F28). bioRxiv and
        # medRxiv postings are indexed in PubMed under the NIH preprint pilot, so they carry a
        # PMID and often a PMCID; arXiv-index results typically carry neither. Asserting the
        # arXiv shape for both talked an author out of a row the schema accepts, while burying
        # the part that is always true and always matters — that none of them has been peer
        # reviewed. Count, never assume.
        with_pmid = [p for p in preprints if p.pmid]
        without_pmid = len(preprints) - len(with_pmid)
        parts = [
            f"{len(preprints)} result(s) are preprints: NOT peer-reviewed. A row grounded on "
            "one is legitimate and must say so in its conclusion, because a PMID alone does "
            "not show it."
        ]
        if with_pmid:
            parts.append(
                f"{len(with_pmid)} of them DO carry a PMID and can ground a studies.csv row."
            )
        if without_pmid:
            parts.append(
                f"{without_pmid} carry no PMID and cannot ground one (pmid is required), though "
                "they may still inform a hedged conclusion."
            )
        findings.append(LintFinding(source=OURS, level="warning", message=" ".join(parts)))
    if papers:
        findings.append(
            LintFinding(
                source=OURS,
                level="info",
                message=(
                    "Titles and abstracts are for you to read. No passage was extracted and no "
                    "paper was judged to support anything — that reading is the authoring work."
                ),
            )
        )
    return findings


# --------------------------------------------------------------------------- #
# Reading a paper — locations, then text
# --------------------------------------------------------------------------- #
def _locations_from_unpaywall(payload: dict) -> list[OpenAccessLocation]:
    """Unpaywall's `oa_locations`, keeping the *article's* licence verbatim."""
    out: list[OpenAccessLocation] = []
    for entry in payload.get("oa_locations") or []:
        if not isinstance(entry, dict):
            continue
        url = _text(entry.get("url_for_pdf")) or _text(entry.get("url"))
        if not url:
            continue
        out.append(
            OpenAccessLocation(
                url=url,
                version=_text(entry.get("version")),
                # `license` is null for bronze OA — free to read, no reuse grant.
                # Null and "cc-by" are different answers and must stay that way.
                license=_text(entry.get("license")),
                host_type=_text(entry.get("host_type")),
            )
        )
    return out


def open_access(
    services: NetworkServices, *, pmid: str | None, doi: str | None, pmcid: str | None
) -> OpenAccessResult:
    """Where a paper may legally be read, and on what terms.

    Two sources, and they answer different halves. Europe PMC says whether *it*
    holds the article; Unpaywall says where else a legal copy lives and, crucially,
    under **which licence** — a per-article fact that decides whether a quoted
    passage may travel inside a module you intend to publish and sell. No static
    table on our side could answer that, which is why this tool exists.
    """
    discovery = Discovery(services=services)
    statuses: list[SourceStatus] = []
    findings: list[LintFinding] = []
    is_oa: bool | None = None
    locations: list[OpenAccessLocation] = []
    best: OpenAccessLocation | None = None

    if pmid:
        try:
            record = (
                (services.lookup_clients.europepmc or EuropePmcClient()).lookup([pmid]).get(pmid)
            )
        except Exception as exc:  # noqa: BLE001 - any client failure is "could not answer"
            statuses.append(
                SourceStatus(source=EUROPEPMC, queried=True, results=None, reason=str(exc))
            )
        else:
            # Europe PMC omits ids it does not know, with no error marker — so a
            # miss here means "not retrievable", NEVER "does not exist".
            if record is None:
                statuses.append(SourceStatus(source=EUROPEPMC, queried=True, results=0))
                findings.append(
                    LintFinding(
                        source=OURS,
                        level="info",
                        message=(
                            "Europe PMC has no record for this id. It omits ids it does not know "
                            "without an error, so read this as 'not retrievable there', not as "
                            "'does not exist'."
                        ),
                    )
                )
            else:
                statuses.append(SourceStatus(source=EUROPEPMC, queried=True, results=1))
                is_oa = record.get("is_open_access")
                pmcid = pmcid or record.get("pmcid")
                doi = doi or record.get("doi")

    if doi:
        try:
            payload = discovery.unpaywall(doi)
        except ServiceUnavailable as exc:
            statuses.append(
                SourceStatus(
                    source=UNPAYWALL,
                    # A missing contact address means we never asked, which is a
                    # different fact from asking and being refused.
                    queried="contact address" not in exc.reason,
                    results=None,
                    reason=exc.reason,
                    rate_limited=exc.rate_limited,
                )
            )
            findings.append(
                LintFinding(
                    source=OURS,
                    level="warning",
                    message=(
                        f"Unpaywall did not answer ({exc.reason}). Open-access status here is "
                        "UNCHECKED — do not read it as 'no free copy exists'."
                    ),
                )
            )
        else:
            locations = _locations_from_unpaywall(payload)
            best_raw = payload.get("best_oa_location")
            if isinstance(best_raw, dict):
                best = next(
                    (loc for loc in _locations_from_unpaywall({"oa_locations": [best_raw]})), None
                )
            unpaywall_oa = payload.get("is_oa")
            if isinstance(unpaywall_oa, bool):
                is_oa = unpaywall_oa if is_oa is None else (is_oa or unpaywall_oa)
            statuses.append(SourceStatus(source=UNPAYWALL, queried=True, results=len(locations)))

    if any(loc.license is None for loc in [*locations, *([best] if best else [])]):
        findings.append(
            LintFinding(
                source=OURS,
                level="warning",
                message=(
                    "At least one location has no licence recorded — typically bronze open "
                    "access: free to read, with NO reuse grant. Free to read is not free to "
                    "reuse, and a quoted passage inside a published module is a reuse."
                ),
            )
        )
    return OpenAccessResult(
        doi=doi,
        is_open_access=is_oa,
        best_location=best,
        locations=locations,
        sources=sorted(statuses, key=lambda s: s.source),
        findings=findings,
    )


#: Said on every fulltext retrieval, because it is the cost of using this tool.
#:
#: Reversed 2026-08-20 alongside `fetch_fulltext`'s docstring, which had already been corrected
#: while this string — the one an agent actually reads at the moment it is deciding — still told
#: it the opposite. Read the two together before editing either.
_NO_PASSAGE_NOTE = (
    "No passage was extracted for you: which sentence supports a given row is a judgement about "
    "that row's claim, and only you have read the row. Read the text and locate it yourself, then "
    "quote it VERBATIM and record who located it. Never the article's title — a title occurs in "
    "its own fulltext, so quotes_found matches it every time and reports coverage over metadata "
    "nobody had to read; one identical string across every row citing a PMID is that signature. "
    "The honest cost, stated rather than used to refuse: having read this text here, quotes_found "
    "on that row is no longer independent evidence that the claim is in the paper. It has become a "
    "citation-pairing check, which still catches a quote filed against the wrong PMID."
)


#: BioC passage types that carry no text a row could be grounded on. The reference
#: list is most of a GWAS paper's passages (186 of 294 for PMC6463297) and none of
#: its evidence.
_BIOC_SKIPPED_SECTIONS = frozenset({"REF"})

#: What the service answers, with HTTP 200, for a PMCID outside the OA subset and
#: the author-manuscript set. An ANSWER, not an outage.
_BIOC_NOT_FOUND = "[Error] : No result can be found"


def parse_bioc(payload: str) -> str | None:
    """A BioC JSON document as readable text, or `None` when PMC holds no copy.

    Tables are kept, one row of cells per line with tabs between them, because
    for a GWAS paper the tables are where the rows are (F108) — the Kunkle 2019
    loci are in Tables 1 and 2 and nowhere else with both allele and OR.
    """
    if payload.lstrip().startswith(_BIOC_NOT_FOUND):
        return None
    collections = json.loads(payload)
    if isinstance(collections, dict):
        collections = [collections]
    blocks: list[str] = []
    for collection in collections:
        for document in collection.get("documents", []):
            for passage in document.get("passages", []):
                infons = passage.get("infons") or {}
                if infons.get("section_type") in _BIOC_SKIPPED_SECTIONS:
                    continue
                text = (passage.get("text") or "").strip()
                if not text:
                    continue
                if infons.get("type") == "table":
                    label = f"[Table {infons['id']}]" if infons.get("id") else "[Table]"
                    blocks.append(f"{label}\n{text}")
                else:
                    blocks.append(text)
    return "\n\n".join(blocks) or None


def _bioc_fulltext(services: NetworkServices, pmcid: str) -> tuple[str | None, str | None]:
    """The PMC BioC rung: `(text, None)`, `(None, None)` for "PMC holds no copy",
    or `(None, reason)` when the service could not be asked. The last two are
    different answers and are never folded together."""
    service = Discovery(services=services).service(PMC_BIOC)
    try:
        response = service.get(f"BioC_json/{pmcid}/unicode")
    except ServiceUnavailable as exc:
        return None, exc.reason
    try:
        return parse_bioc(response.text), None
    except (ValueError, AttributeError) as exc:
        return None, f"unreadable BioC answer: {type(exc).__name__}"


def _pubmed_ids(
    services: NetworkServices,
    pmid: str,
    pmcid: str | None,
    doi: str | None,
    findings: list[LintFinding],
) -> tuple[str | None, str | None]:
    """Fill a missing PMCID or DOI from PubMed's own record of `pmid`.

    Says which ids PubMed supplied, and says when PubMed could not be asked: an id
    still missing after that is unchecked, not absent.
    """
    try:
        found = Discovery(services=services).pubmed_summaries([pmid])
    except (ServiceUnavailable, ValueError) as exc:
        # ValueError: a 200 whose body is not JSON, which answers nothing either.
        reason = exc.reason if isinstance(exc, ServiceUnavailable) else "unreadable answer"
        findings.append(
            LintFinding(
                source=OURS,
                level="warning",
                message=(
                    f"PubMed could not be asked for PMID {pmid}'s ids ({reason}), so a "
                    "missing PMCID or DOI is UNCHECKED — not answered no."
                ),
            )
        )
        return pmcid, doi
    record = next((c for c in found if c.pmid == pmid), None)
    supplied: list[str] = []
    if record and not pmcid and record.pmcid:
        pmcid = record.pmcid
        supplied.append(f"PMCID {pmcid}")
    if record and not doi and record.doi:
        doi = record.doi
        supplied.append(f"DOI {doi}")
    if supplied:
        findings.append(
            LintFinding(
                source=OURS,
                level="info",
                message=(
                    f"PubMed's record of PMID {pmid} supplied {' and '.join(supplied)}, "
                    "which Europe PMC's answer did not carry."
                ),
            )
        )
    return pmcid, doi


def doi_ids(
    services: NetworkServices, doi: str, findings: list[LintFinding]
) -> tuple[str | None, str | None]:
    """The PMID and PMCID of the PubMed record carrying `doi`, or `(None, None)`.

    F122: a paper fetched whole by PMID came back empty by its DOI, because only the
    PMID route joins ids. PubMed's `[doi]` field answers the other direction, and
    the record is taken only when its own DOI is the one asked: existence never
    settles identity. One `esearch` plus one `esummary`, on the shared NCBI budget.
    """
    try:
        found = Discovery(services=services).pubmed(f'"{doi}"[doi]', 2)
    except (ServiceUnavailable, ValueError) as exc:
        reason = exc.reason if isinstance(exc, ServiceUnavailable) else "unreadable answer"
        findings.append(
            LintFinding(
                source=OURS,
                level="warning",
                message=(
                    f"PubMed could not be asked which record carries DOI {doi} ({reason}), so "
                    "whether a PMID would reach this paper's text is UNCHECKED."
                ),
            )
        )
        return None, None
    wanted = doi_token(doi)
    record = next((c for c in found if c.pmid and doi_token(c.doi) == wanted), None)
    if record is None:
        return None, None
    ids = f"PMID {record.pmid}" + (f" and PMCID {record.pmcid}" if record.pmcid else "")
    findings.append(
        LintFinding(
            source=OURS,
            level="info",
            message=f"PubMed's record for DOI {doi} is {ids}; the text was looked up by those.",
        )
    )
    return record.pmid, record.pmcid


def fulltext(
    services: NetworkServices,
    *,
    pmid: str | None,
    pmcid: str | None,
    doi: str | None,
    max_chars: int | None,
) -> FullTextResult:
    """The document, or an honest account of why not and where else to look.

    Never silently substitutes: an abstract is *named* as an abstract in
    `text_source`, and when nothing could be retrieved `text_source` is null with
    the open-access locations attached rather than an empty string that reads
    like an empty paper.
    """
    client = services.lookup_clients.europepmc or EuropePmcClient()
    findings = [LintFinding(source=OURS, level="info", message=_NO_PASSAGE_NOTE)]
    record: EuropePmcRecord | None = None
    asked_pubmed = False

    if doi and not pmid and not pmcid:
        pmid, pmcid = doi_ids(services, doi, findings)
        asked_pubmed = True

    if pmid:
        try:
            record = client.lookup([pmid]).get(pmid)
        except LiteratureUnavailable as exc:
            reason = str(exc).splitlines()[0].removeprefix("Europe PMC could not be asked: ")
            findings.append(
                LintFinding(
                    source=OURS,
                    level="warning",
                    message=(
                        f"Europe PMC could not be asked ({reason}), so its record for PMID {pmid} "
                        "is UNCHECKED."
                    ),
                )
            )
        pmcid = pmcid or (record or {}).get("pmcid")
        doi = doi or (record or {}).get("doi")
        if not pmcid and not asked_pubmed:
            # Europe PMC's lookup is one join of PMID to PMCID and DOI, and it misses
            # records PubMed holds both ids for (F31: a preprint-pilot record, keyed
            # only by its PMCID at Europe PMC when it was found). The DOI alone is
            # not worth a request here: it is read only when nothing was retrieved.
            pmcid, doi = _pubmed_ids(services, pmid, pmcid, doi, findings)
            asked_pubmed = True

    text: str | None = None
    source: str | None = None
    # F133: Europe PMC answers `fullTextXML` with HTTP 500 on and off (measured 2026-11-09:
    # 5 of 10 requests for one article). `fetch_fulltext` (0.8, their RM258) raises for a
    # request that never got an answer and returns None only for an absent copy, so an
    # outage is named as one rather than folded into "no text".
    epmc_down: str | None = None
    if pmcid:
        try:
            text = client.fetch_fulltext(pmcid)
        except FulltextUnavailable as exc:
            epmc_down = str(exc)
        source = "fulltext" if text else None

    if not text and pmcid:
        # Europe PMC 500s on some author manuscripts PMC serves whole (F108), so a
        # miss there is worth one more ask before settling for the abstract.
        text, bioc_failure = _bioc_fulltext(services, pmcid_token(pmcid) or pmcid)
        if text:
            source = PMC_BIOC
            findings.append(
                LintFinding(
                    source=OURS,
                    level="info",
                    message=(
                        "Europe PMC returned no fulltext, so this is PMC's BioC copy of the "
                        "same article: passages in reading order, tables as tab-separated "
                        "rows, reference list omitted."
                    ),
                )
            )
        elif bioc_failure:
            findings.append(
                LintFinding(
                    source=OURS,
                    level="warning",
                    message=(
                        f"PMC BioC could not be asked ({bioc_failure}), so whether PMC holds "
                        "this article's fulltext is UNCHECKED — not answered no."
                    ),
                )
            )

    abstract = (record or {}).get("abstract")
    if not text and abstract:
        # Named as a substitute, never passed off as the article. Europe PMC
        # returns abstracts for paywalled records too, which is why this is worth
        # falling back to at all.
        text = abstract
        source = "abstract"
        findings.append(
            LintFinding(
                source=OURS,
                level="warning",
                message=(
                    "Fulltext was not retrievable, so this is the ABSTRACT. A claim you cannot "
                    "find in an abstract may still be in the paper — an abstract miss is not a "
                    "verdict."
                ),
            )
        )

    truncated = False
    if text and max_chars and len(text) > max_chars:
        text = text[:max_chars]
        truncated = True

    locations: list[OpenAccessLocation] = []
    if not text:
        if pmid and not doi and not asked_pubmed:
            pmcid, doi = _pubmed_ids(services, pmid, pmcid, doi, findings)
        if doi:
            locations = open_access(services, pmid=None, doi=doi, pmcid=None).locations
        if locations:
            where = "Try the locations below."
        elif doi:
            # F50: the advice named a list the same failure had left empty.
            where = (
                f"No open-access location came back for DOI {doi}; `lookup_open_access` "
                "says which sources answered."
            )
        else:
            where = "No DOI is known for it, so no open-access location was looked up."
        retry = ""
        if epmc_down:
            retry = (
                f"Europe PMC could not answer for {pmcid} ({epmc_down}): an outage, not an "
                "absent copy, so call again before taking the text as unavailable. "
            )
        findings.append(
            LintFinding(
                source=OURS,
                level="warning",
                message=(
                    "Nothing was retrieved. `text_source` is null, which means UNCHECKED — not "
                    f"that the paper has no text. {retry}{where}"
                ),
            )
        )

    return FullTextResult(
        pmid=pmid,
        pmcid=pmcid,
        doi=doi,
        retrieved=bool(text),
        text=text,
        text_source=source,
        truncated=truncated,
        locations=locations,
        findings=findings,
    )


def citation_graph(
    services: NetworkServices, *, paper_id: str, direction: str, limit: int
) -> CitationGraph:
    """Papers citing this one, or cited by it — the replication question.

    Semantic Scholar only: it is the source that publishes the graph. A failure
    comes back as `results=None` rather than an empty list, because "S2 is rate
    limiting us" and "nobody has cited this" would otherwise look identical, and
    the second one is a real finding about the evidence.
    """
    discovery = Discovery(services=services)
    try:
        found, more = discovery.citations(paper_id, direction, limit)
    except ServiceUnavailable as exc:
        return CitationGraph(
            paper_id=paper_id,
            direction=direction,
            papers=[],
            sources=[
                SourceStatus(
                    source=SEMANTICSCHOLAR,
                    queried=True,
                    results=None,
                    reason=exc.reason,
                    rate_limited=exc.rate_limited,
                )
            ],
        )
    # A list that ended by itself is its own total. A cut one costs a second request, and that
    # one failing leaves the total unknown and the papers in hand.
    total: int | None = None if more else len(found)
    if more:
        try:
            total = discovery.citation_total(paper_id, direction)
        except ServiceUnavailable as exc:
            log.warning("citation total unavailable for %s: %s", paper_id, exc)
    return CitationGraph(
        paper_id=paper_id,
        direction=direction,
        total=total,
        truncated=more,
        papers=found,
        sources=[SourceStatus(source=SEMANTICSCHOLAR, queried=True, results=len(found))],
        withheld=doi_refusals(found),
    )
