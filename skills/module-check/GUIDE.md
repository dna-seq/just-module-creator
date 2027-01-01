---
name: module-check
description: >-
  Compare what the module claims against what the sources say, and record that the question was put.
  Covers which checks exist and what each one reads, the two that deliberately never escalate, how to
  tell a check that was skipped from one that ran over nothing, the attestations that record a check
  nobody could have run, the three passes whose strict gate fires on the usual answer, and the
  mismatches that are decisions rather than defects.
  Triggers: "cross-check", "verify", "check identifiers", "clin_sig conflict", "ACMG SF", "gene
  locus", "validate strict", "why is this a warning", "verification.json", "unverifiable", "skipped",
  "subjects", "did the check run", "strict failed on correct data".
---

# Stage 5 — cross-check what you asserted

**Lifecycle stage:** 5. The second stage that fetches, and the one whose output is a **record** as much
as a verdict.

This stage turns an assertion into a **checked** assertion, and writes down which checks ran — so a
later reader can tell silence from a pass.

## What a finding is, and what it is not

**A mismatch against a source is not a defect report.** Archives lag the edge: a paper is retracted, a
meta-analysis refutes it, a bigger cohort moves the call. A row that disagrees with ClinVar may be
**the module being right and current while the archive is stale**. Conforming it to the source silently
*degrades* the module — and the check then agrees with itself and reports green.

So this stage produces **findings**, and where a human must choose, **decisions**. It does not conform
rows to sources. That is a statement about *evidence*, not a rule against writing: this layer writes,
and editing against a source is legitimate **when there is a reason that outranks the source and that
reason is written down.** An outranked row keeps warning — *somebody decided this* never means green,
because two releases on nobody remembers whether the retraction that motivated it was itself
superseded.

## Before the checks: what is decidable without a source

```
audit_module(spec_dir="spec")           # offline, writes nothing; decisions | clear | not_computed
```

Every gate below this line asks a source. `audit_module` asks the arithmetic instead — the questions
answerable from the authored files alone, which is why it is not a check and does not belong in
`verification.json`. Two unattended curation passes over eighteen real modules found **every** genuine
defect by hand-writing exactly this arithmetic while `validate_module`, `compile_module`, `lint_rows`,
`registry_check` and `registry_validate` all returned green. They were right to: those tools answer
*"will this build?"*, and the modules built.

What it asks: whether `weighting:` says what the `weight` column means (in both directions — an empty
weight column and a deliberately unweighted module are the same bytes); whether any recorded check ran
over zero subjects or was skipped; whether a check counted disagreements and kept none; whether an
`effect_size` is really the Z-statistic of its own p-value under a label saying otherwise; and whether
clinical claims have a paper behind them, over every table that can carry `clin_sig` rather than
`variants.csv` alone.

Its three lists are three different claims, and the third is the one to read carefully.
**`not_computed` is not a pass** — the file that signal reads is absent, so nothing about it is
established. A signal is not a verdict on the work either: a module that raises one is out of date or
undeclared, not broken.

**Then read each row's chain:** `trace_module(spec_dir="spec")`, also offline. It joins every authored
row to the module's provenance ledger (`logs/trace/`, which this plugin's hook writes while you author).
A row of `studies.csv` comes back `traced` (its PMID came back from a recorded search, the article was
fetched, and the quote sits verbatim in it), `contradicted` or `not_traceable`, each with its `why`.
**A `contradicted` row is the one to act on first:** a PMID no search returned is the recalled-PMID
failure, and a quote that is the article's title, or is not in the fetched text, is not a located
passage. Re-read the paper and fix the row, or cite the paper that does support it. `not_traceable`
is an unknown, never a defect: every row written before the ledger existed reads that way. And
`traced` covers the citation only: a traced row can still carry a weight or conclusion nothing
recorded, which the result's `scope` says in its own words.

