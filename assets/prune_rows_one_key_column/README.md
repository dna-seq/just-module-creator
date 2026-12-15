# `prune_rows` keys on one column; a ClinVar draft carries two key shapes

A reference example from the tester seat, 2026-12-15 01:33-01:35Z (the log's and captures' stamps), plugin 0.48.34,
installed copy, host MCP, unattended. `prune_rows` had three mentions in the tester's notes and no recorded probe
since it shipped (0.39.0, F104).

Subjects, drafts that `draft_from_clinvar` wrote (HFE under 0.48.33, BRCA under 0.48.31, HFE again under 0.48.34):

- HFE, `significance=[likely_pathogenic, pathogenic]`: `data/interim/r53_hfe_short` (13 `variants.csv` rows, 8 with
  an rsID and 5 keyed only by `chrom`/`start`/`ref`/`alts`; 36 `studies.csv` rows). Copies `r55_prune` and
  `r55_prune_filled` (the second has its `<<REPLACE>>` cells filled so `validate_module` reaches the study join).
- BRCA1 and BRCA2: `data/interim/r40_brca_big` (6,579 rows: 1,230 with an rsID, 5,349 without). Copy `r55_prune_brca`.

## Calls, in order

| copy | call | answer |
|---|---|---|
| `r55_prune` | `keep=[rs1800562, rs1799945, rs111033563]`, `dry_run` | kept 2, dropped 11, `blank_key_rows` 5, `unmatched_keep` [rs1799945], `refused: null` |
| `r55_prune` | same, real run | refused on rs1799945, "Nothing was touched"; sha256 of every file unchanged (`r55_prune.before.sha256`) |
| `r55_prune` | `key_column=start`, `keep=[26091590]`, `dry_run` | kept 2 (both alleles at 6:26091590), dropped 11, `blank_key_rows` **8**: every rsID row |
| `r55_prune` | first call, `allow_unmatched=true` | kept 2 of 13; capture `.../sidecar-captures/r55_prune-.../prune-variants/20261215T013343Z.csv` has the same sha256 as `r53_hfe_short/variants.csv`; one log line, one `provenance.json` record |
| `r55_prune_filled` | `validate_module`, strict and not | `study_variant_orphan` warning in both: ten keys, six rsIDs and four `chrom:start:ref` |
| `r55_prune_filled` | `prune_rows(studies.csv, keep=[rs1800562, rs111033563])` | kept 6 of 36 |
| `r55_prune_filled` | `prune_rows(variants.csv, keep=[rs1800562])`, a second trim | both `variants.csv` records stay in `provenance.json` and the log; `review_queue` lists three `table_scope` entries |
| `r55_prune_brca` | `key_column=start`, `keep=[43124027, 43057062, 32340300]` (BRCA1 c.68_69del, c.5266dup; BRCA2 c.5946del), `dry_run` | kept **10**, dropped 6,569, `dropped_keys` 50 values (the schema says "first 50"; the answer has no count of distinct keys), `blank_key_rows` 1,230 |

None of the three founder variants has an rsID in the draft (`grep` on rs80357914, rs80357906, rs80359550: 0 rows);
by position they are there, with five other alleles at 17:43124027 and two others at 13:32340300. Each position was
checked by genomic HGVS through `lookup_allele_identity`: `NC_000017.11:g.43124028_43124029del` CA003783,
`g.43057063dup` CA003404, `NC_000013.11:g.32340301del` CA023403 (c.5946del). A first version of this table used
13:32340629, which is c.6276del (CA023810); the count was 10 there too.

`lookup_variant(17, 43124027, ACT, A)` answers `rsid_candidates: [rs80357914]`, so the rsID can be found per row. The
drafter removed it deliberately: a fresh `draft_from_clinvar(HFE, non_commercial, [likely_pathogenic, pathogenic])`
on 0.48.34 into `data/interim/r56_hfe_draft` writes the same 13 rows, 5 positional, and warns that multi-allelic and
indel rsIDs are "written with their full coordinate, since an rsID row's genotype names no frame" (RM449).

