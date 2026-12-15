# `check_literature_coverage` leaves a coordinate-authored locus out of its own denominator

A reference example from the tester seat, 2026-12-15 01:47-01:51Z (the `checked_at` of the records written), plugin
0.48.34 (just-dna-enricher 0.11.0), installed copy, host MCP, unattended. It found **F234** (`docs/dogfooding.md`).

The module is the committed HFE reference example, `assets/reference_examples/hfe_hemochromatosis`, so nothing is
copied here. The probe copies are `data/interim/r57_litcov`, `r57_litcov_off` and `r57_litcov_draft` (a copy of the
0.48.34 ClinVar draft `r56_hfe_draft`). Each copy has a sha256 list beside it, taken before the first call.

## The module's loci

`variants.csv` has 13 rows: 11 authored by rsID (10 distinct rsIDs; rs1800562 appears twice, A/A and A/G), and 2
authored by coordinate, 6:26091590 G>A and G>T. `resolution.csv` resolves both of the coordinate rows to
**rs773443949**, `status=resolved`. That makes 11 loci.

## Calls, in order

| copy | call | answer |
|---|---|---|
| `r57_litcov` | `check_literature_coverage(detail=true)` | `total_loci: 10`, `answered: 10`, tiers allele 4 / position 3 / absent 3, `position_only_residue` 381, `tables_read` [studies, variants, resolution]; `next_step` "10 of 10 loci were answered"; rs773443949 is in no list |
| `r57_litcov` | the record in `verification.json` | `check: literature_coverage`, `subjects: 10`, `findings: 3`, `skipped: null`, producer just-dna-enricher 0.11.0; only `verification.json` changed (sha256 diff) |
| `r57_litcov_off` | `offline=true` on a fresh copy | `answered: 0`, tiers unchecked 10; record `subjects: 0`, `skipped: "offline"` (holds) |
| `r57_litcov` | `offline=true` over the online record | the online record is unchanged, `checked_at` still 01:47:48Z (holds) |
| `r57_litcov_draft` | `check_literature_coverage` on the unfilled draft | `variants.csv` in `tables_not_read` (`<<REPLACE>>`); `total_loci: 8`, `answered: 8`, "8 of 8 loci were answered"; record `subjects: 8`, `skipped: null` |
| — | `literature_search(rsid=rs773443949)` | no paper in crossref, europepmc, openalex, preprints or pubmed; semanticscholar rate-limited (HTTP 429), so unchecked |

## Where the locus drops out

Upstream's `just_dna_enricher.litvar.module_loci` builds the roster from the rsID-bearing authored tables. It reads
`resolution.csv` only for loci already in that roster: "A resolution row for a subject no authored table names is a
coordinate-keyed row; this pass is keyed on rsIDs, so it has nothing to add there." This row carries an rsID. The
report (`LiteratureCoverageReport`) has no count of the loci it did not ask. Our `check_literature_coverage` then
reports `len(report.loci)` as `total_loci` and writes "N of N loci were answered".

## What it broke on the old behaviour

The tool's own instruction, "Read `answered` as the denominator: `total_loci - answered` were never established
either way", reads 0 on this module, while one locus was never asked. The published record then says 10 subjects
and nothing skipped. A fix is checked here: the answer either asks rs773443949 or counts it as not asked, and
`next_step` and the record say the same.
