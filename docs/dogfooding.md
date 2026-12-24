# Dogfooding — open findings

Open quirks, bugs and UX gaps found by **using the shipped surface for real
work**, not by testing it. Read before touching the tool surface.

Findings carry stable `F#` IDs and **move** between files rather than being
duplicated: resolved here → [previous_issues.md](previous_issues.md); blocked on
an upstream change → [just-dna-format-pending-fixes.md](just-dna-format-pending-fixes.md).
One legitimately appears in two files when we have mitigated it and upstream
still owes the fix.

Layer 1 (the suite) proves the code does what it was told. This asks whether it
is usable, and what is missing.

---

## F327 — `check_variant_impact`'s `threshold` names a straddle an author has no way to aim at, and the run that could not ask reads as "offline" when it was online

**Found:** 2026-12-24 22:39-22:50Z, tester, plugin 0.48.60 (installed copy), AVI snapshot 2026-08-27, no Atlas
key · **Severity:** medium (the Atlas leg is the documented half of the tool, and on round thresholds it never
fires; the author is told `decided` either way) · **Status:** open, ours. Asset `assets/avi_knot_straddle`,
answers in `answers_0_48_60.json`.

**One — the threshold cannot be aimed from our surface.** The docstring says *"With a PHRED `threshold`, only
the variants whose score interval spans it are asked of the AlphaGenome Atlas"*. On this snapshot
`avi_knots.parquet` holds 41,474 knots, of which **2,001** have `phred_lo < phred_hi`; the widest of those
intervals is about **0.0007** PHRED. Every other knot is a point, and a point spans nothing. Measured beside
it: thresholds 1, 5, 10, 20 and 30 on `assets/longevity_2026` (19 rows, 16 scored alleles) each answered
`straddling: []`, so no request was ever put and the report said `decided` without saying the threshold could
not have straddled anything. The threshold that does straddle (2.8016, inside the knot at `raw_score_e5 -230`,
PHRED 2.80137-2.80194) was found by reading the snapshot's parquet **outside the tool**: `VariantImpactReport`
returns no score, no knot and no interval, so nothing on the surface leads an author to a number that works.
What would close it: say in the report (or in `next_step`) that the threshold given lies in no knot's
interval, and give the author a way to see a row's interval.

**Two — the skip key says `offline` on a run that was not.** With the straddling row, `offline: true` and
`offline` unset-with-no-key differ in our answer (`unanswered_by_reason` `{"offline": 1}` against
`{"no_client": 1}`) and in the record's `detail`, but both write `skipped: "offline"` into `verification.json`,
and our `next_step` ends *"Recorded as skipped (`offline`)"* on both. The typed key is upstream's deliberate
choice (`just_dna_enricher/alphagenome_check.py`, the comment citing RM242); the sentence that repeats it
without the discriminator our own field carries is ours. The upstream half is a question for the liaison, not
an F#.

**Not a finding, and measured here:** S256's `variant_impact` half. With a straddling row both arms write a
`detail` naming the count, the threshold and the reason, which is RM662 in enricher 0.13.1 working — and it
could have failed, since before 0.13.1 that `detail` was null. The morning's note that the half was
unreachable was true of the inputs we had, not of the fix.

---

## F326 — `remote_derive`'s plan tells an author to run an interval the same instance has just said it will refuse, and the refusal then sends them to a tool that answers green

**Found:** 2026-12-24 20:29-20:40Z, tester, plugin 0.48.60, installed copy, polygon (registry 0.43.6, alphagenome
leg open) · **Severity:** medium (the plan is the call an author makes *in order to decide*, and following its
step costs a refused round trip and then a wrong diagnosis) · **Status:** open, ours — both sentences are
`tools/proxy.py::remote_derive`'s. Asset `assets/remote_derive_plan_only` (its 0.48.60 section), answers in
`answers_0_48_60.json`.

The polygon scores at most 20,000 bp per request, and says so in the plan. Measured at the boundary, both ends
counted: 53767000-53786999 (20,000 bp) plans clean, 53767000-53787000 (20,001 bp) plans with the cap named.

**One.** For any `planned` entry our step appends the same closing sentence, so at 20,001 bp the author reads:

