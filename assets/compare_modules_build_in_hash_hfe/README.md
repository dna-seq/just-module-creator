# `compare_modules` says a `genome_build` edit moves no hash, in the same report where it moved `content_signature`

F272, found 2026-12-16 01:09-01:11Z (the copies' mtimes) by the tester, plugin 0.48.39, host MCP, offline, unattended.

## What was run

Seven copies of the HFE revision spec `data/interim/r40_hfe_rev` (13 variant rows, rsid-only, `genome_build: GRCh38`),
as `data/interim/r75_cmp_<case>`, made by `data/interim/r75_edit.py` (Python's `csv`, `\n` line ends) for
`build`, `rows`, `key` and `fetch`, and by `sed` for `title` and `name`. Each differs from `r75_cmp_base` in one way, checked with `diff -rq`:

| Case | The one edit |
|---|---|
| `build` | `genome_build: GRCh38` → `GRCh37` in `module_spec.yaml` |
| `title` | `module.title` gets `, r75` appended |
| `name` | `module.name` gets `_r75` appended |
| `rows` | `conclusion` changed in three `variants.csv` rows; `conclusion` and `phenotype` in a fourth |
| `key` | one row's `genotype` `C/C` → `C/T` (part of the natural key), nothing else |
| `fetch` | every `fetched_at` in `gwas_effects.csv` and `resolution.csv` set to `2026-12-16T01:30:00Z` |

Then `compare_modules(left_dir=r75_cmp_base, right_dir=r75_cmp_<case>)` for each.

## What broke

`MetadataDelta.in_hash`'s description: *"False throughout: the field exists to say **this moved and no hash will tell
you**."* The report's `note`: *"`metadata[]` carries what moved that no identity records."*

| Case | `content` | `content_signature` (right) | `metadata[]` |
|---|---|---|---|
| `title` | `same` | `44ad4449…` (= base) | `module_spec.yaml:title`, `in_hash: false` |
| `name` | `same` | `44ad4449…` (= base) | `module_spec.yaml:name`, `in_hash: false` |
| `build` | **`moved`** | **`5b46e7b1…`** | `module_spec.yaml:genome_build`, **`in_hash: false`** |

Title and name are labelled truly. The build edit moved `content_signature`, and the report still files it under
"no hash will tell you". Cause, read in the installed copy: `compare.read_build` returns the `module:` block with
`genome_build` grafted into it, and every key of that dict that differs becomes a `MetadataDelta`, whose `in_hash` is
`False` by default.

## What holds

- `frame` on `build`: `verdict: "moved"` and the "not comparable rather than clean" note, before 13 unchanged rows.
- `rows`: two groups, `["conclusion"]` × 3 and `["conclusion", "phenotype"]` × 1, with examples.
- `key`: `added: 1, removed: 1, changed: []`; the rows are not paired.
- `fetch`: `content: same`, every `derived[]` signature equal, `checks[]` all `same`.
- On every case that moved `content_signature` (`build`, `rows`, `key`) and on `title` and `name`, `unknown[]` says
  the right side's `verification.json` describes other bytes, and `checks[]` are `unknown` rather than `same`. On
  `fetch` (derived sidecars only) `unknown[]` is empty and every `checks[]` record is `same`.
- `max_groups=1` on `rows` (01:14Z): one group listed, and `unknown[]` says *"1 further group(s) covering 1 row(s)
  are not listed"*, the counts including it.
- `checks[]` across two real directories whose records each match their own bytes, `r40_hfe_rev` against
  `r46_close_enrich` (01:14Z): `placement_agreement` 10 subjects against 0 and `dataset_currency` 0 against 2 are
  both `moved`, the rest `same`; the `sources.csv`/`licensing.csv` spellings pair as one table.

## `compare_to_published` does not share it

`compare_to_published(target="test", spec_dir=r75_cmp_build, namespace="test-sheep",
name="test_hfe_hemochromatosis")` against the polygon's 0.1.2 (01:15Z): `frame` `moved`, `content` `moved`, and its
`metadata[]` holds only `compiler_version` and `toolchain`; the build is not mislabelled there. `read_build` on `origin/main` at d1dfb2c is unchanged from 0.48.39.
