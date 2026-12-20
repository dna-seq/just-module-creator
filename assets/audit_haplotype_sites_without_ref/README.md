# `haplotype_sites_without_ref` over four real haplotype modules, and the description that does not name it

RM155's recheck, 2026-12-20, in the half hour before 13:34Z, by the tester, plugin 0.48.45 (installed copy, host MCP), offline.
The lead asked for the signal to be tried on a real haplotype module after their own run on
`data/interim/issue9/c`. Four were used; none is copied here, each is named by path.

## What the signal said

| Module | haplotypes.csv | Answer |
|---|---|---|
| `assets/reference_examples/cyp2c19_star_alleles` | 106 rows, 35 sites, no `ref` column | **clear** — every site carries a reference base |
| `assets/mthfr_folate` | present | **clear** |
| `data/interim/clawbio_pgx/modules/cyp2c9` (published rehearsal `test-sheep/test_clawbio_pgx_cyp2c9`) | 90 rows, 88 sites | **decide** — 87 of 88 sites with no `ref`; `*2` and `*3` of 3 defined haplotypes unplaceable; 5 of 6 distinct diplotype pairs name one |
| `data/interim/clawbio_pgx/modules/cyp2d6` (published rehearsal `test-sheep/test_clawbio_pgx_cyp2d6`) | 162 rows, 153 sites | **decide** — 153 of 153 sites with no `ref`; all 5 defined haplotypes unplaceable; 20 of 21 distinct diplotype pairs name one |

Both `clear` answers and both counts were read back against the CSVs:

- cyp2c19: `resolution.csv` has 35 rows and no empty `ref`; the 35 rsIDs the haplotypes list are all in it. The
  `clear` is honest.
- cyp2c9: `*1` lists all 88 sites, so it needs no fallback and is placeable; `*2` and `*3` list one site each.
  The one site that does carry a `ref` is rs1057910, `*3`'s own defining site. "87 of 88" and "2 of 3" are exact.
- cyp2d6: the pair the signal does **not** count, 1 of 21, is `*6/*6`, and `*6` is a star allele
  `haplotypes.csv` never defines — a different hole, and `validate_module(strict=true)` already warns on it
  ("Star allele(s) used but not defined in haplotypes.csv: ['*6']"). So "20 of 21" is exact too.

Before 0.48.45 none of this was said anywhere: `validate_module` and the strict compile are green on both
rehearsals, and the published CYP2D6 module answers only genomes matching a placeable pair, of which it has one.

## F286: the description still says five questions

`audit_module`'s docstring (read in the installed `0.48.45/src/just_module_creator/tools/authoring.py`, not from a
cached schema) enumerates what it asks "today" and closes on *"five specific questions computable without a
network"*. `audit.SIGNALS` plus `derivations_changed_since` is nine. Unnamed: `sidecar_rows_nothing_authors`,
`directional_claims_without_studies`, and `haplotype_sites_without_ref`, which shipped in this release. No skill
names the new signal either.
