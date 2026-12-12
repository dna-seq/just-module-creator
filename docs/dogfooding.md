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

## F201 — `refresh_sidecar` refuses gene_metrics.csv without `use` because "'unstated' silently skips the source", and it does not

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/refresh.py`, to the lead). Asset `assets/refresh_first_fill_hfe`.

Asked for `gene_metrics.csv` with no `use`, the tool refuses: *"`use` is required for gene_metrics.csv:
enrich_dosage_sensitivity reads a licence-bearing source ... There is no default because both possible defaults are
wrong — 'unstated' silently skips the source, and anything else asserts a position you may not hold."* On a copy of
the HFE reference example, `use="unstated"` ran both passes and wrote ClinGen's HFE dosage row
(`haploinsufficiency: autosomal_recessive`) with `declared_use_applied_to: [enrich_dosage_sensitivity]`, and a ClinGen
licence row reading `declared_use=unstated`. `use="commercial"` on a second copy wrote the same facts
(`fact_signature_after` equal, `sha256:5e2017a4…`); the one difference is that licence cell. So the refusal makes an
author state a licence position to get data whose terms allow every use, and the reason it gives describes a skip
that does not happen.

Why: upstream's gate (`licensing` fetch gate) skips under `unstated` only a source whose terms forbid sale.
`CLINGEN_TERMS.commercial_use` is `True` (CC0-1.0), and `enrich_dosage_sensitivity` does not consult the gate at
all; it only records the declaration. Our `SidecarPass("enrich_dosage_sensitivity", reads_licence_bearing_source=True)`
is a hand-written fact about a source's terms, which the enricher's `*_TERMS` constants already state. The same flag
sits on `enrich_gwas` for `gwas_effects.csv`; `GWAS_CATALOG_TERMS.commercial_use` is `None`, where upstream's gate
says *"no declared use changes that"*. Run: a first fill of `gwas_effects.csv` on a third copy with
`use="unstated"` wrote 200 rows from the Catalog (`declared_use_applied_to: [enrich_gwas]`), so it skips nothing
there either; `enrich_gwas` does not consult the gate, and only the declaration is recorded. The same sentence
is in `_shared.normalize_declared_use`'s docstring, where it is true only of a source that forbids sale.

## F202 — a first fill tells the author "The source added these" about a copy that did not exist

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP · **Severity:** low · **Status:** open; ours
(`tools/refresh.py`, to the lead). Asset `assets/refresh_first_fill_hfe`.

Every first fill this probe ran (frequencies, resolution, gene_metrics, literature on the HFE copy) answers
`capture: null` and `next_step` *"There was no sidecar to capture, so this was a plain derivation and nothing was at
risk"*, and in the same answer the warning *"156 row(s) are on subjects your copy did not have. The source added
these."* There was no copy. Read as drift, it says the source changed its answer, which is what `refresh_sidecar`
teaches as the one signal to look for (*"Read `signature_moved` first. It is the canary"*). `signature_moved` is
`null` there, rightly. On a first fill `only_in_rederived` also lists up to 40 rows with every cell (about 45 KB of
answer for `frequencies.csv`), nothing to compare them against.

## F203 — `refresh_sidecar` says literature.csv's pass is "sized by how much has been published"; it is sized by the module's citations

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP · **Severity:** low · **Status:** open; ours
(`tools/refresh.py`, to the lead). Asset `assets/refresh_first_fill_hfe`.

The docstring: *"`literature.csv` and `gwas_effects.csv` run passes sized by how much has been published rather than by
the rows you wrote"*; the code comment above `corpus_sized=True`: *"`enrich_literature` searches per variant across
the whole corpus."* A first fill on the HFE copy wrote 19 rows, one per PMID its `studies.csv` cites (19 distinct
over 33 rows, set-equal), and `answer_usage` reads `db=pubmed ... live=19`. Upstream's `enrich_literature`
docstring: *"Fill `literature.csv` from the citations a module makes."* It searches nothing; it checks each cited
PMID (plus DOI and full-text checks per PMID). A literature refresh is therefore bounded by the author's own
citations, which the five-of-seven split puts on the wrong side, and the corpus-cost notice the tool sends before
it runs overstates the bill.

## F204 — `draft_from_pubmind` says it "always skips" and "writes nothing whatever you pass"; under `use="commercial"` it wrote 15 rows and a NonCommercial licence row

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/passes.py` docstring, `skills/module-draft/GUIDE.md`, to the lead). Asset
`assets/pubmind_hfe_draft`.

