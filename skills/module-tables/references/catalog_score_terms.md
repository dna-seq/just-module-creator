# catalog_score_terms.csv — a bound PGS Catalog score's terms, as the Catalog publishes them

> **Written 2026-12-21 against format 0.12.0 / compiler 0.12.0 / enricher 0.12.0, read from the
> installed code.** The table landed in format 0.12 (upstream `RM542`, C2). Anchor on symbol names:
> `pgs.CatalogScoreTermRow`, `pgs.scoring_digest`, `catalog_terms.prepare_catalog_terms` and
> `commit_catalog_terms` in the enricher. Never on `file:line`.
>
> **Columns, types and requiredness are generated upstream**, at
> <https://just-dna.life/just-dna-compiler/tables/catalog_score_terms/>, and live in-session from
> `describe_machine_table("catalog_score_terms.csv")`. This file keeps who decides which cell, what a
> re-run moves, and the symptom when the table is wrong.

## In one paragraph

When `pgs.csv` binds a local `model` to a PGS Catalog score, the module needs that score's terms. This
table is the Catalog's harmonized scoring file for the module's assembly, written whole by
`enrich_module`: one row is **one counted allele at one placed locus of one Catalog score**, zero
weights included. It is the base; corrections go in `model_terms.csv`, never here.

## Identity card

| | |
|---|---|
| Model | `just_dna_format.pgs.CatalogScoreTermRow` |
| One row is | one counted allele at one locus of one bound score, on one build |
| Natural key | run `hints.key_fields("catalog_score_terms.csv")` |
| Becomes | `catalog_score_terms.parquet` |
| Machine-produced | yes; `enrich_module` (upstream's `enrich`) fetches it online, only for bound scores |
| Fact signature | `integrity.catalog_score_term_signature` over `CATALOG_SCORE_TERM_FACT_FIELDS` |
| Compiler cross-check | `scoring_digest` (`jdf1`) recomputed over the base, compared with `pgs.csv`'s pin |

## Who decides which cell

- **The Catalog fills every cell.** Two distinct counted alleles at one locus are two contributions to
  the sum; the same allele twice refuses the score. Nothing here is the author's to edit.
- **The author decides the binding and the pin, on `pgs.csv`**: which score, which `model` handle, and
  `scoring_digest`. The compiler's `scoring_digest_unpinned` warning prints the value to pin, and the
  pin says only that the terms have not changed since: review the table before pinning it, since a
  match never says the terms are right.
- **The licence position is the author's.** A run that fetches the file writes the score's licence row
  with `enrich_module`'s `use`, asked whenever a score is bound (the Catalog publishes `license` per score
  and it varies). `unstated` is a position too.

## What a re-run moves

- An online `enrich_module` keeps a score's rows when they are on the module's build and fetches them
  when they are absent or on another build. `catalog_scores` in its answer says per score: `verified`
  (the terms read, stored or fetched, hash to the pin), `mismatch` (they do not; strict refuses), or
  `unverifiable` with the reason (offline, no pin, the Catalog unreachable). Unverifiable is never a
  pass. **A plain re-run does not ask the Catalog again for terms already stored on the module's
  build**: a verdict on stored rows says the table is unchanged since pinned, not that the Catalog
  still serves it. To ask again, `refresh_sidecar(sidecar="catalog_score_terms.csv", use=...)`
  captures the table, re-fetches every bound score and reads `signature_moved`; a score the Catalog
  did not serve puts the captured bytes back rather than reading as withdrawn.
- Offline, nothing is fetched and the stored rows stand.
- **No snapshot lane holds a Catalog score** (0.12, upstream's open RM551): the first online run that
  needs a score's terms fetches them live from the Catalog, and **there is no way to bind a scoring file
  already on disk** (RM552). An author offline from the start cannot get these rows; the stored table is
  the only copy a module carries.

## The symptom when the table lies

- **`catalog_terms_missing`** ("needs catalog_score_terms.csv rows") from validate or compile: the
  binding exists and `enrich_module` has not run online. Run it, then validate again; the checks on a
  score's own terms and its pin run only once the rows are there.
- **`scoring_digest_unpinned`** or **`scoring_digest_mismatch`**: no pin, or the base differs from the
  pinned one. A mismatch means the table changed since pinning (a fetch, a hand edit) or the pin was
  for another score; decide which before re-pinning.
