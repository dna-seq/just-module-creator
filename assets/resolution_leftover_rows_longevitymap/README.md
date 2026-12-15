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
