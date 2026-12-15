# One edited `evidence_level` turns 308 drafter copies into "compared" rows in `check_clinpgx`'s record

A reference example from the tester seat, 2026-12-14 22:22-22:26Z (the records' `checked_at`), plugin 0.48.33 (enricher 0.11.0, ClinPGx snapshot
`clinpgx_2026-08-05`), installed copy, host MCP, unattended. `check_clinpgx` had two mentions in the tester's notes.
Subject: the 309-row `pharm_variants.csv` that `draft_from_clinpgx` wrote for CFTR and MT-RNR1 on 2026-12-12
(`data/interim/r38_clinpgx`, F214's probe), untouched since.

## Calls, in order

| copy | change | `check_clinpgx(use="non_commercial")` | `verification.json` record |
|---|---|---|---|
| `r49_cpgx` | none | `compared: 0`, `not_checked: "tautology"`, the warning says each value is a copy of what it would be compared against, "Edit any of them and it runs again" | (replaced by the next run; see `r49_cpgx0`) |
| `r49_cpgx0` (fresh copy) | none | as the first row | `subjects: 0`, `skipped: "tautology"`, `checked_source: "clinpgx"`, `independence: "self_consistent"` |
| `r49_cpgx` | row 1 (rs121908755, ivacaftor, `A/A`) `1A` → `3` | `compared: 309`, one conflict, that row | `subjects: 309`, `findings: 1`, `skipped: null`, `checked_source: null`, `independence: null` |
| `r49_cpgx2` (fresh copy) | row 28 (rs267606617, aminoglycosides, `A`) `1A` → `4` | `compared: 309`, one conflict, that row | read: the same five values (`checked_at` 22:22:48Z) |

`use="noncommercial"` (no underscore) is refused, naming the three accepted values; that holds.

## What it found (F228, in `docs/dogfooding.md`)

The tautology skip is all or nothing. `clinpgx.py` skips when the licence row names this release **and**
`drafted_unchanged` says the drafter's digest over the column still matches; one moved cell breaks the digest, and
then all 309 rows are compared against the snapshot they were copied from. The record says 309 subjects and one
finding, so 308 rows read as agreeing with ClinPGx when each is ClinPGx's own value: the "apparently verified" state
`CLAUDE.md` §2 names. Nothing in the result or the record says how many of the 309 were copies, and the record loses the
`independence: "self_consistent"` label the untouched module carried: it goes to `null`.

The claims this attacks, upstream's own words: the warning's *"Edit any of them and it runs again"* (true, and it then
runs over every row, the 308 unmoved ones too), and `clinical.py`'s *"Either half missing runs the leg, which is the
conservative direction"*. For the 308 unmoved cells it is the other direction: they go from a record that says
self-consistent to one that counts them as compared. `clinical.py`'s
`tautology_reason` docstring says the same conjunction is applied per authority, so the ClinVar and CPIC legs are
likely the same; only ClinPGx was run here.

## Corroboration: the CPIC leg of `check_pgx`, 22:27Z by the records

`draft_from_cpic(TPMT, alleles=[*1, *2, *3A, *3B, *3C], use=non_commercial)` into a fresh scaffold
(`data/interim/r50_cpic_tpmt`): 5 `allele_function.csv` rows. `check_pgx(pharmvar=false)` on it: `compared: 0`, the
CPIC warning says each value is a copy and *"Edit any of them and this leg runs again in full"*. On a copy
(`r50_cpic_edit`) with `*1` moved `normal_function` → `decreased_function`: `compared: 5`, one conflict, and the
record `allele_function` says `subjects: 5`, `findings: 1`, `independence: null`; four of the five are the drafter's
copies. The CPIC wording states the whole-leg rerun outright, so on this leg it is the design, and the record's count
is what is questioned.

## Corroboration: the ClinVar leg of `enrich_module`, 22:34Z by the records

A `draft_from_clinvar(SHOX)` module (56 rows, licence row `dataset=clinvar_2026-11-29`, the snapshot this host
reads), copied twice; the drafter's `<<REPLACE>>` genotypes were filled identically in both copies with `G/G` so
`enrich_module` would run (a probe placeholder, not a genotype anyone decided). Control (`data/interim/r51_cv_ctl`):
`clin_sig_not_checked` is the tautology note, ending *"Edit any clin_sig and this check runs again in full"*, and the
record `clinical_significance` says `skipped: "tautology"`, `independence: "self_consistent"`. Edited copy
(`r51_cv_edit`, rs201157428 `pathogenic` -> `likely_pathogenic`): `clin_sig_compared: 45`, `clin_sig_no_record: 2`,
and the record says `subjects: 45`, `findings: 0`, `independence: null`; 44 of the 45 are the drafter's copies.
Same shape as the ClinPGx and CPIC legs.

Why the edit raised no conflict, and why a further copy moved to `benign` (`r51_cv_benign`) raised none either: the
comparison is by camp (`CLIN_SIG_CAMP`; pathogenic and likely_pathogenic share one), and the site X:630879 carries
two ClinVar records, G>A `Pathogenic/Likely_pathogenic` and G>C `Benign`. With no allele authored the row is compared
locus-wide, where *"Agreement anywhere at the locus settles it"* (`clinical.compare_clin_sig`), so either edit agrees
with one of the two. That is upstream's stated design and the `G/G` placeholder leaves the row allele-less; not
filed. A cross-camp edit on a single-record site was not run.

Seen, not filed: the untouched module's record reads `skipped: "not_requested"`, `source: "pharmvar"`,
`checked_source: "cpic"`, `independence: null`, i.e. it is labelled by the leg the caller switched off, while the CPIC
leg's tautology sits only in `detail`.

The fix would land upstream (the enricher), so it goes to the liaison. Our wrapper passes `compared` through as
upstream counts it.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

Our half (3632756). `check_clinpgx(use=non_commercial)` on a copy of `r49_cpgx2` (`r54_cpgx_edit`, one edited
`evidence_level`): `compared: 309`, the one conflict. `next_step` now adds *"This module was drafted from clinpgx
clinpgx_2026-08-05, the release just read, and a checked cell has moved since, so every row was compared: rows still
as the drafter wrote them agree by construction, and nothing records how many there are. Only the rows somebody
changed are independent comparisons."* `check_pgx(pharmvar=false)` on a copy of `r50_cpic_edit` (`r54_cpic_edit`):
`compared: 5`, one conflict, the same sentence naming cpic. **F228's half that is ours holds fixed.** The record still
counts the copies as checked (`subjects: 309`); that half is upstream's and still the liaison's to file.
