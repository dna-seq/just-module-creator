# `list_supplementary` answers `none_published` for papers that have supplementary files

F274, found 2026-12-16 10:33Z-10:37Z by the tester, plugin 0.48.39, live Europe PMC and Springer, host MCP.

## The claim

The description: *"`none_published` says the paper has no supplementary material. `not_determinable` says no rung
could answer … and it is never evidence of absence."* And: *"When the article is in Europe PMC its fulltext XML names
every file."*

## What was run

PMIDs and DOIs are from `literature_search(sources=["pubmed"])` results.

| Call | `verdict` | What the paper has |
|---|---|---|
| `pmid=31049640` (Chen 2019, T2D in Africa, Diabetologia; PMC6560001) | `found`, `europepmc_xml`, 2 files | `125_2019_4880_MOESM1_ESM.pdf`, `125_2019_4880_MOESM2_ESM.xlsx` ("ESM Tables") |
| **`doi=10.1007/s00125-019-4880-7`, the same paper** | **`none_published`**, `pmcid: null`, `notes: []` | the same two files |
| **`pmid=32772156`** (Muntané 2021, Human Genetics; not in PMC) | **`none_published`**, `notes: []` | `439_2020_2213_MOESM1_ESM.xlsx`, HTTP 200, 235,004 bytes |
| **`pmid=23354976`** (Ganna 2013, Human Genetics; not in PMC) | **`none_published`**, `notes: []` | `439_2013_1267_MOESM1_ESM.docx`, HTTP 200, 400,061 bytes |
| `pmid=23870195` (Wojczynski 2013, BMC Med Genet; PMC3733595) | `found`, `europepmc_xml`, 4 files, every `url` null | four additional files (docx, three pptx) |
| **`doi=10.1186/1471-2350-14-75`, the same paper** | **`none_published`**, `pmcid: null`, `notes: []` | the same four files |

The two Human Genetics files were confirmed with `curl -I` on `static-content.springer.com`. The same paths with the
stem the tool builds (`00439_2020_2213`) answered for no extension tried (pdf, docx, xlsx, doc, xls; indices 1 and 2).

## Why, read from the code

1. `supplementary.esm_stem` strips leading zeros from the article number and not from the journal number: it builds
   `00439_2020_2213`, the host's name is `439_2020_2213`. So every Springer journal whose number starts with a zero
   misses on every index.
2. The pre-2015 BMC DOI form (`1471-2350-14-75`: ISSN, volume, article) matches the same pattern by accident and
   gives `1471_2350_14`, with half the ISSN as the year. An unparseable DOI would have been `not_determinable`.
3. A call with `doi` alone never looks up the PMCID (`_supplementary_list` asks Europe PMC only for a `pmid`), so the
   authoritative rung is skipped, and nothing in the result says so.
4. The pattern rung's caveat (*"an extension we did not try reads as absent"*) is attached to `found` only. The
   `none_published` branch rests on the same guess and returns `notes: []`.
5. Read, not reproduced: `_probe_one` returns `None` when Springer is unreachable, under a comment saying "unknown …
   never absent", and the caller counts it as an absent index. The PLOS branch keeps the two apart.

## Expected

The three `none_published` calls on the Springer papers list the files in the last column. The BMC paper by DOI
gives the four files its PMID gives. A pattern rung that found nothing either says `not_determinable` or states
that its answer is a guess.

## Seen beside it

`pmid=30820047` (Kunkle 2019, PMC6463297) is answered by the pattern rung, correctly, although the paper has a PMCID.
That the Europe PMC XML could not be read goes to the server's log, and the result does not say it.
