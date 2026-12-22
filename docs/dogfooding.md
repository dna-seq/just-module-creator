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

## F311 — `provision_lanes` and `provision_mb` are described as what it would cost *here*, and come from an answer that cannot know

**Found:** 2026-12-22 05:15-05:30Z, tester, plugin 0.48.51, installed copy, stdio · **Severity:** medium (an author sizing a laptop seat reads `0` for a 15 GB pull) · **Status:** open, ours, with an upstream half. Asset `assets/registry_caches_provision_cost`.

`CacheLaneRow.provision_lanes` is documented as *"The lanes provisioning this one would pull here,
itself included"* and `provision_mb` as *"What provisioning it would cost here, in MB … Null when
not stated, which is not free."* Both are filled straight from the registry's per-lane answer
(`tools/proxy.py`: `getattr(far, "provision_lanes", None) or []`, `getattr(far, "provision_mb",
None)`), and `registry_caches` costs one **anonymous** request — the instance is never told what
this machine holds.

Measured on two machine states, the same installed 0.48.51, one call each:

| lane | this machine (19 of 20 lanes) | `JUST_DNA_PIPELINES_CACHE_DIR` at an empty dir (0 of 20) |
|---|---|---|
| `ensembl` | `local: true`, `approx_mb: 15000`, `provision_lanes: []`, `provision_mb: 0` | `local: false`, `approx_mb: 15000`, `provision_lanes: []`, **`provision_mb: 0`** |
| `ensembl_rsid_index` | `local: false`, `provision_lanes: ["ensembl_rsid_index"]`, `provision_mb: 6100` | `local: false`, `provision_lanes: ["ensembl_rsid_index"]`, `provision_mb: 6100` |

**The pair does not move with what this machine holds** — which is the whole of what "here" would
mean. On the emptied machine `local_count` falls to 0 and `unreachable` correctly grows to
`["ensembl_rsid_index", "ipd_imgt_hla"]`, so the rest of the row *is* local-aware; these two fields
are not.

The cost lands on the author the tool is for. A laptop seat with no lanes reads `provision_mb: 0`
for `ensembl` beside `approx_mb: 15000`, and `0` is not the documented "not stated" — the model
says that case is `null`, *"which is not free"*. So a number that cannot be about this machine is
read as a free pull of 15 GB.

Our half is the description: it promises a local reading of a field we pass through. The upstream
half is whether the registry means something else by it (a lane it will not serve, so provisioning
is the author's only route) — in which case the name and our wording are both wrong rather than the
value.

## F310 — the server's own "which wire am I on" test reads false on the 2026-07-28 wire, so `record_decision` took `ctx.elicit` and held the session 35m 23s

**Found:** 2026-12-22 04:26:46-05:02:09Z, tester, plugin 0.48.49, installed copy, Claude Code 2.1.354, host MCP, unattended seat · **Severity:** high (the session stops; and the same test gates the token-storage refusal) · **Status:** open, ours. Asset `assets/record_decision_approval_blocks`.

One `record_decision(basis="author")` call, made to run the round trip the liaison asked for
(653705590), returned `approved: null` through the `action == "cancel"` arm. The host's own MCP log
— `~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`
— is the witness for what the tool answer does not carry:

```
04:26:46.091Z  Calling MCP tool: record_decision
04:26:46.145Z  Received elicitation request: mode=form fields=["value"]
04:27:16.092Z  Tool 'record_decision' still running (30s elapsed)      … every 30s …
05:02:09.710Z  Tool 'record_decision' completed successfully in 35m 23s
```

It ended because the lead found the pane and pressed Esc (653770355). **One call, one completion,
no second call** — so the tool did not return an `InputRequiredResult` and get called again with
the answer. It awaited `ctx.elicit` inside, which is the `not on_modern_wire(ctx)` arm.

**And the connection is on the modern wire.** `MODERN_PROTOCOL_VERSIONS` is exactly
`('2026-07-28',)`, and every one of the 103 negotiation lines in that log directory, today's
included, says `connected on 2026-07-28`. So `on_modern_wire(ctx)` — `rc.protocol_version in
MODERN_PROTOCOL_VERSIONS` — evaluated **false on a connection that is modern**.

The log names the likely cause in the same breath:

> *"stdio server rejected initialize after the version negotiation probe timed out, then answered
> a second server/discover on the same process; connected on 2026-07-28 without restarting it"*

Initialize never completed on that process, so nothing populated `request_context.protocol_version`
for the requests that followed. The wire is modern; the server's reading of it is not. (That the
negotiation goes this way at all is the host's business, not ours — what is ours is a wire test
that answers from a field a skipped initialize leaves unset, with no fallback and no uncertainty.)

