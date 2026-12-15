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

## F262 — `describe_table` says ClinVar checks `clin_sig` on a bin table, and in the same answer that nothing does; two dossiers teach the first

**Found:** 2026-12-15 18:52Z, tester, plugin 0.48.38, host MCP, unattended · **Severity:** medium (a green run reads as agreement with ClinVar on a cell nothing compared) · **Status:** open, the lead's (`describe_table` in `tools/authoring.py`, and the dossiers). Asset `assets/describe_table_two_answers_clin_sig`.

`describe_table("heteroplasmy.csv")` answers `clin_sig` twice. The top-level `redundancy_bearing` is scoped: *"… but that checker does not read heteroplasmy.csv: it loads variants.csv only. Nothing cross-examines this column here"*. The column's own entry in `columns[]` is upstream's bare string: *"enricher.clinical.verify_clin_sig (authored call vs ClinVar's)"*. The comment above the scoping calls the bare one *"Right advice, false reason, and a false reason implies a green run was an agreement"*; it is still delivered, beside the column, where an agent filling the row reads it. Thirteen table and column pairs are affected (`clin_sig`, `doi`, `evidence_level`; the asset lists them).

The scoped answer is the true one: `enrich_module` on a module with a `pathogenic` bin at MT:3243 A>G compares 0 calls.

The dossiers split the same way. `heteroplasmy.md` quotes the bare reason as what `describe_table` prints and adds that filling the cell *"from the source that later checks it"* makes the check vacuous; `repeat_alleles.md` says the same in its column table. Neither says that nothing checks it. `activity_phenotype.md`, `copynumbers.md` and `diplotypes.md` do say so, though `activity_phenotype.md`'s column table still carries the bare reason above its own warning.

## F261 — `compare_to_published` says a sidecar was "removed or emptied since" when the directory it was published from never had it

**Found:** 2026-12-15 18:48Z, tester, plugin 0.48.38, polygon, host MCP, unattended · **Severity:** low (a false history, no wrong verdict) · **Status:** open, the lead's (`compare.py`, the published-only arm of the fact loop, and the check count in `next_step`). Asset `assets/compare_published_server_made_sidecars`.

A spec published without a local enrich, compared with its own published version a minute later and unchanged, answers for `licensing.csv` and `resolution.csv`: *"published, and absent from this directory: removed or emptied since, so there is nothing to compare"*. Neither was ever in the directory: the registry enriched the spec while publishing and wrote both. An author reading this looks for a file they lost. The opposite arm already hedges (*"added or filled since, or empty then"*); this one has no word for the third cause, that the registry made it.

In the same result `next_step` says *"9 check record(s) differ … read their counts in `checks`"*. All nine are `right_only`: this side has no record, so nothing differs.

`content: same` and the per-file verdicts are right.

## F260 — an indel row reads `gene_not_at_locus`, "predictions at that position for other genes only", when the sidecar holds the row's own gene

**Found:** 2026-12-15 18:37-18:41Z, tester, plugin 0.48.38, live Atlas, host MCP, unattended · **Severity:** medium (a false reason, and advice that loops) · **Status:** fixed in 0.48.39 (lead, 2026-12-15: `allele_not_scored`); the tester's recheck owed. Asset `assets/atlas_dry_run_queries_hfe`.

`enrich_expression_effects(rows=true)` on the HFE reference scores 11 of 13 rows and puts rs765804978 (ACC>A) and rs1199530060 (GGCACTACGTCTTA>G) under `gene_not_at_locus`. `top_expression_effects(module_rows_only=true)` then says *"the sidecar holds predictions at that position for other genes only … the row's own gene, which may never have been asked; enrich_expression_effects with rows=true asks each row's own gene"*. The sidecar's 990 rows are all HFE, three of them at each of those two positions, and `rows=true` is the call that had just run.

What is missing is the allele: every row the Atlas returned is a single-base change, so a deletion matches none. The status is given whenever the position is present and the exact key is not, with no look at which genes are there. An author reads "ask again", and nothing says this pass returned no score for a deletion. F140's fix wrote this wording for the case it does describe.

## F259 — `enrich_expression_effects(dry_run=true)` runs the whole Atlas query in the interval form, up to 47 minutes of it, and stopping the task does not stop it

