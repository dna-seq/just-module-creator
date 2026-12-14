# One edited `evidence_level` turns 308 drafter copies into "compared" rows in `check_clinpgx`'s record

A reference example from the tester seat, 2026-12-14 ~22:20-22:45Z, plugin 0.48.33 (enricher 0.11.0, ClinPGx snapshot
`clinpgx_2026-08-05`), installed copy, host MCP, unattended. `check_clinpgx` had two mentions in the tester's notes.
Subject: the 309-row `pharm_variants.csv` that `draft_from_clinpgx` wrote for CFTR and MT-RNR1 on 2026-12-12
(`data/interim/r38_clinpgx`, F214's probe), untouched since.

## Calls, in order

| copy | change | `check_clinpgx(use="non_commercial")` | `verification.json` record |
|---|---|---|---|
| `r49_cpgx` | none | `compared: 0`, `not_checked: "tautology"`, the warning says each value is a copy of what it would be compared against, "Edit any of them and it runs again" | (replaced by the next run) |
| `r49_cpgx` | row 1 (rs121908755, ivacaftor, `A/A`) `1A` → `3` | `compared: 309`, one conflict, that row | `pgx_evidence_level`, `subjects: 309`, `findings: 1`, `independence: null` |
| `r49_cpgx2` (fresh copy) | row 28 (rs267606617, aminoglycosides, `A`) `1A` → `4` | `compared: 309`, one conflict, that row | as above |

`use="noncommercial"` (no underscore) is refused, naming the three accepted values; that holds.

## What it found (F228, in `docs/dogfooding.md`)

The tautology skip is all or nothing. `clinpgx.py` skips when the licence row names this release **and**
`drafted_unchanged` says the drafter's digest over the column still matches; one moved cell breaks the digest, and
then all 309 rows are compared against the snapshot they were copied from. The record says 309 subjects and one
finding, so 308 rows read as agreeing with ClinPGx when each is ClinPGx's own value: the "apparently verified" state
`CLAUDE.md` §2 names. Nothing in the result or the record says how many of the 309 were copies. `clinical.py`'s
`tautology_reason` docstring says the same conjunction is applied per authority, so the ClinVar and CPIC legs are
likely the same; only ClinPGx was run here.

The fix would land upstream (the enricher), so it goes to the liaison. Our wrapper passes `compared` through as
upstream counts it.
