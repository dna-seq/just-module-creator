# `draft_from_cpic` without `drugs` drafts no drug recommendation, and does not say so

F279, found 2026-12-16 14:16Z to 14:18Z by the tester, plugin 0.48.39, the local CPIC snapshot, host MCP, `offline=true`,
`dry_run=true` throughout. The spec is a fresh three-table scaffold with `rows=0` (`data/interim/r77_cpic`).

## The claims

`draft_from_cpic`: *"Every clinical context is drafted and kept apart by `clinical_context` … Leave it [`population`]
unset to get them all. An unrecognised value is an error listing what CPIC publishes, so a typo cannot quietly draft
nothing."* `skills/module-draft/GUIDE.md` says the same. `drugs` is in the signature; neither the description nor any
skill says what it does.

## What was run

CYP2C19, `alleles=["*2"]`, so three diplotypes. The snapshot holds clopidogrel recommendations in three contexts
(CVI ACS PCI, CVI non-ACS non-PCI, NVI), and recommendations for 14 drugs on this gene.

| `drugs` | `population` | `diplotypes.csv` rows | Said |
|---|---|---|---|
| unset | `paediatric` | 3 | **nothing about drugs, contexts or the population** |
| `clopidogrel` | unset | 12 (3 + 3 × 3) | |
| `clopidogrel` | `paediatric` | 3 | a warning: "no CPIC recommendations for population 'paediatric'. Available: …", on a run with `skipped: false` |
| `clopidogrell` | unset | 3 | a warning: "nothing drafted for 'clopidogrell'" |

1. With no drug named, the rows carry a phenotype and no recommendation. An author who follows "leave it unset to get
   them all" gets no clinical context, and nothing tells them so.
2. `population` without `drugs` is ignored. `paediatric` is a likely typo: CPIC spells it `pediatrics` (voriconazole).
3. With a drug, an unknown population is a warning on a successful run, not an error. The rest of the draft would be
   written with `dry_run=false` (not run).

Expected: the description says that recommendations are drafted only for the drugs named; a run with none says which
drugs the gene has recommendations for; `population` without `drugs` is refused or named as unused.

## What held

- `alleles` covers all three tables. The reference allele is kept: `*1`, and `Reference` on DPYD, which has no `*1`.
- Three alleles give 6 diplotypes and two give 3, as *n(n+1)/2* says.
- An allele CPIC does not publish (`*999`) is an error that lists the real ones.