> `alphagenome expression` was planned, not run: 20,001 bp is 60,003 variants, about 55 s of Atlas time; nothing
> was asked. **This server scores at most 20,000 bp per request, so split it. Drop `plan_only` to score the
> interval.**

The instance says split; our next sentence says run it. Run it is what the author does, and the run is refused:
`HTTP 422: expression_interval_too_large` — *"20,001 bp, both ends counted; this server scores at most 20,000 bp
per request … Split the interval, or run just-dna-enricher's `alphagenome expression` on your own key."*
**The local tool is the control**: `enrich_expression_effects(dry_run=true)` over an interval past `max_rows`
says *"Narrow the interval or set min_score first"* **before** *"Drop dry_run to run it"*, so the shape exists
on our side already.

**Two.** The refusal our tool wraps that 422 in reads:

> A 422 means the spec did not validate there; this route's contract is to produce, so it refuses rather than
> returning an empty archive, and `registry_validate` is the tool that reports instead.

`registry_validate` on that same directory, same target, same minute: **`valid: true`, `errors: []`**. Nothing
is wrong with the spec — the 422 is about an argument of the call. So the author is told their module failed
validation, sent to a tool, and told it is fine. F144 fixed the sibling case (a 409 is the instance's, and its
note replaces this advice); a 422 that is not about the spec has no such note.

Both sentences are unconditional appends. The plan's own detail carries the discriminator in the instance's
words, and the 422's `error` key (`expression_interval_too_large`) carries it in a machine-readable one.

## F325 — F324's narrower guard: a `logs/authoring.log` that is not valid UTF-8 now raises out of `draft_from_cpic`, after the draft is written

**Found:** 2026-12-24 11:27-11:28Z, tester, plugin 0.48.60 (format/compiler/enricher 0.13.1), installed copy ·
**Severity:** low (the input is unusual, and the draft on disk is correct) · **Status:** open, ours — the
guard is `tools/passes.py::_trace_dropped`, the read is `tools/cpic_trace.py::log_dropped`. Asset
`assets/cpic_dropped_positions` (its 0.48.60 section), answers in `draft_from_cpic_0_48_60.json`.

0.48.59 wrapped the whole trace in `except (OSError, ValueError)`. The F324 fix moved the log write into a `try`
of its own that catches **`OSError` alone**. `log_dropped` dedups by reading the existing log with
`read_text(encoding="utf-8")`, so a log holding one non-UTF-8 byte raises `UnicodeDecodeError` — a `ValueError`
— which nothing catches any more. Same gene, same injected log, a fresh directory each:

| | 0.48.59 | 0.48.60 |
|---|---|---|
| the call | answers | raises `Error calling tool 'draft_from_cpic': 'utf-8' codec can't decode byte 0xff in position 33: invalid start byte` |
| `dropped_positions` | `null`, with *"the draft stands, but the positions it left out could not be traced"* | no answer at all |
| on disk | `haplotypes.csv`, `allele_function.csv`, `diplotypes.csv`, `draft_rows.csv`, `licensing.csv` | the same five files, written and unreported |

So the tool errors **after** it has written five files, and the message names neither the file that could not be
decoded, nor the gene, nor the fact that the draft stands. 0.48.59's answer was itself wrong about why
(that is what F324 was), but it was an answer.

The docstring the fix carries says *"A log that cannot be written loses the log line only: the trace needs no
log, so the list stands"*. A log that cannot be **read** is outside that sentence and outside the guard, and the
dedup has to read. `logs/authoring.log` publishes with every compile and travels with the module, so the file a
re-draft reads is not always the file this machine wrote.

**The blast radius is measured, not inferred.** On the same directory with the same bad log, `review_logs`
answers (*"1 log(s), 46 bytes … 0 finding(s)"*) and `trace_module` answers (its row list, `unreadable_lines: 0`),
neither raising: both read through `logscan`, which passes `errors="replace"`, and `provenance.append_move`
opens for append and never reads. `draft_from_cpic` is the one tool that raises. Seen, not filed beside it: a
field named `unreadable_lines` reads 0 on a log line that cannot be decoded, because `errors="replace"` leaves
it garbled rather than unread.

## F315 — the compile says to read a record's `detail` for which rows, and `rsid_currency` writes its findings with `detail: null`

