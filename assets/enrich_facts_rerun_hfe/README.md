# `enrich_facts` run twice on the HFE reference

A tester probe of 2026-12-12 05:09-05:12Z, plugin 0.48.31 (just-dna-enricher 0.10.0; gnomAD v4.1 joint and v4.1.2
constraint lanes, ClinGen's live dosage export of 11 Dec 2026), host MCP, run unattended. `enrich_facts` had one
mention in the notes and no probe. Module: a copy of `assets/reference_examples/hfe_hemochromatosis` under
`data/interim/r39_hfe_facts`, which has no `frequencies.csv` or `gene_metrics.csv`. Both runs used the defaults: all
three passes, `use="unstated"`, `strict=false`.

## What it answered

| | `rows_written` | `covered` | `missing` | files after |
|---|---|---|---|---|
| first run | frequencies 156, gene_metrics 1, dosage 2 | 14 variant keys; HFE; HFE | 2 variant keys; none; none | `frequencies.csv` 156 rows, `gene_metrics.csv` 2 rows (gnomAD, ClinGen), `sources.csv` +3 rows |
| second run, nothing changed | frequencies 156, gene_metrics 2, dosage 2 | all three empty | all three empty | both sidecars byte-identical; `sources.csv` +1 row |

`declared_use_applied_to: ["dosage"]` both times, and dosage ran under `unstated` (F201's shape).

The row the second run added to `sources.csv`:

| source | layer | dataset | fetched_at |
|---|---|---|---|
| clingen | annotation | clingen_dosage_11 Dec,2026 | 05:09:51Z (first run, the dosage pass) |
| clingen | **gene_metrics** | clingen_dosage_11 Dec,2026 | 05:11:50Z (second run) |

## What it broke on

- **F215** (upstream). On a re-run the gene_metrics pass records a licence row for every source in the table it
  rewrites, including the ClinGen rows the dosage pass merged in on the first run, so the module declares ClinGen
  twice, at two layers, and which rows exist depends on how many times the tool ran.
- **F216** (ours). `rows_written` is the length of the table, not what the run wrote: the second run says 156
  frequency rows written beside byte-identical files, and `covered` and `missing` both empty, which reads as a pass
  that asked nothing.

The rest held: the sidecars merge without duplication, `declared_use_applied_to` names dosage only, and the merge
note is accurate.

## Recheck on 0.48.32 (2026-12-12 20:57-21:00Z, installed copy, host MCP, unattended)

A third run on the same copy: `rows_before {frequencies: 156, gene_metrics: 2, dosage: 2}` beside `rows_written
{156, 2, 3}`, and the warning *"No row was added by: frequencies, gene_metrics; the table's row count is what it was
before (rows were counted, not compared) ... upstream does not report whether rows already present were asked again:
that is unchecked."* **F216 holds fixed.** The dosage pass's 2 → 3 is a second ClinGen row for HFE, from the next
day's export: F220, `assets/clingen_dosage_daily_rows`. F215 is unchanged (RM534 not released).

## Recheck on 0.48.52 (2026-12-23 16:13-16:18Z, installed copy, host MCP, unattended) — F215 is gone

Released with just-dna 0.12.3. A fresh copy of `assets/reference_examples/hfe_hemochromatosis` under
`data/interim/r89_f215`, two `enrich_facts` runs on the defaults, nothing changed between them.

| | `rows_written` | `rows_before` | `sources` |
|---|---|---|---|
| first run | frequencies 156, gene_metrics 1, dosage 2 | frequencies null, gene_metrics null, dosage 1 | frequencies gnomad; gene_metrics gnomad |
| second run | 156, 2, 2 | 156, 2, 2 | frequencies gnomad; **gene_metrics clingen, gnomad** |

`sources.csv` after the second run holds **one** ClinGen row, layer `annotation`, dataset
`clingen_dosage_23 Dec,2026`. The second row at layer `gene_metrics` that F215 is about is not written, although the
run still reports ClinGen among `sources.gene_metrics` — the pass sees the dosage pass's rows in the table it
rewrites and no longer declares them as its own. `gnomad,gene_metrics` is in `sources.csv`, but it was there
after the first run too, so it discriminates nothing by itself.

**The control that does** (`data/interim/r89_f215b`, 16:24-16:27Z): a fresh copy, `enrich_facts(passes=["dosage"])`
first — one ClinGen row at layer `annotation`, `gene_metrics.csv` holding ClinGen's ratings and nothing else — then
`enrich_facts(passes=["gene_metrics"])` alone, which is the pass rewriting a table that already carries ClinGen's
rows. It wrote `gnomad,gene_metrics` into `sources.csv` **in that run**, so its licence-recording path ran, and
wrote no `clingen,gene_metrics` beside it, though it still reports `sources.gene_metrics: ["clingen", "gnomad"]`.
That is F215's exact state, and the fix holds in it.

F216's warning holds as fixed and now names all three passes: *"No row was added by: frequencies, gene_metrics,
dosage; the table's row count is what it was before (rows were counted, not compared)."*

**F220 is not settled by this run** and cannot be in one sitting: both runs read the same ClinGen export
(`clingen_dosage_23 Dec,2026`), so the date line never moved and `dosage` stayed at 2. `data/interim/r89_f215` is
left as the day-0 baseline for it: a third run on a later day, after ClinGen's file date advances, is the probe.
