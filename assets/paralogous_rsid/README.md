# `test_paralogous_rsid`: one rsID, two genuinely distinct places

A tester probe of 2026-12-10 on main (3d8a1d5, plugin 0.48.29, just-dna 0.10.0), stdio, local snapshots. It is the
paralogous half `lookup_variant`'s description promises (*"More than one locus means the rsID is paralogous (several
genuinely distinct places) or pseudoautosomal"*); the pseudoautosomal half is `assets/shox_par`. No studies, so a
compile stops on the missing `studies.csv`; the name is `test_`-prefixed for that reason.

## The subject, and how it was found

Every multi-locus rsID among ClinVar's keys is pseudoautosomal (the `shox_par` scan), so the subject came from
Ensembl's own variation snapshot: rsIDs on chr22 that also appear on another chromosome (a DuckDB semi-join, 6 GB
cap, 62 s) gave 11,625 placements, the first cluster on chr2 near 89.77 Mb (the IGK region) against chr22 near
16.39 Mb, reverse-complemented:

| rsID | chr2 | chr22 |
|---|---|---|
| rs1240277043 | `89767875 C>T` | `16387084 G>A` |
| rs1161014739 | `89767874 G>A,T` | `16387085 C>A,T` |

## What held

- `lookup_variant(rsid=…, ambiguity=true)`, online and offline: both loci, `ambiguous: true`, and the warning
  *"ambiguous: 2 locus/loci and 0 rsID candidate(s). Reported, never picked"*.
- `enrich_module` keeps the loci the authored alleles fit. Authored as here, rs1240277043 (`C/T`, chr2's spelling)
  is placed on chr2 alone with `source_loci` = `2:89767875,22:16387084`. Authored `A/G` (chr22's) it lands on chr22
  alone. rs1161014739 authored `A/T`, alleles both places carry, gets two rows, `locus_index` 0 and 1.
- `validate_module(strict=false)` then says, for rs1161014739, *"maps to 2 loci in the resolution table; expanded
  to 2 rows, one per (authored genotype, locus) pair"*, summary `rsid_expanded_to_multiple_loci: 1`, as
  `SYMPTOMS.md` and `module-enrich` describe.

## What it did not show

No defect. One silence, not a broken claim: when the authored alleles fit one place, enrich's answer does not say a
second place was set aside; `resolution.csv`'s `source_loci` is the only record. Whether a paper meant chr2 or chr22
is the author's call either way.

## Reproduce

Copy this directory, `enrich_module(spec_dir=COPY)`, then `validate_module(strict=false)`. Swap rs1240277043's
genotype to `A/G` to see it land on chr22.
