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

## F272 — `compare_modules` files a `genome_build` edit under "no hash will tell you", in the report where it moved `content_signature`

**Found:** 2026-12-16 01:09-01:11Z, tester, plugin 0.48.39, host MCP, offline, unattended · **Severity:** low (the one spec edit that changes what every coordinate means is told to the reader as unhashed metadata; `frame` and `content` still say it moved) · **Status:** open, the lead's (`compare.read_build` grafts `genome_build` into the `module:` keys that become `MetadataDelta`). Asset `assets/compare_modules_build_in_hash_hfe`.

`MetadataDelta.in_hash`: *"False throughout: the field exists to say **this moved and no hash will tell you**."* The report's `note`: *"`metadata[]` carries what moved that no identity records."* On copies of the HFE revision spec differing from the base in one edit each: a `module.title` edit and a `module.name` edit give `content: same`, `content_signature` equal, and a `metadata[]` line with `in_hash: false`, truly. A `genome_build: GRCh38` → `GRCh37` edit gives `content: moved`, `content_signature` `44ad4449…` → `5b46e7b1…`, and the same `metadata[]` line, `module_spec.yaml:genome_build`, `in_hash: false`. The build is hashed; the report says no hash records it.

Held in the same run: `frame` says `moved` and "not comparable" on the build edit; three one-column edits and one two-column edit come back as two groups by column set; a genotype (key) edit is one removed and one added, unpaired; every `fetched_at` moved in two sidecars leaves `content`, every `derived[]` signature and every `checks[]` record `same`; a group cut by `max_groups` is named in `unknown[]`; a check that compared 10 rows on one side and 0 on the other is `moved`. Scope: `compare_modules` only; `compare_to_published` on the same copy against the polygon's 0.1.2 lists no build line in `metadata[]` and says `frame: moved`.

## F271 — `literature_search(pmids=…)` asks PubMed whatever `sources` names

**Found:** 2026-12-16 00:52Z, tester, plugin 0.48.39, host MCP · **Severity:** low (an id read-back answered by a source the caller left out, unsaid) · **Status:** open, the lead's (the description's `sources` sentence, or the result saying which path ran).

The description: *"`sources` narrows which services are asked, never widening what `JMC_LITERATURE_SOURCES` permits."* `literature_search(pmids=["8696333"], sources=["openalex","semanticscholar"])` asked PubMed alone and answered from it (`found_in: ["pubmed"]`), with no word that the two named sources were skipped. The code means it (`search_literature`: an id read-back is "its own path … only PubMed can answer it"), and that path skips the `JMC_LITERATURE_SOURCES` check as well. One sentence in the description, or a line in the result, would cover it.

## F270 — `paper_citations` gives no total and caps the list unsaid, so it cannot tell one paper from forty, the thing it claims only it can do

**Found:** 2026-12-16 00:50-00:53Z, tester, plugin 0.48.39, live Semantic Scholar and OpenAlex, host MCP, unattended · **Severity:** medium (the replication judgement behind `weight` and `state` is taught to rest on this call, and the number it gives reads as the answer) · **Status:** open, the lead's (`paper_citations`, `CitationGraph`, `find-evidence`'s cost line). Asset `assets/paper_citations_no_total_hfe`.

The description: *"This is how you ask whether a finding was replicated … One paper reporting an association and forty papers reporting it are different evidence, and no other call here distinguishes them."* On Feder 1996 (PMID 8696333, the HFE paper) the default call returns 20 papers, all from 2026, and `results: 20`. `limit=1000` returns 1,000 back to 2010 and `results: 1000`. Neither says the list was cut, and `results` is the only number in the result. A paper cited 21 times reads the same as this one. `literature_search` through OpenAlex gives this paper `citation_count: 3972`, so another call does tell them apart, and this one does not.

The cost claim is wrong too: *"Its size is set by the corpus, not by you … a traversal follows whatever is there"*, and `find-evidence`: *"follows a citation graph as large as the paper is cited"*. It is one request, capped by `limit` and by Semantic Scholar's 1,000 a page. The real cost is the size of the answer: 1.5 MB at 1,000 with abstracts, over the host's result ceiling. Smaller: `limit=1001` comes back `results: null`, `HTTP 400`, which reads as an outage. That limit can be refused locally, as the tool already refuses a bad `direction`.

## F269 — `module-publish` says `registry_profile` sets the name a card shows; no card shows it

**Found:** 2026-12-16 00:43-01:05Z, tester, plugin 0.48.39, polygon 0.38.4, host MCP, unattended · **Severity:** low (a success with nothing visible changed) · **Status:** open, the lead's (`skills/module-publish/SKILL.md`, the profile row; `registry_profile`'s description if it should say where the name shows). Asset `assets/profile_name_not_on_card`.

