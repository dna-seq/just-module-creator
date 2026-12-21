# A real supplement through `draft_from_supplement` — strand, stubs, and a build nobody declared

Reference example for **F302** and **F303**, measured on plugin 0.48.47 (just-dna-format
0.12.1, compiler 0.12.0, enricher 0.12.0) on 2026-12-21 between 21:00 and 21:25Z, through the
installed copy, driven from the host's MCP surface.

This is the first real paper to reach the supplement drafter: until 0.48.47 it could not read a
workbook at all (F295), and the workbook it then refused by name still needed a sheet saved as a
table. The point of the probe was the drafter's **substance**, which nothing had exercised — the
strand check, what a stub looks like, and whether `withheld` sums to upstream's refused plus
dropped.

## The paper, and why it fits

Cho 2024, *Large-scale cross-ancestry genome-wide meta-analysis of serum urate*, PMID 38658550,
PMC11043400, Nature Communications. Its Supplementary Data 3 publishes 270 European lead loci
with one value per cell — `SNP`, `Chromosome`, `Position`, `Effect allele`, `Reference allele`,
`Effect`, `Standard Error` — which is what the drafter needs and what Bell 2021 does not have
(its effect and interval are packed into one cell, RM167).

## The recipe

```
list_supplementary(pmid="38658550", pmcid="PMC11043400")   → 5 files, the xlsx named by the publisher
fetch_supplementary(url=…MOESM4_ESM.xlsx)                  → /just-dna-cache/supplementary/41467_2024_47805_MOESM4_ESM.xlsx
describe_supplementary(path=…)                             → 29 sheets, ST3 = "Supplementary Data 3. Lead loci of European ancestry meta-analysis"
read_supplementary(path=…, sheet="ST3", limit=5)           → the header is row 1, data from row 2
read_supplementary(…, save_from_row=1)                     → …MOESM4_ESM.ST3.from_row1.csv, 270 data rows
scaffold_module(spec_dir=…/urate_prs, name="urate_prs", kinds=["model_terms"], rows=0)
draft_from_supplement(… columns=[rsid=SNP, chrom=Chromosome, start=Position,
                                 effect_allele=Effect allele, other_allele=Reference allele,
                                 coefficient=Effect], dry_run=true)
```

## What the first run said

```
270 rows read; 269 terms would be added
forward 2 (including 0 no_witness), flipped 0, stubbed 267, refused 1, zero dropped 0
empty effect_allele: 1 (* P-values were determined using a two-sided test. …)
prs_supplement_locus_mismatch: 267 (rs56863140, rs2480712, rs10754894, … and 262 more) (stub)
forward: 2 (rs62107261, rs553653)
columns dropped: 5 (Standard Error, P-value*, Region, Associated Gene, Exonic variant function)
```

267 of 270 rows carry one fact between them: **the supplement is on GRCh37, the module declares
GRCh38.** `lookup_old_assembly(chrom="22", start=44324730, ref="C", alts="T")` — the supplement's
own row for rs738408 — answers `recovered`, names rs738408 and says *"author that rs-number
instead of the coordinate"*; Ensembl places that rsID at 22:43928850 on GRCh38. The two rows that
did not mismatch, rs62107261 (2:422144) and rs553653 (9:4114353), lie where the two builds agree.
Nothing in the drafter's answer raises the build, and `next_step` reads the 267 as decisions to
take one at a time. That is **F302**.

The one refused row is the sheet's footnote line: `save_from_row` saves down to the last
populated row, which on a published sheet is prose. The drafter refused it by name (`empty
effect_allele`) rather than inventing a term, so this is a nit and not a finding — pass
`save_to_row` to leave it out.

## What the second run measured

The route `lookup_old_assembly` recommends is the rsID without the coordinate. `columns` cannot
express it — `Position` matches the `start` alias on its own and nothing unbinds it (**F303**) —
so the saved CSV was cut to `rsid,effect_allele,other_allele,beta` outside the tool. Then:

```
269 rows read; 269 terms added
forward 179 (including 0 no_witness), flipped 1, stubbed 89, refused 0, zero dropped 0
prs_supplement_palindromic: 31 (rs56863140, rs2480712, rs114165349, …) (stub)
prs_supplement_strand_ambiguous: 58 (rs3767964, rs141990161, rs10888386, …) (stub)
flipped: 1 (rs10910845)
```

Each number says something the surface had only claimed:

- **The flip is real and conservative.** rs10910845 is published `A`/`C`; Ensembl places it at
  1:145711946 with `T`/`G`. The drafter wrote `effect_allele=T` — the complement — and kept
  `coefficient=0.0552`, which is right for a strand flip and would be wrong for an allele swap.
- **A stub decides nothing.** Every stubbed row is written with `effect_allele=<<REPLACE>>` and
  its coefficient intact, so an unsettled strand reaches the author as a blank to fill, never a
  guess. 89 of 269 rows are stubs, and `next_step` counts them.
- **The palindromic count is the input's own.** 31 rows carry an A/T or C/G pair; 31 rows are
  stubbed palindromic.
- **`strand_ambiguous` is the multi-allelic case**: both the published pair and its complement
  are among the site's Ensembl alleles, so forward and flipped are both consistent and neither is
  chosen (rs1260326 is one of the 58).
- **`withheld` summed to upstream's refused plus dropped** in both runs — 1 = 1 + 0 and 0 = 0 + 0
  — so our guard at `tools/passes.py:2730` stayed quiet. Its zero-coefficient half remains
  unexercised: no published supplement in reach carries a zero weight, and writing one would be a
  fabricated input.

The module the run wrote (`data/interim/r86_urate/urate_prs`, gitignored) carries
`model_terms.csv` with 269 terms, a `meta.csv` row selecting `model_terms[model=urate_eur_2024]`
with `pmid=38658550`, `phenotype=serum urate`, `versus=identity` and `conclusion=<<REPLACE>>`, and
a `licensing.csv` row for `cho2024_urate` at layer `annotation` with `declared_use=unstated` and
every licence cell empty — matching the drafter's own closing line, *"The supplement supplies no
licence terms. Check the article's terms in the module's licence row."* `draft_digest` stays empty
because a local paper has no draft projection upstream, which is the honest "no copy established".

## After the fix (lead, 2026-12-21, from the checkout through the in-process server)

The same saved table, the same bindings, `dry_run=true`:

- **F302**, coordinates bound: still 2 forward and 267 `prs_supplement_locus_mismatch` stubs (upstream's
  reason, right per row), and now one sentence in `source_findings` and as `next_step`: *"267 of 270
  rows give a position other than where Ensembl places their rsID on GRCh38 ... usually one fact,
  coordinates on another build (GRCh37), not 267 decisions. Check one row with
  lookup_old_assembly(...); if it names that row's rsID, re-run with ignore_columns=[...]"*, with the
  cost of declaring GRCh37 instead (every term a stub). It reads; it decides neither repair.
- **F303**, `ignore_columns=["Chromosome", "Position"]` on the file as saved: 179 forward, 1 flipped,
  89 stubs (31 palindromic, 58 strand-ambiguous), the footnote refused, the numbers the hand-trimmed
  CSV gave, with no edit outside the tool. The copy the drafter read is named in `source_findings`.
