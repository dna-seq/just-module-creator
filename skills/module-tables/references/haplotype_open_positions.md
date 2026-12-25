# haplotype_open_positions.csv: where a star allele accepts either base

> **Written 2026-12-25 against the compiler's `0.14` branch at `3553ff68`** (format, compiler and
> enricher, preview; this repo's `rm185-species` worktree). Every column, type and requirement is
> generated upstream at <https://just-dna.life/just-dna-compiler/tables/haplotype_open_positions/>, and
> live in a session from `describe_table("haplotype_open_positions.csv")`. This file keeps what a model
> cannot state: who decides which cell, what an edit moves, and the symptom when the table lies. Where
> the two disagree, the generated page and the tool are right and this file is the bug.

## What it is

One row per **(haplotype, position)** where a star allele is consistent with more than one base. CPIC
writes such a position as an IUPAC code (`R` for A or G); CYP2C19 `*2` is `rs4244285 A` plus three
positions CPIC writes `R` (rs12769205, rs58973490, rs3758581). A row says that at this position the named
haplotype accepts any base in `allowed`, or no call; a base outside `allowed` still rules it out.

It sits **beside** [`haplotypes.csv`](haplotypes.md), never inside it: `HaplotypeRow.allele` holds one
defining base, and an older reader compares that cell literally, so a code letter there would stop it
calling the haplotype for anyone. The identity columns mirror `haplotypes.csv`'s (an rsID, or `chrom`
with `start`), and the compile fills positions from `resolution.csv` the same way.

## When a module needs it

A star-allele module whose source states either-base positions: in practice a CPIC gene re-drafted on
0.14. `draft_from_cpic` writes it from CPIC's codes. A directory carrying only this table counts as a
module, as one carrying only `model_terms.csv` does, but it means nothing without the haplotypes it opens.

## Who decides which cell

- **`draft_from_cpic` writes the rows** it decodes from CPIC's IUPAC codes (`alleles.IUPAC_BASES`), and
  withholds a row where `haplotypes.csv` already defines that haplotype at that position, saying so.
- **`allowed` is plain bases**, at least two, comma-separated, stored upper-cased and sorted. A code letter
  is refused: write `A,G`, never `R`.
- **Taking CPIC's open row over existing defining rows is the pilot's decision, and it is a consumer
  decision too (RM694).** Some modules state CPIC's either-base as two `haplotypes.csv` lines (`*2` at
  rs3758581 as `A` and as `G`), because the format refused a code. To take the open row the author deletes
  those lines, and then `haplotypes.csv` no longer names the position. A consumer that does not read
  `haplotype_open_positions.parquet` reads the **reference base** there and rules a G/G `*2` carrier out,
  which it did not do before. **Do not delete defining rows to take an open row, and do not publish such a
  module, until its consumers read this table.** As of 2026-12-25 just-dna-lite's correspondence seat asks
  exactly that: keep such positions as rows in `haplotypes.csv` until -lite says it reads the file.
- **The compiler** fills `alts` and stamps `variant_key` and `authored_ident`; none of them is authored.

## What an edit moves

- Hashed raw into `manifest.inputs`, so any edit moves `content_signature`; it compiles to
  `haplotype_open_positions.parquet`. Adding the table to a module changes no cell of `haplotypes.csv`, and
  a module without it keeps the same parquets and both digests.
- `compilation.diplotype_ambiguities` reads the open positions: a group of `kind` `open` lists diplotype
  pairs an unphased genotype cannot separate because of them.
- A 0.13 compiler ignores the file and compiles the module without it; a 0.13 reader of a 0.14 artifact
  sees one more parquet in `artifact.files`.

## The symptom when it lies

- **`haplotype_position_defining_and_open`** (an error): a position is both defining in `haplotypes.csv`
  and open here for one haplotype. Keep the row that states what the source says; see the RM694 warning
  above before deleting a defining row. [`SYMPTOMS.md`](../../module-101/references/SYMPTOMS.md).
- **`star_allele_undefined`** on an open row: it names a haplotype no `haplotypes.csv` row defines
  (in that gene, or in any gene when the row states none).
- **The CPIC drafter's "open position(s) withheld" warning**: the module already defines the haplotype
  there, so CPIC's open row was not written. Nothing is wrong; read the RM694 paragraph before acting.

## Ask the live schema

`describe_table("haplotype_open_positions.csv")`, `table_requirements`, `get_template`, `lint_rows`.
Symbols worth naming rather than quoting: `just_dna_format.pgx.HaplotypeOpenPositionRow`, `ALLOWED_SEP`,
`just_dna_format.alleles.IUPAC_BASES`; `just_dna_compiler.compiler.table_checks.open_positions`,
`open_position_conflict`.