**Found:** 2026-12-15 18:37-18:41Z, tester, plugin 0.48.38, live Atlas, host MCP, unattended · **Severity:** high (the call made to learn the cost spends it, and the server's memory grows until it is killed) · **Status:** points 1, 2, 3 and 5 fixed in 0.48.39 (lead, 2026-12-15), the tester's recheck owed; point 4, stopping a sent query, is only documented here and needs a hook upstream (the liaison's). Asset `assets/atlas_dry_run_queries_hfe`.

The description: *"`dry_run=true` reports the cost and writes nothing"*, for a pass it prices at about 47 minutes a gene. With `rows=true` that holds. With `gene` it passes `write=not dry_run` to upstream's `enrich_expression`, which skips only the write.

1. **It queries, and reports no cost.** A 21 bp window came back with `candidates: 63`, **`written: 63`**, `rows: null`, and *"Cost only; nothing was written."* No field holds a duration or an SNV count: upstream's estimate goes to the log, which the host does not show.
2. **A whole gene is the expensive case and the natural one to price first.** `gene="HFE", dry_run=true` was still running when I stopped it two minutes in.
3. **A forgotten `end` becomes the whole gene, silently.** `chrom` and `start` without `end` is not refused: upstream uses the interval only when all three are given, and otherwise widens the gene's span by 512 kb each side. Nothing in the answer could say so, since it was still running too.
4. **Stopping the task does not stop the query.** After both were stopped, the server's resident memory went from 5.3 GB to 8.9 GB in about 95 seconds, roughly 35 MB a second and still climbing. It ignored SIGTERM for 6 seconds and needed SIGKILL, which took the plugin's tools out of the session. How far it would have grown is not known.
5. **A failed dry run says it was not one.** With `start` above `end` the Atlas refused the query and the result reads `dry_run: false`, with a warning that a data table may have been left on disk.

What holds: `use="commercial"` is refused before any fetch; the rows form's plan asks nothing; the live rows run took 8 s for 6 windows and accounts for every candidate.

## F258 — a typo in one `variants.csv` cell makes the validator tell you to delete that variant's `resolution.csv` row

**Found:** 2026-12-15 18:33-18:36Z, tester, plugin 0.48.38 (compiler 0.11.0), unattended · **Severity:** low (the real error is reported first, by line) · **Status:** open; upstream's (`compiler/fact_checks.py`, the `derived_row_orphan` arm over `resolution.csv`), filed as S209 by the liaison, 2026-12-15. Asset `assets/publish_review_pass_refused`, spec `r69_rv_invalid`.

With `state` set to `harmful` on rs776994377's only row, `validate_module` reports the bad cell, drops the row, and then warns *"resolution.csv places 1 identity(ies) no table in this module names: ['rs776994377']. Delete those rows"*. The variant is in `variants.csv`; its row only failed to load. Three more warnings follow from the same dropped row (`clinical_assertions.csv`, `gwas_effects.csv`, `studies.csv`), but this is the one that instructs a deletion, and a `source=manual` placement deleted on its word is not re-derived. The check already withholds itself when a locus table *"loaded no row"*, for this reason; a table that loaded some of its rows is not covered.

## F257 — `registry_publish` refuses a new version of the same module when its rows did not change, so the review pass `module-revise` teaches cannot be published

**Found:** 2026-12-15 18:33-18:36Z, tester, plugin 0.48.38, polygon 0.38.3, host MCP, unattended · **Severity:** high (a taught route is closed, on both targets: the guard does not look at `target`) · **Status:** fixed in 0.48.39 (lead, 2026-12-15); the tester's recheck owed, a live review-pass publish on the polygon above all. Asset `assets/publish_review_pass_refused`.

`module-revise` says the duplicate gate *"exempts a later version of the same module — which is what makes a pure review pass publishable at all"*. On a copy of the spec published as `test-sheep/test_hfe_hemochromatosis@0.1.1`, with one `authorship` entry appended and every CSV byte-identical, `registry_publish(version="0.1.2")` answers *"Not published: … already holds this exact authored data as … version='0.1.1' … Change the rows, or publish a new version of the module that already has them."* Publishing a new version of that module is the call it just refused, and changing a row to get past it would be worse than the refusal.

The server allows it. Its `_reject_duplicate_content`: *"A collision under the *same* module (a later version with unchanged data) is fine and allowed"*. Our pre-flight in `registry_publish` stops on any hit from `client.is_published(spec)`, which knows no module name, so the call never reaches the server. (Read in the registry's checkout and shown by its own `would_publish_module_level: true` on this spec; the publish itself was not seen to succeed, since our guard is in front of it.)

Three more places say the same wrong thing:

- **`registry_validate` and `registry_check` contradict themselves in one result**: `module_level_clear: true` and *"Nothing module-level blocks this"* beside `blocking: ["… a publish would 409 duplicate_content, and on production that claim is permanent"]`. `_project` builds that line from `published_as`, which the server's model calls *"Informational: a hit here does not by itself predict a `409`"*; `published_elsewhere`, the subset that does, is in the installed client and unused here.
- **`registry_is_published`**: `free_to_publish: false`, and `published_as`'s description says *"Non-empty means a publish would 409"*. The tool is not told which module is asking, so it can only say who holds the data.
- The refusal prints the client's raw object (`namespace='test-sheep' name=… yanked=False`) where the other tools print `test-sheep/test_hfe_hemochromatosis@0.1.1`.

What holds: the same rows under another name are blocked, and rightly; a name mismatch is blocked by name; an invalid spec is `valid: false` with the line.

## F256 — two dossiers tell you to call `describe_spec_file("overrides.csv")`, which takes no argument; `module_spec.md` says no such tool exists

**Found:** 2026-12-15 18:30-18:33Z, tester, plugin 0.48.38, unattended · **Severity:** medium (a taught call that always fails, and a one-call answer hidden behind a 260k-character one) · **Status:** fixed in 0.48.39 (lead, 2026-12-15); the tester's recheck owed.

Probing `authoring_reference`. Its content holds: on the installed copy, every column of every table in `list_tables` matches `describe_table` / `describe_machine_table` with no difference in a shared field. What fails is who points where.

1. **An impossible call, four times.** `overrides.md` (*"confirm with `describe_spec_file("overrides.csv")` before acting on any specific cell"*, *"Ask `describe_spec_file("overrides.csv")` for the operation vocabulary"*, and "How to write one") and `locus_to_gene.md` ("Ask the live schema"). The tool has no parameters, so the call returns *"Unexpected keyword argument"*. `describe_table("overrides.csv")` answers it, `operation`'s options included. `overrides.md`'s key row names the same wrong tool without the argument, and that call succeeds with `module_spec.yaml`, which says nothing of overrides.
2. **`module_spec.md` denies the tool that answers it.** *"No `describe_table` for this file … `authoring_reference()` is the sole route … just a gap"*, and that `describe_table` *"will answer 'Unknown table kind'"*. `describe_spec_file()` returns the whole file in one call, and `describe_table("module_spec.yaml")` redirects to it by name. The dossier never mentions it, nor does `module-start`, the stage that writes the file: it sends the reader to `authoring_reference` for `authorship:`'s roles (`logs.md` does too, twice), which `describe_spec_file` lists with `kind`'s seeds.
3. **What following them costs.** `authoring_reference()` returned 259,613 characters on this host: over the result limit, spilled to a file as one JSON string inside another. `schemas=true` is larger (326,488 characters). `gene_metrics.md` ("Ask the live schema": *"Use these instead"*) and `resolution.md` ("The other live-schema routes") also end on it, while their own headers name `describe_machine_table`, which answers in one ordinary result.

Not a pointer fault, so separate: `verification.json` has no other route. `describe_machine_table("verification.json")` is *"Unknown table"*, so `verification.md` is right to name `authoring_reference`, and its fields and 28 check names can only be had from the spilled file.

## F255 — the `create-module` router still says every sidecar merges, after F253's fix named the exception

**Found:** 2026-12-15 17:45-18:16Z, tester, plugin 0.48.38, installed copy, unattended · **Severity:** low (a routing line; the stage guides it routes to are right) · **Status:** fixed in 0.48.39 (lead, 2026-12-15: the row names the concordance pair as rewritten whole); the tester's recheck owed.

F253's fix says *"`enrich_module`'s note, `refresh_sidecar`'s description, `DOMAIN.md` and the enrich guide stop saying every sidecar merges"*. The router's row for *"re-running something that already ran"* still reads *"every sidecar merges rather than clobbers, so a plain re-run refreshes **nothing** and says so quietly"*. A plain `enrich_module` re-run rewrites `clin_sig_concordance.csv` and `clin_sig_authority_calls.csv` whole (F253's asset), so for those two a re-run refreshes everything, and a row typed there is gone.

## F254 — `verify_artifact` names only the first bad file of each part, and `checked` says the whole part was hashed

**Found:** 2026-12-15 17:45-18:16Z, tester, plugin 0.48.38, host MCP, unattended · **Severity:** low (every bad part is named, so `verified: false` is right; which files to repair is not) · **Status:** fixed in 0.48.39 (lead, 2026-12-15: a failing part is hashed again one file at a time); the tester's recheck owed. Asset `assets/verify_artifact_unhashed_inputs`, section "Recheck on 0.48.38".

The description: *"Past the artifact, every bad file is named."* On copies of `r66_va_oneinput` (`studies.csv` deleted, otherwise intact): with three derived sidecars tampered (`resolution.csv`, `gwas_effects.csv`, `clin_sig_concordance.csv`, a CRLF appended to each), the message names `studies.csv` missing and `resolution.csv` only, and `checked` lists `"derived (6 of 6 on disk)"`. With `variants.csv` tampered beside the missing `studies.csv`, the message names `variants.csv`, `resolution.csv` and `README.md`, and drops `studies.csv`, which on its own copy fails by name (*"input file missing on disk: studies.csv"*). Upstream's check stops at the first mismatch, and each part is now one call. Copies `data/interim/r68_va_*`.

## F215 — a second `enrich_facts` run declares ClinGen again, at a second licence layer

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; upstream's (`just_dna_enricher.gene_metrics`, `record_table_sources(table_datasets(out, …),
"gene_metrics", …)`, to the liaison). Asset `assets/enrich_facts_rerun_hfe`.

On a copy of the HFE reference, the first `enrich_facts` wrote one ClinGen licence row, layer `annotation` (the dosage
pass's own). A second run with nothing changed left both sidecars byte-identical and added a second, layer
`gene_metrics`, same dataset. The gnomAD gene_metrics pass records a row for every source in the rows it rewrites,
and on the second run those include the ClinGen rows the dosage pass merged in. `clingen.py` guards this exact case
for itself (*"`covered` rather than `out` is the predicate because `out` carries the rows a previous run merged
in"*); the sibling pass does not. The published `licensing.csv` then depends on how many times the tool ran.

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

## F191 — `lookup_variant` says `rsid_state: live` for an rsID dbSNP classifies unsupported, which 0.11's `enrich_module` writes as withdrawn

**Found:** 2026-12-10, tester, plugin 0.48.29 (enricher 0.10.0) and `adopt-0.11` (6f939a5, enricher 0.11.0),
stdio · **Severity:** medium · **Status:** open; upstream's (enricher), filed as format S186 (2026-12-10),
answered the same day as compiler RM515 (a proposed minor; not in our lock).

The description promises *"its loci, alleles, ClinVar calls and rsID currency"*. For rs2152382691 it answers
`rsid_state: "live"`, `rsid_current: null`, from a live dbSNP eutils call (`answer_usage`: Build250306, `live=1`).
dbSNP's own record (`variation/v0/refsnp/2152382691`, read the same day) holds it as `unsupported_snapshot_data`,
build 157. On 0.11 the same server's `enrich_module` writes it `rsid_status=withdrawn`, `authority=dbsnp`, and
validate and compile refuse the row (F190). So one install answers "live" to the lookup an agent uses to decide a
row and "withdrawn" at enrich; an agent that checked first is told the rsID is fine.

`rsid_state` is the enricher's `RsidStatus.state` from its currency leg, passed through by `routing.variant_fields`;
the 0.11 `dbsnp_history` lane that knows the classification is not consulted by `lookup.lookup_variant`. Ours to
carry nothing: a merge of the two answers here would be a second producer of upstream's value.

**Wider than the lookup: one row, online kept and compiled, offline refused** (upstream's S186 answer, reproduced
here 2026-12-10 on `adopt-0.11` 6f939a5, stdio). `enrich_module(offline=false)` on a copy of
`assets/dbsnp_withdrawn_rsid` answers `success: true` with no warning and writes rs2152382691 at `6:56464724 C>A`
with `authority=ensembl`, `rsid_status=live`, `source_release=ensembl_116`; `compile_module(strict=false)` then
stops only on the probe's missing `studies.csv`. Offline, the same row is written `withdrawn` and refused in both
modes (F190). So whether a module carrying this row compiles depends on the author's network flag, and the online
path is the default. Upstream's cause: eutils returns the id with empty `chrpos`/`spdi`, and `classify_rsid` reads
neither; RM515 proposes reading the empty placement.

**Reproduce:** `assets/lookup_route_divergence/` (`local_0.10.json`, `local_0.11.json`); the enrich half from
`assets/dbsnp_withdrawn_rsid` (its README, "Online").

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

## F44 — the full network pre-flight cannot tell a module whose every quote is the article's title from one where the quotes are honest

**Found:** 2026-08-20, remediating `aggression_anger`'s quotes on the polygon · **Severity:** high ·
**Status:** open, and narrowed 2026-08-21 · **Upstream:** `S54` and `S56` both **released in 0.6.5**
— the pass reports `titles_as_quotes` (which we surface on `LiteratureReport` as a warning naming the
PMIDs) and warns when a stale quote counter disagrees with `studies.csv`.

**What is still open is this entry's own subject: the pre-flight.** `registry_check` runs the
literature pass on the *server*, and what comes back is a verdict, not the pass's warnings — so the
new signal reaches an author who runs `enrich_literature_pass` locally and not one who runs the most
expensive check on the surface — twice over, since both live instances were still serving
`format: 0.6.1` on 2026-08-21 and the server runs its own pass, not ours. `RM17`'s local check is what covers the second author today, from the
authored file and with no network. The measurement below is the pre-0.6.5 behaviour and is kept as
the record of it.

**The probe.** Two spec directories, identical except for `studies.csv:provenance_quote`:

- `baseline_original` — the module as published: 69 of 69 rows quoted, 3 distinct strings, one per
  PMID, each the article's own title.
- `aggression_anger` — remediated: 1 row carries a passage located in the article's Discussion that
  names that row's variant, 68 are empty on purpose.

Both were put through `registry_check(target="test", literature=true, strict=true)` — the most
expensive check on the surface, the one that runs the literature pass over the network, ~20 s each.

**What came back, both times:**

```
verdict: true      blocking: []      non_blocking: []      unchecked: []
```

Byte-for-byte the same answer. The literature pass ran (the elapsed time says so) and produced no
finding, no counter and no mention of quotes in either direction. `validate_module(strict=true)` and
`compile_module(strict=true)` are equally silent — their warnings on the remediated module were the
deprecated `sources.csv` spelling and the missing closure, and nothing else.

So an author who does the most careful thing the tool offers, and reads the result honestly, learns
nothing about the one column that carries the module's evidence. That is how 3668 title-quotes
reached production through this workflow without anybody being careless.

**`lint_rows` is silent too, and its silence has a shape.** Three rows carrying the *same* title
string, pasted straight in:

```
errors: 0   warnings: 0
findings: 6 × info — chrom, start, ref, doi, p_value_num, provenance_regex
              "left to the author on purpose: … comparing it against a source"
```

`provenance_quote` is absent from that list only because those `info` findings name the
redundancy-bearing columns you left **empty**. Fill it with anything at all — the article's title
included — and the linter stops mentioning it. The one thing it will never say is that the same
string is in every row.

**Why upstream's two notes do not close this one.** `S54` asks the compiler to reject a quote equal
to `CitationHint.title`; `S56` asks it to notice that `literature.csv` disagrees with `studies.csv`.
Both are right and neither is ours. But `registry_check` is *our* projection of the registry's dry
run, it is what the skill tells an author to run before publishing, and its docstring says it
"checks what nothing offline can". A pre-flight that says `verdict: true` and nothing else, on a
module whose entire evidence layer is metadata, is a green light we issued.

**The cheap detector needs no pass at all**, which is the part that makes this ours to build: group
`studies.csv` by `pmid`, count *distinct* non-empty `provenance_quote` values, and report any PMID
with exactly one across many rows. That is offline arithmetic over an authored file. It belongs in
`lint_rows` and in `validate_module`, beside the other authored-table findings, at `warning` — a
repeated quote is a signal, not a malformed module.

**Two candidate repairs that are wrong.**

- *Wait for upstream.* `S54`'s fix lands inside `_study_quote_found`, which — per `S56` — never runs
  on the modules that have the problem. Our check reads the authored file directly and does not
  care whether any pass ran.
- *Refuse the publish.* One quote per PMID is legitimate when a module cites a paper for one row.
  The signal is one quote across *many* rows citing it, and even then a warning is the honest level:
  the author may have chosen a trait-level grain deliberately and said so.

**What was done meanwhile.** Nothing in code — this is the finding, not the fix. The skill half
shipped: `find-evidence` now carries "what may honestly go in `provenance_quote`" with the shape
detector in it, and `studies.md` carries the measurement as its first gotcha.

**Status (2026-09-25): partly addressed.** The "nothing in code" line above is out of date. `authored_checks.repeated_quote_findings` (RM17) reaches `lint_rows` and `validate_module` as a `just-module-creator` finding. Still unverified: whether `registry_check`'s server-side verdict mentions quotes at all. Its result is still the projected verdict and nothing else.

**Decided (lead, 2026-12-15):** the open half is a probe, handed to the tester: run `registry_check(target="test", literature=true, strict=true)` on a title-quote module on today's polygon (format 0.11) and read whether `titles_as_quotes` or the repeated-quote warning reaches the result. If it does, this entry closes; if not, our `registry_check` gains the offline repeated-quote finding beside the verdict.

**Probed (tester, 2026-12-15 18:24Z, plugin 0.48.38, polygon 0.38.3 on format 0.11.0): silent, so the second branch
holds.** `registry_check(namespace="test-sheep", name="test_aggression_anger_baseline", target="test",
literature=true, strict=true)` on `data/interim/r68_f44_baseline` (a copy of `baseline_original`: 69 rows, three
distinct quotes, each its PMID's title; 65 rows share 29500382's "Item-level analyses reveal genetic heterogeneity in
neuroticism."). 93 s; `verdict: true`, `blocking: []`, `non_blocking: []`, `unchecked: []`. No `titles_as_quotes`, no
repeated-quote finding. Three warnings only: `sources.csv` declares unused dbsnp/gnomad, no closure, and
`literature.csv`'s `quotes_authored` disagrees with `studies.csv` for all three PMIDs ("re-run the literature pass
online"), which says the pinned sidecar is stale and nothing about what the quotes are. That warning comes from the validation half;
nothing in the result shows the literature pass itself ran or what it found, though `literature=true` was asked (no
field names it, unlike `verdict_unavailable` for the network tier). The spec's files hash as before. Two earlier tries the same day: HTTP 504
`enrichment_timeout` after >120 s (~18:18Z) and 503 `enrichment_busy` (~18:20Z), each arriving as a task failure with
no `verdict` or `rerun_rather_than_fix`.

## F45 — no tool writes an authored cell, so no authoring move can go through the log that policy requires

**Found:** 2026-08-20, editing 69 `provenance_quote` cells · **Severity:** high · **Status:** open

`CLAUDE.md` §2's counterstance has three parts, and the second is *"every authoring move goes
through the log… there's a whole `logs/` surface for this and I would want to have every authoring
move going through any tool logged"*, with the corollary *"a move the agent makes by hand is harder
to capture, so make it go through a skill that logs"*.

**There is no such tool and no such skill.** The write surface is `scaffold_module`, the drafters,
the enrich passes, `compile_module` and `close_module`. Not one of them writes a cell an author
chose. So the central authoring act — deciding what goes in a cell and putting it there — happens
entirely outside the product, and therefore outside anything that could log it.

**Measured by doing it.** Replacing the quotes meant `uv run python` with a `csv.DictWriter`, driven
by hand. Per §7 that is the exercise stopping: I stepped outside the product, and I am recording it
rather than presenting the script as a method. The log entry the policy asks for
(`logs/quote-remediation.log`) I then *typed*, which is exactly the "harder to capture" case the
corollary predicts — nothing verified it against what actually changed, and nothing would have
noticed if I had written a different number.

**What a fix looks like, and the ordering matters.** The smallest honest thing is not a general cell
writer. It is a tool per *decided* authoring move, each of which appends its own log line: for this
case, something like `write_provenance_quote(spec_dir, rsid, pmid, quote|null, located_by, reason)`
that verifies the quote is verbatim in the retrieved text before writing, refuses a string equal to
the article's title, and appends to `logs/`. That is small, it is auditable, and the log becomes a
record of what happened rather than a note about it.

**Why the general version is wrong.** A `write_cell(table, row, column, value)` tool would put the
same tooling behind a `weight`, a `clin_sig` and a `conclusion` — the values §10 says an agent must
put in the decision list rather than write. The write surface should widen one *decision* at a
time, not one *column* at a time.

**Status (2026-09-25): partly addressed.** `record_override` (RM16) logs a hand edit to `logs/authoring.log`, and `prune_rows` (`F104`, 0.39.0) is the first write tool shaped around a decision: it applies an author's keep-list and logs it. No tool writes a `provenance_quote` or checks it against the fetched text before writing, which is the tool this entry proposed.

**Decided (lead, 2026-12-15):** the proposed tool is built as RM149 (`docs/ROADMAP.md`), `unattended`; this entry moves when it lands.

