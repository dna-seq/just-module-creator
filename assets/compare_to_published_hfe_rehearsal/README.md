# `compare_to_published` against a rehearsal that carries an override, `gene_validity` and `clinical_assertions`

A reference example from the tester seat, 2026-12-15 02:33-02:37Z (by the commit, 96ee5e6) (the publish's `published_at` is 02:36:06Z), plugin
0.48.36 installed copy (compiler 0.11.0), host MCP, unattended. It is the independent recheck of **F230** the lead
asked for: a module carrying derived tables no compile had exercised through `compare_to_published`, compared with a
version the registry compiled itself. It found **F236** and **F237** (`docs/dogfooding.md`).

## The module

`data/interim/r60_f230`, a copy of `r44_hfe_check` (the spec behind `test-sheep/test_hfe_hemochromatosis@0.1.0`) with:

- `gene_validity.csv` (1 row) and `clinical_assertions.csv` (16 rows), first fills by `refresh_sidecar`, both started
  at once on the one directory (both licence rows landed in `sources.csv`);
- `overrides.csv`, one `update` of `gwas_effects.csv` association `163386233` (rs1800562), `effect_size` 0.1253 to
  0.1254, its reason saying it is a probe and not a correction.

`compile_module(strict)`: green, content signature `40e7b0cf…`. `registry_check(test)`: `verdict: true`, the same
signature. Published as `test-sheep/test_hfe_hemochromatosis@0.1.1` on the polygon, left there for the purge.
`data/interim/r60_f230.published.sha256` lists the spec as published.

## Calls, in order

| spec | call | answer |
|---|---|---|
| `r60_f230` (as published) | `compare_to_published(test, version=0.1.1)` | `content: same`; facts `same` for `gwas_effects` (the override), `clinical_assertions`, `gene_validity`, `clin_sig_concordance`, `resolution`; `moved` for `clin_sig_authority_calls` (reading `null`) and `licensing`; **`checks: []`**, `unknown` naming the local `verification.json` as stale; `next_step` **"Nothing to chase: every authored row matches what was published."** |
| `r60_f230_ctl` (copy, one `review_stars` cell of `clinical_assertions.csv` raised 2 → 3) | `check_literature_coverage`, then the same compare | `clinical_assertions` now `moved` (control holds), `content: same`; `checks` lists `literature_coverage` `left_only` and **nine `right_only` records** of the published version (`clinical_significance` 13 subjects, `reference_allele` 12, …); `next_step` the same "Nothing to chase" |

## What held (F230)

- `gwas_effects.csv` under an override reads `same` against the registry's own compile, which is the case that read
  `moved` on 0.48.34.
- `clinical_assertions` and `gene_validity` are paired, recomputed and read `same`; an edited derived cell moves only
  its own fact.
- `checks[]` compares records once both sides have them.

The two facts that move on the unedited spec do so because the registry's compile wrote a newer ClinVar release into
them (the lead's note on F230: the published copy carries `clinvar_2026-11-29`, the upload `clinvar_2026-06-27`).

## What it found

- **F236.** `next_step` says "Nothing to chase: every authored row matches what was published" beside three moved
  facts, one of them a cell edited by hand. The docstring says a moved fact under unchanged content is "the
  interesting case".
- **F237.** With the local `verification.json` stale, `checks` is `[]`: the published version's nine records are not
  listed either, though they describe the published bytes. The same published version shows them once a local record
  binds.
