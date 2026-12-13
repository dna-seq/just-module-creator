# `study_facts` on a real module (HFE)

A tester probe of 2026-12-12, plugin 0.48.31 (just-dna 0.10.0), host MCP, run unattended. `study_facts` had never
been probed. Its claim: *"**Answers `population` without leaving the module.**"* The module is a copy of
`assets/reference_examples/hfe_hemochromatosis` whose `gwas_effects.csv` was refilled by `refresh_sidecar` under
`use="unstated"` (the copy `data/interim/r34_hfe_gwas` of `assets/refresh_first_fill_hfe`, 200 rows).

## What it answered

`study_facts(spec_dir=<copy>)`: 182 entries, and the note *"181 distinct studies in gwas_effects.csv, 180 carrying
an ancestry. Join to studies.csv on pmid."* The first entry is `pmid: null, study_accession: null, ancestry: null,
rows: 9`.

Counted from the files (2026-12-12): `studies.csv` cites 19 distinct PMIDs, `gwas_effects.csv` carries 58, and
the two sets do not meet. The nine rows with no PMID are the nine `status=not_found` rows.

## What it broke on

- **F206.** The tool and `find-evidence` send the Catalog's ancestry to `population`. The installed `StudyRow` has
  an `ancestry` column, coded as 1000 Genomes superpopulations, and its description says `population` *"stays free
  text for the cohort"*. Nothing names `ancestry`.
- **F207.** The `not_found` rows are counted as a study with no ancestry, which the docstring explains as *"the
  pass ran with `study_facts` off or the Catalog published none"*. And the join the note asks for covers none of
  this module's study rows, which the answer does not say.

## Reproduce

Copy the HFE reference example, delete `gwas_effects.csv`, `refresh_sidecar(sidecar="gwas_effects.csv",
use="unstated")`, then `study_facts(spec_dir=<copy>)`.

## Recheck on 0.48.32 (2026-12-12 ~20:55-21:10Z, installed copy, host MCP, unattended)

On the same copy (`data/interim/r34_hfe_gwas`): 180 studies, `with_ancestry: 180`, `not_found_rows: 9` (no
longer counted as a study), `studies_csv_pmids: 19`, `joined_pmids: 0`, and the note says none of the 19 cited
PMIDs is among the GWAS studies. It quotes `ancestry`'s live description (the five 1000 Genomes codes) beside free-text
`population` and says translating the Catalog's strings is the author's. **F206 and F207 hold fixed.**