The docstring: *"**Its licence is unknown, so today this always skips.** Measured 2026-09-12 ... this returns
`skipped=true` and writes nothing whatever you pass."* `module-draft` repeats it: *"`draft_from_pubmind` always skips
today, and that is upstream's gate rather than your mistake."* On a copy of the HFE reference,
`draft_from_pubmind(genes=["HFE"], use="commercial")` answered `skipped: false` and wrote 15 `variants.csv` rows
(`written: true`, each with `genotype=<<REPLACE>>` and a PubMind `clin_sig`) and a `pubmind` licence row:
`CC-BY-NC-ND-4.0`, `commercial_use=false`, `declared_use=commercial`. Its own warning says the terms now: *"It may not
be sold, so a module carrying these values compiles only under a non-commercial declaration"*. The skip was never
upstream's: `S99`'s answer (format `CONSUMER_SUGGESTIONS_HISTORY.md`) is *"does not reproduce on the drafter"*, since
the drafter never calls `check_declared_use`, which gates a fetch (RM320, *"acquisition-gate-is-not-a-read-gate"*);
the terms were stated by WGLab on 2026-09-28 and are now reported (`pubmind_draft.py`: *"So the terms are *reported*
and the draft proceeds"*). Our docstring and the guide kept the measurement S99 corrected. An agent reading the docstring will not call the tool, or will read a written draft
as impossible; one that does call it under `commercial` gets rows its declaration cannot ship, told only in a
warning. Checked: with the 15 placeholders filled by hand on a second copy, `compile_module(strict=false)` refuses: *"licensing: ['pubmind'] contribute annotation-layer content under terms that forbid sale, and this module records no non-commercial declaration for them. Re-run the enricher with a declared use (`--use non-commercial`)"*. So the gate holds and the cost is a draft the author must redo; that refusal's remedy names a CLI flag, and its `on_this_surface` maps only `close`, not the `use` argument of the tool that wrote the row.

## F205 — `draft_from_pubmind` says "306 of 41 position(s) the corpus speaks about could be mapped to a coordinate"

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** low ·
**Status:** open; ours (`tools/passes.py`, `draft_from_pubmind`, to the lead). Asset `assets/pubmind_hfe_draft`.

`draft_from_pubmind(genes=["HFE"])` on a copy of the HFE reference answers in `source_findings`: *"306 of 41
position(s) the corpus speaks about could be mapped to a coordinate; the rest name a variant this pass could not
place."* Upstream's own warning in the same answer reads the same two fields correctly: *"PubMind states nothing at
265 of the 306 position(s) ClinVar attributes to HFE."* In `PubMindDraftResult`, `mapped_positions` is the positions
ClinVar attributes to the genes asked (306) and `spoken_positions` the ones PubMind has a record at (41). Our
sentence reads them as numerator and denominator of a mapping rate, so it prints a fraction above one and says some
variants could not be placed, which nothing measured. The arithmetic is upstream's warning already.

## F206 — `study_facts` says the Catalog's ancestry belongs in `population`; 0.10's `studies.csv` has an `ancestry` column for it

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/authoring.py` `study_facts`, `skills/find-evidence/SKILL.md`, to the lead).
Asset `assets/study_facts_hfe`.

The docstring: *"**Answers `population` without leaving the module.** `studies.csv`'s `population` is the studied
cohort's ancestry"*; `find-evidence` says the same (*"`population` rarely needs to be reconstructed from the paper by
hand"*). The installed `StudyRow` has both fields, and upstream's description of `ancestry` is *"The 1000 Genomes
superpopulation(s) this estimate was measured in (AFR, AMR, EAS, EUR, SAS; multi-valued ...). `population` beside it
stays free text for the cohort."* `ld_pairs.md` says `ancestry` is the panel an LD pair is asked in. So the tool
points an agent with the Catalog's ancestry at the free-text column and never names the coded one that a later pass
reads; the Catalog's strings (*"African American or Afro-Caribbean, East Asian, European, Hispanic or Latin
American"*) are not those codes either, and nothing says the mapping is the author's. `find-evidence` also says *"The
accession belongs in `studies.csv`'s own identifier columns"*, while `module-tables/references/studies.md` says
studies.csv has no `study_accession`. A floor bump that was not adopted (`ancestry` arrived upstream; the tool's text
stayed on `population`).

## F207 — `study_facts` counts the GWAS pass's `not_found` rows as a study with no ancestry, and does not say none of the module's studies joined

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP, unattended · **Severity:** low · **Status:** open; ours
(`tools/authoring.py` `study_facts`, to the lead). Asset `assets/study_facts_hfe`.

On the HFE copy whose `gwas_effects.csv` the probe of `assets/refresh_first_fill_hfe` filled (200 rows), the answer
is *"181 distinct studies in gwas_effects.csv, 180 carrying an ancestry. Join to studies.csv on pmid."* The 181st
"study" is `pmid: null, study_accession: null, rows: 9`: the nine `status=not_found` rows for rsIDs the Catalog has no
association for. The docstring explains a null ancestry as *"the pass ran with `study_facts` off or the Catalog
published none"*; here it is neither, and it is not a study. Then the join it tells the author to make finds nothing:
none of the 58 GWAS PMIDs is among the 19 that `studies.csv` cites (clinical papers on HFE), so the tool that
*"Answers `population` without leaving the module"* answers it for zero of this module's study rows. The tool reads
both files' directory and could say how many of `studies.csv`'s rows it covers.

## F208 — `audit_module`'s derivation signal drops a release upstream cannot speak for once another release changed the table, and calls that release a change

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), host MCP, unattended · **Severity:** low ·
**Status:** open; ours (`audit.derivations_changed_since`, to the lead). Asset `assets/audit_enriched_with_hfe`.

On `assets/reference_examples/hfe_hemochromatosis`, `audit_module(enriched_with="0.8.3")` lists *"gwas_effects.csv:
0.8.4 derivation_corrected, RM428"* and, for the two clin_sig tables, *"cannot say, enricher 0.8.8 has no derivation
record"*. Upstream's `rederive_reasons("0.8.3", "0.10.0", "gwas_effects.csv")` gives changes `[0.8.4]` and
`unknown_releases ("0.8.8",)`; `resolution.csv` the same, with 0.8.8 unknown beside two known changes. Our code reads
`unknown_releases` only when `needs_rederive` is `None`, so where a known change makes it `True` the unknown release
disappears from the detail. The verdict (decide) is still right, Kleene-wise; what is lost is that 0.8.8 may also have
moved these tables, unrecorded. Without `enriched_with`, the same signal says *"gwas_effects.csv: last changed by
enricher 0.8.8"*, from `newest_rederive_release`, about the release the other answer calls one with *"no derivation
record"*: one says a change happened, the other that nothing says whether it did.

## F209 — `registry_upgrade_status` says "21 current version(s) match ..., 21 not current", and explains `held` and `behind` to an answer that is all `would_upgrade`

**Found:** 2026-12-12, tester, plugin 0.48.31 (registry client 0.36.0), host MCP, unattended · **Severity:** low ·
**Status:** open; ours (`tools/research.py`, the message of `registry_upgrade_status`, to the lead). Asset
`assets/upgrade_status_wording`.

`registry_upgrade_status(target="test", namespace="test-sheep")` answered *"21 current version(s) match on the
polygon ..., 21 not current. `held` names a sweep verdict to read; `behind` may be a hold from before sweeps were
recorded. Republishing is the author's call, and never needed for a version that reads `current`."* The first
"current" is upstream's `version` field (*"current (non-yanked) latest version"*), the second the state `current`;
read aloud, the sentence says 21 current versions are not current. All 21 items, and 47 of 48 in the catalog, are
`would_upgrade`, which upstream defines as *"the newest recorded sweep was a dry run that would re-publish it"*; the
message names neither that state nor what it asks of the author (here: nothing yet, the registry's sweep would
re-publish them), and spends its guidance on `held` and `behind`, which number zero. An author told "21 not current"
and "republishing is the author's call" reads it as 21 republishes owed. The docstring lists the five states; the
message is what a lay author reads.

## F210 — `check_acmg` with no `acmg_sf` stated says "Every stated acmg_sf agrees with the list", and leaves its own note's decision out of `next_step`

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0, ACMG SF v3.3), host MCP, unattended · **Severity:**
low · **Status:** open; ours (`tools/checks.py`, `_acmg_next_step`, to the lead). Asset `assets/acmg_blank_hfe`.

On a copy of the HFE reference, whose 13 rows leave `acmg_sf` blank, `check_acmg` answered `checked: 13`,
`clean: true` and `next_step` *"Every stated acmg_sf agrees with the list, and verification.json records it."* No row
states a value. The same copy with `acmg_sf=true` on every row gets the identical `checked`, `clean` and `next_step`;
only `notes` tells them apart, where the blank copy carries *"HFE is on ACMG SF v3.3 ... set it to true if the module
means to carry the flag"*. That is a decision for the pilot (CLAUDE.md §10: a revisit outputs a decision list), and
the line an agent acts on says there is none. The check itself can fail (`false` on every row gives an HFE mismatch),
and upstream's attestation is honest (*"13 row(s) leave acmg_sf blank for a listed gene"*); the vacuous sentence is
ours. Asked of the green: could "every stated value agrees" have failed with zero stated? No.

## F211 — `draft_from_mitomap` calls itself "the only source here for mtDNA"; on the LHON genes it drafts nothing and `draft_from_clinvar` drafts 23 rows

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/passes.py`, the docstring and the empty-run `next_step`, to the lead). Asset
`assets/mitomap_lhon_draft`.

