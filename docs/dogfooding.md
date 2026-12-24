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

## F323 — a CPIC dropped position says it is "wrong for an ambiguity code" on genes whose every drop is a notation

**Found:** 2026-12-24 03:16-03:33Z, tester, plugin 0.48.59 (installed copy, own stdio server), CPIC snapshot lane
on this machine · **Severity:** low (the structured field carries the right `reason`; the prose beside it does
not) · **Status:** open; ours (`tools/passes.py`'s `_trace_dropped`). Asset `assets/cpic_dropped_positions`.

`draft_from_cpic` reports the defining positions it left out, and ends the warning with one fixed sentence:

> Without the row a matcher can read the position as the reference base, which is wrong for an ambiguity code
> (CPIC's `R` is A or G): say so in the module's README until upstream's table of open positions ships
> (compiler RM669).

That sentence is said whatever the drop's `reason` is, and the two clauses in it fail on different rows.

**The "ambiguity code" clause is wrong on every `notation` drop.** TPMT's one dropped position is
`{"haplotype": "*1", "rsid": "rs759836180", "cpic_allele": "DEL", "reason": "notation"}` — no ambiguity code
anywhere in that answer — and NUDT15's five are all `notation` too, with values like `GAGTCG(3)`, `GAGTCG(4)`
and `GAGTCG(3) OR GAGTCG(4)`. The reader is told why `R` means A-or-G in a run that reported no `R`, and is
sent to write that into the module's README.

**The "reference base" clause is wrong only on a `*1` drop**, and that is the narrower half: TPMT's one and two
of NUDT15's five are on `*1`, the reference allele, where *"a matcher can read the position as the reference
base"* is not the wrong reading. NUDT15's `*3`, `*6` and `*9` drops are on real star alleles, so there the
clause holds and only the ambiguity wording is wrong — a fix written from the first half alone would delete a
true warning.

CYP2C19 is the control where the whole sentence fits: five drops, every one `reason: ambiguity`, on `*2`, `*4`
and `*35`, with `R`, `M` and `Y`.

The field distinguishes the two reasons already. The consequence sentence is what generalised from the one gene
the feature was measured on.

---

## F324 — a log the author cannot write nulls the dropped positions that were already traced, and calls them untraceable

**Found:** 2026-12-24 03:25Z, tester, plugin 0.48.59 (installed copy, own stdio server) · **Severity:** low (an
unwritable `logs/` is rare, and the draft itself stands) · **Status:** open; ours
(`tools/passes.py`'s `_trace_dropped`, around `cpic_trace.log_dropped`). Asset `assets/cpic_dropped_positions`.

With `logs/` at `chmod 555` in the spec directory, `draft_from_cpic(gene="CYP2C19")` writes all three tables
(132 / 49 / 666 rows) and answers:

```json
{"dropped_positions": null,
 "warnings": ["CYP2C19: the draft stands, but the positions it left out could not be traced
               ([Errno 13] Permission denied: '<DIR>/logs/authoring.log');
               `dropped_positions` is null, not empty."]}
```

The positions **were** traced: the trace reads `haplotypes.csv` against CPIC's defining variants and needs no
log at all. Only the append failed, after the list existed. The list is then discarded, and the author loses the
five positions a readable-log run would have handed them — on a run where every table was written and the
information is the whole point of the field.

The field's own description names three ways to get `null`: *"a refused or skipped draft, or upstream picked its
own CPIC client"*. A log the author cannot write is a fourth, and it reads the same from outside, so a reader
cannot tell "nobody counted" from "counted, then dropped on the way to the log".

Kleene is not the issue — `null` over `[]` is right if nothing can be said. The question is whether anything
stops the positions being said: the warning could name the log failure beside the list rather than instead of it.

---

## F316 — `registry_caches` says the alphagenome live leg is open for a pass the same deployment cannot run

**Found:** 2026-12-23 20:55-21:00Z, tester, plugin 0.48.54 (installed copy, own stdio server), polygon registry
0.42.0 · **Severity:** medium (an author picks `remote_derive` over installing a 19 MB extra on the strength of a
field that says the instance can do it) · **Status:** open; upstream's (the registry owns the field and the
deployment), with a wording mitigation possible here. To the liaison. Asset `assets/remote_derive_plan_only`.

`registry_caches(target="test")` reports the instance's gated live legs:

```json
{"upstream": "alphagenome", "open": true, "setting": "REGISTRY_PROXY_ALPHAGENOME",
 "passes": ["alphagenome expression"], "hint_flags": []}
```

`remote_derive(..., target="test", plan_only=true, passes=["alphagenome expression"], gene="FTO", chrom="16",
start=53767032, end=53767052)` against that same instance, minutes later, comes back with that pass
`status: "failed"` and the instance's own reason: *"no Atlas client, so nothing was queried: the `[atlas]` extra
is not installed… Install it with `pip install 'just-dna-enricher[atlas]'`."*

`plan_only` does reach the instance: the client appends it as a query parameter (`just_dna_registry/client.py`,
*"sent only when asked, so an older server is not handed a word it ignores"*), so this is the instance's answer
to a plan, not a flag we dropped. The leg was asked for, too: `remote_derive` sends `offline = not live` and
`live` defaults to false, so the first run of this probe asked the plan offline; re-run with `live=true` and the
same interval, the answer is identical, `status: failed` with the same sentence.

The field's description is about the caching proxy's operator-gated legs, which is a different mechanism from the
enricher the derive route runs server-side — but the field names the pass, by the same command name `passes`
takes, so the two readings are not distinguishable from the surface. Either the polygon's proxy really is open for
the hint route and the wording owes that qualifier, or the flag is stale against its own deployment; an author
cannot tell which, and that is the defect. It also blocks the probe the release asked for: with no reachable
instance able to plan the pass, `plan_only`'s `planned` status stays unmeasured (production was not tried,
because `remote_derive` uploads the spec).

**Recheck 2026-12-24 03:12-03:40Z on the installed 0.48.59, polygon registry 0.43.1: the symptom is gone, and
the two surfaces now agree.** `registry_caches(target="test")` reads the alphagenome leg `open: false` with
`closed_because`: *"the operator opened it (REGISTRY_PROXY_ALPHAGENOME), but this server has no Atlas client:
the enricher's `atlas` extra is not installed here"*. `remote_derive(..., plan_only=true, live=true,
passes=["alphagenome expression"], gene="FTO", chrom="16", start=53767000, end=53767100)` minutes later answers
that pass `status: "skipped"` with the same sentence. One reason, both surfaces, no contradiction left for an
author to resolve. **Which side moved**: the same `registry_caches` call on the installed **0.48.58** against
the same instance already reads `open: false` but carries no `closed_because` (the 0.42 client drops the field),
so the leg's honest state came from the instance's 0.43 upgrade and the reason text from 0.48.59. The finding is
the lead's to move. The arm it blocked is still blocked: with the leg honestly closed on every instance
reachable from here, `plan_only`'s `planned` status stays unmeasured.

---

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

