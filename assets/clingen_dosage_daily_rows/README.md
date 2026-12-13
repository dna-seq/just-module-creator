# ClinGen dosage rows accumulate as the export's date line moves: `enrich_facts` re-run on HFE 16 hours later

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
On the two downloads, 05:09Z and 20:58Z on 12 Dec UTC, that line read 11 Dec and 12 Dec. HFE's ratings did not change
between them; whether any other gene's did is not checked, and is the fact the question turns on. If the line moves
without the curation moving, every re-run after it moves adds one more identical row per curated gene.

The licence table (`sources.csv` in this copy) gained no row, but the run rewrote one: the ClinGen `annotation` row,
which read `dataset` `clingen_dosage_11 Dec,2026` after the first run (`assets/enrich_facts_rerun_hfe`), now has a
blank `dataset` (its `fetched_at` unchanged, 05:09:51Z). The pass labels it by `stated_release` over every ClinGen
row in the table (`record_table_sources`, RM373), and with two releases present it names none. The `gene_metrics`
layer row (F215's) keeps `11 Dec`.

## What it broke on

- **F220** (upstream, to the liaison). A module re-enriched across N moves of the date line carries N ClinGen dosage rows per gene with
  identical ratings (if the ratings did not move), each naming a "release" that may be only a file date; the strict compile accepts them silently, and
  a consumer reading `gene_metrics` gets several rows from one authority for one gene. Whether a new date line with
  unchanged ratings should be a new row is upstream's call: it is their stated design that each release keeps its
  own row. The licence row's release label goes blank at the same time. Not checked: whether ClinGen's date line moves daily,
  or whether any gene's ratings differ between the two exports.
- Our half, small: the warning names the passes that added nothing, but says nothing of a pass that added a row for
  a gene it had a row for already. `refresh_sidecar("gene_metrics.csv")` would drop the stale row (not run here).

## Upstream answer (2026-12-12, relayed by the liaison, e99833c)

Filed as compiler S196, answered `6f1ec417` and reproduced on their main: RM540, a proposed patch, takes candidate (a), a
gene whose newest ClinGen row has the same ratings counts as covered, while changed ratings still add a row. Their
interim advice: keep the newest row per gene, and run the dosage pass only to take a new export. Not yet released;
recheck by a fourth `enrich_facts` on a copy of `r39_hfe_facts` once the release carrying RM540 is in our lock (the
row count for HFE should not grow with the date line moved, and the licence row's `dataset` should not blank). The
blanking half: the relay does not say whether RM540 covers it; recheck it on its own.

**Built, not published (compiler triage, 9f26ca38, 2026-12-13):** RM540 is on just-dna-compiler's main. Same two ratings,
no new row; a changed rating still adds one. Rows already duplicated stay. Deleting the older duplicates stops the
growth but leaves the licence row's `dataset` blank until a run adds a row; deleting every `source=clingen` dosage row
and re-running relabels it, losing the rows that recorded an earlier, different rating. Measured upstream on a
hand-built duplicate module, not here. So on `r39_hfe_facts` the recheck is: a fourth run adds no HFE row, and the
licence row stays blank (expected, by their account), not relabelled.
