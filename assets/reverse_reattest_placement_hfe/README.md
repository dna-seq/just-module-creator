# After `reverse_module`: re-running `enrich_module` brings all nine check names back, one of them empty

A reference example from the tester seat, 2026-12-14, plugin 0.48.33 (just-dna 0.11.0), installed copy, host MCP,
unattended. It finishes the probe F212's recheck left open: which tool restores each check record `reverse_module`
says it dropped.

## Start

`data/interim/r43_hfe_reversed`: `reverse_module` of the HFE artifact whose manifest carried nine check records
(producer enricher 0.7.3) and a closure. The answer's `next` says *"To restore the check records, re-run what produced
them on the reversed spec ... Then `close_module`"*. Its `lost_checks` names each check and its producer, not a tool.

## Two paths, on two copies

| check | original (`r40_hfe_rev`) | `enrich_module` on the reversed copy (`r45_reattest`) | `refresh_sidecar(resolution.csv)` (`r45_reattest_rederive`) |
|---|---|---|---|
| clinical_significance | 13 | 13 | 13 |
| dataset_currency | 0, `unsupported` | 2 (2 findings) | 2 (2 findings) |
| evidence_status_currency | 0 | 0 | 0, `nothing_to_check` |
| genome_build_agreement | 0 | 0 | 0, `nothing_to_check` |
| **placement_agreement** | **10** | **0, `nothing_to_check`** | **10** |
| published_refutation | 0 | 0 | 0 |
| reference_allele | 12 | 12 | 12 |
| rsid_coordinate_agreement | 0 | 0 | 0, `nothing_to_check` |
| rsid_currency | 11 | 11 | 11 |

(subjects, and `skipped` where set; `dataset_currency` moved with the enricher, 0.7.3 → 0.11.0, on both paths.)

`enrich_module` alone writes all nine names back, so the file looks restored. But it keeps the reversed
`resolution.csv` (every row `source=reversed`), and upstream's placement check compares *"recorded rows ... only
under --rederive"* (`just_dna_enricher.enrich.verification_records`), which `enrich_module` does not expose. So
`placement_agreement` returns as a record that compared nothing, where the original compared 10 placements.
`refresh_sidecar("resolution.csv")` captures, deletes and re-derives the file (rows back to `source=cache`, the fact
signature unmoved), and the same check comes back at 10.

## What it found (F223, in `docs/dogfooding.md`)

The route that restores the dropped records whole is `refresh_sidecar(resolution.csv)`, and nothing on the surface
says so: `reverse_module`'s `next` says "re-run what produced them", and the obvious re-run gives back the name
without the comparison. Our `skills/module-tables/references/verification.md` producer table, *"the 0.6.4 walk"*,
lists five members for `enrich_module`; on 0.11.0 it wrote all nine of these.
