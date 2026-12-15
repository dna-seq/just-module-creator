# `describe_table` says ClinVar checks `clin_sig` on a bin table, and in the same answer that nothing does

A reference example from the tester seat, 2026-12-15 18:50-19:00Z, plugin 0.48.38 (just-dna 0.11.0), host MCP,
unattended.

## Call

`describe_table(csv_name="heteroplasmy.csv")`:

| where in the answer | `clin_sig` |
|---|---|
| `columns[].redundancy_bearing` | *"enricher.clinical.verify_clin_sig (authored call vs ClinVar's)"* |
| top-level `redundancy_bearing` | the same, then *"— but that checker does not read heteroplasmy.csv: it loads variants.csv only. Nothing cross-examines this column here …"* |

`doi` has the same two answers.

## Which is true

The top-level one. `data/interim/r72_bin_check` is the authored files of `assets/mt3243_heteroplasmy`, whose second bin
is `clin_sig=pathogenic` with a coordinate (MT:3243 A>G). `enrich_module` on it, online: `clin_sig_compared: 0`,
`clin_sig_not_checked: null`. The polygon's own enrich of the same rows recorded `clinical_significance` with
`subjects: 0`.

## How wide

Read off the installed package: each table whose column entry names a checker that never opens it, by
`hints.REDUNDANCY_BEARING_TABLES`.

| column | tables |
|---|---|
| `clin_sig` | `activity_phenotype`, `copynumbers`, `diplotypes`, `heteroplasmy`, `repeat_alleles` |
| `doi` | `activity_phenotype`, `copynumbers`, `heteroplasmy`, `meta`, `model_organisms`, `pharm_variants`, `repeat_alleles` |
| `evidence_level` | `diplotypes` |

## What it found

**F262** (`docs/dogfooding.md`).