The docstring: *"MITOMAP is **CC-BY-3.0** and the only source here for mtDNA."* On a fresh scaffold,
`draft_from_mitomap(genes=["MT-ND4","MT-ND1","MT-ND6"])` answered `candidates: 151`, `tables: []`, `withheld`
`photocopy 97` (*"publish an allele ClinVar already carries and were not drafted"*) and `unrated_miss 54`, and
`next_step` *"Nothing was drafted ... it may simply have nothing for what you asked."* The source had 151 rows. The same
three genes through `draft_from_clinvar(dry_run=true)` would add 23 `variants.csv` rows. Upstream's drafter is built
as *"the MITOMAP-miss increment (RM171). **Only the rated misses are written**"*, an increment over ClinVar. An agent
building an mtDNA module reads our docstring, calls this tool, gets nothing and is told the source may have nothing;
neither the docstring nor the answer names `draft_from_clinvar`. MT-TL1 gave the same empty draft
(`assets/mt3243_heteroplasmy`): two runs over four genes. Over all 37 MT genes (`dry_run=true`) the lane would
draft 2 of 1,052 candidates (one `[LB]` in MT-RNR1, one `[VUS]` in MT-TL2), 679 withheld as ClinVar's, so the lane
works and is what upstream says, an increment. `skills/module-draft/GUIDE.md` repeats the claim: *"draft_from_mitomap(...)
# mtDNA, and the only source for it"*.