**State what no edit shows** with `record_decision`: a paper read and set aside, a variant left out,
how a weight was set. Give `basis="read"` with a `passage` copied verbatim from an article fetched this
session, `recalled` when the reason comes from knowledge, or `author` for the person's own decision in
an English paraphrase ("Author decided to ..."). The tool shows that wording to the person to approve;
`approved: false` means they declined it and nothing was recorded, so ask how they would put it and call
again. `approved: null` means no answer was seen (a host that cannot ask, or a dismissed question): it is
kept as stated, so pass only wording they approved in the chat. The question holds the call until someone
answers at the host, and nothing times it out: an open session nobody attends waits until a person reaches
it. So with nobody there, do not state an `author` decision; `waited_s` says how long the question stood.
`trace_module` reads each back as `anchored`, `declared` or
`recalled`. **`anchored` says where a passage is, never that it supports the reason:** it needs the
passage verbatim in a fetched text and naming the variants the decision names. A passage can name the
right variant and say the opposite, and a reason naming no variant (a weight's, usually) reads
`declared`, since nothing ties it to any passage.

**Then hand the module to a reader who did not write it.** Start a fresh agent, never this one, with the
spec directory and this brief, and nothing of your reasoning:

> Read the module cold. First the tables and the shipped files that are not tables (README, the
> licensing notices, the spec's version). Then the `logs/trace/` ledger: for each article fetched,
> fetch it again with `fetch_fulltext`, check its hash against the ledger, and read every anchored span
> beside the row or decision that cites it. Check each judged cell by name (`weight`, `direction`,
> `conclusion`) for a stated basis, and note the search results nobody opened. Only after that, run
> `trace_module` and compare its labels with what you read. Return questions for the author, never
> verdicts: which rows have no chain, which reasons the passage beside them does not support, which
> shipped file contradicts the tables.

The order matters: a reviewer who reads `trace_module`'s labels first is handed a conclusion before
looking, and the check that caught a wrong reason in the hand trial was reading the passage beside it.

## The checks, and what each one actually reads

```
check_identifiers(spec_dir="spec")        # trait CURIEs (OLS4), gene symbols (HGNC), gene <-> chromosome
check_acmg(spec_dir="spec")               # acmg_sf vs the ACMG SF list
check_repeat_bands(spec_dir="spec")       # repeat_alleles.csv bands vs STRchive
check_literature_coverage(spec_dir="spec")  # which papers a variant-literature index holds, per locus
check_pgx(spec_dir="spec", use="non_commercial")      # function_status vs PharmVar and CPIC
check_clinpgx(spec_dir="spec", use="non_commercial")  # pharm_variants.csv evidence_level vs ClinPGx
check_drug_labels(spec_dir="spec", use="non_commercial")  # gene/allele/drug claims vs regulators' labels
check_variant_impact(spec_dir="spec")    # variants vs AlphaGenome's precomputed impact scores
```

**Every one of these writes `verification.json` and none writes an authored cell.** `check_acmg` takes
`sf_list` where you built a snapshot; omit it and a provisioned lane is used. `check_repeat_bands`
is the one to run whenever `draft_from_strchive` wrote the table — that drafter writes loci and leaves
the bands to you, and this checks the bands you wrote against the same catalogue, with no network
request of its own. The two PGx checks
pair the two PGx drafters the same way, and **`use` is required on both**. PharmVar and ClinPGx forbid
sale (CPIC does not, since 0.15), so on their legs `commercial` is refused and `unstated` skips, **unless
`licensing.csv` already declares a use for that source: then the declaration decides and the check runs**.
`check_pgx` also writes a
`licensing.csv` row per source it consulted — a source you checked against is a source the module
records. On a module drafted from CPIC or ClinPGx the leg that reads the drafting release reports
`tautology` rather than agreement; only an edited value is compared. Since 0.15 (RM703) a genotype
the cited ClinPGx deletion cannot host (`A/G` at F508del) warns as unmatched instead of taking the
deletion's level. PharmVar is not a second opinion on
`check_pgx`: it displays CPIC's function, so its agreement with a CPIC draft confirms names only. An
allele a source names with no function (PharmVar's `function not assigned`) is not compared, and
`next_step` counts it with the authored functions no source was found for.

`check_drug_labels` reads a PGx module's gene + drug and allele + drug claims against the labels five
regulators publish (ClinPGx's drug-label snapshot, the `drug_labels` lane). `use` is required here too,
and unlike `check_pgx` it writes no `licensing.csv` row. **Regulators disagree with each other**: for
clopidogrel and CYP2C19 four agencies say Actionable and the EMA Informative, so a finding is two
authorities apart, never a defect in the row. A label stating no testing level is unknown, never a
negative, and an `unplaced` position is a verdict the check declined to reach, not agreement.

`check_variant_impact` reads `variants.csv` against AlphaGenome's precomputed impact (AVI) snapshot,
offline. A PHRED `threshold` asks the AlphaGenome Atlas about the rows whose score interval spans it, and
only those (needs `ALPHAGENOME_API_KEY`, and `use="non_commercial"` or that declaration in `licensing.csv`:
otherwise each such row stays straddling as `not_permitted`). `sides` gives each allele's interval and side. An rsID-only row is scored at its `resolution.csv` placement
(`overrides.csv` applied) where that names a usable locus and the row's genotype calls one of the locus's ALTs, so run
it after `enrich_module`; a placement that moved needs the check run again. A row it could not place (a
reference-homozygous one, for one) comes back `unplaced`, never looked up; `absent_from_snapshot` means looked up and
absent. Each row with no answer keeps its reason, and none is a low score. A model's score is evidence beside an authored
`weight`, never authority over it. A skip never replaces an earlier answer in `verification.json`;
`record_unchanged` says when the record on disk is an older run's.

**Read the denominator, not the conflict list.** `check_pgx` answers `compared` and `routes` (which
leg answered, snapshot or live); `check_clinpgx` answers `compared` and `not_checked`, which is null
exactly when the comparison ran. Zero compared beside zero conflicts is nothing measured.
`check_literature_coverage` answers `answered` out of `total_loci`, the rsIDs it asked: a locus
authored by coordinate is asked by the rsID `resolution.csv` places it at, and one placed nowhere is
listed in `not_asked` rather than counted, so `enrich_module` first is what gets it asked.

The reference-base, `clin_sig` and rsID-currency checks are folded into `enrich_module` rather than
living here — [`module-enrich`](../module-enrich/GUIDE.md) owns them, because only that tier holds a reference sequence.

**Read `gene_locus_conflicts` even when `stale` is empty.** A fabricated row usually pairs a real gene
name with a real-but-unrelated rsID: both halves pass their own check, and only the *relationship* is
false. If `gene_locus_check_skipped` is non-null the comparison never ran, which is not a pass.

⚠️ **CHECK — a check is only as wide as the table it reads.** `check_identifiers` reads every
authored table that carries a `gene`, `trait_efo_id` or `pgs_id` column, and its `tables_read` says
which it actually read; a table present but unparseable is in `tables_unreadable`, and its ids went
unchecked. The shape recurs across the toolchain, and three instances of it are closed — this one,
`stats.genes` reading every gene-bearing table, and a redundancy advisory saying when its checker
cannot see your table — while `enrich-pgx` still never opens `diplotypes.csv`. **Naming a check without naming its scope is how
a reader over-trusts it**, and the fix for the reader is the same either way: ask what the checker
loads before reading a green run as agreement.

## Severity, and the two that never escalate

`--strict` escalates a finding to a refusal; `--best-effort` (the default) warns and carries on.

**Two deliberately never escalate — the ClinVar `clin_sig` and the allele-function comparisons.**
Failing would make the format arbitrate between expert panels. Two opinions differing is not a factual
error, and ClinVar is not truth: a curator who has read the primary literature may correctly disagree
with a one-star submission. The finding carries ClinVar's **review-star count** so you can weigh it.

🚧 **ROADWORKS — three passes fire their strict gate on the *usual* answer**, so `--strict` there is a
run that fails on correct data:

| Pass | The gate fires when | Reality |
|---|---|---|
| clinical assertions | a resolved allele has no ClinVar record | true of most alleles — the error says so itself |
| GWAS effects | `unusable` or `p_value_underflows` | `hfe_hemochromatosis`, a shipped flagship, fails today on **six** Catalog underflows |
| gene metrics | gnomAD has no constraint row for a gene | ordinary |

**Guard:** run these three at their default; if a pipeline sets `--strict` globally, exempt them **by
name**, and never read the failure as *"the module is wrong"*. The GWAS ladder has no test coverage in
either direction.

🚧 **ROADWORKS — `enrich_pgx(mode="strict")` does not raise.** `mode` is stored and never read, while
`PgxEnrichmentError`'s docstring and the CLI's `--strict/--best-effort` help both advertise a failure.
**Guard:** never gate a pipeline on it; read the conflicts yourself. This is why `check_pgx` exposes
no `mode` at all — a `strict` that cannot fail would be a gate the surface advertises and does not have.

## `check_acmg` needs its list, or it answers nothing

**And it will not tell you that by looking clean — read `version` first.** With no list obtained,
every row is `unchecked`, so the tool reports `version: null`, `checked: null`, `clean: null` and a
`skipped` sentence. Upstream's own report returns `clean=True` in that state, because its `clean` is
*no mismatches* and an unchecked verdict is not a mismatch; the tool re-derives it rather than
passing it through (filed as format-tree `S100`). **A green here that names no version compared
nothing.**

NCBI's page serves SF **v3.2** while ACMG has published **v3.3** — it lacks `ABCD1`, `CYP27A1` and
`PLN`. Without a built list every disagreement comes back `unverifiable` rather than as a finding.
`provision_caches` builds the lane, or build the snapshot once:

```bash
just-dna-enricher acmg build <workbook.xlsx> --out acmg/
```

and pass it as `sf_list`; the check then also stops needing the network. **`acmg_sf` is gene-level list membership**: if the row is
about a variant in a listed gene that is not itself a reportable finding, leave the cell **blank** —
blank means *not stated*, and ACMG scopes some entries more narrowly than the gene.

## Telling a skipped check from a check that found nothing

**A check that could not run is not a check that passed.** The record distinguishes them and you must
read it that way:

| In the record | Means |
|---|---|
| `subjects: 0`, **no** `skipped` key | it **ran**, over nothing |
| a `skipped` key | it **did not run**, and the key says why |
| `unchecked` / `null` in a report | the question was never put |

Two `clin_sig` skip reasons that read alike and are not:

- *"this module declares it was drafted from the very snapshot the check reads"* — the licence row's
  `dataset` names the release the rows came from, so every value would be matched against its own
  source and the answer would be zero whatever the data said. **A guaranteed zero looks like evidence
  without being any.** Once a human has edited those calls, enrich with `strict=true`: it does the
  look-up and reports which cells are still copies, which were edited, and which conflict.
- *"no ClinVar snapshot this run"* — nothing was compared because there was nothing to compare against.

**Every check member has a live emitter except `gene_disease_validity` and `dosage_sensitivity`,
which are RESERVED** (RM72). Name the two exceptions rather than a ratio: measured on 2026-09-11
against the installed enricher it is 24 of 26, where the same walk answered 23 of 25 eight days
earlier — both halves keep moving, so a fraction copied out of any of them is
wrong within the week. The widely-cited *"five of seventeen"* is stale in the corpus README.

## Attestations that record a check nobody could have run

The record is only worth what its narrowest claim is worth, and three known cases inflate it:

1. **`enrich_pgx` grading CPIC's own table** — a draft pinned to a source, compared against that source.
2. **`hints._flag_advisory_columns` naming checkers that cannot see the table quoted** — the advisory is
   keyed on a bare column name, so it prints on tables its named checkers never open.
3. **`enrich_facts` collapsing "no constraint published" into "not asked"** — two different states in
   one cell.

**Guard:** when you read a green attestation, ask **could this check have failed?** If not, it measured
nothing, and that is worth saying in the README rather than leaving for a reviewer to discover.

### The one check the compiler cannot make, and this layer does

**No compile sees a quote repeated across every row citing a paper.** Two spec directories differing
*only* in `provenance_quote`, one honestly located and one all article titles, compile alike, and a local
copy of four modules carried **3668** title-quotes that way (none reached a public version). The literature pass catches
one shape of it, the article's own title, and only when it is asked for: `enrich_literature_pass`, or
`registry_check(literature=true)`, whose `non_blocking` names the papers.

**So this layer computes it** (`RM17`). `lint_rows` and `validate_module` both report a **warning**
naming any PMID whose every quoted row carries the same passage, with the row count and the first few
words so you can recognise the paper; `registry_check` and `registry_validate` carry it as one line. It reads `studies.csv` alone, offline, and deliberately not
`literature.csv`, whose counters are stale on every module that has the problem.

**It is keyed on the shape, not the string** — the next variant of this is one real sentence pasted
onto 2,000 rows, and a rule that only caught the title would miss it. Confirming that the repeated
string *is* the title needs `lookup_citation`, a network call, so it belongs where a round trip is
already being paid for rather than in the offline linter.

**Read it from `authored_findings`, not from `warnings`.** `validate_module`'s `warnings` transport
upstream's own strings field-for-field, and mixing a finding *we* computed into that list would make
it impossible to tell which layer spoke. Every finding carries `source`: `upstream` or
`just-module-creator`. An authored finding does **not** move `valid` — the compiler would still build
the module, which is the whole point of it being visible here.

**A blank quote is not the defect.** The remediation that found this located passages for 21 of 859
rows — a 2–3% yield, *inverse* to row count — so mostly empty cells is the honest result, and the
check counts only rows that carry a quote.

## Counting findings honestly

**The `faf95` arithmetic warning reaches `manifest.compilation.warnings` once.** The check runs in
`validate_spec` and again on the compile side, and the compile side dedupes it — so count it once.

**A duplicate `(source, layer)` row in `licensing.csv` is an ERROR**, in `validate` and in `compile`
alike, in both modes:
`licensing.csv: duplicate row for key ('clinvar', 'annotation')`. An inherited module may carry one —
possibly with the opposite `commercial_use` — and stop compiling on the first run: that is the pair
being noticed, not the module breaking. Which of the
two rows is right is a decision, not a merge: `licensing.merge_sources_csv` keeps the LAST row under
the key, which is exactly the wrong tool where the two disagree. One source at two layers is
untouched, which is why the key is a pair.

**Findings aggregate by reason with a count**, never one per row. A wall of near-identical warnings is a
bug worth reporting upstream rather than filtering.

## Run the checks after you close, not before

`close_module` **drops** any check record attested over bytes that no longer match — correct, because
carrying it across would re-bind a claim to different bytes — and it reports the loss only in
`CloseResult.dropped_checks`, which is not a compile warning and never reaches `manifest.verification`.
**15 of 16 reference examples record zero checks.**

So the order is: close, then check, then read `dropped_checks`. [`module-close`](../module-close/GUIDE.md) owns the closure itself.

## What needs a pilot, and what you may simply fix

**Apply it and say nothing:** building the ACMG snapshot so the check can answer at all; exempting the
three passes above from a global `--strict`; re-running a check that reported `skipped` for a reachable
reason; deduplicating a doubled warning before reporting a count; deleting an old `panel:` block once
`panel_block_deprecated` says it can go.

**Surface it, and let a pilot settle it:**

- **Every `clin_sig` and allele-function disagreement.** These are two authorities differing, and the
  module may be the current one.
- **Every `gene_locus_conflict`** — a lookup cannot know *which half* is wrong, and fixing the gene and
  fixing the rsID give different modules.
- **A stale identifier.** A rename is what an author needs to *see*; rewriting it destroys the evidence
  that it moved.
- **Whether an attestation that could not have failed should be published as one.**
- **The reason that outranks a source**, whenever you do edit against one — and once you have
  decided, **record it**: `record_override(spec_dir, variant_key, field, authored_value, source_name,
  reason, recorded_by)` writes it into `provenance.json` and logs the move into
  `logs/authoring.log`. Call it **in response to a reported mismatch, never ahead of one**: a row
  markable as outranked before the check runs would destroy the only signal that catches the other
  pathway, which is an ordinary hallucination or a stale recollection. It records; it does not
  silence. `review_queue` reads the records back, and `module-revise` consumes that queue.

## What this stage cannot do

**It cannot tell you the module is true.** It compares cells against archives; both can be wrong, and
the archive can be behind.

**It cannot check what it does not read.** Bin rows, diplotype-only modules and any table outside a
check's scope are simply unexamined — and look identical to examined ones.

**It cannot see a vacuous cell.** A quote that is a title, a coordinate copied from the source that
verifies it, a `false` written where the terms were unknown: every one passes.

**It cannot repair, and neither should it.** The authored value survives so the evidence of the
disagreement does.

## Symptoms

`../module-101/references/SYMPTOMS.md` maps upstream message text to cause and action:

- *"`unverifiable:` …"* and *"the list read is ACMG SF v3.2 but v3.3 is published"* — **not a finding
  about your module.** Build the snapshot.
- *"clin_sig cross-check not run: this module declares it was drafted from the very snapshot the check
  reads"* — working as intended, and more honest than a guaranteed zero.
- *"clin_sig cross-check not run: no ClinVar snapshot this run"* — a different sentence with a different
  meaning.
- *"`clin_sig` differs from ClinVar's"* and `--strict` did not fail — deliberate.
- *"N ClinVar citation(s) skipped: the id ClinVar filed under PubMed is not a PMID"* — a source defect,
  counted rather than listed.

## Where to go next

| You need | Load |
|---|---|
| the reference-base and rsID-currency checks | [`module-enrich`](../module-enrich/GUIDE.md) |
| the closure these records bind to | [`module-close`](../module-close/GUIDE.md) |
| what a record means, field by field | [`module-tables`](../module-tables/GUIDE.md) → `references/verification.md` |
| the tables that record rather than adjudicate | [`module-tables`](../module-tables/GUIDE.md) → `references/{clinical_assertions,gene_validity}.md` |
| what may honestly go in a quote | `find-evidence` |
| a module that already exists, and where a reviewer starts | `module-revise` |