Two consequences, and the second is worse than the first:

1. **F172's non-blocking path is bypassed exactly where it exists to help.** The `InputRequiredResult`
   branch is written, tested and correct, and never runs on this host. The tool falls to the arm
   whose wait nothing bounds, and an unattended seat stops until a human reaches its pane. The seats
   base forbids a seat the client's question dialog for this reason; `AskUserQuestion` is hooked off
   for a seat, and an elicitation from our own server reaches the same pane by another road.
2. **`auth.session_state_persists` gates the token refusal on the same test** — `if not
   on_modern_wire(ctx): return True`. On this very connection (2026-07-28, stdio, no session id,
   so a stored token is gone by the next call) that guard returns **true**, and the refusal written
   to stop a success the next call cannot find does not fire. Derived from the code path, **not
   exercised**: I did not authenticate to see a token stored, and would not unattended.

Also worth separating from the above: F166's `cancel` arm now covers two opposite cases under one
wording — its own comment names `claude -p` answering *"in about a millisecond, with nobody
there"*, and a 35-minute block lands in the same `approved: null`, indistinguishable from the
answer alone. A caller deciding whether to retry needs them apart.

Not filed as a repair because the choice is a decision: make the wire test fall back (a `server/discover`
answer, or treating an unset `protocol_version` as unknown rather than as legacy), refuse to ask when
the caller cannot wait, or keep asking and say in the description that the tool can hold the session.
The `accept` half (a reply carrying `content.value is True`) stays untested — it needs the person at
the pane, and re-firing unattended would stop the session again.

## F309 — a dry run that would write nothing still ends "Re-run with dry_run=false to apply"

**Found:** 2026-12-22 04:05-04:25Z, tester, plugin 0.48.49, installed copy, host MCP · **Severity:** low (the counts in the same answer contradict it) · **Status:** open, ours. Asset `assets/supplement_two_level_header`.

`draft_from_supplement(dry_run=true)` on the Zulu/AADM T2D supplement (asset: Chen J et al. 2019,
PMID 31049640, ESM Table 3 saved from row 3) read 40 rows — 37 loci and three footnote lines — and
found none of them addable:

```
40 rows read; 0 terms would be added
forward 0 (including 0 no_witness), flipped 0, stubbed 0, refused 40, zero dropped 0
next_step: "Preview only, nothing written. Re-run with dry_run=false to apply."
```

The preview invites the apply that its own counts say will write nothing. The honest sentence is
already written, one arm down:

```python
elif dry_run:
    next_step = ("Preview only, nothing written" + (f"; {stubbed} term(s) would be stubs to decide" if stubbed else "") + ". Re-run with dry_run=false to apply.")
elif not result.added:
    next_step = ("Nothing was drafted. `source_findings` says how many rows were read and why "
                 "none was written; `withheld` counts them by reason.")
```

`elif dry_run` precedes `elif not result.added`, so the second arm is reachable only on an applied
run — after the author has spent the call the preview existed to save. Unchanged in 0.48.50; the
build-mismatch case is not affected, because `_build_mismatch_next_step` branches above both and
0.48.49 already gave it a dry-run wording of its own (RM169).

This is a wording order, not a behaviour: nothing was written, and `withheld` and `source_findings`
both say why.

## F308 — a two-level header has no row to save from, and nothing can name the columns the save left blank

**Found:** 2026-12-22 04:05-04:25Z, tester, plugin 0.48.49, installed copy, host MCP · **Severity:** medium (the shape is ordinary in GWAS supplements, and the only route out is an edit outside the tool) · **Status:** open, ours. Asset `assets/supplement_two_level_header`.

