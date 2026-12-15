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

## Closing and compiling both copies (2026-12-14, later, same release)

The README above left closing unchecked. Both copies again (`r46_close_enrich` from `r45_reattest`,
`r46_close_rederive` from `r45_reattest_rederive`):

- `close_module` closes both, same `module_hash`, `dropped_checks: []`, no warning. Expected: it never refuses on
  warnings, and `resolution.csv` is derived, so it is outside the hash.
- `compile_module(strict)` passes both with the same six warnings word for word and the same `content_signature`
  (44ad4449) and `resolution_signature`. The manifests differ in `verification.checks`: `placement_agreement` ships
  as `0, nothing_to_check` from the enrich-only copy and `10` from the re-derived one; `sources.parquet` has 6 rows
  against 7 (the re-derive adds `clinvar_gkm` at `resolution` and moves ClinVar's resolution release 2026-06-27 →
  2026-11-29). No compile warning mentions the skipped check.
- `audit_module` on the enrich-only copy does name it: `checks_that_never_ran` decides *"placement_agreement: did not
  run — nothing_to_check (... recorded rows are compared only under --rederive)"*. So the empty record is
  findable by the audit; what is still missing is the route: `--rederive` is upstream's CLI flag, and neither the
  audit nor `reverse_module`'s `next` says that on this surface it is `refresh_sidecar("resolution.csv")`.
- `compare_modules` from the original to the enrich-only copy says nothing of the drop: F224,
  `assets/compare_modules_unread_files_hfe`.

Not checked still: the registry's server-side rebuild. The reversed copy's content signature is the one
`test-sheep/test_hfe_hemochromatosis@0.1.0` already holds on the polygon, so a publish of it meets the
duplicate-content claim; freeing that claim (`registry_delete_version`) asks to confirm and was not done unattended.

**The server-side half, read rather than published (2026-12-14, before 22:07Z, commit e322bd1).** The polygon's own rebuild of
`test-sheep/test_hfe_hemochromatosis@0.1.0` (enricher 0.11.0 on the server, from `r44_hfe_check`, whose
`resolution.csv` rows were `source=cache`) records `placement_agreement: 0, skipped: nothing_to_check` with the same
"only under --rederive" detail. So the registry's rebuild does not re-derive either: a reversed spec published as is
would ship the empty record too.

## Scope, corrected (2026-12-14 22:12Z, commit b9c40c5)

The reverse is one way in, not the only one. `enrich_module` on the untouched original (`r46_bind`, whose 0.7.3
record still binds) keeps `placement_agreement` at 10 (the 0.7.3 record survives, as `verification.md` point 4
says). On copies whose authored bytes moved by a `module.name` edit (`r46_store_on`, `r46_store_off`) it comes back
0, `nothing_to_check`. Any edit to the authored bytes followed by a re-enrich gives the empty record; the server-side
sentence above was read off a copy of that kind, not a reversed one.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

`reverse_module(data/interim/r43_hfe_out → r54_reversed_next)`: `next` now says *"`enrich_module` writes
`placement_agreement` back over 0 subjects, since it keeps the reversed resolution.csv;
`refresh_sidecar(sidecar='resolution.csv')` re-derives it and brings that comparison back"*. `enrich_module` on a
copy of `r43_hfe_reversed` (`r54_reattest`, rows `source=reversed`) warns: *"placement_agreement compared nothing
... `--rederive` is `refresh_sidecar` here ... `refresh_sidecar(sidecar='resolution.csv')`. A plain
`enrich_module` re-run keeps every recorded row and compares none of them."* `audit_module` on it lists the same
route under `checks_that_never_ran`. Not re-run: `refresh_sidecar` itself (unchanged, it brought 10 back before).
**F223 holds fixed.**
