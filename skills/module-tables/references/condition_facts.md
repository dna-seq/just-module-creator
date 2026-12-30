# condition_facts.csv: published figures about the condition itself

> **Written 2026-12-30 against format, compiler and enricher 0.16.0** (`importlib.metadata`, this
> repo's venv). Every column, type, requirement and vocabulary is generated upstream at
> <https://just-dna.life/just-dna-compiler/tables/condition_facts/>, and live in a session from
> `describe_table("condition_facts.csv")` and `table_requirements("condition_facts.csv")`. This file
> keeps what a model cannot state: who decides which cell, what an edit moves, and the symptom when
> the table lies. Where the two disagree, the generated page and the tool are right and this file is
> the bug.

## What it is

One row is **one published figure about a condition, filed under one report section**: how common it
is, or at what age it appears. It describes a *population*, never a variant and never the person
reading the report — "about 1 in 200 people of European ancestry have this" or "the median age at
diagnosis is 52". It arrived in format 0.16 (upstream `RM648`, `RM763`, extended by `RM773`) beside
[`heritability.csv`](heritability.md), with which it shares its preamble columns and its `status`
discipline.

**It cannot form a module alone**, and it adds its own parquet and joins the authored identity.

## When a module needs it

When the report's section would otherwise assert a prevalence or an age in prose with no citation.
The commonest real use is the sentence a reader needs in order to read a risk at all: a doubled risk
of something that affects one person in fifty thousand is a different fact from a doubled risk of
something that affects one in twenty, and the module should carry the baseline rather than leave the
reader to supply it.

## Identity card

| | |
|---|---|
| Model | `just_dna_format.trait_facts.ConditionFactRow` (its shared half is `_TraitFact`) |
| One row is | one source's figure, or stated absence, for one section, population, kind and stratum |
| Natural key | run `hints.key_fields("condition_facts.csv")` — it is long, and every axis in it is there because two real rows would otherwise collide |
| Becomes | `condition_facts.parquet` |
| Authored | yes; no drafter fills it |
| Lead table? | **no** |
| Compiler checks | `condition_source_missing` (**error**), `condition_source_terms_unknown` (warning), `trait_category_unused` (warning) |

## Who decides which cell

- **`kind` says what was counted, and the distinctions are the point.** `prevalence` is a count at one
  moment, `period_prevalence` over a stated window, `ever_had` over a lifetime, `cumulative_incidence`
  the share who come to have it. The three age kinds are separate facts a source records separately:
  `age_at_onset` (when it began), `age_at_diagnosis` (when it was named) and `age_at_first_record`
  (when a database first saw it). **Neither age reading can be inferred from the other** — a row states
  which one the source published. Read the live vocabulary rather than this sentence.
- **`statistic` goes with an age kind and with nothing else.** An age is a `mean` or a `median`; a
  prevalence is neither. It is required once an age row has a `value` and optional without one: two
  printed ends have no middle to name (RM775). Copy the one the paper names, since the two differ
  wherever a distribution is skewed, as most ages at diagnosis are.
- **The unit is the source's and nothing converts it.** `unit` is `years` for an age — required there,
  and refused everywhere else — and otherwise `percent`, `per_1000`, `per_10000` or `per_100000`. The
  model refuses a value above the scale's full share.
- **Two ends and a middle go together, or not at all.** `value_low`, `value_high` and `interval` are
  stated as a set; `interval` says what the two ends mean — a confidence interval, the middle half of
  a distribution, or a range the source simply printed, each with its own member in the live
  vocabulary (`describe_table("condition_facts.csv")`). **A `reported_range` may have no `value`**: a source that prints two ends and no
  middle is reporting a range, and inventing a midpoint would be writing a number nobody published. A
  consumer draws both ends. Any other interval needs its central value.
- **`status` governs whether a figure may be present at all**, as on the twin table: `estimated` for a
  reported figure including a measured zero, otherwise the reason for its absence. Here `withheld` is
  legitimate — it is what a source says when it suppresses a small count, so the row must say which
  source did, by `source` or by citation (RM777).
- **A figure needs provenance: a `source`, or a citation.** `source` names a dataset in
  `licensing.csv`; `pmid`/`doi` cite a paper. The compiler refuses `condition_source_missing` when a
  named `source` has no `annotation`-layer row in the licence table, because **only annotation terms
  govern the sale of authored content** — a declaration covering a different use of the same source
  cannot cover this figure. `dataset` names the release, `endpoint` the source's own code for what was
  counted.
- **`trait_match` is required whenever `trait` is set**, and it is a judgement: `same`, `broader`,
  `narrower` or `close` says how the source's condition compares with the section's. A registry-wide
  figure for "all dementias" under a section about one subtype is `broader`, and saying so is what
  stops a reader reading it as the subtype's own rate. Without a `trait`, only `same` may stand: any
  other answer has nothing to compare with the section, and is refused (RM777).
- **`sex`, `age_min` and `age_max` are the stratum**, all in the key. A figure not split by sex leaves
  `sex` empty; an open-ended band leaves its bound empty.
- **`category` is the report section**, matched against the module's annotation rows exactly as on the
  twin table, with the same `trait_category_unused` warning when it matches nothing.

## What an edit moves

- Authored, so every edit is a new version of the module, and the long natural key means that changing
  a stratum cell (`sex`, an age bound, `dataset`) **creates a different row** rather than correcting
  one. Removing the old spelling is part of the edit.
- Changing or adding a `source` pulls in the licence table: expect `condition_source_missing` until the
  `annotation` row exists, and `condition_source_terms_unknown` while its `commercial_use` is unstated.
  The second is a warning, and it is the one to clear before distributing.
- Log a hand edit with `record_override`, as for any authored cell.

## The symptom when the table lies

- **An unstated `trait_match` is the dangerous one**, and the model catches only its absence beside a
  `trait`, never a wrong value. `broader` recorded as `same` turns another condition's rate into this
  one's, compiles green, and reads to a lay reader as a fact about them.
- **A converted unit is silent.** Nothing recomputes the figure, so a percent written into a
  `per_1000` row is simply wrong by a factor of ten and every gate passes. Copy the source's own scale.
- **An age kind swapped for its neighbour** shifts a figure by years in the direction nobody can
  detect: onset precedes diagnosis, which precedes a first record.
- `condition_source_terms_unknown` left standing means the module may not be distributable on the
  terms it claims. It is a warning precisely because only a human can settle it.

## Ask the live schema

```
describe_table("condition_facts.csv")        # every column, its type, its vocabulary
table_requirements("condition_facts.csv")    # what is required, and what pairs with what
hints.key_fields("condition_facts.csv")      # the natural key, in full
```