Deliberately measured on a second paper: RM167 and `save_estimate_column` were built against Bell
2021, so measuring there again would measure the tool against the case it was shaped on. Chen J et
al. 2019, *Genome-wide association study of type 2 diabetes in Africa*, Diabetologia, PMID
31049640, doi:10.1007/s00125-019-4880-7 (identity read back from `lookup_citation`). Its ESM Table
3 reports the same three statistics once per cohort, so its header is two rows deep and neither
row names the whole table:

```
save_from_row=2 → SNP,Chr.,"Position (bp, build 37)",Alleles^a,,Locus/nearest gene(s),Zulu GWAS,,,AADM GWAS,,,Meta-analysis,,,,
save_from_row=3 → ,,,Risk,Other,,Risk allele frequency,p-value,OR (95% CI),Risk allele frequency #2,p-value #2,OR (95% CI) #2,…
```

Row 2 names the keys and blanks every statistic; row 3 names the statistics and blanks SNP, Chr.
and Position. `read_supplementary` saves one row as the header, so one half is always unnamed.

**The save reports every rename and no blank.** On the row-3 save, `saved_renamed_headers` lists
all five numbered duplicates (`p-value #2`, `OR (95% CI) #3`, …) and `saved_estimates_split: 37`
says the interval split worked; nothing in the answer says that five of the 20 written fields
(columns 0, 1, 2, 5 and 16 — SNP, Chr., Position, Locus/nearest gene(s) and one padding column)
carry no name at all. `supplementary._distinct_headers` knows it — its docstring reads *"Blank
names are left blank; nothing binds them"* — and keeps it to itself.

**Neither argument reaches the gap.** `columns` binds `FIELD=HEADER`, and a blank header has no
name for the right-hand side: `columns=["rsid="]` is refused, *"expected one --column FIELD=HEADER
per field, got 'rsid='"* (re-confirmed on 0.48.49; that is upstream's CLI flag name reaching an MCP
caller, and the same empty-binding shape upstream sized as RM627 for F303). `ignore_columns` drops
a column and never renames one.

What the author gets is a full-table refusal:

```
40 rows read; 0 terms would be added … refused 40
missing locus: 37 (line 2 '', line 3 '', line 4 '', line 5 '', line 6 '' and 32 more)
empty effect_allele: 3 (line 39, line 40, line 41)
columns dropped: 13 (, Risk allele frequency, p-value, OR (95% CI), …)
```

The 37 are every locus the table has; the 3 are its footnote lines, refused by name rather than
invented into terms (the Cho 2024 nit, repaired with `save_to_row`). So no real row survives, and
the drafter is right per row — with no rsID column bound there is no locus. The gap is one level
up: the only way to a readable table is a hand edit outside the tool, which is the shape F303's
`ignore_columns` repair removed for the single-level case. Unchanged in 0.48.50
(`supplementary.py` does not differ between 0.48.49 and 0.48.50).

Not filed as a repair because what the repair should be is a decision: a second header row to
merge down (`save_header_rows=[2, 3]`, joining `Zulu GWAS` + `p-value`), a `save_rename_columns`
by position, or binding by position in `columns`. Each changes a different surface.

## F298 — `compile_module` now names the whole toolchain to its caller, and still writes an artifact that says nobody compiled it

**Found:** 2026-12-21 16:00-16:01Z, tester, plugin 0.48.46, installed copy, host MCP · **Severity:** low (the author is told; the consumer who downloads the artifact is not) · **Status:** open, ours. Asset `assets/compile_built_with`.

The new field does what it says to the caller. A strict compile of `data/interim/r82_quote` (a copy of `assets/fto_bmi` carrying the written `provenance_quote`) at 16:00:10Z answers

```
"built_with": {"just-module-creator": "0.48.46", "just-dna-format": "0.12.1",
               "just-dna-compiler": "0.12.0", "just-dna-enricher": "0.12.0"}
```