The skill's table: *"the name and funding link a card shows for you | `registry_profile`"*. The funding link holds: `author_funding_url` carries it and the polygon's UI renders "support the author". The name does not. With `display_name="Sheep Probe"` set, the module record carries `owner: "sheep"` and no display name, and the polygon's live `app.js` renders the card's author as `m.owner`, the handle. The display name shows only in the signed-in account's own panel. An author asked to set the name their cards show gets `success: true` and unchanged cards.

Same call, smaller: `display_name="   "` is stored as three spaces, where the registry's own profile form trims the input and sends `null`. Our description says `""` clears a field; a blank one is passed through as a name.

## F268 — `enrich_module` deletes `resolution.csv` rows for variants the module no longer names, hand-placed ones included, and says it keeps every row

**Found:** 2026-12-15 20:29-20:31Z, tester, plugin 0.48.39 (enricher and compiler 0.11.0), host MCP, offline runs · **Severity:** medium (a manual placement is lost unsaid) · **Status:** open; upstream's for the deletion and the validator's sentence (to the liaison), ours for `enrich_module`'s `note`. Asset `assets/resolution_leftover_rows_longevitymap`.

Three texts promise the opposite of what runs. The validator: *"Delete those rows: `enrich` keeps a row it is not asked about, so no run removes them"*. The enrich warning: *"A plain `enrich_module` re-run keeps every recorded row"*. Our `note`: *"An existing sidecar is authoritative and merged, never clobbered … you must DELETE it first, or stale rows persist silently"*. On three copies of longevitymap one offline run removed every row whose variant is in no table: one `not_found`, one `resolved` from the cache, one `resolved` with `source=manual`. Nothing in the result counts or names them.

Dropping a leftover may well be right. Doing it unsaid is not: an author who sets a variant aside, enriches, and brings it back has lost the placement they made by hand, and the tools told them it was kept.

## F267 — `compare_to_published` calls a leftover row "a source that answered differently"

**Found:** 2026-12-15 20:27Z, tester, on the lead's question (650503693), plugin 0.48.39, polygon, host MCP · **Severity:** low (a false cause; the signatures are right) · **Status:** open, the lead's (`compare.py`: the `resolution.csv` `reading`, and `next_step`). Asset `assets/resolution_leftover_rows_longevitymap`.

`data/interim/longevitymap` against its own published version: `content: same`, `resolution.csv: moved`, and *"Under unchanged authored content that is a source that answered differently, unless the fact's `reading` names what else moves it"*. The `reading` names a source's answer or a hand placement. The cause is neither: one local row for a variant that left the module before it was published, which the registry's copy lacks. Delete the line and it reads `same`.

The clue is in hand and not shown: `rows_left: 528, rows_right: null`, where the published table has 527. `validate_module` names the row on the same directory, so the `reading` could send the author there.

## F266 — in Codex, every push to `main` replaces the installed plugin: the environment is rebuilt, and the approved edit log stops without a word

