# sv_extents.csv: how exactly a paper placed a structural allele

> **Written 2026-12-27 against format, compiler and enricher 0.15.0** (`importlib.metadata`, this
> repo's venv). Every column, type, requirement and vocabulary is generated upstream at
> <https://just-dna.life/just-dna-compiler/tables/sv_extents/>, and live in a session from
> `describe_table("sv_extents.csv")` and `table_requirements("sv_extents.csv")`. This file keeps what
> a model cannot state: who decides which cell, what an edit moves, and the symptom when the table
> lies. Where the two disagree, the generated page and the tool are right and this file is the bug.

## What it is

One row says how precisely a paper placed one symbolic allele (`<DEL:1500>`, `<DUP:…>`, `<INS:…>`)
that a `variants.csv` row already carries: a range of starts, a range of lengths, and whether a larger
call that contains the whole allele (a whole-gene deletion around an exon deletion) counts as carrying
it. The row names its variant the way `variants.csv` does, by `rsid` or by `chrom` with `start`, plus
the allele with its length, so two deletions of different lengths at one position are two rows.

It is **a companion, never a lead table**: an extent nothing in the module carries draws
`sv_extent_describes_nothing`. Through 0.15 it could describe `variants.csv` rows only (upstream's
stated residual there); **since 0.16 it may also describe a symbolic allele of `haplotypes.csv`**
(RM751), and that refusal now names both tables. The existing range, chromosome and duplicate checks
cover those rows too, and neither the parquet's columns nor `sv_call_verdict` changed. **The two
tables are joined differently** (RM784): a `weights.parquet` row by non-null `variant_key`, a
haplotype by `variant_chrom` and `variant_start`, never by the key, each with the case-folded
`allele`. When a variant row and a haplotype share an rsID, the variant row supplies the extent's key
and position. Several definitions may share one extent. A consumer matches a sample's structural call to the allele through upstream's
`sv_extents.sv_call_verdict`, passing this row when one exists; without a row the default overlap rule
decides (reciprocal overlap for deletions, start distance and size similarity for insertions). **Since
0.16 a duplication matches from a reciprocal overlap of 0.6** (`SV_DUPLICATION_OVERLAP_MATCH`, RM752),
where deletions and inversions keep 0.7 (`SV_OVERLAP_MATCH`). A `DUP` call between the two numbers was
*unknown* under 0.15 and is a match now; no answer became a no. A consumer that stored its verdicts
should recompute the `DUP` rows, and one applying `SV_OVERLAP_MATCH` to duplications by itself should
call `sv_call_verdict` instead.

## When a module needs it

When a structural `variants.csv` row comes from a paper that gives its breakpoints as a range, or says
that a containing deletion counts (or does not). A paper that states one exact start and length needs
no row: the `variants.csv` row already says it, and a row stating nothing beyond its key is refused.
Rows are written at [`module-curate`](../../module-curate/GUIDE.md), from the paper itself.

## Who decides which cell

- **Every cell is the author's**, read from the paper. No drafter writes this table.
- **Both bounds or neither.** `start_min` with `start_max`, `length_min` with `length_max`; each range
  must hold the row's own start or the allele's own length, or the row is refused.
- **`start` keeps the VCF convention** of the variant row: the padding base before the event.
- **`contained_counts` empty means the paper did not say**, never "no". Leave it empty unless the paper
  states it; the verdict then reads `contained_unstated` and the consumer withholds.

## What an edit moves

The table enters `content_signature` and compiles to `sv_extents.parquet`, which adds `variant_key`,
`variant_chrom` and `variant_start` (empty when the extent describes several sites or none). A module
with no `sv_extents.csv` keeps both digests. A plugin or registry on 0.14 drops the table: publish a
module carrying it only from 0.15 on.

## Symptoms

- **`sv_extent_describes_nothing`** (warning): no `variants.csv` or `haplotypes.csv` row carries this
  allele at this key. Check the allele's length and the key against the row it should describe.
- **`duplicate_row_key`**: two extent rows describe one allele, one by rsID and one by position, so
  they state two tolerances for it. Keep one. For a haplotype's allele this is new in 0.16 (RM784):
  0.15 compiled the pair with `sv_extent_describes_nothing`.
- **`sv_extent_start_outside_range`, `sv_extent_start_contradicts_variant`,
  `sv_extent_chrom_contradicts_variant`** (errors): a row matched by rsID whose start range, lone
  `start` or lone `chrom` disagrees with its variant row. Fix whichever side the paper contradicts.
