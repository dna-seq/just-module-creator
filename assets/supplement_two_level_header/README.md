# A two-level header through `read_supplementary` and `draft_from_supplement`

Reference example for **F304** and **F305**, measured on plugin 0.48.49 (just-dna-format 0.12.1,
compiler 0.12.1) on 2026-12-22 between 04:05 and 04:25Z, through the installed copy, driven from
the host's MCP surface. The two code paths are byte-identical in 0.48.50 (`supplementary.py` does
not differ between the two releases; the `next_step` arms in `tools/passes.py` are unchanged).

## Why a second paper

RM167 and the supplement drafter's own repair (`save_estimate_column`) were built against Bell
2021. Measuring the next probe on Bell again would measure the tool against the case it was
shaped on, so this probe uses a different paper with a different header shape.

Chen et al. 2019, *Genome-wide association study of type 2 diabetes in Zulu and AADM cohorts*,
Diabetologia, doi:10.1007/s00125-019-4880-7, ESM Table 3 — "T2D susceptibility loci with combined
Zulu and AADM meta-analysis with 2.5x10^-8 ≤ p-value < 1x10^-5", 40 data rows.

Its header is two rows deep, which is ordinary in a GWAS supplement that reports the same
statistics once per cohort:

```
row 2:  SNP  Chr.  Position(bp, build 37)  Alleles^a  —  Locus/nearest gene(s)  Zulu GWAS  —  —  AADM GWAS  —  —  Meta-analysis  —  —  —  —
row 3:  —    —     —                        Risk  Other  —                      Risk allele frequency  p-value  OR (95% CI)   …repeated per cohort…
```

Row 2 names the keys and leaves the per-cohort statistics blank. Row 3 names the statistics and
leaves the keys blank. There is no single row that names both.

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

## What the save said (F304)

```
saved_path:            …ESM_Table_3.from_row3.split.24bdda41.csv
saved_data_rows:       40
saved_renamed_headers: 5  (the repeated 'Risk allele frequency', 'p-value', 'OR (95% CI)'
                           numbered #2 and #3 per cohort)
saved_estimate_columns: OR (95% CI) estimate / lower / upper
saved_estimates_split: 37, plain 0, empty 3, unread 0
```

The split and the numbering both work. What the answer does not say is that the save left **eight
columns with no name at all**, the three that identify a variant among them. The written header
begins:

```
,,,Risk,Other,,Risk allele frequency,p-value,OR (95% CI),Risk allele frequency #2, …
```

Columns 0, 1 and 2 are SNP, Chr. and Position. `_distinct_headers` knows this — its own docstring
reads *"Blank names are left blank; nothing binds them"* — and `saved_renamed_headers` reports
every rename while reporting no blank.

Saving from row 2 instead inverts the loss, confirmed in the same session:

```
read_supplementary(…, save_from_row=2)
→ SNP,Chr.,"Position (bp, build 37)",Alleles^a,,Locus/nearest gene(s),Zulu GWAS,,,AADM GWAS,,,Meta-analysis,,,,
```

Now the keys are named and every `OR (95% CI)` is blank.

Neither argument reaches the gap. `columns` binds `FIELD=HEADER` and a blank header has no name
to put on the right-hand side (`columns=["rsid="]` is refused outright, *"expected one --column
FIELD=HEADER per field"*, upstream's own CLI wording reaching an MCP caller). `ignore_columns`
drops a column, never renames one. So the only route to a readable table is an edit outside the
tool — which is exactly what F303's `ignore_columns` repair removed for the single-level case.

## What the drafter did with it (F304's cost)

```
40 rows read; 0 terms would be added
forward 0 (including 0 no_witness), flipped 0, stubbed 0, refused 40, zero dropped 0
missing locus: 37 (line 2 '', line 3 '', line 4 '', line 5 '', line 6 '' and 32 more)
empty effect_allele: 3 (line 39, line 40, line 41)
columns dropped: 13 (, Risk allele frequency, p-value, OR (95% CI), Risk allele frequency #2, …)
```

Every one of the 40 rows is refused. The reason list quotes the unnamed rsID column as the empty
string — `line 2 ''` — which is the drafter honestly reporting what it was handed, and the
dropped-columns list opens with an empty name for the same reason.

## What `next_step` said (F305)

```
"Preview only, nothing written. Re-run with dry_run=false to apply."
```

0 of 40 rows are addable, and the preview invites the apply anyway. The honest line exists —

```python
elif not result.added:
    next_step = ("Nothing was drafted. `source_findings` says how many rows were read and why "
                 "none was written; `withheld` counts them by reason.")
```

— but `elif dry_run` precedes it (`tools/passes.py`, the `draft_from_supplement` branch), so a
dry run never reaches it. The arm is reachable only on an applied run, where the author has
already spent the call the preview was meant to save. The build-mismatch case is not affected:
0.48.49's `_build_mismatch_next_step` takes its own branch above both.

## What this does not claim

The drafter's refusals are correct per row: with no rsID column bound there is no locus, and
three rows genuinely carry no risk allele. Nothing here says a row was written wrongly. The gap
is that the surface offers no way to name a column the save left blank, and that the preview's
closing sentence contradicts its own counts.