## F212 — `reverse_module` drops upstream's notice that the reversed spec loses its attestation and closure

**Found:** 2026-12-12, tester, plugin 0.48.31 (compiler 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/advanced.py`, `reverse_module`, to the lead). Asset
`assets/reverse_drops_attestation_hfe`.

The docstring: *"Use it to recover a spec from a compiled-only module, or to prove a round-trip"*; the answer:
*"Spec written to …"* and *"Compare `module_signature` on this and on the original spec."* On a compile of the HFE
reference, whose manifest carries a closure and nine check records, the reversed spec's signature matches, and its
recompile has the same `artifact_digest`, but `verification: null` and a new warning, *"This module records no
closure"*. Upstream says so at the reverse itself: `_verification_loss_notice`, *"the reversed spec will carry
neither: ... Re-run the enricher on %s to re-attest, and close it yourself"*, emitted as `logger.warning`, with the
comment *"losing it invisibly is the S16 silent-success shape."* Our wrapper returns none of it, so over MCP the loss
is invisible at the step where it happens, and the agent is pointed at the one comparison that passes. The later compile
warning names closure only; the lost check records and the re-attest remedy appear nowhere in what the agent reads.

## F214 — `draft_from_clinpgx` says F508del is recovered; it drafts only the non-carrier genotype and skips every carrier row as a "structural allele"

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0, snapshot `clinpgx_2026-08-05`), host MCP, unattended
· **Severity:** high · **Status:** open; the skip and its warning are upstream's (`just_dna_enricher.clinpgx_draft`,
`skipped_symbolic`, to the liaison); the docstring's claim is ours (`tools/passes.py`, `draft_from_clinpgx`, to the
lead). Asset `assets/clinpgx_f508del_carriers`.

The docstring: *"`CTT/CTT` ... [was] declined, costing CFTR F508del and every MT-RNR1 annotation ... a plain re-run
is the whole repair."* `draft_from_clinpgx(genes=["CFTR","MT-RNR1"], use="non-commercial")` on a fresh scaffold drafts
7 rows for rs113993960, all `CTT/CTT`. The snapshot holds 21: 7 each of `CTT/CTT`, `CTT/del`, `del/del`. The 14
carrier rows are the whole of *"14 annotation(s) skipped: naming a structural allele (del/ins/dup) ... only with a
length, and ClinPGx publishes none ... Add the length by hand if you know it."* The length is in the genotype string:
`del` is the deletion of the record's `CTT`, a 3-base indel, not a symbolic SV. The warning names no rsID, so an agent
cannot tell it lost F508del; the rows it kept say *"as compared to patients with the CTT/del or del/del genotypes"*.
A CF pharmacogenomics module drafted this way holds the drug-response rows for people without the variant only.
MT-RNR1's haploid rows, the other half of the claim, hold.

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

## F216 — `enrich_facts` reports `rows_written` as the table's length: a run that changes nothing says 156 rows written

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP, unattended · **Severity:** low · **Status:** open; ours
(`tools/passes.py`, `rows[name] = len(result.rows)`, to the lead). Asset `assets/enrich_facts_rerun_hfe`.

The second run of F215's probe answered `rows_written: {frequencies: 156, gene_metrics: 2, dosage: 2}` beside
sidecars byte-identical to the first run's, with `covered` and `missing` empty for all three passes. `rows` on
upstream's result is the merged table, so the field counts what the file holds, not what was written, and on a
re-run it even rises (gene_metrics 1 → 2: the ClinGen row is now in the table). Empty `covered` and empty `missing`
on a successful run say nothing about the 16 variants and one gene the file holds; whether the passes skipped them as
already present or asked again is not in the answer (unchecked), and an agent cannot tell this run from one that
consulted nobody.

## F217 — a whole-gene `draft_from_clinvar` answers 560,646 characters, 96 % of it one per-row warning; the host saves it to a file

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), Claude Code 2.1.346, host MCP, unattended ·
**Severity:** medium · **Status:** open; ours (`tools/passes.py`, `draft_from_clinvar` passes upstream's `warnings`
verbatim, to the lead); the per-row lines are upstream's (`clinvar_draft.py`, a CLI sub-list under a count line).
Asset `assets/clinvar_draft_result_size_brca`.

CLAUDE.md §5: *"Aggregate repeated warnings by reason, with a count."* `draft_from_clinvar(genes=["BRCA1","BRCA2"],
use="unstated")` on a fresh scaffold drafted 6,579 variant rows, and its answer carried 6,584 warnings, 6,579 of them
*"  genotype for rs…: ClinVar publishes A>G — an allele pair from {A, G}"*, under the count line that already says
*"6579 row(s) carry an unreplaced genotype placeholder"*. The answer was 560,646 characters. Claude Code 2.1.346 saves
a background result over 50,000 characters to a file (the liaison's hosts note, f3fa1f2): the agent got ~50,000
characters of genotype lines inline, then a file whose one JSON line Read cannot page, with `tables`, `next_step` and
`panel_provenance_status` after the half-megabyte list.

## F218 — `lint_rows` reports no error on a blank defaulted cell that `validate_module` refuses

**Found:** 2026-12-12, tester, plugin 0.48.31 (compiler 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; upstream's (`just_dna_compiler.hints._validate_row`, to the liaison). Ours to carry nothing: a check
here beside it would be a workaround for the producer's lint. Asset `assets/lint_blank_defaulted_htt`.

`lint_rows` promises *"`error` blocks a compile"*, to be used *"before writing anything to disk"*, and
`table_requirements` warns that a `defaulted` column's empty cell *"arrives as None rather than as the field's default
and fails on type"*. On `assets/htt_cag_repeats`' five `repeat_alleles.csv` rows with `measure_kind` blank and
`unresolved` blank where it was `false` (the sentinel's `true` kept), the lint answered 0 errors; `validate_module`
on the same files answered `valid: false` with 9 errors (`Input should be a valid string` / `valid boolean`). The
lint does type the column (`unresolved=maybe` is an error); it passes only the empty cell, because `_validate_row`
drops empty cells (`if v != ""`) and the model's default fills them, while `_load_csv_rows` keeps them as `None`.

## F219 — `todo(list, module=…)` compares the string: the same spec directory with a trailing slash, or relative, lists nothing

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP, unattended · **Severity:** medium · **Status:** open; ours
(`tools/memory.py`, `r.module == wanted` on the raw string, to the lead). Asset `assets/todo_module_spelling`.

The description: *"`module` (`namespace/name` or a spec directory)"*, and *"read the list for a module before
resuming it"*. The person's store holds `longevity_sirt6` under three spellings (a bare name, which is neither form,
and two run directories). `list(module=<run dir>)` returned records 6-8; the same path with a trailing slash returned
none, `open_count: 0`; `assets/htt_cag_repeats`, relative, missed records 2 and 3 stored absolute. `add` stores what
it is given (`assets/lint_blank_defaulted_htt/` became record 13, which the absolute path then does not list). An
agent resuming a module reads an empty list as nothing pending.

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

## F190 — `enrich_module` answers `success` for a row it just marked withdrawn, which then refuses the compile in both modes

**Found:** 2026-12-10, tester, branch `adopt-0.11` (09d7de6, just-dna 0.11.0, not released), stdio on that
worktree's server · **Severity:** low · **Status:** open.

`enrich_module(offline=true)` on `assets/dbsnp_withdrawn_rsid` (rs2152382691, which dbSNP lists as unsupported, and
the merged rs332 as a control) writes what 0.11 promises: rs2152382691 at `6:56464724 C>A` with `authority=dbsnp`,
`rsid_status=withdrawn`, `source_release=dbsnp_157`. But its answer is `success: true`, `resolved: 2`,
`unresolved: []`, and its only warnings are the offline ref check and VRS coverage. Nothing says that one row is
withdrawn and will stop `validate_module` and `compile_module` in `best_effort` too. Upstream's
*"dbSNP history: dbSNP classifies as unsupported (1 rsID(s): rs2152382691)"* is a `logger.warning` in
`just_dna_enricher.dbsnp_history` and reaches only the server's stderr. The value is in the sidecar the run just
wrote (`resolution.csv`'s `rsid_status`), so reading it back is ours (CLAUDE.md §10, a derived value a sidecar
already carries).

Second half, a claim: `stale_rsids` is described as *"rsIDs that were merged or withdrawn"* and comes back `[]`
with one merged and one withdrawn row. Upstream fills it from its identifier check, not from the history lane, so
the description promises more than the field holds offline.

Held: `validate_module(strict=false)` and both compiles refuse with upstream's sentence, and the skills' remedy
(drop the rsID, keep the coordinates, through a logged edit) clears it. So the cost is one round trip: the agent
learns at validate what enrich already knew.

**Reproduce:** `data/interim/t011_withdrawn` (re-keyed; the first run's answer in the README of the asset).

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