**Found:** 2026-12-23 16:10-16:30Z, tester, plugin 0.48.52 and 0.48.53 (enricher 0.12.3, compiler 0.12.3),
installed copy · **Severity:** medium (the one check with findings is the one that says nothing; an author is sent
to an empty field) · **Status:** open; upstream's — the record is the enricher's
(`verification.json`), the sentence is the compiler's (`compiler/manifest.py`, two places). To the liaison.
Asset `assets/dbsnp_withdrawn_rsid` (its F315 section).

`compile_module` warns: *"verification.json records 2 finding(s) across 1 check(s): rsid_currency (2 of 2). A
finding is a disagreement between this module and a source, not a defect — the archive is the stale side often
enough that this never fails a build. **Read the record's `detail` for which rows**, and record why the module is
right in `provenance.json`'s `outranks` where it is."*

The record it points at, written by the same toolchain in the same run:

```json
{"check": "rsid_currency", "subjects": 2, "findings": 2, "skipped": null, "detail": null,
 "source": "dbsnp", "producer": "just-dna-enricher 0.12.3", "independence": "independent"}
```

So the only check with findings is the only one an author cannot act on. **The control is in the same file**: every
other record carries a detail, `clinical_significance`'s naming the rsID outright (*"1 authored clin_sig value(s)
had no ClinVar record at their resolved coordinate, so they were not compared: rs2152382691"*), and
`rsid_currency`'s **offline** record carries one too (*"the live dbSNP currency check requires a connection"*,
`skipped: "offline"`, 0 findings). The field is filled where there is nothing to report and null where there is.

Measured on `assets/dbsnp_withdrawn_rsid`, whose two rows are exactly the two findings (rs332 merged into
rs121909001, rs2152382691 retracted or served without a placement). Reproduced on three runs: online with the
`dbsnp_history` lane, online without it, and on 0.48.53. It matters most in the lane-absent run, where this count
is the **only** trace in the compile that anything is wrong with an rsID — the explicit *"dbSNP retracted
rs2152382691"* warning needs the lane (F191).

**Recheck on 0.48.60 (2026-12-24 11:42-12:00Z, installed copy, online): the symptom is gone in both lane
states.** With the `dbsnp_history` lane present, enricher 0.13.1 reads `detail: "1 merged: rs332 →
rs121909001; 1 withdrawn: rs2152382691"` against 0.48.59's `null`, same two rows, same hour. With the lane
absent — the state this finding said mattered most — it reads `"1 merged: rs332 → rs121909001; 1
rsid_served_without_placement: rs2152382691"`, so the record names the verdict that lane state produced rather
than a generic one. Runs saved in `assets/dbsnp_withdrawn_rsid/f315_0_48_60.json`. Upstream's S256/RM662 is in our lock. **The lead moves this
finding.** Not carried over: the record's own `release` stays null while the run's warning names
`dbsnp_history_release dbsnp_157` — written up in the asset as seen-not-filed, because eight of the nine records
in that file leave `release` null and this check mixes a live answer with a lane verdict.

## F277 — `registry_lane_lookup` says no licence is stated for ClinVar, MITOMAP, CIViC, STRchive and gnomAD rows, all of which have one

