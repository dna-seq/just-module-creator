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

## Online (F191, upstream S186 / RM515)

Rerun 2026-12-10 on `adopt-0.11` 6f939a5 with `enrich_module(offline=false)`: the answer is `success: true`,
`resolved: 2`, no warning, `sources: ["ensembl-rest"]`, and `resolution.csv` holds

    rs2152382691,…,6,56464724,C,A,GRCh38,…,ensembl-rest,ensembl,resolved,,,live,…,ensembl_116,

`compile_module(strict=false)` then reports one error, the missing `studies.csv`. The withdrawn refusal of the
offline run does not appear: eutils serves the id with an empty placement and the enricher's currency check reads
it as live. rs332 comes back `merged` into rs121909001 on both paths.

## Reproduce

Copy this directory; `enrich_module(spec_dir=COPY, offline=true)` with the `dbsnp_history` lane provisioned
(`provision_caches(lanes=["dbsnp_history"])`), then `compile_module(strict=false)`.

## Recheck on 0.48.33 (2026-12-14, installed copy, host MCP, unattended)

Released with just-dna 0.11.0. `enrich_module(offline=true)` on a fresh copy (`data/interim/r44_withdrawn`), the
`dbsnp_history` lane already provisioned: still `success: true`, `resolved: 2`, and `warnings` now ends *"1 rsID(s)
dbSNP withdrew (rsid_status=withdrawn in resolution.csv): rs2152382691 at 6:56464724 C>A. validate_module and
compile_module refuse such a row in best_effort as well as strict. The remedy is the module's: drop the rsID and keep
the coordinates, through a logged edit (module-curate; resolution.md point 5)."* `stale_rsids` is still `[]`, and its
description on the installed copy now says the identifier check fills it, an offline run leaves it empty, and the
history lane's verdicts sit in `rsid_status`. **F190 holds fixed.** Not re-run: the compile's refusal (unchanged
upstream behaviour) and the online path (F191, upstream's).

## Under 0.12 (2026-12-21, compiler and enricher 0.12.0)

Run through upstream's CLIs, not this plugin's tools: `just-dna-enricher enrich --offline` places rs2152382691 the
same way and prints `rsid_retracted_but_placed`. `just-dna-compiler compile` with and without `--strict` no longer
refuses it: the warning *"dbSNP retracted rs2152382691 (fetched_at unknown,
dbsnp_history_release dbsnp_157). The compile used the archived dbSNP placement."* is all it says of the row
(upstream RM546; the one error left is the missing `studies.csv`). That an unplaced withdrawal still refuses in both
modes is upstream's word (RM546's changelog entry), not measured here.

## Recheck on 0.48.52 (2026-12-23 16:10-16:18Z, installed copy, host MCP, unattended) — F191 is gone

Released with just-dna 0.12.3. Two fresh copies of this directory (`data/interim/r89_f191_on`, `r89_f191_off`),
one `enrich_module` each, then `compile_module(strict=false)` on both.

| | `rsid_status` in resolution.csv | `authority` | compile |
|---|---|---|---|
| `offline=false` | `withdrawn` | `ensembl` | warns *"dbSNP retracted rs2152382691 (fetched_at 2026-12-23, dbsnp_history_release dbsnp_157). The compile used Ensembl's placement."* |
| `offline=true` | `withdrawn` | `dbsnp` | warns the same, *"(fetched_at unknown …). The compile used the archived dbSNP placement."* |

Both place it at `6:56464724 C>A`; the one error on each is the probe's missing `studies.csv`. So the two paths no
longer disagree, which is what **F191** was: the online run used to write `rsid_status=live` and say nothing.
`lookup_variant(rsid="rs2152382691")` agrees with them now — `rsid_state: "withdrawn"`, `rsid_live_asked: true`,
`rsid_warning_code: "rsid_retracted_but_placed"`, `rsid_source_release: "dbsnp_157"`, and `checked` names
`dbsnp_history`, the lane the lookup did not consult when F191 was filed.

**A second change, in the opposite direction, recorded rather than filed:** under 0.11 both validate and compile
**refused** this row (*"dbSNP has WITHDRAWN rs2152382691 … this refuses in best_effort too"*, the sentence this
README's 0.11 section quotes). Under 0.12.3 neither refuses: the compile warns `rsid_retracted_but_placed` and ships
the archived placement, and `enrich_module`'s own warning says so and leaves the call to the pilot. A module
carrying a retracted rsID therefore compiles today where it did not in December.
