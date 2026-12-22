# A two-level header through `read_supplementary` and `draft_from_supplement`

Reference example for **F308** and **F309**, measured on plugin 0.48.49 (just-dna-format 0.12.1,
compiler 0.12.1) on 2026-12-22 between 04:05 and 04:25Z, through the installed copy, driven from
the host's MCP surface. Both code paths are byte-identical in 0.48.50: `supplementary.py` does not
differ between the two releases, and the `next_step` arms in `tools/passes.py` are unchanged.

## Why a second paper

RM167 and the supplement drafter's `save_estimate_column` repair were built against Bell 2021.
Measuring the next probe on Bell again would measure the tool against the case it was shaped on,
so this probe uses a different paper with a different header shape.

Chen J et al. 2019, *Genome-wide association study of type 2 diabetes in Africa*, Diabetologia,
PMID 31049640, PMC6560001, doi:10.1007/s00125-019-4880-7 (identity read back from
`lookup_citation`, which also withheld the PMID as `redundancy_bearing` — it is written here as
the asset's own note, not into a module). ESM Table 3 is "T2D susceptibility loci with combined
Zulu and AADM meta-analysis with 2.5x10^-8 ≤ p-value < 1x10^-5": **37 loci, then three footnote
lines**, which is why the saved table has 40 rows.

Its header is two rows deep, which is ordinary in a GWAS supplement reporting the same statistics
once per cohort:

```
row 2:  SNP  Chr.  Position(bp, build 37)  Alleles^a  —  Locus/nearest gene(s)  Zulu GWAS  —  —  AADM GWAS  —  —  Meta-analysis  —  —  —  —
row 3:  —    —     —                        Risk  Other  —                      Risk allele frequency  p-value  OR (95% CI)   …repeated per cohort…
```

Row 2 names the keys and leaves the per-cohort statistics blank. Row 3 names the statistics and
leaves the keys blank. No single row names both.

## The recipe

```
read_supplementary(path=…/125_2019_4880_MOESM2_ESM.xlsx, sheet="ESM Table 3",
                   save_from_row=3, save_estimate_column="OR (95% CI)")
draft_from_supplement(spec_dir=…, file=<the saved CSV>, model="t2d_zulu",
                      source="Chen et al. 2019 …", citation="doi:10.1007/s00125-019-4880-7",
                      phenotype="type 2 diabetes", use="unstated",
                      columns=["coefficient=OR (95% CI) estimate",
                               "effect_allele=Risk", "other_allele=Other"],
                      dry_run=true)
```

## What the save said (F308)

```
saved_path:             …ESM_Table_3.from_row3.split.24bdda41.csv
saved_data_rows:        40   (37 loci + 3 footnote lines)
saved_renamed_headers:  5    (the repeated 'Risk allele frequency', 'p-value' and 'OR (95% CI)'
                              numbered #2 and #3, one set per cohort)
saved_estimate_columns: OR (95% CI) estimate / lower / upper
saved_estimates_split:  37, plain 0, empty 3, unread 0
```

The split and the duplicate numbering both work, and the three "empty" estimates are the three
footnote lines. What the answer does not say is that the save wrote **five columns with no name**
— of the 20 written fields, columns 0, 1, 2, 5 and 16 are blank, and the first three are SNP,
Chr. and Position:

```
,,,Risk,Other,,Risk allele frequency,p-value,OR (95% CI),Risk allele frequency #2, …
```

`_distinct_headers` knows it — its own docstring reads *"Blank names are left blank; nothing binds
them"* — and `saved_renamed_headers` reports every rename while reporting no blank.

Saving from row 2 instead inverts the loss, confirmed in the same session:

```
read_supplementary(…, save_from_row=2)
→ SNP,Chr.,"Position (bp, build 37)",Alleles^a,,Locus/nearest gene(s),Zulu GWAS,,,AADM GWAS,,,Meta-analysis,,,,
```

Now the keys are named and every `OR (95% CI)` is blank.

Neither argument reaches the gap. `columns` binds `FIELD=HEADER`, and a blank header has no name
for the right-hand side: `columns=["rsid="]` is refused, *"expected one --column FIELD=HEADER per
field, got 'rsid='"* (re-confirmed on 0.48.49; that is upstream's CLI flag name reaching an MCP
caller, a nit of its own, and the same shape upstream sized as RM627 for F303). `ignore_columns`
drops a column and never renames one.

## What the drafter did with it (F308's cost)

```
40 rows read; 0 terms would be added
forward 0 (including 0 no_witness), flipped 0, stubbed 0, refused 40, zero dropped 0
missing locus: 37 (line 2 '', line 3 '', line 4 '', line 5 '', line 6 '' and 32 more)
empty effect_allele: 3 (line 39, line 40, line 41)
columns dropped: 13 (, Risk allele frequency, p-value, OR (95% CI), Risk allele frequency #2, …)
```

The 37 are every locus in the table; the 3 are the footnotes (`"Chr.: Chromosome, OR: Odds
ratio…"`, `"aAlleles are aligned to the forward strand of NCBI Build 37."`, `"b Nearest genes are
MIR4686 and ASCL2"`), refused by name rather than invented into terms — the same nit Cho 2024
showed, repaired with `save_to_row`. So **no real row survives**: the reason list quotes the
unnamed rsID column as the empty string, `line 2 ''`, and the dropped-columns list opens with an
empty name for the same reason.

## What `next_step` said (F309)

```
"Preview only, nothing written. Re-run with dry_run=false to apply."
```

Nothing is addable, and the preview invites the apply anyway. The honest line exists —

```python
elif not result.added:
    next_step = ("Nothing was drafted. `source_findings` says how many rows were read and why "
                 "none was written; `withheld` counts them by reason.")
```

— but `elif dry_run` precedes it (`tools/passes.py`, the `draft_from_supplement` branch), so a dry
run never reaches it. The arm is reachable only on an applied run, where the author has already
spent the call the preview was meant to save. The build-mismatch case is not affected: 0.48.49's
`_build_mismatch_next_step` branches above both and has a dry-run wording of its own (RM169).

## What this does not claim

Every refusal is right per row: with no rsID column bound there is no locus, and the three
footnote lines carry no risk allele. Nothing here says a row was written wrongly. The gap is that
the surface offers no way to name a column the save left blank, and that the preview's closing
sentence contradicts its own counts.
