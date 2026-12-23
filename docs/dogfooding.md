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

## F320 — the step written for a lane nobody could read names two causes, and neither of them is permissions

**Found:** 2026-12-23 22:10-22:30Z, tester, plugin 0.48.55 (installed copy, own stdio server), a `cp -a` copy of
the `dbsnp_history` lane with its own variable pointed at it ·
**Severity:** low (the answer carries every fact the step leaves out: `lane_state`, and the per-file reason
naming `Errno 13`) · **Status:** open; ours (`tools/caches.py`'s `_report`, the third `next_step`; the second
half is `tools/proxy.py`'s `registry_caches` note). Asset `assets/cache_lane_states_0_42`, the 2026-12-23
section and `verify_caches_arms.json`.

With the copy's whole `data/` directory `chmod 000`, `verify_caches(lanes=["dbsnp_history"])` answers
`intact: null` — right — with `lane_state: "unreadable"`, `cannot_say: 2` and each file's reason naming
`[Errno 13] Permission denied`. The cause is on the wire. What is written for a reader is not:

- **The `next_step` for that state enumerates two readings and closes "Neither is damage."** Both are about a
  record that cannot be compared (the Hub publishes another release; a lane built here has no record), and the
  repair it offers is a re-pull, `provision_caches(dry_run=false, ...)`. A `cannot_say` that is a permission
  error has a third reading and the host's own repair: fix the mode, verify again. The step does open by
  routing the reader to `state`, `reason` and `cannot_say`, so nothing is hidden; it spends its sentences on
  the two readings that do not apply and tells the reader neither is damage, in the one state where the files
  were never looked at.
- **`registry_caches`' summary sentence has the same gap.** The row is exact — `local: null`, never false,
  with the `Errno 13` reason, and `local_count` 19 -> 18 against the readable control. The `note` beside it
  still reads *"This machine holds 18 of 20 lanes"* with no word that one of the two it does not hold is
  unknown rather than absent, and `unreachable` (held by neither) does not cover it.

Not the finding: `state: "checked"` where no file was compared. It reads that way for a recordless lane too
(`acmg`, one `cannot_say`, `equal: 0`), so the word means *upstream looked*, not *files were compared*, and
`intact: null` carries the verdict in both. Worth one sentence in the field's description, not a repair.

The control is in the same asset: with the directory readable and one byte flipped, the same call answers
`differs: 1` with *"The file digest differs."* and `intact: false`. So the permission state is not the tool
failing to see damage; it is the tool seeing nothing, saying so in fields the step does not read.

Not filed upstream: `lane_state`, the per-file reasons and the `cannot_say` counting are upstream's
`caches.verify_lanes` and `cache status`, and all three are right. The step and the note are ours.

---

## F318 — a failed GWAS pass reports `covered`, `missing` and `unanswered` as empty lists, beside integers that correctly read null

**Found:** 2026-12-23 20:53-21:25Z, tester, plugin 0.48.54 (installed copy, own stdio server), live GWAS Catalog ·
**Severity:** medium (`unanswered` is the field this release added so an unchecked rsID is never read as an
absent one, and on the one run where nothing could be checked it says none went unchecked) · **Status:** open;
ours (`tools/passes.py`'s `enrich_gwas_effects` failure arm, and the three list fields' types in `models.py`).
Asset `assets/gwas_failed_pass_lists`.

Two runs on the same two-rsID module (rs1421085, and rs2152382691 which the Catalog holds nothing for), differing
only in whether a study-facts call met the Catalog's rate limit:

| | run 1, 429 on a study's ancestries page | run 2, completed |
|---|---|---|
| `success` | `false` | `true` |
| `rows`, `requests_made`, `unparsed_effects` | `null`, `null`, `null` | `224`, `219`, `0` |
| `covered` / `missing` / `unanswered` | `[]` / `[]` / `[]` | `["rs1421085"]` / `["rs2152382691"]` / `[]` |

The integers are deliberate, and right: the failure arm omits them, under a comment saying *"`0` would be a real
answer… A counter that nothing counted is not a counter that counted nothing."* The same arm omits `covered`,
`missing` and `unanswered` too — but those are `list[str]`, not `list[str] | None`, so omitting them yields `[]`,
which is an answer rather than a silence. Run 2 is the control: the lists do fill on the same module when the
pass completes, so their emptiness in run 1 is not a fact about the module.

Two things this finding does **not** rest on. Whether a failed pass leaves a `gwas_effects.csv` behind is **not
measured**: a file did appear under run 1's directory, and its rows are stamped a minute before run 1 began, so
an earlier timed-out driver's orphaned server wrote it, not run 1. And run 1's 429 was probably self-inflicted —
two passes of mine were reading the Catalog at once.

Not the same as the timeout branch, which stays unmeasured: a 429 is not a page-read timeout, and nothing in our
surface sets the Catalog's timeout, so provoking one means hammering EBI.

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

---

## F317 — a `plan_only` run whose only pass failed is told to re-run it for real

**Found:** 2026-12-23 20:55-21:00Z, tester, plugin 0.48.54 (installed copy, own stdio server), polygon registry
0.42.0 · **Severity:** low (the outcome is in the report, one field away) · **Status:** open; ours
(`tools/proxy.py`'s `remote_derive`). Asset `assets/remote_derive_plan_only`.

`plan_only=true` plans one pass and nothing else, and refuses when that pass is not asked for. When the plan comes
back `failed`, `next_step` is still the generic dry-run sentence: *"Nothing was written. Read `decisions`… Re-run
with `dry_run=false` when you have decided"* — a write run that on this instance fails the same way. The plan's
own outcome, the whole point of the call, is in `passes_report` and in no line of the step; the 14 names in
`not_produced` get a sentence, the one pass the caller asked about gets none.

The code says the same: `tools/proxy.py` appends a sentence to `next_step` for a `planned` pass (*"was planned,
not run… Drop `plan_only` to score the interval"*) and another for a status the client does not know (*"read it
as did not run"*). There is no arm for `failed`, so the one status this deployment can produce is the one the
step does not mention. `planned` itself was never observed here.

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

