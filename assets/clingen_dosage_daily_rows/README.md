# ClinGen dosage rows accumulate by day: `enrich_facts` re-run on HFE a day's export later

A tester probe of 2026-12-12 20:57-21:00Z, plugin 0.48.32 (just-dna-enricher 0.10.0), host MCP, run unattended, while
rechecking F216. Module: the copy `data/interim/r39_hfe_facts` of `assets/reference_examples/hfe_hemochromatosis` that
`assets/enrich_facts_rerun_hfe` enriched twice at 05:09-05:12Z. Third run: `enrich_facts(spec_dir=<copy>)` with the
defaults (all three passes, `use="unstated"`).

## What it answered

`rows_before {frequencies: 156, gene_metrics: 2, dosage: 2}`, `rows_written {156, 2, 3}`, `covered.dosage: ["HFE"]`,
and one warning, that frequencies and gene_metrics added no row. The dosage pass added a row for HFE, a gene the file
already carried a ClinGen row for. `gene_metrics.after_third_run.csv` is the file after the run:

| gene | haploinsufficiency | triplosensitivity | dataset | fetched_at |
|---|---|---|---|---|
| HFE | autosomal_recessive | no_evidence | `clingen_dosage_11 Dec,2026` | 2026-12-12T05:09:51Z |
| HFE | autosomal_recessive | no_evidence | `clingen_dosage_12 Dec,2026` | 2026-12-12T20:58:25Z |
| HFE | (gnomAD constraint) | | `gnomad_v4.1.2_constraint` | 2026-12-12T05:09:50Z |

The same verdict, twice, 16 hours apart. `compile_module(strict=true)` on the copy succeeds with
`gene_metrics.parquet` at 3 rows and no warning about the second ClinGen row; `content_signature` is unchanged
(`44ad4449…`), since derived sidecars are not in it.

## Why (read from the installed enricher, `just_dna_enricher/clingen.py`)

Rows are keyed `(gene, dataset)` (`GeneMetricsRow._KEY_FIELDS`), and the dosage pass skips a gene only when it has a
row with **this** run's dataset (`done = {... if row.dataset == dataset}`). The dataset is
`release_dataset(DOSAGE_LANE, released)`, where `released` is the curation file's date line (`parse_curation_list`:
*"The release line (`#01 Aug,2026`) is the only version this file carries — ClinGen publishes no numbered release"*).
On the two downloads tonight that line read 11 Dec and 12 Dec, so it moves with the download day, not with a change
in ClinGen's curation. The per-release key then works as a per-day key: every re-run on a new day adds one more
identical row per curated gene. The licence table (`sources.csv` in this copy) gained no row: its ClinGen rows stay layer `annotation` (dataset blank) and layer `gene_metrics` (`11 Dec`, F215's).

## What it broke on

- **F220** (upstream, to the liaison). A module re-enriched on N days carries N ClinGen dosage rows per gene with
  identical ratings, each naming a "release" that is a download date; the strict compile accepts them silently, and
  a consumer reading `gene_metrics` gets several rows from one authority for one gene. Whether a new date line with
  unchanged ratings should be a new row is upstream's call: it is their stated design that each release keeps its
  own row. Not checked: whether ClinGen's date line moves daily always, or only some days.
- Our half, small: the warning names the passes that added nothing, but says nothing of a pass that added a row for
  a gene it had a row for already. `refresh_sidecar("gene_metrics.csv")` would drop the stale row (not run here).