**Found:** 2026-12-15 20:10-20:17Z, tester, plugin 0.48.39 from GitHub, Codex 0.177.4, a throwaway `CODEX_HOME` (desk #720) · **Severity:** high (the provenance ledger is off for a Codex author who approved it) · **Status:** open, the lead's (the README's Codex install line, and what a release channel for Codex is); Codex's fingerprint scope is the liaison's to weigh upstream. Asset `assets/codex_first_install`.

The hooks file says the ledger *"Runs once the author has reviewed it in /hooks."* It ran for no edit. The person approved both hooks at 19:53Z. At its next refresh Codex found `main` moved from c46db79 to 1231830, both still version 0.48.39, and replaced the installed copy. Three things follow:

1. **The approval is void.** Codex fingerprints the whole plugin folder, so a commit to `docs/` counts as a changed hook; `hooks/` and `tracehook.py` are identical in both commits. `/hooks` says *"Modified since last trusted - review required"*. `codex exec` said nothing, and the TUI opened on its usual input line, so an author learns of it only by opening `/hooks`. Four edits to a module table after the approval left no `logs/trace/`.
2. **The environment goes with the copy**, under the running server (20:10:32Z), so the next session is a first install again, with F265's hazard.
3. **It is as frequent as our pushes**: `main` took 146 commits that day, and the README's `codex plugin marketplace add dna-seq/just-module-creator` follows `main`.

A marketplace added with `--ref v0.48.39` stayed still after its first refresh, which itself replaces the copy once. Pinning then costs the author every update. A branch that moves only at a release would keep the updates; each release would still void the approval, so something has to say so.

## F265 — a Codex session that ends during the first install leaves the plugin broken for good, and `compile_module` then fails with `name 'PyDataFrame' is not defined`

**Found:** 2026-12-15 19:53-20:07Z, tester, plugin 0.48.39 from GitHub, Codex 0.177.4, uv 0.12.23 (desk #720) · **Severity:** high (an ordinary first minute does it, nothing names it, and no restart repairs it) · **Status:** open, the lead's (the manifest's start command, or a check at start); uv's half is the liaison's. Asset `assets/codex_first_install`.

The README: *"Dependencies install themselves the first time the plugin starts"*, and on a lost first start: *"Reconnect. The second start is a few seconds."* Install the plugin, ask Codex one short question (13 s), and Codex stops the server while `uv` is still copying. uv writes a package's `dist-info` before its large file has arrived, so every later `uv run` takes the package for installed; `uv sync --check` says *"Would make no changes"*. Seen twice, with two outcomes:

- **`_duckdb` missing:** the server exits at import on each start. Codex shows no tool and no reason; the model answers "unavailable".
- **the polars engine missing:** the server starts, `describe_table` and `validate_module` answer, and `compile_module` fails with *"name 'PyDataFrame' is not defined"*. This one reads as a fault in the author's module.

`codex plugin remove` then `add` repairs it, if the next session stays open until the install ends (87 s here, under heavy load).

`test_a_killed_first_start_does_not_poison_the_next` is the guard for this case and passes: it kills the first start as soon as `.venv/lib` exists, before any package is copied, and afterwards asks only for the tool list.

**Claude Code, 2026-12-15 23:36Z to 2026-12-16 00:37Z, tester, 0.48.39 exported to a folder and loaded with `--plugin-dir`, Claude Code 2.1.348, its own uv cache, load average 90-145.** The same, and none of the README's three remedies repairs it:

- A `claude -p` that answered "ok" in 5 s left 12 packages marked installed, 3 of them incomplete (`typing_extensions` and `fastmcp` with no `RECORD`, `pyyaml` without its files). A session kept open does no better: Claude Code gives up at 30 s (*"connection timed out after 30000ms"*) and `uv` is gone within about 10 s of that.
- **"Reconnect":** each later start meets the same 30 s and stops `uv` again. Fourteen sessions in 18 minutes made three starts (the rest were skipped, next point): the venv reached 31 of 110 packages, the damaged set grew to 4 (the polars engine joined it), and no start reached `initialize`.
- After one timeout Claude Code does not try again for 15 minutes: a new session answers *"Skipping connection (recent failure cached retries automatically in 15 min, or edit the plugin config to retry now)"*. The entry is per configuration, not per name: a complete copy at another path was still tried during it (and timed out under load), whatever folder the session was opened in.
- **"Or warm it yourself"** (`uv sync --project …`): exit 0 after 11.5 min, all 110 packages, `uv sync --check` *"Would make no changes"*, and the same 13 files missing. The server then dies at import: *"No module named 'typing_extensions'"*. `import yaml` succeeds on the damaged copy, as an empty namespace package, so an import probe is no test of completeness.
- **`MCP_TIMEOUT=120000`** was not tried; it helps only a first start that has not yet been cut short.

Runs, debug logs and the RECORD walk: `data/interim/claude-probe/runs/`; section "Claude Code" in `assets/codex_first_install/README.md`.

## F258 — a typo in one `variants.csv` cell makes the validator tell you to delete that variant's `resolution.csv` row

**Found:** 2026-12-15 18:33-18:36Z, tester, plugin 0.48.38 (compiler 0.11.0), unattended · **Severity:** low (the real error is reported first, by line) · **Status:** open; upstream's (`compiler/fact_checks.py`, the `derived_row_orphan` arm over `resolution.csv`), filed as S209 by the liaison, 2026-12-15. Asset `assets/publish_review_pass_refused`, spec `r69_rv_invalid`.

With `state` set to `harmful` on rs776994377's only row, `validate_module` reports the bad cell, drops the row, and then warns *"resolution.csv places 1 identity(ies) no table in this module names: ['rs776994377']. Delete those rows"*. The variant is in `variants.csv`; its row only failed to load. Three more warnings follow from the same dropped row (`clinical_assertions.csv`, `gwas_effects.csv`, `studies.csv`), but this is the one that instructs a deletion, and a `source=manual` placement deleted on its word is not re-derived. The check already withholds itself when a locus table *"loaded no row"*, for this reason; a table that loaded some of its rows is not covered.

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

