# model_terms.csv — the terms of a scored model's equations

> **Written 2026-12-21 against format 0.12.0 / compiler 0.12.0 / enricher 0.12.0, read from the
> installed code.** The table landed in format 0.12 (upstream `RM542`, prediction models). Anchor on
> symbol names: `scoring.ModelTermRow`, `prs_supplement_draft.draft_model_terms`, `meta.MetaRow`,
> `pgs.PgsRow.model`. Never on `file:line`.
>
> **Columns, types and requiredness are generated upstream**, at
> <https://just-dna.life/just-dna-compiler/tables/model_terms/>, and live in-session from
> `describe_table("model_terms.csv")` and `table_requirements("model_terms.csv")`. This file keeps who
> decides which cell, what an edit moves, and the symptom when the table is wrong.

## In one paragraph

A module can carry a scored model rather than a set of separate findings: a local additive score from a
paper, a multinomial model, or edits to a PGS Catalog score. One row here is **one term of one
equation**: a counted allele and its coefficient per copy, or a covariate, or a class constant. The
outcome each equation predicts is a row of `meta.csv`, and `model` ties the two together. The consumer
counts the alleles in a genome and evaluates the equations; nothing here computes a score.

## Identity card

| | |
|---|---|
| Model | `just_dna_format.scoring.ModelTermRow` |
| One row is | one term of one model's equation (a class equation, for a multinomial model) |
| Natural key | run `hints.key_fields("model_terms.csv")` |
| Becomes | `model_terms.parquet` |
| Authored | yes; `draft_from_supplement` transcribes a paper's supplementary table into it (a CSV or TSV; a workbook sheet goes through `read_supplementary(save_from_row=)` first) |
| Read with | `meta.csv` (the outcomes), `pgs.csv` (a Catalog binding), `catalog_score_terms.csv` (that binding's base), `score_references.csv` (published distributions) |

## Who decides which cell

- **The numbers are the paper's.** `coefficient` is the weight per copy of the allele the paper counted,
  copied, never recomputed. For a multinomial model each class equation keeps its own terms and its own
  constant. `draft_from_supplement` transcribes them and writes one `meta.csv` outcome for the model.
- **The counted allele on the genome's strand is a person's call when the paper cannot settle it.**
  The drafter checks each term against Ensembl's placement of the site and writes a term it cannot
  settle (absent, ambiguous, palindromic, alleles not at the site) as a stub, never a guess. Filling a
  stub is curation: decide from evidence about the table as a whole (its reported frequencies, the
  build it states, a term whose strand is not in doubt), and log it with `record_override`. A
  palindromic term (A/T, C/G) with no `effect_allele_frequency` stays ambiguous, and the compiler warns
  `model_term_strand_ambiguous`.
- **Most of a table stubbed as `prs_supplement_locus_mismatch` is one fact, not a stub per row**:
  the table's coordinates are another build's (GRCh37), and the drafter says so once in its answer.
  Settle it on one row with `lookup_old_assembly`, then draft with `ignore_columns` naming the
  chromosome and position headers so each rsID places its own term. Already applied? The stubs sit at
  the table's coordinates, and a second draft adds beside them rather than replacing them, so this
  model's rows come out first.
- **Coordinates may be left to the compiler.** A term given by rsID alone gets its coordinate and
  reference base from the injected placement at compile; the authored identity is kept for reverse.
- **For a model bound to a PGS Catalog score, rows here are edits to the Catalog's base**, which lives
  in `catalog_score_terms.csv`. Correct the base here, never there, so the base can be fingerprinted
  before the edits and recovered on reverse. A zero coefficient removes one base term.

## What an edit moves

- Any change here changes the model a consumer evaluates. On a bound score, an edit that alters the
  score withholds the paper's published distributions from consumers
  (`altered_score_reference_withheld`): they described the score the paper evaluated, not this one.
- The supplement carries no licence terms. The drafter records the paper as a source with your `use`;
  the paper's own terms are yours to check against that row in `licensing.csv`.

## The symptom when the table lies

- **A strand error is silent in the numbers.** A flipped term counts the other allele with the same
  weight, so the score still compiles and still looks like a score. The drafter's stubs and the
  compiler's strand warning are the two places it shows; read both.
- `multiple_counted_alleles_at_site`: two counted alleles at one site make the score count dependent
  dosages. Decide whether the paper meant both.
