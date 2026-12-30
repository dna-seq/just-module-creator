# score_references.csv — a score's published distribution in a reference population

> **Written 2026-12-21 against format 0.12.0 / compiler 0.12.0 / enricher 0.12.0, read from the
> installed code.** The table landed in format 0.12 (upstream `RM542`). Anchor on symbol names:
> `scoring.ScoreReferenceRow`, `manifest.scoring.bound_models`. Never on `file:line`.
>
> **Columns, types and requiredness are generated upstream**, at
> <https://just-dna.life/just-dna-compiler/tables/score_references/>, and live in-session from
> `describe_table("score_references.csv")`. This file keeps who decides which cell, what an edit moves,
> and the symptom when the table is wrong.

## In one paragraph

A raw score means little until it is placed on a scale. One row here is **one statistic a paper
published for a score in one reference population**: a mean, an SD, a quantile at a level. With these
a consumer can say where a genome's score sits among the people the paper measured. It never turns a
score into an absolute risk, and a distribution alone cannot lead a module: it accompanies a model in
`model_terms.csv` or a Catalog binding in `pgs.csv`.

**Since 0.16 the table also carries discrimination, which is not a distribution** (RM653). `statistic`
accepts `auc`: the area under the ROC curve for the cohort, a number in `[0, 1]` rather than in the
model's score units, saying how well the score separates two groups. **A consumer placing a person on
a distribution must skip it** — it describes the model, not a scale anyone sits on. An altered Catalog
score loses its published AUC along with its distribution.

## Identity card

| | |
|---|---|
| Model | `just_dna_format.scoring.ScoreReferenceRow` |
| One row is | one published statistic of one model in one ancestry and cohort, and for an `auc` one outcome class |
| Natural key | run `hints.key_fields("score_references.csv")` |
| Becomes | `score_references.parquet`, in authored order; `authored_score_references.parquet` when rows are withheld |
| Authored | yes; no drafter fills it |

## Who decides which cell

- **Every value is the paper's**, copied with its `pmid` or `doi`. Copy a population's statistics
  together (its mean with its SD, its quantiles as a set) so a consumer can place a complete score on
  that scale. Quantiles must rise or stay level as their levels rise.
- **`ancestry` and `cohort` say whose distribution it is.** A statistic from one population does not
  describe another; never fill a missing population from a neighbouring one. **Since 0.16 `ancestry`
  also takes `multi`**, for a cohort the paper pooled over several populations. Three cells now read
  differently and none of them matches a person's ancestry: `multi` is a stated pooling, empty is
  unstated, and empty **in a row written before 0.16 may also be a pooling** that had no other
  spelling. Say which in `cohort` where the paper does.
- **`phenotype` belongs to an `auc` and to nothing else** (0.16). On a `multinomial_logit` model it
  names the `meta.csv` outcome class the AUC compares against all the others, the reference class
  included; the model refuses it on any other statistic, and the compiler refuses a class that model
  never declared (`score_auc_phenotype_unmatched`) or a `phenotype` on an identity score's AUC
  (`score_identity_auc_phenotype`). It joins the natural key only when it is stated.
- **Nothing here is computed.** A reference computed from allele frequencies is a different thing
  (the compiler's analytic reference, a separate parquet), and neither kind gives an absolute risk.

## What an edit moves

- **An edit to a bound score's terms withholds these rows from consumers.** The paper's distribution
  describes the score it evaluated; once `model_terms.csv` alters that score, the compiler keeps the
  authored rows for reverse and warns `altered_score_reference_withheld`. That is the format being
  honest, not a fault to clear by deleting rows.
- A model with a placed X, Y or mitochondrial term: 0.12 has no sex and dosage coding to interpret its
  published distribution. Say so in the README rather than present it as calibrated.

## The symptom when the table lies

A distribution copied from the wrong population, or a quantile set missing its SD-bearing companion,
compiles and puts a genome on the wrong scale. Nothing downstream can tell; the citation is the check,
so read the table and the population the paper actually reports.
