# An Elsevier article whose supplement starts at `mmc4` — issue #20, fixed in v0.48.61

What this breaks on the old behaviour: `list_supplementary` answered **`not_determinable`, no files**
for an article whose publisher serves four of them openly, because the pattern walk read the gap at
indices 1-3 as the end of the numbering.

The article is paywalled and has no Europe PMC copy, so the publisher's own files are the only
route to it — and the supplement holds a published model's coefficients. The filing seat lost a day
to concluding they were unobtainable while four files sat on the host.

## Before and after, same machine, same DOI

`10.1016/j.fsigen.2013.12.006` (Crossref's `alternative-id` is the PII `S1872497313002536`).
Answers in `answers_0_48_60_and_61.json`.

| | 0.48.60 | 0.48.61 |
|---|---|---|
| `verdict` | `not_determinable` | **`found`** |
| `rung` | `none` | `publisher_pattern` |
| files | none | `mmc4.xls`, `mmc5.xls`, `mmc6.xls`, `mmc7.xls` |
| the sentence | *"No file answered under the names we guess for Elsevier (`…-mmc1` and the next)."* | the bound, stated: *"the first 10 indices are all asked, enumeration stops after two consecutive absent indices once a file answered"* |
| wall clock | 21 s | 45 s |

0.48.60's sentence was honest about the rung as written — it said *"That is not evidence the paper
has none: look at the article page"* — which is why #20 was a report about the walk rather than
about the verdict.

## What the fix is, in its own words

`supplementary._walk_ends` (0f899439): *"Every numbered walk now asks the first ten indices until
one answers, then ends at two consecutive misses."* It is in the shared indexed walk, Springer's and
PLOS's alike, not only Elsevier's, and `LEADING_WINDOW` is the ten. `max_index` defaults to 60 and
`list_supplementary` exposes no way to lower it, so the note's *"the first 10 are all asked"* cannot
be made untrue by an argument.

## The empty walk, measured afterwards — F329

The question the recheck left open is answered in `answers_empty_walk.json`:
`10.1016/j.fsigen.2023.102870`, a paywalled Elsevier review with no Europe PMC copy (so the pattern
rung really runs), found through `literature_search` rather than invented.

| | 0.48.60 | 0.48.61 |
|---|---|---|
| answer | `not_determinable`, no files | `not_determinable`, no files |
| `why_not` | *"…`-mmc1` and the next"* | **byte-identical** |
| wall clock | 21 s | **51 s** |

So 2.4× the time, spent on exactly the width the sentence does not mention, for the same words. The
*found* answer was updated to say *"the first 10 indices are all asked"*; the not-found one, which is
where the author must decide whether to open the article page by hand, was not. Filed as **F329**.

A third measurement, for the walk that never ran: `10.1371/journal.pone.0015958` is in Europe PMC, so
the authoritative XML rung answers it (two `.doc` files, 54 s) and the PLOS numbered walk is never
reached. The PLOS window stays unmeasured.

## What this does not settle

The issue's second half — that this host answers 403 to a request carrying
Python's default client name — is not re-measured here; the files answering at all shows the client
this rung uses identifies itself.
