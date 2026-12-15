# `compare_modules` says nothing about the files outside its seven-sidecar roster

A reference example from the tester seat, 2026-12-14, plugin 0.48.33 (just-dna 0.11.0), installed copy, host MCP,
unattended. It came out of F223's last half: an author who reversed a module and re-ran `enrich_module` asks the
comparator what moved since the original.

## The call

`compare_modules(left_dir=data/interim/r40_hfe_rev, right_dir=data/interim/r46_close_enrich)`:

- left: the HFE spec directory as it was before `reverse_module`, closed, `verification.json` written by enricher
  0.7.3;
- right: the reversed copy after `enrich_module` and `close_module` (F223's `r45_reattest`, copied and closed).

The answer: `content: same`, three authored tables (one licence row's `dataset` changed), `derived[]` with
`gwas_effects.csv` and `resolution.csv` both `same`, `metadata: []`, **`unknown: []`**, and the note *"`unknown[]`
says what this report is not telling you."*

## What the two directories hold that the report does not mention

| file | present | what differs |
|---|---|---|
| `verification.json` | both | `placement_agreement` 10 subjects → 0, `skipped: nothing_to_check`; `dataset_currency` 0 → 2 findings; producer enricher 0.7.3 → 0.11.0 |
| `clin_sig_concordance.csv` | both | `checked_at` only (answers equal) |
| `clin_sig_authority_calls.csv` | both | ClinVar release label `clinvar_2026-06-27` → `clinvar_2026-11-29`, `checked_at` |

None of the three is in `derived[]`, `metadata[]` or `unknown[]`.

## Why

`tools/comparison.py` passes `refresh.ROSTER` to `compare.compare_derived`: the seven sidecars `refresh_sidecar` can
re-derive (`clinical_assertions`, `frequencies`, `gene_metrics`, `gene_validity`, `gwas_effects`, `literature`,
`resolution`). Upstream's `hints.DERIVED_TABLE_MODELS` names sixteen on 0.11.0, `clin_sig_concordance.csv` and
`clin_sig_authority_calls.csv` among them, and the compiled manifest carries a fact signature for
`clin_sig_concordance` (`signature`, `calls_signature`). `verification.json` is read by nothing in the comparator.
A file the comparator does not read is skipped with no line anywhere in the answer.

## What it found (F224, in `docs/dogfooding.md`)

The one difference an author re-attesting after `reverse_module` needs to see (a check that compared ten placements
now compares none, F223) lives in `verification.json`, and the comparator's answer reads as complete: `unknown: []`.

**Count, corrected (2026-12-14 22:12Z, commit b9c40c5).** Of the sixteen, `licensing.csv`/`sources.csv` are compared as authored
tables, so seven derived tables go unread, not nine: the two `clin_sig_*` shown above and five read off the code
(`colocalisations`, `consequences`, `expression_effects`, `ld_pairs`, `locus_to_gene`).

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

The same call, `compare_modules(r40_hfe_rev, r46_close_enrich)`: `derived[]` now holds four tables, with
`clin_sig_authority_calls.csv` `moved` and `clin_sig_concordance.csv` `same` (its `checked_at` excluded by the
signature). A new `checks[]` lists all nine records: `placement_agreement` 10 → 0 `moved` (right skipped
`nothing_to_check`), `dataset_currency` 0 → 2 `moved`, the other seven `same`. `unknown: []`, and this time
nothing in either directory is outside the report. **F224 holds fixed.**
