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

## Recheck on 0.48.52 (2026-12-23 16:10-16:30Z, installed copy, unattended) — F191 is gone where the lane is held

Released with just-dna 0.12.3. Two fresh copies of this directory (`data/interim/r89_f191_on`, `r89_f191_off`),
one `enrich_module` each, then `compile_module(strict=false)` on both.

| | `rsid_status` in resolution.csv | `authority` | compile |
|---|---|---|---|
| `offline=false` | `withdrawn` | `ensembl` | warns *"dbSNP retracted rs2152382691 (fetched_at 2026-12-23, dbsnp_history_release dbsnp_157). The compile used Ensembl's placement."* |
| `offline=true` | `withdrawn` | `dbsnp` | warns the same, *"(fetched_at unknown …). The compile used the archived dbSNP placement."* |

Both place it at `6:56464724 C>A`; the one error on each is the probe's missing `studies.csv`. Both compiles answer the same way under `strict=true`. So the two paths no
longer disagree, which is what **F191** was: the online run used to write `rsid_status=live` and say nothing.
`lookup_variant(rsid="rs2152382691")` agrees with them now — `rsid_state: "withdrawn"`, `rsid_live_asked: true`,
`rsid_warning_code: "rsid_retracted_but_placed"`, `rsid_source_release: "dbsnp_157"`, and `checked` names
`dbsnp_history`, the lane the lookup did not consult when F191 was filed.

**A second change, in the opposite direction, recorded rather than filed:** under 0.11 both validate and compile
**refused** this row (*"dbSNP has WITHDRAWN rs2152382691 … this refuses in best_effort too"*, the sentence this
README's 0.11 section quotes). Under 0.12.3 neither refuses: the compile warns `rsid_retracted_but_placed` and ships
the archived placement, and `enrich_module`'s own warning says so and leaves the call to the pilot. A module
carrying a retracted rsID therefore compiles today where it did not in December.

### Without the `dbsnp_history` lane, F191 survives — and the pass is the quiet one

A machine holding every lane is not the state an author starts in, and the fix above reads the lane. Same installed
copy, a server of my own over stdio with `JUST_DNA_DBSNP_HISTORY_CACHE` at an empty directory; `registry_caches`
first, to see `dbsnp_history` `local: false` and 18 lanes rather than 19. A third copy, `data/interim/r89_f191_nolane`:

| call | answer |
|---|---|
| `lookup_variant(rsid="rs2152382691")` | `rsid_state: "live"`, `rsid_warning_code: "rsid_served_without_placement"`, `rsid_source_release: null`, `checked` without `dbsnp_history`, and the warning *"dbSNP serves the rsID without a placement. It may be current but placed on no GRCh38 contig or unsupported. There is no readable dbsnp_history lane. Install it with `cache pull --only dbsnp_history`."* |
| `enrich_module(offline=false)` | `resolution.csv` gets `rsid_status=live`, `authority=ensembl`. **No warning about the rsID at all**, and `stale_rsids` names only the rs332 control |
| `compile_module(strict=false)` | the row ships; no `rsid_retracted_but_placed`, no mention. The one error is the missing `studies.csv` |

So the lookup now names the gap and its remedy, and the pass that writes the cell says nothing — the reverse of what
an author needs, since the lookup is advisory and `resolution.csv` is what compiles. `rsid_state` also reads `live`
in the same answer that says the tool cannot tell; `null` is the shape that reading takes on the registry route.

### F315: the compile points at a `detail` that is null

The same three runs write `verification.json` with a `rsid_currency` record of `subjects: 2, findings: 2` — the two
rows of this probe — and `detail: null`, online, with the lane and without it. `compile_module` reports it as
*"verification.json records 2 finding(s) across 1 check(s): rsid_currency (2 of 2) … Read the record's `detail` for
which rows"*. The control is the same file: `clinical_significance` names rs2152382691 in its detail, and this very
check's **offline** record carries one (*"the live dbSNP currency check requires a connection"*, `skipped: "offline"`,
0 findings). Filed as **F315**; the record is the enricher's and the sentence the compiler's
(`compiler/manifest.py`).

## Recheck on 0.48.54 (2026-12-23 20:35-20:45Z) — F191 is fixed where it was still alive

The 0.48.52 recheck earlier the same day found F191 gone only where this machine holds the `dbsnp_history` lane,
and alive without it. 0.48.54 was rechecked in that second state, the one that failed: a fresh copy of this
directory, `JUST_DNA_DBSNP_HISTORY_CACHE` pointed at an empty directory, and `registry_caches(target="test")` run
in the same server process to confirm `dbsnp_history local: false` before anything else.

