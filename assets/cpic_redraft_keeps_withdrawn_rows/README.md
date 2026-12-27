# The taught repair for an old phenytoin row leaves the row where it is (F335)

What this breaks: `SYMPTOMS.md` says *"A phenytoin row a module already carries from CPIC has the same fault:
re-draft it under 0.15.1 before publishing."* A re-draft adds rows and never removes one, so an author who
follows that sentence in the module's own directory still has every bad row afterwards, and nothing says so.

Measured 2026-12-27 by the tester on the installed 0.48.67 (enricher 0.15.0), own stdio server, on copies of the
CYP2C9 module behind `test-sheep/test_clawbio_pgx_cyp2c9`, drafted 2026-09-20. Answers in `answers_0_48_67.json`
(`trace_module`'s left out: one line per row, all `not_recorded`, since the module predates the ledger). Upstream's
text says such a module *"keeps them, since drafting appends: delete those rows and re-draft"* (`INTEGRATION_0_15.md`
at `v0.15.1`); our sentence dropped the deletion.

`diplotypes_before.csv` is that module's table. **Its 12 phenytoin rows are the defect (F333, upstream RM754), kept
as a reproduction. Do not copy them into a module.** They omit CPIC's HLA-B*15:02 condition.

| what was run | answer | phenytoin rows after |
|---|---|---|
| `draft_from_cpic`, the five NSAIDs, into a **fresh** directory, from the local snapshot and live | 36 rows, byte-identical to each other | 0 |
| the same draft **in place**, over the old module | `added: 0`, `already_present: 36`; the other 12 unmentioned | **12** |
| `validate_module(strict=true)` on the old module | `valid: true`; phenytoin not named | 12 |
| `compile_module(strict=true)` | `success: true`; not named | 12 |
| `audit_module`, `review_queue`, `trace_module` | not named | 12 |

The control: all 36 shared rows of the fresh drafts match the old table cell for cell, so the only thing that left
is the 12 rows (`diplotypes_fresh_draft.csv`).

## The one tool that removes rows takes six good ones too

`prune_rows(table="diplotypes.csv", key_column="drug", keep=[the five NSAIDs])`, dry run: `dropped: 18`, the 12
phenytoin rows and the 6 phenotype rows whose `drug` is blank. Adding `""` to `keep` changes nothing: it is discarded
silently, not listed in `unmatched_keep`. The model documents the limit (*"No keep-list can name them, so they go"*)
and `blank_key_rows: 6` counts it. Without `key_column` the tool refuses, as the table has no variant identity.

What works today is a draft into an empty directory, with the authored files carried over.

## Not measured

Phenytoin itself was not re-drafted: 0.48.67 refuses it, and the guard was not gone round. That 0.15.1 also leaves old
rows alone is upstream's own statement, quoted above, not run here.