**Found:** 2026-12-16 14:10-14:12Z, tester, plugin 0.48.39, polygon, host MCP · **Severity:** medium (a CC BY lane's attribution duty is not shown where its rows are read, and public-domain rows read as unlicensed) · **Status:** our half done 2026-12-16 (the texts; not the value), open upstream; rechecked on registry 0.39.0 2026-12-21 16:20Z and unchanged. Was open, both: the registry serves the wrong field as the lane's terms (to the liaison); `tools/proxy.py` renames it `licence` and `models.LaneLookup` explains the null (the lead's). Asset `assets/lane_lookup_terms_null`.

The description: *"The lane's `licence`, its notice and its `redistribution` status come with every answer."* The field: *"Null means none is stated for this lane."* A MITOMAP row comes back with `licence: null`; the installed enricher's `MITOMAP_TERMS` says CC-BY-3.0, "Attribution is the one condition". The registry passes on `CacheLane.terms`, which the enricher documents as *"the declared-use gate, not the licence"*: null where the licence refuses no declared use. So null means "nothing to refuse" on these lanes and "nobody has stated any" on `mane` and `acmg`, and the tool gives both the second reading.

**Recheck on the polygon, 2026-12-21 16:20Z, plugin 0.48.46, registry 0.39.0.** The upstream half holds. The `mitomap` lane still answers `licence: null`, `licence_notice: null`, `licence_url: null`, `redistribution: null`, `terms_from: "registry"`, while the installed enricher's `MITOMAP_TERMS` says CC-BY-3.0. Our half reads as it should: the description now says *"A null `licence` is not 'unlicensed': the source may still ask for attribution"*, and names the field `licence` rather than the registry's `terms`.

## F218 — `lint_rows` reports no error on a blank defaulted cell that `validate_module` refuses

**Found:** 2026-12-12, tester, plugin 0.48.31 (compiler 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; upstream's (`just_dna_compiler.hints._validate_row`), filed as compiler S195 (liaison,
e20c8f5), answered 2026-12-12 as RM535, a patch proposed (one cell normaliser for lint and loader); not released,
not in our lock. Ours to carry nothing: a check
here beside it would be a workaround for the producer's lint. Asset `assets/lint_blank_defaulted_htt`.

`lint_rows` promises *"`error` blocks a compile"*, to be used *"before writing anything to disk"*, and
`table_requirements` warns that a `defaulted` column's empty cell *"arrives as None rather than as the field's default
and fails on type"*. On `assets/htt_cag_repeats`' five `repeat_alleles.csv` rows with `measure_kind` blank and
`unresolved` blank where it was `false` (the sentinel's `true` kept), the lint answered 0 errors; `validate_module`
on the same files answered `valid: false` with 9 errors (`Input should be a valid string` / `valid boolean`). The
lint does type the column (`unresolved=maybe` is an error); it passes only the empty cell, because `_validate_row`
drops empty cells (`if v != ""`) and the model's default fills them, while `_load_csv_rows` keeps them as `None`.

## F228 — after one edited `evidence_level`, `check_clinpgx` compares all 309 rows and records the 308 drafter copies as checked

**Found:** 2026-12-14, tester, plugin 0.48.33 (enricher 0.11.0), host MCP, unattended, first probe of `check_clinpgx`
· **Severity:** medium · **Status:** open; upstream (enricher, `clinpgx.py`'s tautology skip over `drafted_unchanged`;
to the liaison). Asset `assets/clinpgx_one_edit_reopens_all`. **Our half, shipped 2026-12-15:** `check_clinpgx` and
`check_pgx` say in `next_step` that a leg run after an edit counted the drafter's copies as agreeing and that nothing
records how many (`checks._edited_draft_note`, keyed on upstream's own conjunction: same release, `drafted_unchanged`
False). Not covered: `enrich_module`'s ClinVar leg, whose result names no release to key on; that and a per-row copy
count are upstream's.

On a module `draft_from_clinpgx` wrote, `check_clinpgx` rightly answers `not_checked: "tautology"`. Edit one row's
`evidence_level` and it answers `compared: 309` with one conflict, and `verification.json` records
`pgx_evidence_level` with `subjects: 309`, `findings: 1`: the other 308 are counted as agreeing with the snapshot they
were copied from, nothing says how many were copies, and `independence` drops from `self_consistent` (untouched) to
`null`. Upstream calls running the whole leg "the conservative direction"; for the 308 unmoved cells it is the
opposite. Reproduced on a second copy with a different row edited, and on `check_pgx`'s CPIC leg (TPMT, 5 alleles: one
edit, `subjects: 5`, four copies), whose warning says the leg "runs again in full", and on `enrich_module`'s ClinVar leg (SHOX, one `clin_sig` edit: `subjects: 45`, 44 copies,
`independence: null`).

---

## F220 — `enrich_facts` re-run after ClinGen's file date moved adds a second, identical dosage row per gene and blanks the licence row's release; the strict compile ships both

**Found:** 2026-12-12, tester, plugin 0.48.32 (enricher 0.10.0), host MCP, unattended, rechecking F216 ·
**Severity:** low · **Status:** open; upstream's (`just_dna_enricher.clingen.enrich_dosage_sensitivity`: rows keyed
`(gene, dataset)`, the dataset being the curation file's date line; to the liaison). Asset
`assets/clingen_dosage_daily_rows`.

A third `enrich_facts` on the HFE copy F215/F216 used, 16 hours after the first, wrote `dosage` 2 → 3: a second HFE
row with the same ratings, `dataset` `clingen_dosage_12 Dec,2026` beside the first's `11 Dec,2026`. The pass skips a
gene only when a row carries this run's dataset, and the dataset is the date line of ClinGen's file, which upstream
reads as its release (*"ClinGen publishes no numbered release"*). Between the two downloads (05:09Z and 20:58Z, both 12
Dec UTC) that line moved from 11 Dec to 12 Dec, and the per-release key added a row for a release whose HFE ratings
are the same (checked for HFE only). The same run rewrote the ClinGen licence row (layer `annotation`) with a blank
`dataset`, where it had read `11 Dec`: it is labelled by the release every ClinGen row states, and two now coexist. `compile_module(strict=true)` succeeds with
`gene_metrics.parquet` at 3 rows and no warning. Keeping each release's row is upstream's stated design; a date line
that moves without the ratings changing is the question to put. Our half is small: the F216 warning names passes that
added nothing and is silent on one that added a row for a gene already present.

## F184 — `draft_from_clinvar` drafts the ACMG interpretation guideline as a study for the variant

**Found:** 2026-12-01, tester, plugin 0.48.25 (enricher 0.9.0), host wire, SHOX probe · **Severity:** medium ·
**Status:** open; upstream's. The lead's call (2026-12-01): filed, not filtered here. Which citations a ClinVar submission's assertion method contributes is the drafter's knowledge, and a filter of ours would be a workaround for its defect; the liaison files it.

`draft_from_clinvar(genes=["SHOX"], min_review_stars=1)` wrote 60 `studies.csv` rows for 54 variants. 29 cite
PMID 25741868 (Richards et al. 2015, *"Standards and guidelines for the interpretation of sequence variants"*)
and 5 cite 26467025 (Karbassi et al. 2016, *"A Standardized DNA Variant Scoring System for Pathogenicity
Assessments in Mendelian Disorders"*). Both are methods papers a ClinVar submitter cites as its assertion
method. Neither names a SHOX variant: `fetch_fulltext(pmid="25741868")` returns 98,087 characters
(`pmc_bioc`) and `fetch_fulltext(pmid="26467025")` 49,325 (`fulltext`), with no occurrence of `SHOX`,
`rs137852` or `Leri` in either. Upstream's own reference example `hfe_hemochromatosis/studies.csv` carries
25741868 on 7 rows.

Such a row reads as cited while witnessing nothing about the variant, the same shape as title-as-quote (F42).
Nothing on our surface notices: on a copy of the reference example with a third study row,
`rs137852556,25741868`, `enrich_literature_pass` answers `success`, `missing: []`, `warnings: []`
(`data/interim/test_shox_par_acmg`), and a reviewer counts the row as evidence. The drafter
says *"25 further ClinVar citation(s) not drafted (--max-citations 3)"*, so the guideline also takes one of the
three slots a real paper could have had.

**Reproduce:** `data/interim/test_shox_par_draft/studies.csv`; `cut -d, -f5 studies.csv | sort | uniq -c`.

**Recheck 2026-12-07, release 0.48.27 (enricher 0.10.0, RM494): the drafter's half holds, the literature pass is
unchanged.** `draft_from_clinvar(genes=["SHOX"], min_review_stars=1, use="non_commercial")` on a fresh
`data/interim/r27_draft` still writes 25741868 on 30 rows and 26467025 on 5 (28 of 40 variants have only those two),
but now says so: *"35 drafted studies.csv row(s) cite a PMID ClinVar links to 10,000 or more variations, more likely
the classification method a submitter used than a study of the variant: 25741868 (901,090 variations, 30 row(s)),
26467025 (45,041 variations, 5 row(s)). Each was kept only because its variation has fewer narrower citations than
--max-citations; review them before keeping."* A row kept past that warning is silent afterwards:
`enrich_literature_pass` on `data/interim/r27_acmg` (the three-row copy with `rs137852556,25741868`) answers
`success`, `missing: []`, `warnings: []`, as on 0.9.0. Upstream's follow-up is RM495 (ClinVar's XML marks an
assertion-method citation per occurrence; a minor, placed at 0.12).

---

## The 2026-08-31/09-01 round: what four runs asked for, and how many asked

Four authoring runs, two papers, two builds (0.27.0 and 0.28.0). Every one was asked the same
usability question at the end. **These are corroborations on findings that already have ids, not new
ones** — the count is the point, because a gap four independent runs hit is a different priority from
one a single run mentioned.

| Asked for | Runs | Finding |
|---|---|---|
| A way to read rows out of a downloaded `.xlsx` | **4 of 4** | `F68` — every one hand-wrote a zip+XML parser or reached for `uv run --with openpyxl`; no spreadsheet engine exists in the venv (`openpyxl`, `pandas`, `xlrd` absent, `polars.read_excel` has no backend) |
| `lint_rows` taking a path instead of CSV text | **4 of 4** | `F66` — files were 79–129 KB; two runs skipped the taught `lint_rows → validate_module` step entirely rather than round-trip the table through the model |
| `lookup_citation(doi=…)` to return a title | **4 of 4** | `F113` — upstream `S113`, in pending-fixes |
| A trait CURIE **search**, not just verification | 3 of 4 | `F79` (resolved: `search_trait_terms`) / `F29` — one run guessed four EFO ids, all four obsolete, before finding the live one |
| `registry_check` not reporting `study_count: 0` when the file failed to parse | 3 of 4 | `F60`-adjacent; three-valued rule, `null` is the honest answer |
| `review_queue` showing a real `authored_value` | 3 of 4 | `F71c` — confirmed unchanged |
| An earlier warning than `registry_check` for the `curator`/0.6.1 refusal | 2 of 4 | `F77` — both runs correctly refused to drop the column |
| A liftover, or any warning that the paper is GRCh37 | 2 of 4 | `F73` — cost one run 40% of its module |
| `list_supplementary`'s Europe PMC rung to return URLs that resolve | 2 of 4 | `F114` |

Both have their own entries now: `F113` (in `just-dna-format-pending-fixes.md`) and `F114` (resolved, in `previous_issues.md`).

## F82 — the dogfooding loop burns its own benchmark papers, and the fixture cannot be un-briefed

**Found by a run flagging it against its own interest, 2026-08-31.** A benchmark run on the
centenarian paper reported, unprompted, that `skills/module-curate/GUIDE.md` names **the paper it had
just been given**: *"Measured on PMID 41057961 … `rs61849494` is `chr10:51613269 G/A` on GRCh37 and
`chr10:45982565 C/T` on GRCh38 — 5.6 Mb apart and strand-flipped"*, plus *"Two independent runs met
this on the same paper and both excluded 47 rows."* `skills/module-start/GUIDE.md:130` carries the same
variant. So the run's two headline decisions — rsID-only identity, and excluding the coordinate-only
variants — were **pre-briefed by artifacts of earlier runs on the same paper**, not independently
reached. It said so itself and separated them from the catches that were genuinely its own.

**This is structural, not an oversight.** §7 says to finish each dogfooding probe as a committed
reference example that names what it broke, and the skills are where a measurement becomes guidance.
The benchmark corpus is made of the papers those probes ran on. So **every paper this project learns
from ends up in the guidance the next run reads**, and a fixture is burned as an unbriefed measurement
the moment its lesson is worth keeping. The two are the same pipeline pointed in opposite directions.

**The repair is not to mask the skill.** Masking would break §2's real-identifiers rule and gut a
worked example that is product — and the guidance is *correct*, which is why it is there. Nor is the
repair to stop writing measurements down. What changes is the claim a centenarian score may carry:
`assets/benchmarks/centenarian/metadata.json` now records `pre_briefed: true` with the two skill
locations, so its runs measure **guidance-following** (`F81`'s narrower claim) rather than unbriefed
authoring. Run-to-run agreement remains measurable, because the briefing is constant across runs.

**What it costs, stated rather than designed around.** An unbriefed fixture has to be a paper the
skills have never seen, and it stays unbriefed only until somebody writes down what it taught. There
are three papers in the corpus; `sirt6` is where the adjudicated reference lives and its answer cell
reached `CLAUDE.md` (see the runbook's pitfall 1), and now `centenarian` is briefed in two skills.
**Budget a fresh paper per round rather than expecting the corpus to keep.**

## F64 — the plugin cannot see the channel a whole family of modules is published on

**Found:** 2026-08-21, run 2 · **Severity:** medium · **Status:** open, acknowledged.

`compare_to_published`, `registry_is_published` and `registry_search` all answer about the
module registry. Six of `just-dna-lite`'s modules have been published for months on
HuggingFace at `just-dna-seq/annotators`, where each carries a `manifest.json` today, and
that is where that repo's discovery tier actually reads modules from.
`registry_is_published` returns `free_to_publish: true` for them. That verdict is true
about the registry and **false about the world**, so for every module in that repo the
question a revision pass opens with cannot be asked at all.

The plugin is careful about precisely this class of mistake one level down — `target` is
required with no default on every catalog read, because a search that guessed would answer
confidently about the wrong instance. The same argument applies to which *kind* of
publication is being asked about, and there it is not applied. The minimum their run asked
for is the right shape: say what was not looked at.

---

## Probes not yet run

Recorded so the gaps in *this* file are visible too, per the completeness rule.

- ~~**Re-probe `F100` and `F101` on a current server**~~ Run 2026-11-07 on 0.48.2: F100's repair text no
  longer fired (F125) and F101's claims held (`previous_issues.md`, F125 and the F101 re-probe beside it).
- ~~**Run `enrich_expression_effects(rows=true)` against the live Atlas** (`F105`, 2026-09-24).~~ Run
  2026-11-09 on `fto_bmi`, plugin 0.48.3: the pass worked, wrote and licensed as documented, and produced
  F140 and F141. Reference example: `assets/fto_bmi_atlas`. A 13-window plan on `longevity_2026` ran
  the same day: it took 11 to 14 s and produced F142.
- ~~**Author a real module end to end and publish it**, and **`enrich_module` and `registry_publish` end to end
  against the live services.**~~ Both run many times since the polygon came up: `enrich_module` on the HFE example
  (2026-11-30) and on `pathogenic_clinvar` (0.48.21), and full polygon rehearsals read back and deleted, e.g.
  `test-sheep/test_htt_cag_repeats@0.1.0` and `test_mthfr_folate@0.1.0` (2026-11-11, `UX_TESTER.md`).
- **A binning module.** ~~scaffold → validate → compile on a binning module~~: run 2026-11-07 on HTT CAG repeat
  bands, strict validate and strict compile agree (`assets/htt_cag_repeats/README.md`, F128/F129, `S136`/`S137`).
  ~~`heteroplasmy.csv`~~, the other endpoint convention: run 2026-11-30 on m.3243A>G blood heteroplasmy, bins
  sharing a bound on a continuous measure, validate, compile and a polygon dry run (`assets/mt3243_heteroplasmy`,
  F179, F180).
- **A module with two of something the examples show one of.** Half run: the HFE reference example carries one
  gene with three variants (C282Y, H63D, S65C). ~~An rsID mapping to several loci~~, the pseudoautosomal half:
  run 2026-12-01 on SHOX PAR1 (`assets/shox_par`, F182, F183; F184 and F185 found on the way). ~~A genuinely
  paralogous rsID~~ (two distinct places): run 2026-12-10 on main 3d8a1d5, holds, no finding
  (`assets/paralogous_rsid`, chr2 IGK against chr22). ClinVar's keys held none (every one of the 640 multi-locus
  rsIDs a scan found was pseudoautosomal), so the subject came from Ensembl's variation snapshot.

---

## F34 — every publish uploads the previous version's `published.json`

**Found:** 2026-08-12, upstream's review of a publish (theirs to notice, ours to own) ·
**Severity:** low · **Status:** upstream's: filed as registry `S41` by the liaison 2026-12-15 (51f53b1); nothing of ours mitigates it. Closes when the fix is in our lock.

**One thing upstream noticed that we did not.** `gather_spec_files` uploads our own `published.json` on
every publish, so each version's storage carries the previous version's receipt. We are the ones who
tell authors to commit that file beside the spec, so the loop is ours to have spotted. Harmless, and
still something shipping that nobody chose.

**The process lesson is the expensive one.** `F27` was already in this repo, filed hours earlier by
another session, with the upstream number on it. This session found the same defect, wrote a fresh
`S7` against the registry, and got it closed as a duplicate of `S5`. The rule that would have caught it
— *"check whether it is already filed first"* — is in `CLAUDE.md` §8 and neither session ran it. Filing
fast is right; filing without reading `docs/` first is how the same note gets written twice.

