# heritability.csv: how much of a trait a source says is inherited

> **Written 2026-12-30 against format, compiler and enricher 0.16.0** (`importlib.metadata`, this
> repo's venv). Every column, type, requirement and vocabulary is generated upstream at
> <https://just-dna.life/just-dna-compiler/tables/heritability/>, and live in a session from
> `describe_table("heritability.csv")` and `table_requirements("heritability.csv")`. This file keeps
> what a model cannot state: who decides which cell, what an edit moves, and the symptom when the
> table lies. Where the two disagree, the generated page and the tool are right and this file is the
> bug.

## What it is

One row is **one published estimate of how much of a trait is inherited, filed under one report
section** — or a statement that nobody has estimated it. It is a fact about a *population*, never
about a variant, a genome or a person: "twin studies put the heritability of this trait at 0.4 to
0.6" belongs here, and nothing in the row joins to a genotype.

It arrived in format 0.16 (upstream `RM648`) beside [`condition_facts.csv`](condition_facts.md), its
twin: the same preamble columns, the same `status` discipline, one about *inheritance* and the other
about *the condition itself*. Both exist so that the paragraph a report prints above its findings
carries a citation instead of a curator's memory.

**Neither table can form a module alone.** A module is still led by its annotation rows; these
describe a section of the report those rows feed. Each adds its own parquet and contributes to the
authored identity.

## When a module needs it

When the module's report would otherwise state a heritability figure in prose with nowhere to put its
citation, and when a reader would reasonably ask *how much of this is genetic at all?* A module whose
sections have no published estimate needs no rows, and a `status` row saying so is worth more than a
guessed number: the vocabulary carries `not_estimated` and `unknown` precisely so the absence can be
stated rather than implied.

## Identity card

| | |
|---|---|
| Model | `just_dna_format.trait_facts.HeritabilityRow` (its shared half is `_TraitFact`) |
| One row is | one source's heritability estimate, or stated absence, for one section and population |
| Natural key | run `hints.key_fields("heritability.csv")` |
| Becomes | `heritability.parquet` |
| Authored | yes; no drafter fills it |
| Lead table? | **no** — it describes a section of a module led by other rows |
| Compiler checks | `trait_category_unused` (the section-name check, shared with `condition_facts.csv`) |

## Who decides which cell

- **Every figure is the source's.** `low` and `high` are copied, never recomputed and never converted:
  a point estimate repeats the same share in both cells, a range gives both ends, and a limit (`bound`
  `at_least` / `at_most`) repeats the limit in both. The model refuses a bound that describes a range,
  and refuses `low > high`.
- **`category` is the report section as the annotation rows name it**, and it is the join. It is free
  text matched against the `category` of the module's own annotation rows, so a typo is not a
  validation error — it is a row that silently describes nothing. The compiler warns
  `trait_category_unused` and names the unmatched spellings; read that warning as a spelling check.
- **`status` carries the absences, and `estimated` is the only member that may carry a figure.** A
  measured zero is `estimated` with `0` in both cells. The other members distinguish *why* there is no
  number — nobody measured it, the question does not arise for this section, or the curator does not
  know; read them from `describe_table("heritability.csv")`, and pick the one the source supports
  rather than the first that fits. `withheld` is refused outright on this table: it means a source hid
  a small count, which a heritability share never is.
- **`kind` says which share was estimated**, and a figure cannot be written without it. Ask
  `describe_table("heritability.csv")` for the members. The distinction is not decoration: a twin
  study's estimate and a common-variant one for the same trait are both correct, differ by a long
  way, and are not comparable — a row that picks the wrong `kind` is a claim nobody published.
- **A figure needs a citation**: `pmid`, or `pmid` `NONE` with a `doi`. The model enforces it.
- **`population` is whom the source measured, in its own words.** Heritability is a property of a
  population in an environment, not of a trait: never carry one population's figure over to another,
  and never blend two sources' populations into one row.
- **`trait` empty means the section itself**; a named trait is the thing the source measured when it
  is narrower or broader than the section. `note` is where the curator qualifies the claim, `caption`
  the short label beside the figure.

## What an edit moves

- The table is authored, so every row joins the content signature and the artifact: adding, editing or
  removing one is a new version of the module, exactly like an edit to `variants.csv`.
- **Changing `category` moves the row between sections**, which is a report-level change no check can
  weigh for you. The only automatic signal is `trait_category_unused` when the new spelling matches
  nothing.
- A hand edit here is an authored cell like any other: log it with `record_override`.

## The symptom when the table lies

- **A wrong `kind` is invisible.** Every gate passes; the report prints a twin-study figure labelled as
  a common-variant one, and a reader concludes the opposite about what genotyping can tell them. The
  citation is the only check — read the paper's own words for which share it estimated.
- **A right figure under a misspelled `category` prints nowhere**, and the module still compiles. The
  warning is the signal; do not filter it.
- **A population carried across** reads as a fact about the reader. Nothing downstream can tell that
  the figure was measured in a different cohort than the section implies.

## Ask the live schema

```
describe_table("heritability.csv")        # every column, its type, its vocabulary
table_requirements("heritability.csv")    # what is required, and what pairs with what
hints.key_fields("heritability.csv")      # the natural key
```
