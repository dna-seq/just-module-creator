# `draft_from_mitomap` on the LHON genes, beside `draft_from_clinvar`

A tester probe of 2026-12-12 ~04:53Z, plugin 0.48.31 (just-dna-enricher 0.10.0, the `mitomap_miss` lane on this
machine), host MCP, run unattended. The earlier MT-TL1 run (`assets/mt3243_heteroplasmy`) drafted nothing; this asks
whether that generalises to the genes MITOMAP is best known for. Spec: `scaffold_module(kinds=["variants.csv"],
rows=0)` into `data/interim/r39_lhon_mitomap`.

## What it answered

| Call | Result |
|---|---|
| `draft_from_mitomap(genes=["MT-ND4","MT-ND1","MT-ND6"], use="non-commercial")` | `candidates: 151`, `tables: []`; `withheld`: `photocopy 97`, `unrated_miss 54`, `gene_not_requested 949`. `next_step`: *"Nothing was drafted, so there are no cells to curate. ... it may simply have nothing for what you asked."* |
| `draft_from_clinvar(same genes, use="non_commercial", dry_run=true)` | `variants.csv` `added: 23`, `studies.csv` `added: 54`; *"23 row(s) on non-diploid contigs (MT) were written with a single-allele genotype"* |

Upstream (`just_dna_enricher.mitomap_draft`, module docstring): *"Draft ... rows from the MITOMAP-miss increment
(RM171). **Only the rated misses are written**"*; a photocopy *"is an allele ClinVar already publishes"*.

Over all 37 MT genes, `dry_run=true`: `candidates: 1052`, `variants.csv added: 2` (MT:961 T>CC `[LB]`, MT:12324
CC>C `[VUS]`), `withheld` `photocopy 679`, `unrated_miss 364`, `unmintable 7`.

## What it broke on

- **F211.** Our docstring calls MITOMAP *"the only source here for mtDNA"*, and the empty run's `next_step` says
  the source *"may simply have nothing for what you asked"*. MITOMAP held 151 rows for these genes. Upstream built
  the drafter as an increment over ClinVar, and `draft_from_clinvar` drafts 23 rows for the same three genes.
  Neither the docstring nor the answer names it.

The rest held: the withheld buckets are counted with their reasons, and nothing was written.
