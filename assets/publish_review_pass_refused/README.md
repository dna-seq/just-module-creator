# A review pass that `registry_publish` refuses: same module, same rows, one `authorship` entry

A reference example from the tester seat, 2026-12-15 18:33-18:36Z, plugin 0.48.38 installed copy (registry client
0.38.x), polygon 0.38.3, host MCP, unattended. It found **F257** and **F258** (`docs/dogfooding.md`).

Base: `data/interim/r60_f230`, published on the polygon as `test-sheep/test_hfe_hemochromatosis@0.1.1`
(`assets/compare_to_published_hfe_rehearsal`), signature `40e7b0cf…`.

| spec | call (target `test`) | answer |
|---|---|---|
| `r69_rv_renamed` (only `module.name` changed) | `registry_validate` under the new name | `module_level_clear: false`, `blocking` names `@0.1.1`: right, the server refuses this |
| `r60_f230`, unchanged | `registry_validate` under its own name | `module_level_clear: true`, `next_step` "Nothing module-level blocks this", and `blocking`: "a publish would 409 duplicate_content … permanent" |
| `r69_rv_review` (one `authorship` entry appended, every CSV byte-identical) | `registry_validate` under its own name | the same contradiction |
| `r69_rv_review` | `registry_publish(version="0.1.2")` | `success: false`, "Not published … Change the rows, or publish a new version of the module that already has them." Nothing was uploaded |
| `r69_rv_invalid` (`state` of rs776994377 set to `harmful`) | `registry_validate`, `validate_module` | the error, named by line; then "resolution.csv places 1 identity(ies) no table in this module names: ['rs776994377']. Delete those rows" |
| `r68_f44_baseline`, under a name not its own | `registry_validate` | `name_matches_path: false`, blocking: right |

To recheck F257: append an `authorship` entry to a spec already on the polygon, change no CSV, and publish it as the
next version of the same module. It should go through; under another name it should still be refused.

## Recheck on 0.48.39 (2026-12-15 19:31-19:34Z, host MCP, installed copy)

**F257 holds as fixed.**

| spec | call (target `test`) | answer |
|---|---|---|
| `r69_rv_review` | `registry_validate` under its own name | `blocking: []`, `published_elsewhere: []`; `non_blocking` names `@0.1.1` as this same module, "that is a review pass" |
| `r69_rv_review` | `registry_publish(version="0.1.2")` | published, signature `40e7b0cf…` unchanged; the receipt reads `owner: sheep` (F22) |
| `r69_rv_renamed` | `registry_publish` as `test_hfe_renamed_copy@0.1.0` | the server's 409 `duplicate_content`, naming 0.1.1 and 0.1.2 |
| `r69_rv_review` | `registry_is_published`, unnamed / named as itself | `free_to_publish` null / true |
| `r69_rv_renamed` | `registry_is_published`, named as the copy | `free_to_publish` null |

`test-sheep/test_hfe_hemochromatosis@0.1.2` is left on the polygon for the purge. Production was not tried: this seat
has no account there.

## Recheck on 0.48.52 (2026-12-23 16:12-16:16Z, installed copy, host MCP, unattended) — F258 is gone

Released with just-dna 0.12.3, which carries upstream's answer to S209. The input is the same
`data/interim/r69_rv_invalid` the finding was measured on, byte-identical (both `variants.csv` and `resolution.csv`
still have their 2026-12-15 18:33Z mtimes), and `resolution.csv` still places rs776994377 at `6:26087518 T>C`.

`validate_module(strict=false)` now answers the bad cell and nothing else: *"variants.csv line 2 [state]: Value
error, state must be one of \[…\], got: 'harmful'"*. The sentence F258 was filed for — *"resolution.csv places 1
identity(ies) no table in this module names: \['rs776994377'\]. Delete those rows"* — is absent, and so are the
three that followed it from the same dropped row (`clinical_assertions.csv`, `gwas_effects.csv`, `studies.csv`).
`warnings_summary` carries no `derived_row_orphan` at all.

**Two controls, because an absent warning is not a fix.** Both are copies of the same spec with the invalid cell's
row *removed* rather than invalid, so the identity is genuinely gone:

| control | what was removed | what fired |
|---|---|---|
| `r89_f258_ctl` | rs776994377's row in `variants.csv` only | `derived_row_orphan: 2` — the `clinical_assertions.csv` coordinate and the `gwas_effects.csv` identity — plus `study_variant_orphan`. Not the `resolution.csv` arm, and rightly: `gwas_effects.csv` and `studies.csv` still name the identity |
| `r89_f258_ctl2` | rs776994377 from `variants.csv`, `clinical_assertions.csv`, `gwas_effects.csv` and `studies.csv`, leaving only `resolution.csv` | exactly the arm F258 is about, once |

So the check is alive and its own sentence still reachable. **Its remedy changed too**, which is the other half of
the finding: it now reads *"resolution.csv places 1 identity(ies) no table in this module names:
\['rs776994377'\]. The next `enrich` that writes the table keeps a `source=manual` row and drops the others, naming
both. Delete a `manual` one yourself if its variant is gone for good"* — no longer a bare "Delete those rows" over
placements a re-derive restores by itself.