| call | 0.48.52, lane absent | 0.48.54, lane absent |
|---|---|---|
| `lookup_variant` | `live`, `rsid_warning_code: rsid_served_without_placement` | unchanged |
| `enrich_module(offline=false)` | no warning at all; `stale_rsids` named only rs332 | warns, naming rs2152382691, upstream's sentence and its `cache pull --only dbsnp_history` repair line |
| `registry_check` (polygon 0.42) | not run | `non_blocking`: rs2152382691 (withdrawn), dbSNP retracted it, `dbsnp_history_release dbsnp_157` |

The registry's row is also the lane-held control for the same warning: the instance holds `dbsnp_history`, so
its sentence reads *"(withdrawn): dbSNP retracted rs2152382691"* where this machine, without the lane, reads
*"(live): dbSNP serves the rsID without a placement"*. Same rsID, same evening, two states of the same check.

The warning's own words: *"1 rsID(s) drew a currency warning that does not refuse (`rsid_warnings`;
verification.json's rsid_currency record holds the same): rs2152382691 (live): dbSNP serves the rsID without a
placement. It may be current but placed on no GRCh38 contig or unsupported. There is no readable dbsnp_history
lane. Install it with `cache pull --only dbsnp_history`."*

F315 is unaffected and still open: the `rsid_currency` record this warning points at still carries `detail: null`
on what we install (upstream's fix is enricher 0.13.1, S256/RM662, not in our lock).

## Recheck on 0.48.60 (2026-12-24 11:42-12:00Z): F315 is fixed, measured against 0.48.59 and in both lane states

The online re-run F315 was waiting for. Fresh copies of this directory, `enrich_module(offline=false)` through
each installed copy's own stdio server, the `ensembl_variations`, `dbsnp_history` and `clinvar` lanes pointed at
the real cache read-only (`JUST_DNA_*_CACHE`) with `JUST_DNA_PIPELINES_CACHE_DIR` on a scratch path. Nothing in
`/just-dna-cache` was newer afterwards. Both answers and both `verification.json` record sets are in
`f315_0_48_60.json`.

| `rsid_currency` record | 0.48.59 (enricher 0.13.0) | 0.48.60 (enricher 0.13.1) |
|---|---|---|
| `subjects` / `findings` | 2 / 2 | 2 / 2 |
| `detail` | `null` | **`"1 merged: rs332 → rs121909001; 1 withdrawn: rs2152382691"`** |

**And with the `dbsnp_history` lane absent**, which is the state F315 said mattered most, because there the
count was the only trace in the compile that anything was wrong with an rsID. Re-run 12:00Z on 0.48.60 with
`JUST_DNA_DBSNP_HISTORY_CACHE` on an empty directory, Ensembl and ClinVar still on the real lanes:

> `detail: "1 merged: rs332 → rs121909001; 1 rsid_served_without_placement: rs2152382691"`

The detail names the verdict that lane state actually produced — `withdrawn` where the lane answers,
`rsid_served_without_placement` where it does not — so the two runs are told apart from the record alone, which
is more than the finding asked for.

Both rows are named, and each is named with what happened to it. The compile's *"Read the record's `detail` for
which rows"* now has something to read, so **F315's symptom is gone on what we install** (upstream's S256 /
RM662, released as 0.13.1). Same machine, same two rows, same hour: the only thing that moved is the enricher.

**Seen, not filed.** The record's own `release` is `null` on both copies, while the same run's warning names the
snapshot that answered (*"dbSNP retracted rs2152382691 (fetched_at 2026-12-24, dbsnp_history_release
dbsnp_157)"*). Eight of the nine records in this file leave `release` null and only `clinical_significance`
fills it (`clinvar_2026-12-08`), so the field is not generally filled, and this check mixes a live dbSNP answer
with a lane verdict — what upstream means by one release string there is not something this probe can state. It
is written down here so the next reader does not have to re-measure it.

**S256's other half is still not tested, and the first attempt at it could not have failed.** The release also
claims the `variant_impact` record names its rows. That record is `variant_impact_agreement`, written by
`check_variant_impact` on any module — not by `enrich_module`, which is why this file holds none. Run on
2026-12-24 20:26Z against the real `alphagenome_avi` lane (2026-08-27) over a copy of `assets/fto_bmi`, offline
and then with `threshold=3.0`: both write the record with `findings: 0, detail: null`.

That is **not** evidence either way. Every finding kind the detail would group (`ref_mismatch`, `not_scored`,
`refused`) is raised inside the Atlas refinement, and the threshold run reported `straddling: []`, so no request
was made. Reaching the claim needs a row whose score interval spans the threshold *and* an Atlas key. Recorded
as unreachable from here rather than as a pass.

What the two runs do show is the tri-state holding: rs1421085 lands in `decided` **and** in `unanswered`
(`unplaced`, *"Genotype names no placed ALT"*), the step says so outright and adds *"None of these is a low
score"*, and `decided` carries two entries for one subject with the step explaining that it counts once.
