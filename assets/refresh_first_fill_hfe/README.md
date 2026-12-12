# First fills by `refresh_sidecar` on a real module (HFE)

A tester probe of 2026-12-12, plugin 0.48.31 (just-dna 0.10.0), host MCP, run unattended. The question, from
`docs/UX_TESTER.md`: of the seven sidecars `refresh_sidecar` lists, which fill from nothing, and what each needs
first. Each run was on its own copy of `assets/reference_examples/hfe_hemochromatosis` (upstream's reference
example, v0.8.3), with the sidecar under test absent.

The roster, from the tool's own refusal of an unknown name: *"Refreshable: clinical_assertions.csv,
frequencies.csv, gene_metrics.csv, gene_validity.csv, gwas_effects.csv, literature.csv, resolution.csv."*
`gene_validity.csv` (F197, `assets/gene_validity_first_fill`) and `clinical_assertions.csv` (F199, needs
`resolution.csv` first) were probed on 2026-12-10 and are not rerun here.

## What filled

| Sidecar | Needs first | Result |
|---|---|---|
| `frequencies.csv` | nothing beyond `resolution.csv` | 156 rows, 16 alleles x 11 gnomAD groups (two alleles have a global row only) |
| `resolution.csv` (file removed) | nothing | 12 rows, the same subjects as the shipped file |
| `gene_metrics.csv` | `use`, refused without it | 2 rows: gnomAD v4.1.2 constraint and ClinGen dosage for HFE |
| `literature.csv` | nothing | 19 rows, one per PMID `studies.csv` cites; `answer_usage` `db=pubmed live=19` |
| `gwas_effects.csv` (file removed) | `use` (by the tool's own rule; the refusal was not rerun here) | 200 rows under `use="unstated"`: 191 Catalog associations, all for rs1800562, and 9 `not_found` rows for the other rsIDs |

`compile_module(strict=false)` on the frequencies copy passes, and its BA1 check reads the new table: *"rs1800562
genotype A/A: clin_sig 'pathogenic' but the faf95 of ALT 'A' in 'nfe' is 0.07062, above the ACMG BA1 threshold"*.

## What it broke on

- **F201.** Without `use`, gene_metrics is refused: *"'unstated' silently skips the source"*. With
  `use="unstated"` the ClinGen dosage row was written anyway (`gene_metrics.unstated.csv` here), and
  `use="commercial"` gave the same `fact_signature_after` (`sha256:5e2017a4…`). The only difference is the
  ClinGen licence row's `declared_use` cell (`licensing_unstated_vs_commercial.diff`; the copy spells the table
  `sources.csv`). The same holds for `gwas_effects.csv`: `use="unstated"` wrote 200 rows.
- **F202.** Every first fill above says *"N row(s) are on subjects your copy did not have. The source added
  these."* beside `capture: null` and *"There was no sidecar to capture"*.
- **F203.** The tool says literature.csv's pass is *"sized by how much has been published rather than by the rows
  you wrote"*. It made 19 PubMed requests for the module's 19 cited PMIDs.

## Handed to the liaison, not a finding of ours

`frequencies.csv` keys 14 of its 16 alleles by their VRS id, which equals a `vrs_id` in the compiled
`weights.parquet`. The two indels (`6:26091518:ACC:A`, rs765804978; `6:26094198:GGCACTACGTCTTA:G`, rs1199530060)
are keyed by coordinate, though each row carries the minted VRS id in `vrs_id`, the same id `weights.parquet`
holds. `describe_machine_table("frequencies.csv")` gives `variant_key` as *"Coordinate-derived identity of the
allele (matches the post-expansion weights key)"*. A consumer joining `variant_key` to the weights' VRS ids misses
both indels. Whether that is the intended key is upstream's to say.

## Reproduce

Copy the reference example, delete the sidecar under test, call `refresh_sidecar(spec_dir=<copy>,
sidecar=<name>[, use=...])`. The copies were `data/interim/r34_hfe_*` (not committed).

## Recheck on 0.48.32 (2026-12-12 ~20:56-21:00Z, installed copy, host MCP, unattended)

Fresh copies of the reference (`data/interim/r43_hfe_gm`, `r43_hfe_lit`), the sidecar under test deleted.

- **F201.** `refresh_sidecar("gene_metrics.csv")` without `use` is still refused, now as *"`use` is required for
  gene_metrics.csv: enrich_dosage_sensitivity writes it as the declared_use of its source's licence row, which
  publishes with the module ... 'unstated' records that you declare none and the pass still runs."* Holds fixed.
- **F202.** `refresh_sidecar("literature.csv")`, a first fill: `capture: null`, `rows_rederived: 19`,
  `only_in_rederived: []`, no warning; `next_step` says there was nothing to capture. Holds fixed.
- **F203.** No corpus-sized warning before the literature pass; `answer_usage` `db=pubmed live=19` for the 19 PMIDs
  `studies.csv` cites, which is what the docstring now says. Holds fixed.
