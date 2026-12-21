# A leftover `resolution.csv` row reads as a source's new answer, and `enrich_module` deletes it unsaid

A reference example from the tester seat, 2026-12-15 20:27-20:31Z, plugin 0.48.39 (just-dna 0.11.0), host MCP, polygon.
Asked for by the lead (650503693). It found **F267** and **F268** (`docs/dogfooding.md`).

Subject: `data/interim/longevitymap`, published as `test-sheep/test_longevitymap@1.0.0` on 2026-09-21. Its six set-aside
variant rows include all four of rs479744; that variant's `resolution.csv` row (`not_found`, no coordinate) stayed.

## Why `resolution.csv` reads `moved`

The published copy (`registry_download`, `data/interim/r73_longevity_dl`) has 527 rows, the local one 528. The 527 are
equal cell for cell; the extra one is rs479744. With that line deleted (`r73_lm_norow`), `compare_to_published` answers
`resolution.csv: same`, signature `77de3612…` on both sides. No source answered anything differently.

`validate_module` names the row on the same directory: *"resolution.csv places 1 identity(ies) no table in this module
names: ['rs479744']"*.

## What an offline `enrich_module` does to a leftover

Each copy is `longevitymap` with the rs479744 row in place; rs776994377 (HFE, 6:26087518 T>C, taken from
`r60_f230`'s table) is in no table of this module.

| copy | leftover rows before | after |
|---|---|---|
| `r73_lm_enrich` | rs479744, `not_found` | gone |
| `r73_lm_placed` | and rs776994377, `resolved`, `source=cache` | both gone |
| `r73_lm_manual` | and rs776994377, `resolved`, `source=manual` | both gone |

`success: true` each time; no warning or count names a removed row. Online was not tried.

## Recheck on the released 0.48.46, 2026-12-21 16:05-16:13Z (enricher 0.12.0)

Upstream fixed its half and ours now says the wrong thing. The copy is `data/interim/r85_dropped`: `longevitymap`
with its own leftover `rs479744` (`not_found`, `source=ensembl`) plus two rows appended by hand for variants no table
in the module names — `rs4988235` with `source=manual`, `rs1421085` with `source=cache`.

One offline `enrich_module` run:

| row | source | after the run |
|---|---|---|
| rs4988235 | manual | **kept** |
| rs1421085 | cache | dropped |
| rs479744 | ensembl | dropped |

`resolution_rows_dropped` names exactly the two dropped (`rs1421085 (resolved, source=cache)`,
`rs479744 (not_found, source=ensembl)`), and the warning counts them: *"2 resolution.csv row(s) were there before this
run and are not now"*. So **F268's counter works** — and **upstream's RM569 has landed**: enricher 0.12.0's writer says
*"A `source=manual` row is the exception: a run keeps it, even for a variant no table names any more (RM569), and
deleting the file loses it"* (`just_dna_enricher/enrich/resolution_csv.py`). The validator agrees on the same
directory: *"resolution.csv places 1 identity(ies) no table in this module names: ['rs4988235']. The next `enrich` that
writes the table keeps a `source=manual` row and drops the others, naming both. Delete a `manual` one yourself if its
variant is gone for good"*.

Our own three sentences in that same answer still describe the old behaviour, which is `F299`: the `note` says *"a row
for a variant no table names is dropped, source=manual included, and `resolution_rows_dropped` names each"*, the
drop warning says *"a recorded row for a variant no table names is dropped by an ordinary enrich"*, and the
placement_agreement warning says *"a row for a variant no table names it drops"*. The mitigation's wording outlived
the defect it was written for.