## What it found (in `docs/dogfooding.md`)

- **F231.** `module-curate`: "`prune_rows` applies it to one authored table: it keeps the rows whose `key_column`
  (default `rsid`) is in the list". A drafted `variants.csv` holds rsID rows with no position and positional rows with
  no rsID. One call names one shape and drops the other as `blank_key_rows`, so a mixed panel cannot be applied, and a
  positional variant is reachable only by `start`, which keeps every allele there.
- **F232.** The trim orphans the companion `studies.csv` rows (30 of 36) and nothing says so outside `validate_module`'s
  warning. The dry run the guide asks you to read cuts `dropped_keys` at 50 (said only in the schema), and says
  `refused: null` where the real run refuses.

## What held

The unmatched-value refusal touches nothing. The capture is outside the spec directory and byte-identical to the
original. Each trim is one log line and one `provenance.json` record, a second trim of the same table included, and
`review_queue` lists them as table-scope. `provenance.json` is in `just_dna_registry.specfiles.RECOGNIZED_SPEC_FILES`
(checked on the installed 0.38 client).

## Fixed (lead, 2026-12-15)

`brca_founder_positions.csv` is 13 rows of `r40_brca_big/variants.csv` (the three rsID rows first in the draft, and
the ten at the founder positions), kept here because `data/interim` does not travel. On the old behaviour a dry run by
`start` kept all ten; `tests/test_prune.py` now keeps one row per founder by its allele key (`17:43124027:ACT:A`,
`17:43057062:T:TG`, `13:32340300:GT:G`). The mixed panel and the orphan count are tested on
`assets/reference_examples/hfe_hemochromatosis`, whose two alleles at 6:26091590 make `6:26091590:G` ambiguous.


## Recheck on 0.48.36

The tester, 2026-12-15 02:30-02:36Z (the log's and captures' stamps), plugin 0.48.36 installed copy (RECORD walk of
its `.venv`: 5,333 files, none mismatched), host MCP, unattended. 0.48.35 carried the fix; the session moved straight
to 0.48.36, which carries it too. Fresh copies: `data/interim/r59_prune` and `r59_prune_amb` (of `r53_hfe_short`),
`r59_prune_brca` (of `r40_brca_big`), each with a sha256 list beside it.

| copy | call | answer |
|---|---|---|
| `r59_prune` | `keep=[rs1800562, rs111033563, 6:26091590:G:A, 6:26091040:AG:A]`, `dry_run` | kept 4 of 13, `blank_key_rows` 0, `orphaned_studies` 24 (recounted by hand from `studies.csv`: 24) |
| `r59_prune` | `keep=[rs1800562, 6:26091590:G]`, `dry_run` | `ambiguous_keep` names both alleles, `refused` says so, `orphaned_studies` 30 |
| `r59_prune` | `keep=[rs1800562, rs1799945]`, `dry_run` | `unmatched_keep` [rs1799945], `refused` set (no longer `null`), `orphaned_studies` 33 (by hand: 33) |
| `r59_prune` | the mixed list, real | kept 4; then `studies.csv` with the same list kept 12 of 36 (`orphans_not_counted` says why it is null there); both captures byte-identical to the originals |
| `r59_prune_amb` | `keep=[rs1800562, 6:26091590:G]`, real | the dry run's refusal word for word; sha256 of every file unchanged |
| `r59_prune_brca` | the three founder allele keys, `dry_run` | kept **3** of 6,579 (was 10 by `start`); `dropped_distinct` 6,576, `dropped_keys_truncated: true`; `orphaned_studies` 12,123 (by hand: 12,123 over 4,457 distinct keys) |
| `r59_prune_brca` | `keep=[17:43124027:ACT:A, rs80357914]`, dry run then real | the same `refused` text from both; nothing touched |

**F231 holds fixed. F232 holds, with one residual, F235:** `orphaned_study_keys` lists 50 of the 4,457 distinct keys
with no count and no flag, the shape F232 named for `dropped_keys`.