and its description reads *"The plugin and just-dna releases (format, compiler, enricher) this server compiled with … `toolchain` names only polars and python; this names the rest."*

The artifact it wrote in the same call does not carry any of it. `manifest.json`'s `compilation` block has `compiler_version: "just-dna-compiler 0.12.0"`, `toolchain: {"polars": "1.44.2", "python": "3.14.8"}` — and **`compiled_by: null`**. The string `built_with` appears nowhere in the manifest.

That is the half of [#12](https://github.com/dna-seq/just-module-creator/issues/12) a consumer meets: its own complaint was that *"a consumer whose own environment had moved to a newer just-dna saw nothing saying its artifact was written by the plugin's older one, nor which cached plugin copy served the session"*, and a consumer reads the manifest, not this session's tool result.

Upstream already has the slot and we pass nothing into it: `just_dna_compiler.compile_module(..., compiled_by=…)` is *"Provenance tag for the manifest (e.g. marketplace-server)"*, and `_shared.compile_pinned` calls upstream with `resolve_with_ensembl`, `ensembl_cache` and `strict` only. Nothing in the plugin reads or writes `compiled_by`.

What to write there is a decision, not an obvious fill, which is why this is reported rather than patched: the compiler's own verify can *"Demand compile_success and compiled_by=marketplace-server"* for a server-built artifact (`just_dna_compiler/cli.py:260`), so a local tag has to be one that cannot be mistaken for the registry's.

## F297 — `rsid_live_asked: true` on an answer whose own usage line says the dbSNP batch was replayed, not asked

**Found:** 2026-12-21 15:54-15:58Z, tester, plugin 0.48.46, installed copy, host MCP · **Severity:** low (the truth is in `answer_usage`, in the same answer) · **Status:** open, ours, with an upstream half. Asset `assets/region_rows_and_rsid_currency`.

The field, new in 0.48.46: *"Whether `rsid_state` came from a live dbSNP batch: true a completed one, false the batch failed and the dbSNP history lane answered instead (an outage), null no live batch was asked (an offline lookup). The same state from opposite histories."*

Two `lookup_variant` calls four minutes apart, both `rsid_live_asked: true`:

| rsID | `rsid_live_asked` | that answer's own `answer_usage` |
|---|---|---|
| rs1800562 (HFE C282Y) | true | `Answer store … db=snp release=Build250306-1408.1 stored=1 live=0` |
| rs1061170 (CFH Y402H) | true | `Answer store … db=snp release=Build250306-1408.1 stored=0 live=1` |

The first spent no request: the answer store replayed a stored `esummary` under a pinned release, so nothing was asked of dbSNP, and the flag that exists to say whether it was reads the same as for the call that did ask. Upstream sets it from `batch.failure is None` (`just_dna_enricher/identifiers.py:882`) and its own docstring names one such case — *"A completed batch sets `live_asked=True` even when history supplies the verdict"* — while the store's replay is a third case neither text names.

The value's job is attribution, which this layer's rule puts above convenience: a routed answer may not hide who answered it. Ours: say what `true` means (a batch that completed, which the answer store may have served without egress) and point at `answer_usage` for whether anything was spent. Upstream's: a replay is not a live ask, and the two deserve different values.

## F296 — `lookup_variant` documents an `rsid_state` value it never returns

**Found:** 2026-12-21 15:54-15:58Z, tester, plugin 0.48.46, installed copy, host MCP · **Severity:** low (an author switching on the documented word matches nothing) · **Status:** open, ours. Asset `assets/region_rows_and_rsid_currency`.

The field: *"current | merged | withdrawn | absent — or null if unchecked."* Both real calls answered `rsid_state: "live"`, for rs1800562 and rs1061170.

`live` is upstream's word (`just_dna_enricher/identifiers.py:174`, `state: str  # live | merged | absent | withdrawn`), passed through untouched (`routing.py:468`, `getattr(status, "state", None)`), and the registry client switches on it too (`just_dna_registry/client_cli.py:1314`, `report.rsid_state != "live"`). Nothing anywhere maps `live` to `current`, so the one state an author meets on a healthy rsID is the one the description does not list, and the word it does list is returned by nothing.

The line dates from the server's first commit (`a6dd6d9`, 2026-08-11), so it has never matched. It is also a vocabulary written into a description by hand, which is what §2 asks us to generate or guard rather than keep. `F191` is the other defect on this field and is upstream's: the value `live` itself is wrong for an rsID dbSNP classifies unsupported. Naming the word correctly does not settle that, and settling that does not name the word.

## F290 — `write_provenance_quote` says the quote could only be checked against the abstract, in the same answer that checked it against the fulltext

**Found:** 2026-12-21 00:04-00:06Z, tester, plugin 0.48.45, installed copy, host MCP · **Severity:** low (the write is correct; the reader is told the check was weaker than it was) · **Status:** open, ours, with an upstream half. Asset `assets/quote_write_checked`.

Writing a located passage into `assets/fto_bmi`'s one row (PMID 26287746, rs1421085) returns `text_source: "pmc_bioc"`, `verbatim: true` and `rows_written: 1`, and beside it this finding, carried from upstream's citation lookup: *"not open access: a quote can only be checked against the abstract, where a miss is not a verdict"*. The passage was checked against the whole article.

Europe PMC marks the paper not open access and has no fulltext for it; our fetch falls through to PMC's BioC copy, which is why `text_source` is `pmc_bioc`. Upstream emits the sentence whenever `open_access is False` and an abstract exists (`just_dna_enricher/lookup.py`), with no knowledge of what the caller then retrieved — true where it is written, false where we carry it.

Both halves are small. Ours: the note belongs with the retrieval that justified it, so an answer whose `text_source` is not `abstract` either drops it or says what it really means (Europe PMC does not list this paper as open access; the check used PMC's copy). Upstream's: the sentence states the caller's options rather than its own finding.

The refusals themselves hold, and the write is clean: a paraphrase one word off is refused, the article's own title is refused although verbatim, a key the module does not carry is refused before any request, `quote=null` clears offline and keeps `curator`, and the published log line carries a hash and a length, no path and no paste.

## F277 — `registry_lane_lookup` says no licence is stated for ClinVar, MITOMAP, CIViC, STRchive and gnomAD rows, all of which have one

**Found:** 2026-12-16 14:10-14:12Z, tester, plugin 0.48.39, polygon, host MCP · **Severity:** medium (a CC BY lane's attribution duty is not shown where its rows are read, and public-domain rows read as unlicensed) · **Status:** our half done 2026-12-16 (the texts; not the value), open upstream; rechecked on registry 0.39.0 2026-12-21 16:20Z and unchanged. Was open, both: the registry serves the wrong field as the lane's terms (to the liaison); `tools/proxy.py` renames it `licence` and `models.LaneLookup` explains the null (the lead's). Asset `assets/lane_lookup_terms_null`.

The description: *"The lane's `licence`, its notice and its `redistribution` status come with every answer."* The field: *"Null means none is stated for this lane."* A MITOMAP row comes back with `licence: null`; the installed enricher's `MITOMAP_TERMS` says CC-BY-3.0, "Attribution is the one condition". The registry passes on `CacheLane.terms`, which the enricher documents as *"the declared-use gate, not the licence"*: null where the licence refuses no declared use. So null means "nothing to refuse" on these lanes and "nobody has stated any" on `mane` and `acmg`, and the tool gives both the second reading.

**Recheck on the polygon, 2026-12-21 16:20Z, plugin 0.48.46, registry 0.39.0.** The upstream half holds. The `mitomap` lane still answers `licence: null`, `licence_notice: null`, `licence_url: null`, `redistribution: null`, `terms_from: "registry"`, while the installed enricher's `MITOMAP_TERMS` says CC-BY-3.0. Our half reads as it should: the description now says *"A null `licence` is not 'unlicensed': the source may still ask for attribution"*, and names the field `licence` rather than the registry's `terms`.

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

**Re-probed 2026-12-19 on 0.48.43: still reproduces** — `lookup_variant(rsid="rs2152382691")` answers `rsid_state: "live"` from a live dbSNP call, and the offline route says `null` instead, which is the honest shape.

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

