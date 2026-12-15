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
