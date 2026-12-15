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

## F247 — the registry-stamped-key refusal offers `--strip-identity`, and `on_this_surface` says nothing of it

**Found:** 2026-12-15 03:14-03:18Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (an upstream
remedy that names a flag no tool here takes; the first remedy, omit the key, is the right one) · **Status:** open; ours
(`cli_map.FLAGS`; to the lead). Asset `assets/module_signature_scope` (its F247 section).

`validate_module` on a spec with `module: {namespace: test-sheep}` (`data/interim/r64_spec_ns`) is refused by name:
*"Omit them from module_spec.yaml, or have the publishing consumer strip them before validation (... threaded as
validate_spec(..., authority_keys=...) or the compiler CLI's --strip-identity)"*. The result's `on_this_surface`
carries one line, for `close`. `cli_map.FLAGS` maps flags upstream messages name (F204's `--use`, F222's
`--no-answer-store`, F223's `--rederive`) and has no entry for `--strip-identity`; no argument of `validate_module` or
`compile_module` strips, and `docs/just-dna-format-pending-fixes.md` gives no reason for not wrapping it. The
dossier `skills/module-tables/references/module_spec.md` documents the refusal and the registry's on-disk rewrite.

## F246 — `module_signature` says it covers "the authored content"; a licence, title or `weighting:` edit leaves it unmoved

**Found:** 2026-12-15 03:13-03:16Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (wording; the
hash is upstream's design and three skills state its scope) · **Status:** open; ours (`authoring.module_signature`'s
docstring and `note`; to the lead). Asset `assets/module_signature_scope`.

The note: *"Covers the authored content only — not the compiled artifact."* The docstring: *"Use it to tell whether two
specs are the same content."* On one-edit copies of the HFE spec (`data/interim/r64_sig_*`), the clinvar annotation
row's `license` `public-domain` → `CC-BY-4.0`, a new `module.title`, and a changed `weighting.scale` each leave
`content_signature` at the original's `40e7b0cf…`; an `overrides.csv` value and a `studies.csv` pmid move it. The
licence table is authored (`describe_table`: `hand_authored: true`), and upstream's `spec_tables` docstring says it is
outside; `skills/module-diff/GUIDE.md` says *"'authored' and 'in `content_signature`' are different sets"*. The tool's
note says the opposite, and it names no table it read (no earlier finding on the wording; `content_signature` grepped
in this file, `previous_issues.md` and `just-dna-format-pending-fixes.md`). The `reverse` round-trip it names holds
(`r64_rev`, `40e7b0cf…` both sides). The `defaults:` fold it claims holds (a
non-default `curator` under `defaults:` and on every row hash alike; one row's curator moves it).

## F245 — `verify_artifact`'s `signature_checked` is `true` where no signature was checked, and nothing on our surface can make that check pass

**Found:** 2026-12-15 03:08-03:09Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (a field that
reads as the opposite of what happened) · **Status:** open; ours (`verify_artifact`, `VerifyResult`; to the lead).
Asset `assets/verify_artifact_unhashed_inputs`.

The description: *"Without `public_key` the signature is NOT checked — `signature_checked` says so"*. The field is
`public_key is not None`, so it says a key was passed, not that a check ran. With a key, an unsigned polygon download
answers `verified: false, signature_checked: true, "public_key pinned but manifest carries no signature"`, and a copy
with one flipped byte in `weights.parquet` answers `signature_checked: true` beside `artifact hash mismatch for
weights.parquet`: upstream stops at the hash, before the signature step. `public_key=""` is taken as a pinned key
(the same answer), while the success message tests `if public_key`, so the two disagree on what "" means. Every
manifest under `data/interim/` (local compiles and four polygon downloads, `compiled_by: marketplace-server`) carries no
signature, and no skill, docstring or tool here yields a key, so the argument cannot succeed on any artifact this
surface produces or fetches; the description does not say so.

## F244 — `verify_artifact` says it re-hashes every file; tampered inputs, readme, sidecars and logs, or deleted inputs, all verify

**Found:** 2026-12-15 03:08-03:09Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** medium (a
`verified: true` over a module whose authored rows and readme say something else; the tool the compile stage teaches
as its integrity step) · **Status:** open; ours (`verify_artifact` passes only `require_marketplace` and `public_key`
to upstream's `verify_manifest`, whose `check_inputs`, `check_logs`, `check_derived`, `check_readme`, `check_logo` and
`check_provenance` all default off; to the lead). Asset `assets/verify_artifact_unhashed_inputs`.

The description: *"Re-hash every file in a compiled artifact and recompute the digest."* On copies of the polygon
download of `test-sheep/test_hfe_hemochromatosis@0.1.0` (`data/interim/r63_va_*`, hashes beside each, unchanged after),
each of these answered `verified: true`, `"Digests verified"`:

- `variants.csv` (in `manifest.inputs[]`) with row 1's `state` `risk` → `protective` and its conclusion rewritten;
- `README.md` (in `manifest.readme`, hashed) with *"clinically validated for diagnosis"* appended;
- `resolution.csv` (in `manifest.derived[]`) with a byte changed;
- `logs/run.log` (in `manifest.logs[]`, on a local compile `r48_logs_out`) with a line appended;
- all three inputs deleted (upstream's `check_inputs` raises *"input file missing on disk"*);
- `manifest.json` rewritten to `dna-seq/hfe_official@0.1.0` with a new `curator`, even with
  `require_marketplace=true`: the answer returns the forged `canonical_id` beside `verified: true`.

Control: one flipped byte in `weights.parquet` answers `verified: false` and names the file. So only the parquet set
in `artifact.files[]` is re-hashed. The manifest half is upstream's design (the signature covers `artifact.digest`
alone, and nothing is signed); the switches for the rest exist upstream and are ours to turn on, or the description
to narrow. `skills/module-tables/references/logs.md` already says no tool here turns `check_logs` on; the description
and `module-compile`'s `verify_artifact(module_dir="out")` step say nothing of it.

## F243 — `search_trait_terms` sets `replacement_checked: "obsolete"` beside a successor the same answer lists as current

**Found:** 2026-12-15 02:57-02:59Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (a field that
reads as the opposite of what it carries; the tester misread it) · **Status:** open; ours (`TermHit`,
`traitsearch.search_terms`; to the lead). Asset `assets/trait_search_replacement_checked`.

On "hereditary hemochromatosis", EFO_0006513 comes back `replaced_by: MONDO_0021001, replacement_checked: "obsolete"`
while MONDO_0021001 sits in the same answer's `current` (and `lookup_identifier` says `current`); likewise
MONDO_0016363 → MONDO_0006507. The field's description makes the value the obsolete term's own state, the same on
every row, so it says only that the question was put; beside `replaced_by` it reads as "the successor is obsolete",
against `next_step`'s *"`replaced_by` names its current successor"*. Nothing checks the successor's state (`traitsearch.search_terms` calls `successor()` on the obsolete curie only). The
description is accurate: this is naming friction, not a broken promise, save `next_step`'s unchecked "current".

## F242 — `toolbox`'s description names nine of its thirteen groups, and a layered size neither listing has

**Found:** 2026-12-15 02:55-02:57Z, tester, plugin 0.48.36, host MCP and this checkout in process, unattended ·
**Severity:** low (wording in a `CORE` description; `toolbox()` itself lists all thirteen) · **Status:** open; ours
(`toolbox.py`'s description; to the lead). Asset `assets/toolbox_docstring_roster`.

The description: *"The groups are `evidence` … `closing`"*, nine names, and *"`JMC_TOOLBOX=layered` … is measured at
40,800 tokens of context"*. `toolbox()` answers *"80 tools in 13 groups, about 81914 tokens"*: `catalogue_checks`,
`drafting`, `people` and `snapshots` (17 tools) go unnamed. The layered listing, measured the way
`test_layering_saves_what_it_claims` measures (JSON length ÷ 4), is 21 tools and about 27,000 (26,966); the held groups
are about 81,900. No test pins 40,800.

## F241 — `get_template` and `enrich_module` say a `<<REPLACE>>` anywhere makes enrich refuse; one in `studies.csv` enriches green

**Found:** 2026-12-15 02:54-02:55Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (lint, validate
and compile still refuse; the false claim is that enrich is one of the gates) · **Status:** open; ours (the two
docstrings, `authoring.get_template` and `passes.enrich_module`; to the lead). Asset
`assets/enrich_passes_placeholder_in_studies`; copies `data/interim/r62_stub_v`, `r62_stub_s`.

`get_template`: *"That placeholder is rejected before type coercion by every loader — including enrich"*;
`enrich_module`: *"a `<<REPLACE>>` anywhere makes this refuse, deliberately"*. On the HFE reference with one cell set
to the placeholder `get_template(stub=true)` marks: in `variants.csv` (`genotype`) `enrich_module(offline=true)`
refuses, naming it; in `studies.csv` (`pmid`) it answers `success: true`, `resolved: 12`, says nothing of the stub,
and writes `resolution.csv`, both ClinVar sidecars, the ClinVar licence row's `dataset` and `verification.json` over
the half-filled spec. `lint_rows`, `validate_module` and `compile_module` (best-effort too) all refuse the same row.
Widened 03:02-03:04Z: an `allele` stub in the CYP2C19 reference's `allele_function.csv` also enriches green
(`resolved: 35`; `r62_stub_af`). Of three placements only `variants.csv` stops enrich. The promise is ours alone (no
upstream document makes it).

## F240 — `registry_caches` says `remote_reason` is "why the instance lacks it", and five lanes it holds carry one

**Found:** 2026-12-15 02:38-02:45Z, tester, plugin 0.48.36, host MCP, polygon, unattended · **Severity:** low
(wording; a reader cannot tell "held, not pullable" from "not held") · **Status:** open; ours (`LaneStatus`,
`proxy._lane_rows`; to the lead). Asset `assets/remote_draft_civic_vhl`.

`LaneStatus.remote_reason`'s description: *"Why the instance lacks it, in the sentence recorded beside the lane
upstream"*. `registry_caches(target="test")` answers `remote: "present"` beside a `remote_reason` for `pharmvar`
(*"refused: … personal and non-transferable"*), `pubmind` (*"refused: … NoDerivatives forbids sharing"*), `mane` and
`acmg` (*"unestablished: …"*) and `mitomap_miss` (*"derived, not downloaded …"*); `ipd_imgt_hla`, the one lane the
polygon lacks and could pull, has a null reason. `_lane_rows._reason` fills the field from `licence_skip` or else
`route_reason`, and the installed registry client defines `route_reason` as *"Why a stage is missing … (`unpublished`
/ `unbuilt`)"*: why nobody can **pull** the lane, not why the instance lacks it. The lane's `route`
(`pullable`/`buildable`/`none`), which says which of the two the sentence is about, is not carried. The docstring
also says *"fifteen lanes"*; the answer lists 20.

## F239 — `remote_draft` says `added: 0` for every draft and drops the report's warnings: 84 unplaced VHL rows go unsaid

**Found:** 2026-12-15 02:41-02:49Z, tester, plugin 0.48.36 (registry 0.38.0 on the polygon and installed), host MCP,
unattended · **Severity:** medium (counters that read "nothing happened", and the one sentence that says why a draft
is short is dropped) · **Status:** open; ours (`remote_draft`'s result; to the lead); a registry half (the report
carries no `withheld`, and its warning tells a remote caller to "re-run online"; to the liaison). Asset
`assets/remote_draft_civic_vhl`; copies `data/interim/r61_vhl_local`, `r61_vhl_offline`, `r61_vhl_remote`.

Three fresh scaffolds (`variants.csv`, `studies.csv`, `rows=0`), `use="commercial"`, VHL, `civic_01-Nov-2026`:

| call | `variants.csv` | `studies.csv` | what the answer says |
|---|---|---|---|
| `draft_from_civic` online | 204 | 392 | `added: 204` |
| `draft_from_civic(offline=true)` | 120 | 309 | `added: 120`; `withheld.caid_unresolved: 138`; *"138 CIViC row(s) could only be placed through the ClinGen Allele Registry and it was not consulted (offline, or the lookup failed). Those variants are unplaced, NOT unplaceable — re-run online and they may draft."* |
| `remote_draft(civic, target="test")`, dry run (*"the documented first move"*) | — | — | `added: 0, already_present: 0, differs: 0, needs_curation: []` |
| the same, `dry_run=false` | 120 | 309 | **`added: 0, already_present: 0, differs: 0`**, `installed` four files, nothing else |

The remote tree is byte-identical to the offline one (sha256 `6df03bbe…` and `9c593113…`). Nothing was lost by the
registry; the server drafts as the offline path does, and the 84 rows the online draft adds are the Allele-Registry
placements it cannot make.

- **The counters are always zero.** `tools/proxy.py` reads `report.get("added") or 0` at the top level of
  `draft-report.json`; the installed registry 0.38.0 (`services/drafting.py`, `_tables`) writes them per table under
  `tables[]`. `or 0` turns "not read" into zero, which CLAUDE.md §2 forbids for a counter.
- **The report's `warnings`, `lanes_read` and `skipped` are dropped.** `DraftArchiveReport` has no field for them;
  `_draft_report`'s docstring promises that an absent report *"the archive did not describe itself — which `notes`
  then says"*, and there is no `notes`. The 0.38.0 report passes the drafter's `warnings` through, so the
  "138 … not consulted" sentence is most likely in the archive and stops at our proxy (not read off the archive: no
  tool of ours keeps it).
- **Registry half:** the report has no `withheld` key at all, and the warning it would carry tells the caller to
  "re-run online", which a `remote_draft` caller cannot do; the remedy here is the local drafter.

Corroborated 02:46Z, `remote_draft(source="pubmind", genes=["HFE"], use="commercial", dry_run=false)` into a fresh
scaffold (`data/interim/r61_param`): 15 `variants.csv` rows and a `CC-BY-NC-ND-4.0` licence row, counters 0, and no
word of the licence. The local `draft_from_pubmind` leads `source_findings` with that warning under the same `use`
(F204's resolution; not re-run locally this time). It also shows the polygon drafts from the `pubmind` lane that
`registry_caches` lists with a "refused:" reason (F240).

## F238 — `remote_draft` and `module-101` say the plugin has three local drafters; it has seven

**Found:** 2026-12-15 02:41Z, tester, plugin 0.48.36, read on main 96ee5e6 · **Severity:** medium (it teaches an
upload where a local call exists) · **Status:** open; ours (`remote_draft`'s docstring, `skills/module-101/GUIDE.md`;
to the lead). Asset `assets/remote_draft_civic_vhl`.

`remote_draft`'s docstring: *"It is not only a route — it is four drafters this plugin does not have. The local tools
cover ClinVar, CPIC and ClinPGx; `source` here also takes `pubmind`, `civic`, `mitomap-miss` and `strchive`."*
`skills/module-101/GUIDE.md`'s thick/thin table: *"Drafting | `draft_from_clinvar` and two siblings | `remote_draft`,
which serves **seven** sources"*. The session lists `draft_from_civic`, `draft_from_mitomap` (reads the
`mitomap_miss` cache), `draft_from_pubmind` and `draft_from_strchive` beside the three; `skills/module-draft/GUIDE.md`
is headed *"The seven drafters"*. The docstring dates from 0.31.0 (48f8110, 2026-09-11) and the four local tools from
0.34.0 (c2df9b0, the next day); neither sentence moved. A reader who believes it sends the whole spec, `logs/`
included, to a registry for a draft a local call would make without uploading anything.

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

## F185 — the placement witness answers `unplaced` when ClinVar holds only some of a row's alts, the authored one included

**Found:** 2026-12-01, tester, plugin 0.48.25 (enricher 0.9.0), reading `resolution.csv` in the SHOX probe ·
**Severity:** low · **Status:** open; upstream's (enricher RM267 witness), for the liaison to file. Neighbour:
upstream RM448 (the witness reading another alt of a multi-allelic indel site as a disagreement).

`placement_verdict` is documented as *"`unplaced` means the witness holds no placement of this allele, so the
row has one witness only"*. Measured on enricher 0.9.0:

| rsID | row's `alts` | ClinVar holds | verdict |
|---|---|---|---|
| rs137852556 (SHOX) | C>A,G,T | C>T, the authored allele (VCV 9878, 2★), and C>G (no rsID); not C>A | `unplaced` |
| rs137852552 (SHOX) | C>A,T | C>T, the authored allele (VCV 9872, 2★) | `unplaced` |
| rs421016 (GBA1), control | A>C,G | A>C and A>G | `same_event` |
| rs2395029 (HCP5), control | T>G | T>G | `same_event` |

So a multi-allelic row is not the trigger; a row with an alt ClinVar lacks is, even when ClinVar holds the
allele the row authors. Upstream's own `hfe_hemochromatosis/resolution.csv` (their v0.8.3 tag) shows the same
split: rs1800562 at 6:26092913 G>A,T, which ClinVar holds as G>A only, reads `unplaced`. Nothing gates on it
today; upstream's RM449 answer proposes `same_event` as the tie-breaker for an indel genotype two spellings
host, which such a row would then never win.

**Reproduce:** `data/interim/test_shox_par/resolution.csv` and `data/interim/test_witness_ctl/resolution.csv`
(the control, enriched 2026-12-01); ClinVar's rows from `clinvar-*.parquet` by `rsid`.

**Recheck 2026-12-07, release 0.48.27 (enricher 0.10.0, RM493): resolved as upstream scoped it.** On fresh copies
(`data/interim/r27_honest`, `r27_ctl`) the values do not move, by design: both SHOX rows still read `unplaced`, and
rs421016 and rs2395029 read `same_event`. What moved is the wording, read through `describe_machine_table`:
`placement_verdict` is now *"What `placement_witness` answered about every ALT this row lists … `unplaced` when some
ALT has no placement by the witness (it may hold the others) … A multi-allelic row whose witness holds only the
allele a module is about reads `unplaced` (RM493)."* The per-ALT verdict, the finding's option (a), is recorded and
not placed upstream.

## F180 — a `heteroplasmy.csv` that names no variant compiles strict, and its warning says it joins by an rsID it does not have

**Found:** 2026-11-30, tester, plugin 0.48.24 (compiler 0.9.0), host wire, m.3243A>G heteroplasmy probe ·
**Severity:** medium · **Status:** open; upstream's (format's `HeteroplasmyRow` and the compiler's warning),
filed by the liaison as format `S170` (2026-11-30). **Our half, weighed by the lead 2026-11-30: no change here, the whole fix is S170.** `on_this_surface` translates upstream's remedy faithfully, so when S170 corrects the warning the translation follows; making it context-aware would special-case a wrong message we filed. A lint of our own for identity-less rows would hold format's policy (whether a variant-less heteroplasmy row may exist, which S170 asks them). `next_step` stays null because no tool here repairs a row that names no variant: authoring its identity is module-curate's. Reopen if S170 is refused. The finding as recorded:  the compile's
`on_this_surface` translates the inapplicable remedy into ours (`just-dna-enricher enrich` is `enrich_module`),
so our surface repeats the wrong advice, and `next_step` stays null with 0 of 3 rows placed.

`table_requirements("heteroplasmy.csv")` has `any_of: []`, where `variants.csv` carries "rsid OR chrom+start".
So three bins with `gene=MT-TL1`, `reference_sequence=NC_012920.1`, `tissue=blood` and no `rsid`, `chrom`,
`start`, `ref` or `alts` lint clean (no warning), and `compile_module(strict=True)` succeeds with
`positional_rows: 3, positional_rows_placed: 0, fully_resolved: true, next_step: null`. The one warning,
`positional_rows_unjoinable`, says:

> heteroplasmy.csv: 3 of 3 row(s) have no chrom+start, so this table joins by rsID only — a VCF whose ID
> column is empty matches none of them. no resolution.csv row places them — run `just-dna-enricher enrich` first.

Neither half fits: there is no rsID to join by, and enrich has nothing to resolve. The artifact holds bins that
no VCF record can select, built under strict. Whether a variant-less heteroplasmy row is meant to exist (a
large deletion has no single position) is format's call; the warning's text is wrong either way.

**Reproduce:** `data/interim/test_mt3243_noid` is the reference example's `heteroplasmy.csv` with the five
identity cells emptied; `compile_module(spec_dir=..., strict=True)`.

**Recheck 2026-12-07, release 0.48.27 (compiler 0.10.0, S170): the warning is fixed.** `data/interim/r27_noid`
still compiles strict (`positional_rows_placed: 0`, `next_step: null`), and the warning now reads *"heteroplasmy.csv:
3 of 3 row(s) have no chrom+start and no rsid either, so they name no variant: no VCF record selects them by either
key and no pass can place them; give each row the variant it is about (rsid, or chrom+start)."* `on_this_surface`
no longer carries a translated `just-dna-enricher enrich`, so the wrong advice is gone from our surface too.

## F179 — `lookup_variant` by coordinate says ClinVar was checked and returns no call, for variants ClinVar calls pathogenic

**Found:** 2026-11-30, tester, plugin 0.48.24 (enricher 0.9.0), host wire, while authoring an m.3243A>G
heteroplasmy probe · **Severity:** high · **Status:** upstream's (enricher `lookup`), filed by the liaison as format S169; **stated here** 2026-11-30 (unreleased): a coordinate key with no `rsid`, an empty `clin_sig` and an `rsid_candidates` entry gets a warning naming the rsID to re-ask by. No pivot: re-asking inside the tool would be a workaround in their layer, and a pick among several candidates ours to get wrong. The warning comes out when the fix is in what we install.
as format `S169` (2026-11-30)

`lookup_variant` promises *"Look up one variant: its loci, alleles, ClinVar calls and rsID currency"*, and
says `start` is the number ClinVar shows. Keyed by that coordinate, it returns no ClinVar call and no locus,
while `checked` lists `clinvar`:

| key | `clin_sig` | `loci` | `checked` | `rsid_candidates` |
|---|---|---|---|---|
| `rsid=rs1800562` (HFE C282Y) | pathogenic, 2★ | 6:26092913 G>A,T | `ensembl` | — |
| `chrom=6, start=26092913, ref=G, alts=A` | **none** | **none** | `clinvar`, `ensembl` | rs1800562 |
| `rsid=rs199474657` (m.3243A>G) | pathogenic, 3★ expert panel; likely_pathogenic, 3★ | MT:3243 A>G,T | `ensembl` | — |
| `chrom=MT` (or `chrM`), `start=3243, ref=A, alts=G` | **none** | **none** | `clinvar`, `ensembl` | rs199474657 |

Both answered `route.answered_by: local`. On the coordinate key the only clinical advisories left are
PubMind's: for C282Y, *conflicting (6), benign (2), uncertain_significance (4)*; for m.3243A>G,
*uncertain_significance*. So an author working from a position, which is how mtDNA and a VCF-first author
work, reads "ClinVar checked, nothing" beside an LLM's "benign/conflicting" for a well-known pathogenic
variant. The `rsid_candidates` field names the rsID that would have answered, and nothing says to pivot to it.
A second oddity in the same calls: the rsID key, which did get ClinVar's call, leaves `clinvar` out of `checked`.

**Layer.** Our tool passes the enricher's answer through unchanged on the local route. Reproduced in-process
on the installed `just_dna_enricher.lookup.lookup_variant` 0.9.0, offline and online, with and without
`ref`/`alts`: same four answers. With `rsid` and the coordinate together, the call returns the ClinVar call.

**Reproduce:** `lookup_variant(chrom="6", start=26092913, ref="G", alts="A")` against
`lookup_variant(rsid="rs1800562")`.

**Recheck 2026-12-07, release 0.48.27 (enricher 0.10.0, RM490): the ClinVar call holds.** By coordinate,
`lookup_variant(chrom="6", start=26092913, ref="G", alts="A")` returns `pathogenic`, 2★ (VCV 9), and `chrom="MT",
start=3243, ref="A", alts="G"` returns `pathogenic`, 3★ expert panel (VCV 9589); our interim warning is gone.
Two smaller things stand: on a coordinate key `loci` is still `[]` and `rsid` null (the rsID is only in
`rsid_candidates`), and the rsID key still leaves `clinvar` out of `checked` while returning ClinVar's calls
(`rs137852556`: `checked: ["ensembl"]`, two ClinVar calls).

**Not decided here** (the lead's): whether our side owes anything before upstream answers, such as a pivot on
a single `rsid_candidates` entry or a `next_step`. The tester only records.

## F169 — a round's version pin can't see a commit landed between its runs, so "one build" doesn't hold

**Found:** 2026-11-19, benchmark round 4 · **Severity:** medium for the benchmark · **Status:** mitigated (the round now notices), isolation still open, the lead's
(`docs/BENCHMARKING.md` is the runbook)

`docs/BENCHMARKING.md` step 1: *"Pin the version. Every run in a table must be one build … Put the expected version
in the prompt and have the agent stop if the MCP server reports another."* Round 4's runs ran `claude -p` from this
shared checkout, one after another. Each session started a fresh server from the working copy, so each picked up
whatever was on `main` when it started. Run c started at 00:09Z, nine minutes after 59e11d5 (F167's text changes in
`provision_caches` and the `module-start` guide). It read that guide and called that tool. It still reported
"plugin v0.48.15", as a and b did, because the version string only moves at a bump. Run d started from 5a5a031, with
54134ca also in. The pin caught nothing because there was nothing it could catch.

Pitfall 2 covers the opposite case, a fix that doesn't reach a running server. This one is a commit that does reach
the next run while the version string stays the same. In this round the extra commits touch nothing that feeds a
module cell, so the scores stand, but nothing in the procedure would have noticed if they had. A run that starts from
a tree held at the tag (a worktree, or the installed release) would close it.


**Mitigated 2026-11-19, not fixed.** `docs/BENCHMARKING.md` step 1 now records the main checkout's commit at the
round's start, asks the repository's seats to hold plugin commits, and checks after each run what landed under
`src`, `skills`, `hooks` and both manifests, naming the runs it reached. Isolation was measured and is still open:
a session started in a worktree at `v0.48.15` saw main's `provision_caches` text, because the tracked settings load
the plugin from the main checkout; `--plugin-dir <worktree>` with `--setting-sources user`, and from a directory
outside the repository, showed no plugin tools at all (the debug log lists the plugin's hooks but starts no server
for it), cause not found. The tester's `--plugin-dir` sessions this week, all from outside the repository, did get a
server every time; from inside the repository or a worktree the tracked `./` marketplace enables the same plugin
name, which may be what blocked mine. A round's cwd must stay the repository, so that is no fix for the benchmark.
Next: find why my outside-the-repository probe started no server where the tester's did.
---

## F128 — a session in this checkout runs this checkout's server with the released 0.47.0's skills

**Found:** 2026-11-07, loading `create-module` for the HTT probe · **Severity:** medium (low today, see the
diff) · **Status:** resolved outside the code, 2026-11-19, ready to move to `previous_issues.md`. The person removed
`just-module-creator@dna-seq` from `~/.claude/settings.json`'s `enabledPlugins`. The three round-4 benchmark runs
(`claude -p` from this checkout) each loaded `Skill` from `/data/sources/just-module-creator/skills/`. Desk #229
withdrawn as done.

CLAUDE.md §11: *"the tracked `.claude/settings.json` enables `just-module-creator@just-dna` from a `directory`
marketplace at `"./"`, so sessions here run this checkout."* That holds for the MCP server: its process is
`uv run --no-dev --project /data/sources/just-module-creator …`, and it announces v0.48.2. It does not hold for
the skills. `Skill("just-module-creator:create-module")` loaded
`~/.claude/plugins/cache/dna-seq/just-module-creator/0.47.0/skills/create-module/SKILL.md`. The cause is that
`~/.claude/settings.json` also enables `just-module-creator@dna-seq` in **user** scope, which
`installed_plugins.json` records as 0.47.0, beside two local/project entries for -lite (0.43.0, 0.48.0). Two
plugins with one name are both on, and the host took the skills from one and the server from the other.

Today the two skill trees differ in one paragraph: `module-publish/SKILL.md`'s line that 0.48.0's server saves
the environment's token at start. So a seat here reads skills one release behind the server it is testing.
After the next skill change, the tester probes a tool against instructions that no longer describe it, and
the lead's edits to `skills/` never reach the sessions in this clone. The two-installs hazard is the one memory
`local-marketplace-copy-is-not-live` records.

Not ours to fix in code, and not the tester's to change: the user-scope enable is the person's setting.
Candidates: disable `@dna-seq` in user scope and enable it per project where the released plugin is wanted
(-lite already does); or say in §11 that the skill half is not pinned. A guard could check
`Skill`'s base directory against the server's version at start, but nothing in the plugin sees which copy the
host loaded skills from, so that is a host gap rather than ours.

## F121 — when the seats restart together, every one of them starts without the plugin, and stays without it

**Found:** 2026-11-07, by the tester seat, twice in one day · **Severity:** medium · **Status:** open, a
surface item: each repair below is a decision.

The plugin runs from this checkout, and every seat session starts its own server with
`uv run --no-dev --project . just-module-creator stdio`. Claude Code gives a server 30 s to answer
`initialize`. When the machine is quiet, the server answers in 7.7 s. Measured at 14:40 UTC: the sync
check takes 0.03 s, `import just_module_creator.server` 2.2 s, and `build_server()` 2.4 s. That is about
4× headroom, and both real restarts used all of it:

- **13:51 UTC**: every repo's sessions and watchdogs restarted at once (the kit's pin moved to v0.1.140).
  The liaison's server timed out (`a85b4db8`). The tester's session started at 13:58 and never tried: it has
  no connect log at all, because the host keys a cached failure to the project.
- **16:22 UTC**, after a reboot (kernel 7.2.12 → 7.2.15): the lead (`a8d51777`), the tester (`4d89cf0e`) and
  the liaison (`a85b4db8`) resumed within two seconds of each other. All three of this server's connects
  timed out at 30 s, on a cold page cache with three imports of the toolchain running at once.

The host message says *"retries automatically in 15 min"*, and no retry was logged in 46 min. A session cannot
type `/mcp`, so until v0.1.141 of the seats kit (`watchdog.sh reload --mcp`) the person was the only way back.
The cost is a whole unattended stretch spent by every seat without the product, which is exactly when the seats
are meant to work. The logs are under
`~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`.
They record the host's side only: no server stderr, so where the 30 s went is not recorded.

Candidate repairs, none applied, each with its cost:
- **Raise `MCP_TIMEOUT`** in the clone's tracked settings. This is one line. It hides a start that has become
  slow, and it is the person's setting, not ours.
- **Answer `initialize` before importing the toolchain** (lazy imports behind the listing). This wins the race
  under any load, but the tool listing is generated from the live models, so the listing itself would still
  wait. It also sits against the "never an inline import" rule (§2), so it needs a decision first.
- **The kit retries a failed server at resume** (`reload --mcp` from the resume hook). This repairs it for every
  repo, so it belongs on the kit's issues if it is wanted.

**Lead, 2026-11-07:** the third is filed as kit #300 (the resume hook queues `reload --mcp` for a seat whose
plugin server failed, or spreads one clone's resumes). The first is the person's setting and the second needs
§2 reopened, so neither is taken while the kit's answer is pending. Until then a seat that finds the server
missing runs `watchdog.sh reload --mcp` itself (kit v0.1.141).

**Measurement (lead, 2026-11-15):** first `initialize` after a long test run took 35 s, then 15.7 s, then 6.0 s
warm. That fits the cold-cache reading above. The cause is not established: the lead first named a dev-group
resync by `uv run`, then withdrew it, because `uv run --no-dev` syncs inexactly, left pytest and ruff installed,
and its stderr showed no install or uninstall.

**A headless session hits it too (tester, 2026-11-18, just after 0.48.14 shipped):** `claude -p --plugin-dir` this
checkout reported the server `CONNECT_TIMEOUT` after 30 s and ran without its tools. A retry 15 s later failed at once:
the host caches a failed connect for about 15 minutes, so one slow first start costs every session on that
configuration a quarter of an hour. Measured right after, by hand, `initialize` answered in 2.5 s and 2.9 s. Same
shape as above: slow once, fast after, cause not established.
A second occurrence, 2026-11-18 evening, on main 069e6a9 with no release in between: the first headless session
since about 12:40 timed out after 30 s, and a by-hand `initialize` straight after answered in 3.8 s. So it is not
tied to a release; the common factor so far is the first start after a long idle gap.
**Lead, 2026-11-24:** the lead's session still reported `CONNECT_TIMEOUT` after each of the day's `/reload-plugins`
(kit pins v0.1.266 to v0.1.273), so a reload brings the cached failure along rather than retrying it. By hand, straight
after: `initialize` in 16.7 s, then 2.4 s. Kit #300 is still unanswered; the session queued `watchdog.sh reload --mcp`, and its `/mcp reconnect all` brought the server back (v0.48.20).

## F86 — LitVar2 is the rsID↔CAID bridge we lack, and it is DEFERRED to upstream's 0.7

**Not a defect. A probed capability, parked deliberately on 2026-09-01** so the notes are not
re-measured. Upstream is building it as **`RM167`**; the right move here is to consume theirs rather
than ship a second client. **Do not start this without checking `RM167`'s state first** — and check
the *installed* package, not their tree.

> **Checked 2026-09-03: BUILT in their `0.7` branch, and NOT installable.**
> `enricher/src/just_dna_enricher/litvar.py` exists on branch `0.7` with 31 tests, a recorded fixture
> slice and a `just-dna-enricher litvar coverage` CLI command. **But 0.7.0 is in-tree only** — the
> newest tag is `v0.6.6`, PyPI's newest is `0.6.6`, and `from just_dna_enricher import litvar` raises
> in our venv. This is §8's *fixed in tree ≠ released* state, so nothing can be wrapped yet.
>
> **It covers everything below and more.** `LitvarClient` is the reusable primitive: `node(id)` returns
> the raw record where `clingen_ids` lives (rsID → CAID), `allele_node(caid).rsid` goes the other way,
> `pmids(node_id)` is the literature axis, and `gene_nodes(gene)` wraps the repr route through
> `ast.literal_eval`. Both of our corrections are independently theirs, and their `LITVAR_API_BASE`
> comment records the same wrong-base trap costing them two hours.
>
> **Two things a consumer must not assume.** The field is `clingen_ids` **plural** on `variant/get`
> and `clingen_id` **singular** on `autocomplete`; `LitvarNode.parse` reads only the singular, so
> `position_node(rsid).clingen_id` is `None` and the conversion runs through `node()`'s raw dict —
> which their docstring states outright. And their entry point `check_literature_coverage` is a
> **coverage checker that writes an attestation and no rows**, not a conversion tool: it answers
> *allele-resolved / position-only / absent* per locus. The client is what we would wrap; the pass is
> not.
>
> **No overlap with our 0.30.0 work.** Their `ClingenAlleleClient.resolve()` is CAID → coordinates;
> our `lookup_allele_identity` is HGVS → CAID. Opposite directions, and both are wanted.

**Why it was worth probing at all.** `lookup_allele_identity` (0.30.0) answers *what allele does this
HGVS name*, in CAIDs. `lookup_variant` answers *what is at this rsID*. **Nothing joins the two**, and
LitVar2 does: `variant/get/litvar@rs1801133##` returns `clingen_ids: ["CA170990"]` beside the rsID,
the gene, `hgvs: c.677C>T` and `1:11796321`. That is the conversion the identity work left open, plus
a literature axis — 8,951 PMIDs on that rsID, variants indexed *as mentioned in papers*, which a
keyword search does not reach.

**What the probe established, all against the live service:**

- **The base URL is `https://www.ncbi.nlm.nih.gov/research/litvar2-api`.** The `bionlp/litvar2/api`
  path 404s; `bionlp/litvar/api/v1/` exists, is a *different* Django app, and its `entity/` routes
  502 or time out. Its `health/` answers `{"healthcheck": "OK"}` while `entity/search` is down, so
  **that health endpoint does not cover the routes anyone would call.**
- **A LitVar id has SLOTS**, `litvar@<clingen_id>#<rsid>#<gene_id>`, unfilled ones collapsing to a
  bare `#`. So `litvar@rs1800562##` is the **position** node and `litvar@CA113795#rs1800562##` is the
  **allele** node beside it — two records, not one id with a suffix. Reading the trailing `##` as
  decoration is the misreading upstream's own earlier draft made, and it produced the opposite
  conclusion about whether the source is adoptable.
- **The tiers answer differently and the answerable tier is a property of the locus.** BRAF
  `rs113488022` carries three CAIDs — three ALTs at one position. HFE `rs1800562`'s allele node
  returns `clingen_ids: None` and `data_clinical_significance: None` where its position node returns
  both.
- **`data_clinical_significance` is position-level only.** Populated on position nodes, `None` on
  every allele node measured. It is a verdict channel, and it is **not usable as an allele
  authority** — on a multi-allelic rsID it is not a claim about the author's allele. It would also
  land in `clin_sig`, which `enricher.clinical.verify_clin_sig` checks against ClinVar, so writing it
  from here makes that check compare a convention against itself.
- **`variant/search/gene/<GENE>` returns line-delimited Python `repr()`** — single-quoted keys —
  under `Content-Type: application/json`. `.json()` raises `JSONDecodeError`. MTHFR: 1,526 lines.
  The other endpoints are well-formed JSON. **Pinned before anyone writes a client.**
- **`variant/get/<id>/publications` returns `{pmids, pmcids, pmids_count}`** — bare id lists, 8,951
  and 4,585 for `rs1801133`. Corpus-sized, and a PMID list is not a table kind.

**Terms are NCBI's policy rather than a licence**, so there is no `licensing.csv` row to write from
it and no gating axis to declare — which is itself a thing to state rather than leave blank.

**Status (2026-09-25): partly addressed.** 0.7 is installed now (enricher 0.7.2, `just_dna_enricher/litvar.py` under `.venv/site-packages`), and the coverage pass is wrapped as `check_literature_coverage` (`tools/checks.py`, commit `c8c1076`). The rsID↔CAID join through `LitvarClient.node()` / `allele_node()` is still not on our surface: `lookup_allele_identity` goes from HGVS to CAID only.

**Corroborated 2026-12-15 (tester, 0.48.34, host MCP), with a case where the join is the only way forward.** F231's
three BRCA founder variants have no rsID in the `draft_from_clinvar` rows. `lookup_allele_identity` on
`NM_007294.4:c.68_69del`, `NM_007294.4:c.5266dup` and `NM_000059.4:c.5946del` registers all three (CA003783,
CA003404, CA023403), each with `dbSNP` in `external_records`. The answer names the database and drops its
identifier, and it gives no coordinate either: `alleles.py` keeps only the names of `externalRecords`
(`sorted(str(k) for k in external)`). Going from a name to an rsID still works on our surface by a second route:
the coordinate from the draft row, then `lookup_variant` (17:43124027 ACT>A gives `rsid_candidates: [rs80357914]`).
The allele tool alone, given only a name, stops at the CAID.
The rest of the call held: `185delAG` is `malformed` with "not a negative", `NM_000410.4:c.845A>G` is
`reference_mismatch` naming G, the `delAG` spelling collapses onto the same CAID as `del`, and four distinct
alleles give `collapsed: false` with the judgement note.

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

## F66 — `lint_rows` echoes its whole input back, and that is load-bearing

**Found:** 2026-08-21, run 2 · **Severity:** low · **Status:** open, deliberately not changed.

`lint_rows` returns the entire input as `normalized_csv`. On a twelve-row slice that is
fine; on a 1,039-row module it doubles a response that is already the largest thing the
tool returns, and the run's ask was to make it opt-in.

**Left as it is, and the reason is the `alterations` list beside it.** The tool reports
what it normalised — `-2.0` written back as `-2` — and a caller applying those needs the
normalized text to apply them *to*. Defaulting the echo off would leave `alterations`
describing edits against bytes the caller no longer has, which trades a size problem for a
correctness one.

The size complaint is still real. The shape that would resolve both is a flag that returns
the normalized rows **only where something was altered**, which is neither the whole file
nor nothing — recorded here rather than built, because it is a behaviour change and this
pass was scoped to surfaces.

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

## F22 — `published.json`, the receipt we tell the author to commit, records `owner: null`

**Found:** 2026-08-11, rehearsing `test-sheep/fto_bmi@1.0.0` · **Severity:** low · **Status:** open

`registry_publish` says *"Identity recorded in published.json; commit it with the spec"*, and the file
it writes carries:

```json
{ "target": "test", "canonical_id": "test-sheep/fto_bmi@1.0.0", "owner": null, … }
```

`owner` is null in both the tool result and the committed receipt. The registry does know it — a
`registry_get_module` on the same module one call later reports `"owner": "sheep"`, and
`registry_claim_namespace` had already returned `{"namespace": "test-sheep", "owner": "sheep"}`. So the
value was available on the claim and is absent from the publish payload we persist.

Low severity because nothing depends on it and `canonical_id` carries the namespace, from which the
owner is recoverable via the registry. Worth fixing because the receipt's whole job is to be the local
record of what was published where, and "who published it" is a field it declares and then leaves
empty — a reader cannot tell an unowned module from a dropped field.

Probably the same root as `F15` (no enumerated client-surface contract for the registry client): the
publish response shape is read defensively and `owner` may simply not be on it. If so the fix is to fill
the receipt from the claim/whoami we already hold rather than from the publish response — but confirm
where the null originates before choosing, because `research.py::_module_card`'s defensive projection is
deliberate and must not be tightened on the strength of undated client docs.

**Related payload inconsistency, same call, not filed separately:** the top-level `resolution` block
reports `sources: ["clinvar"]` with a signature, while `versions[0].resolution` reports `sources: []`
and `signature: null` for the same version. Ours is the read side only; noting it here so the next
reader of that payload does not treat the nested copy as authoritative.

**Status (2026-09-25): still open, cause located.** The null comes from the model. Installed format 0.7.0's `just_dna_format.manifest.Identity` has no `owner` field (`namespace, name, version, version_coerced_from, canonical_id`), so `_record_receipt`'s `getattr(identity, "owner", None)` is always `None`. To fill it, take the owner from `registry_whoami` or the claim, not from the publish manifest.

## F25 — nothing reports the resolved contact address or which step supplied it

**Found:** 2026-08-11 · **Severity:** low · **Status:** open

The polite-pool contact resolves `JMC_USER_EMAIL` → `JUST_DNA_CONTACT_EMAIL` →
`settings.DEFAULT_CONTACT_EMAIL`, and no tool answers which one won — or whether the author is on the
shared project default at all. `build_services` logs the origin at `debug`, which no MCP client sees.

That matters because `skills/create-module/SKILL.md` now instructs an agent to ask the author for an email
**only when nothing is configured**, and the only way to establish that is to read `.env` off disk — a step
outside the tool surface, in a file that also holds tokens. It is the shape `F23` had before 0.5.4
closed it (see [previous_issues.md](previous_issues.md)): a documented procedure whose precondition the
product cannot report. That one was closed by upstream giving us the check; this one has no upstream half
— the address is ours to report.

**Candidate fix:** surface it read-only on an existing result rather than adding a tool — the origin string
`build_services` already computes (`"JMC_USER_EMAIL"` / `"JUST_DNA_CONTACT_EMAIL"` / `"project default"`)
on `literature_search`'s `sources` block or alongside `lookup_open_access`'s findings, where an agent is
already looking when it matters. **Never the address itself** on a tool result: the origin answers the
question, and echoing a configured address writes personal data into a transcript for no gain — the same
argument as the `registry_register` install-id echo already noted in `UX_TESTER.md`.

## F29 — `lookup_identifier` can verify a trait CURIE but nothing can find one, so the honest routes are luck

**Found:** 2026-08-12, authoring `assets/longevity_2026` · **Severity:** medium · **Status:** open

`describe_table` says `trait_efo_id` takes an "EFO/MONDO/OBA/HP trait ontology id", and
`lookup_identifier` exists precisely so the id is checked rather than recalled — its own docstring says
"writing an ontology id from memory is the failure this exists to prevent."

**But it only answers a closed question.** Given an id it returns current / obsolete / absent with a
label. There is no call that goes the other way, from "human longevity" to a CURIE. So an author who
does not already hold the id has three options, and two of them are the thing the tool exists to stop:

1. recall one and check it — the check passes or fails, but the *recall* is the forbidden step, and a
   plausible wrong id that happens to be `current` passes;
2. leave the column blank — legitimate, and it loses the one machine-readable trait key the row has;
3. go outside the surface to OLS4, which is what "a capability the tool lacks" means.

**What actually happened here was luck, and it is worth writing down because it will not repeat.**
Guessing `EFO_0007796` returned `current` with label `parental longevity` — a real, current term for a
*different* trait, which is exactly failure mode 1 rendering as a pass. Guessing `EFO_0004300` returned:

```json
{"state": "obsolete", "current": "OBA_VT0005372", "label": "obsolete_longevity"}
```

The obsolescence pointer named the replacement, `OBA_VT0005372` ("life span determination trait"), and a
second call confirmed it `current`. **The module got a correct CURIE because a guess happened to land on
a deprecated term.** Had `EFO_0004300` been merely absent, the honest outcome was an empty column.

**The `label` field is the thing to lean on, and half a search already lives in it.** It is what turned
`parental longevity` from a pass into a rejection. A `lookup_identifier(kind="trait", label="longevity")`
returning candidate ids with their labels — reporting, never writing, like every other lookup here —
would close this without touching the refusal model: the author still reads the labels and chooses, and
`trait_efo_id` is not redundancy-bearing, so nothing downstream is made vacuous by it.

**Why not just leave it blank.** Blank is honest and we say so everywhere. But `check_identifiers`
reports traits alongside genes, `registry_get_module` surfaces them, and a trait key is how two modules
about the same phenotype are ever going to find each other. A column that is empty because the surface
cannot help you fill it is a different thing from one that is empty because nothing was stated.

---

## F34 — every publish uploads the previous version's `published.json`

**Found:** 2026-08-12, upstream's review of a publish (theirs to notice, ours to own) ·
**Severity:** low · **Status:** open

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

## F107 — a session's MCP server dies mid-run when `uv sync` swaps its venv, and nothing says so until the next call

Same day, on the session that adopted fastmcp 4. The plugin's server process imports lazily, so
after `uv sync` replaced fastmcp 3 with 4 under it, every tool answered *No module named
'fastmcp.server.tasks.routing'* — a message about a package, from a tool the caller asked about a
module. `/reload-plugins` fixes it and the rule is simply *reload after a sync*; the finding is that
the error names nothing the caller can act on. The workaround that let the run continue is worth
keeping: a forty-line script that builds the server in-process and drives tools through
`fastmcp.client.Client(server, mode="legacy")` is the whole product surface without the host, and
it is what the unattended run used for every call above.

**Status 2026-09-24: documented, not fixed.** `SYMPTOMS.md` now maps the message to the cause and to
`/reload-plugins`, so an agent that looks it up has the repair. The message itself is unchanged: a
middleware translating `ModuleNotFoundError` would run inside the same swapped environment and can
fail the same way, so it is not worth building on a guess. The durable fix would be a host-side
notice that the plugin's venv changed — a Claude Code / Codex behaviour, not ours.

## F111 — a published card says 24 quotes were read and missed when none could be checked (upstream `S109`)

**Found:** 2026-09-24, reading back `test-sheep/test_late_onset_alzheimers_kunkle2019@0.1.0` ·
**Severity:** medium · **Status:** format-tree `S109` accepted 2026-09-24 as their `RM256`, which is
on their `0.8` branch — close on that release; its root on the fetch side is `S110` (`F108`).
**2026-09-27:** format 0.7.1 (installed) shipped only RM264, the descriptions: `quotes_found` and
`quotes_unchecked` now send a reader to `abstract_only_count`. The shape is kept for 0.7.x, so
`skills/module-publish/SKILL.md`'s read-back step now carries the sentence.

`enrich_literature_pass` reported `quotes_unchecked: 24`. The manifest it fed reports
`quotes_found: 0, quotes_unchecked: 0`, because an abstract-only row stores `quotes_found=0` rather
than null, and the compiler counts only nulls as unchecked. Our tool reports the pass's own number,
which is right. The published record doesn't match it, and only `abstract_only_count: 1` beside it
says why. Nothing to change on our side. `module-publish`'s read-back step is where an author would
notice, so if upstream keeps the shape, add one sentence there.
