# `test_dbsnp_withdrawn`: an rsID dbSNP withdrew, under just-dna 0.11

A reference example from the tester seat's probe on 2026-12-10 of the lead's branch `adopt-0.11` (09d7de6, just-dna
0.11.0, not released), driven over stdio against that worktree's server. It is a probe, not a catalog candidate: no
studies, so even a clean compile stops on the missing `studies.csv`. The name is `test_`-prefixed for that reason.

## The rows

| row | authored as | why |
|---|---|---|
| rs2152382691 | rsID alone | upstream's known case: dbSNP lists it as unsupported (every observation behind it lost) |
| rs332 | rsID alone, `C/CTTT` | the control: dbSNP merged it into rs121909001 (CFTR, `7:117559592 CTTT>C`) |

## What held (0.11 as the lead expected)

- `enrich_module(offline=true)` places rs2152382691 from the `dbsnp_history` lane at `6:56464724 C>A`, with
  `authority=dbsnp`, `rsid_status=withdrawn`, `source_release=dbsnp_157`, and writes a `dbsnp` row into
  `licensing.csv`. rs332 keeps its spelling, `rsid_current=rs121909001`, `rsid_status=merged`.
- `validate_module(strict=false)` and `compile_module` in both modes refuse with upstream's sentence: *"dbSNP has
  WITHDRAWN rs2152382691 … Remove the row or re-key it onto a coordinate; this refuses in best_effort too"*.
- The skills' remedy (`resolution.md` point 5, `SYMPTOMS.md`): the row re-keyed as `6,56464724,C,A` with no rsID,
  logged with `record_override(field="rsid", source_value="rs2152382691")`, re-enriched from scratch: the refusal
  is gone and the compile's one error left is the missing `studies.csv`.
- An authoring slip was caught: rs332 first authored `A/G` came back unresolved, with
  `allele_mismatches: ["rs332 A/G: cache gave 7:117559592 CTTT>C"]`.

## What it found (F190, in `docs/dogfooding.md`)

`enrich_module`'s answer says `success: true`, `resolved: 2`, and no word that one row is withdrawn and will refuse
the compile in both modes: upstream's *"dbSNP history: dbSNP classifies as unsupported (1 rsID(s): rs2152382691)"*
reaches only the server's stderr. Its `stale_rsids`, described as *"rsIDs that were merged or withdrawn"*, is `[]`
with one of each.

## Reproduce

Copy this directory; `enrich_module(spec_dir=COPY, offline=true)` with the `dbsnp_history` lane provisioned
(`provision_caches(lanes=["dbsnp_history"])`), then `compile_module(strict=false)`.
