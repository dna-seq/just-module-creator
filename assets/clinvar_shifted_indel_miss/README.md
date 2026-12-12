# CFTR F508del in two spellings: ClinVar answers one and not the other

A tester probe of 2026-12-10, plugin 0.48.29 (just-dna 0.10.0), host MCP, online. Two copies of
`assets/cftr_shifted_indel`'s spec, identical but for the CFTR row's spelling, and in both that row's `clin_sig` set
to `benign` (ClinVar calls F508del pathogenic at four stars). It is a probe, not a catalog candidate.

| directory | CFTR row as authored | `resolution.csv` |
|---|---|---|
| `shifted/` | `7,117559591,TCTT,T` | `left_aligned=false`, `ga4gh:VA.1XMYiWeH-zAzuRLwPcJGQaQ1MHV5Sf0n`, no rsID |
| `left_aligned/` | `7,117559590,ATCT,A` | `left_aligned=true`, the same VRS id, rs113993960 |

The VRS id says the two rows are one allele. `observed/` holds what each run wrote.

## What it broke on (F198, upstream's: the enricher)

Both ClinVar readers look the row up by its spelled `(chrom, start, ref, alt)`, not by the allele:

1. **`enrich_module`'s `clin_sig` cross-check.** `left_aligned/`: `clin_sig_conflicts` names *"authored clin_sig
   'benign' contradicts clinvar's 'pathogenic' ... (4-star, 'practice_guideline')"*. `shifted/`: `success: true`,
   `clin_sig_conflicts: []`, `clin_sig_not_checked: null`, no warning. Its `verification.json` record
   `clinical_significance` says `subjects: 1, findings: 0` for a module with two `clin_sig` rows. The enricher counts
   the miss (`ClinSigComparison.no_record`) but its result does not carry it, so the wrong call reads as checked.
2. **`refresh_sidecar(sidecar="clinical_assertions.csv")`, a first fill.** `left_aligned/`: variation 7105,
   `pathogenic`, `practice_guideline`, 4 stars. `shifted/`: a row with `status=not_found` and
   `dataset=clinvar_2026-11-29`, which reads as "ClinVar has nothing on this allele".

The class is format S120 / RM270 (an indel's key is its source's spelling). This is the same class reaching the
clinical check and the assertions table, for an authored row. Handed to the liaison on 2026-12-10, filed as compiler S189.

## What held

- The GBA1 row (rs421016) gets both of its ClinVar records (93449 A>C, 4288 A>G) in both directories.
- `refresh_sidecar` fills `clinical_assertions.csv` the first time once `resolution.csv` exists.

## Also seen here (F199, ours)

Run before `enrich_module`, `refresh_sidecar(sidecar="clinical_assertions.csv")` refuses with upstream's
*"run `just-dna-enricher enrich` first"*. The result has no `on_this_surface` line naming `enrich_module`, and its
`next_step` says *"your copy is at `capture` either way"* while `capture` is `null`.

## Reproduce

Copy one directory without `observed/`, run `enrich_module(spec_dir)` online, then
`refresh_sidecar(spec_dir, sidecar="clinical_assertions.csv")`. Compare `clin_sig_conflicts` and the CFTR row of
`clinical_assertions.csv` across the two.

## F198's own half rechecked on main aa38e4e (unreleased), 2026-12-10 ~22:20Z

`enrich_module(spec_dir)` online on a copy of `shifted/` without `observed/`, stdio from main: `clin_sig_compared: 1`
(GBA1), `clin_sig_no_record: 1` (the right-shifted CFTR row), and a warning that the row's clin_sig *"was not
compared ... unchecked, not agreed"*, naming right-shifted indels as one cause. The miss no longer reads as checked.
Holds; recheck at the release that carries it. ClinVar's miss itself is upstream's (compiler S189 / RM518).

**Release 0.48.31 (installed copy, stdio), 2026-12-11 ~00:20Z:** the same run answers `clin_sig_compared: 1`,
`clin_sig_no_record: 1` and the no-record warning. Holds in the release.
