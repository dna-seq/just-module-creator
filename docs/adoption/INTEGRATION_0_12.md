# Integration ledger: just-dna 0.12

Read at: `v0.12.3` (rows for 0.12.2 and 0.12.3 added 2026-12-22; earlier rows read at `v0.12.1`)

# Ledger: upstream INTEGRATION_0_12.md (tag v0.12.1) against just-module-creator

Source: `git -C /data/sources/just-dna-format show v0.12.1:docs/INTEGRATION_0_12.md` (617 lines).
Lock (checked by `importlib.metadata`): format 0.12.1, compiler 0.12.0, enricher 0.12.0 (pyproject.toml:79-92,
enricher `!=0.12.1`). The 13 new warning codes and `scoring_digest` are in the installed `vocab`. The other new members
are in the installed package too: `scoring.VALID_LINKS` {identity, multinomial_logit}, `scoring.VALID_COVARIATES`
{constant}, `scoring.VALID_STATISTICS` {mean, quantile, sd} and `pgs.VALID_SCORING_DIGEST_ALGORITHMS` {jdf1}. All
checked. The installed compiler 0.12.0 emits `variant_without_study` and `population_without_ancestry` (checked by grep
of site-packages).

**The tree moved during the audit.** A concurrent session committed `ade2874` (router lines for prediction models), then
`1f5e47c` (SYMPTOMS.md entries for 0.12's twelve new codes, and the module-voice fix), both on build/integration-ledger.
Evidence is stamped **HEAD `ade2874`** (committed before) or **`1f5e47c`** (the SYMPTOMS entries; line numbers checked
at that commit).

**Probes run in process (scratch dir only, nothing written to the repo; all checked):**
- `list_tables` names `model_terms.csv`, `score_references.csv` and `catalog_score_terms.csv`.
- `describe_table`, `table_requirements` and `get_template` answer for `model_terms.csv`, `score_references.csv`,
  `meta.csv` and `pgs.csv`; `describe_machine_table` answers `catalog_score_terms.csv`. `get_template("pgs.csv")` still
  emits `match_rate_floor` (upstream's template).
- `scaffold_module(kinds=[model_terms, meta, score_references], dry_run=true)` plans those files.
- On a copy of upstream's `v0.12.1` `reference_examples/hirisplex`:
  - `lint_rows` gives 0 errors on `model_terms.csv` and `meta.csv`.
  - `validate_module(strict)` and `compile_module(strict)` succeed, writing `model_terms.parquet` and `meta.parquet`.
    Warnings: `vrs_coverage_incomplete` x2 and `verification_findings_recorded` x1.
  - `reverse_module` rewrites `meta.csv`, `model_terms.csv` and `resolution.csv`, and names the 9 check records it
    could not carry.
- `compile_module`'s report keys contain no `scoring` (checked by listing the keys).
- `draft_from_supplement`'s description reads "one local additive score". A multinomial (class) model such as
  IrisPlex has no drafter; it is authored by hand.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| Title / scope: "0.12 is ... RM489, RM495, RM514-517, RM519, RM542" | yes | docs/CHANGELOG.md:8 ("Adopts just-dna 0.12") | umbrella |
| "The re-cut (D22)" | no: upstream process | n/a | our `D22` hits (tools/registry.py:204, tests/test_registry_targets.py:648) are our own unrelated id |
| RM494 (breadth order of drafted citations, named in RM495 step 3) | indirect | NONE FOUND | upstream ranking inside draft-panel |
| §1 "Old-reader breaks" (raise format floor) | yes | pyproject.toml:80 (`just-dna-format>=0.12.1,<0.13`) | floor done |
| warning `rsid_served_without_placement` | yes (enricher finding) | SYMPTOMS.md:294 (1f5e47c) | not in warnings_summary (RM524) |
| warning `rsid_currency_disagrees` | yes (enricher) | SYMPTOMS.md:307 (1f5e47c) | |
| warning `rsid_retracted_but_placed` | yes | SYMPTOMS.md:591; skills/module-tables/references/resolution.md:252; tests/test_dryrun.py:340; src/just_module_creator/dryrun.py:502 (HEAD) | covered |
| warning `duplicate_row_by_spelling` (RM543, D9) | yes | SYMPTOMS.md:674 (1f5e47c) | no dossier line |
| warning `match_rate_floor_deprecated` (D15) | yes | SYMPTOMS.md:684-688 (1f5e47c) | pgs.md still teaches `match_rate_floor` as the only floor (pgs.md:218, 292, HEAD) |
| warning `multiple_counted_alleles_at_site` | yes | model_terms.md:63 (HEAD); SYMPTOMS.md:728 (1f5e47c) | |
| warning `model_term_strand_ambiguous` | yes | model_terms.md:43 (HEAD); SYMPTOMS.md:693 (1f5e47c) | |
| warning `scoring_digest_unpinned` | yes | catalog_score_terms.md:37,62 (HEAD); SYMPTOMS.md:700 (1f5e47c) | |
| warning `scoring_digest_mismatch` | yes | catalog_score_terms.md:62; models.py:2073 (HEAD); SYMPTOMS.md:706 (1f5e47c) | |
| warning `catalog_term_overrides` | yes | SYMPTOMS.md:713 (1f5e47c) | not named in model_terms.md / catalog_score_terms.md |
| warning `altered_score_reference_withheld` | yes | model_terms.md:54; score_references.md:44 (HEAD); SYMPTOMS.md:720 (1f5e47c) | |
| warning `variant_without_study` (RM539) | yes | SYMPTOMS.md:734 (1f5e47c) | no studies.md line |
| warning `population_without_ancestry` (RM557) | yes | SYMPTOMS.md:743 (1f5e47c) | no studies.md line |
| `VALID_VERIFICATION_CHECKS` + `scoring_digest` | yes | catalog_score_terms.md:30 names the cross-check (HEAD) | NONE FOUND in verification.md |
| `VALID_LINKS` + `identity`, `multinomial_logit` | yes | meta.md:28 (HEAD) | installed set checked |
| `VALID_COVARIATES` + `constant` | yes | model_terms.md:17 ("a class constant", prose) (HEAD) | literal member not named; describe_table serves it |
| `VALID_STATISTICS` + `mean`, `sd`, `quantile` | yes | score_references.md:15,33 (HEAD) | |
| `VALID_SCORING_DIGEST_ALGORITHMS` + `jdf1` | yes | catalog_score_terms.md:30; tests/test_passes.py:3394 (HEAD) | |
| "RM542 piece C1 - consuming a bound score" (manifest `scoring`, score_references.parquet, analytic_score_references.parquet) | partly (consumer side is -lite's) | tests/test_compare_published.py:606 (`scoring.catalog_terms_signature`); compare.py:646 (HEAD) | `analytic_score_references` NONE FOUND; `compile_module` report has no `scoring` (checked) |
| RM548 (named only in the "RM542 to RM548, the late additions" range) | n/a | n/a | range label; no item of its own |
| RM515 "rsID served without a placement judged against history snapshot" | yes | resolution.md:255-260; SYMPTOMS.md:294 (1f5e47c) | resolution.md:68 still says the currency check is "online only" |
| RM515: `lookup_variant` reads history offline, records `dbsnp_history` in `checked`/`snapshots` | yes | src/just_module_creator/routing.py:477-479 (passes `checked`+`snapshots` through) | pass-through |
| RM515: new offline info line "live dbSNP currency and frequencies were not checked" | yes | NONE FOUND (old wording also NONE FOUND) | we match neither wording, so nothing breaks |
| RM515/RM514: `lookup_variant(dbsnp_history_cache=)`, `enrich(dbsnp_history_cache=)`, `--dbsnp-history-cache` | unclear: wrapped calls, host-only argument | NONE FOUND | "None keeps 0.11's search"; whether to expose is a decision |
| "RM515 review round 1 - offline withdrawal over an Ensembl placement" (RM546, D13) | yes | resolution.md:249-262; SYMPTOMS.md:588-595; CHANGELOG.md:32 | src/just_module_creator/tools/passes.py:1230-1233 tells the author every `rsid_status=withdrawn` row is refused in best_effort too. `_withdrawn_lines` (:1421-1439) filters only on `rsid_status`, so a placed withdrawal also gets that line (checked by reading the code) |
| RM495 step 2: `citations.parquet` `assertion_method`, release.json `vcv_xml_*` | no: lane build (operator) | NONE FOUND | |
| RM495 step 2 CLI `clinvar citations --vcv-xml / --download-vcv-xml / --vcv-xml-url` | unclear: operator lane build, not wrapped | NONE FOUND | CLI.md does not list it |
| RM495 step 2 new enricher names (`assertion_method_for`, `read_assertion_method_roles`, ...) | no: internal | NONE FOUND | |
| RM495 step 3: draft-panel leaves method-only citations out; new draft warnings; "kept unjudged" | yes | src/just_module_creator/tools/passes.py:805 (warnings verbatim), :810 (`withheld` dict) (HEAD) | no skill/SYMPTOMS line; "assertion method" and "kept unjudged" NONE FOUND |
| RM495: hub snapshot `clinvar_2026-12-08` | yes (boxes drafting panels) | NONE FOUND | |
| RM517: `genes_unmatched` counts rows under block significance | yes | tests/test_panelspec.py:108,122; panelspec.py:7 (HEAD) | SYMPTOMS panel entry (`panel_unmatched_has_rows`) does not mention the significance filter |
| RM517: `derive.under_panel_significance` | no: internal | NONE FOUND | |
| RM519: `resolution.csv` dbsnp licence row; `authority` + `dbsnp` | yes | resolution.md:257; models.py:1261 (HEAD) | resolution.md:257 ties `authority=dbsnp` to an archived withdrawal; the doc ties it to a LIVE placement over the history withdrawal (O1). Unverified |
| RM516: `vrs.REFSEQ_GRCh38` | no: registry | NONE FOUND | `_refseq` grep: 0 hits (checked) |
| RM489: `resolver.variants_in_region`, `RegionVariant(s)` | yes (§3 jmc 1) | research.py:50,676,708,812; models.py:1212; CHANGELOG.md:20-21 (HEAD) | done |
| "Review round 1, C1": `clin_sig_comparison` `not_asked`, `not_asked_reasons` | yes | passes.py:1219-1226,1289-1290; models.py:2129-2139 (HEAD) | only `compared`, `no_record` projected; `not_asked` NONE FOUND |
| C1: `ClinicalAssertionResult.not_asked` | yes (refresh_sidecar clinical_assertions) | refresh.py:312 (HEAD) | not projected |
| C1: `clinical_significance` skip instead of empty `ran` | yes | module-diff/GUIDE.md:180 (generic `nothing_to_check`) | |
| C1: `snapshot.release_block`; draft-panel `vcv_xml_sha256` check | no: internal | NONE FOUND | |
| "Review round 2, K1": live answer carried; `resupport_undecided`; O1 | yes (log text) | NONE FOUND | log text only |
| K1: `lookup_variant` returns live status for a merged id dbSNP places | yes | routing.py:465-483 (HEAD) | pass-through |
| O5, OP3, OP4 (review-finding ids in §4) | n/a | see RM524 / RM530 rows | |
| "Patches built after the first cut" RM344 parquet fallback | indirect | NONE FOUND | |
| RM312, RM321 reserved-flag text | no | n/a | |
| RM545 pt2, RM571 study draft compares citations as compile | indirect (drafters) | NONE FOUND | |
| RM569 manual resolution row kept | yes | passes.py:181; CHANGELOG.md:69 (HEAD) | comment still says "unreleased"; 0.12.0 ships it |
| RM572 passes ask only module's variants | indirect | NONE FOUND | |
| RM573 OT leftover is a `derived_row_orphan` arm | yes | locus_to_gene.md:105; consequences.md:82 (HEAD) | generic |
| RM576 model_terms structural allele: `symbolic_allele_unusable` | yes | NONE FOUND | not in model_terms.md / SYMPTOMS |
| RM560, RM561, RM562 text halves | no | n/a | |
| RM570 CIViC/PubMind indel spellings | yes (re-derive) | audit.py:1033 (needs_rederive, generic) | |
| RM580, RM581, RM582 enrich-pgx corrections | yes | checks.py:1076; tests/test_checks.py:790; CHANGELOG.md:13 (HEAD) | done |
| "Folded in from 0.13" RM509 `LaneInspectionError` | yes | routing.py:53,104-113; caches.py:22; passes.py:601; tests/test_passes.py:2669; CHANGELOG.md:10-11 (HEAD) | done |
| RM589 inspection message rewording | yes | old strings ("present but not queryable", "no ClinVar snapshot reachable", "located but could not be read", "no PubMind snapshot was provisioned", "would not answer") grep 0 hits in src/tests/skills (checked) | nothing of ours matches the old text; new text not taught either |
| RM521 `ClinVarReferenceUnavailable` | indirect | NONE FOUND | |
| RM522 release.json URLs nullable | no | n/a | |
| RM575 `ClinVarDraftResult.withheld` by reason; `unjudged_links` | yes | passes.py:810 (`withheld` dict kept, None preserved) (HEAD) | `unjudged_links` NONE FOUND |
| RM541 `cache verify` | yes | caches.py:161-175 (`verify_caches`); tests/test_verify_caches.py:3; cli_map.py:77; CHANGELOG.md:17 (HEAD) | done |
| RM523 `sequences=` for assertions/compare/verify | yes | passes.py:1117,1632,2259 (HEAD) | |
| RM528 `VariantHint.source` | yes | routing.py:461,482; models.py:1261; tests/test_routing.py:1097 (HEAD) | done |
| RM529 `RsidStatus.live_asked` | yes | routing.py:462,483; models.py:1253 (HEAD) | done |
| RM558 `TraitStatus.consider` | yes | models.py:1395; tests/test_answer_usage.py:126; CHANGELOG.md:28 (HEAD) | done |
| RM563 authority-calls rewrite warning | indirect | NONE FOUND | log only, no code |
| "Reverse" RM507 `compilation.resolution_misses` | yes | NONE FOUND | |
| RM531 `reverse_loss_notice` | yes (reverse_module) | NONE FOUND as symbol | our `reverse_module` already names lost check records (probe, checked) |
| "New members of sets only the enricher holds" `VALID_RECOVERY_OUTCOME` + `place_unknown` (RM559) | yes | research.py:397-406; models.py:1465; tests/test_old_assembly.py:277-298; CHANGELOG.md:9 (HEAD) | done |
| "Compiler warnings" RM511 `rsid_alternates` | yes | resolution.md:213; SYMPTOMS.md (rsid_ambiguous entries) | |
| RM512 `rsid_ambiguous` for positional/proxy picks | yes | SYMPTOMS.md rsid_ambiguous entries | not specific to positional tables |
| RM588 `overlay_update_unmatched` vs `_target_unreachable` | yes | NONE FOUND | overrides.md silent |
| RM513 longer `rsid_genotype_reads_as_two_events` | yes | SYMPTOMS.md:181 | pinned phrases unchanged |
| RM584 per-cause strict refusal | yes | authoring.py:437; dryrun.py:440; tests/test_dryrun.py:483; CHANGELOG.md:12,49 (HEAD) | done |
| "Corrected derivations" RM506 | yes (re-derive) | audit.py:1033 (generic) | |
| RM527 / RM586 `nothing_to_check` skip | yes | dryrun.py:376-378; models.py:4876; module-diff/GUIDE.md:180 (HEAD) | generic |
| RM556 litvar coverage by resolved rsID | yes | litcov.py:4; checks.py:912; tests/test_checks.py:1007; CHANGELOG.md:14 (HEAD) | done |
| RM536 mirrored indel fill, `positional_rows_placed` | yes | models.py:1004; authoring.py:1611; module-compile/GUIDE.md:86 (HEAD) | |
| "Patches after 0.11.0" RM520 ClinVar citation keyed on ref | indirect | NONE FOUND | |
| RM532, RM559 repair 1 `recover_rsid` text | yes | research.py:397 (HEAD) | |
| RM538 `event_profile` drops `*` | no | n/a | |
| RM540 dosage count line "genes with a new row" | indirect | old "genes curated:" grep 0 hits (checked) | |
| RM564 orphan findings withheld on load failure | yes | NONE FOUND | |
| RM566 expression stops at page | yes | passes.py:3129,3192; CHANGELOG.md:15 (HEAD) | done |
| "0.12.1": RM577 `RS…` key | not in our lock (compiler 0.12.1) | NONE FOUND | |
| RM578 lead-rsID join; RM604 its reverse half (0.13) | not in our lock | NONE FOUND | |
| RM579, RM590 `resolution_not_injected` text | not in our lock | NONE FOUND | |
| RM596 phase check after positional fill | not in our lock | CHANGELOG.md:39 (our haplotype_sites_without_ref advice) | |
| RM585, RM591, RM592 text | not in our lock (enricher 0.12.1) | NONE FOUND | |
| RM595 CPIC `ref` from reference row | not in our lock | CHANGELOG.md:39 | |
| RM597, RM606 | not in our lock | NONE FOUND | |
| RM612 `cache verify` reads `.env` | not in our lock | caches.py:41,123,162 (explicit dir per lane) | |
| `RELEASE_RECORDS["0.12.1"]`, `needs_recompile`/`needs_rederive` | yes (format 0.12.1 in lock) | module-revise/SKILL.md:156-178; audit.py:48,1033 (HEAD) | generic, answers come from upstream |
| "0.12.2": RM616 (S229) `enrich_gwas(client=...)` takes a stand-in client again | yes | pyproject.toml enricher floor (the liaison's 734480c, merged 25db265); `tools/passes.py` injects its gated client | the 0.12.1 exclusion came out with the 0.12.2 floor |
| "0.12.2": RM614 `gwas --strict` refuses before it writes | yes | 3d8b3c5: `enrich_gwas_effects`' strict warning and `gwas_effects.md` say a refusal writes nothing; the test pins the file unchanged | carried in 0.48.52 |
| "0.12.2": `DERIVATION_RECORDS["0.12.2"]` empty | yes (generic) | module-revise/SKILL.md (needs_rederive is asked, never restated) | nothing to re-derive |
| "0.12.3": RM629 duckdb 2 supported, floor `duckdb>=1.3.0` | yes, deferred | pyproject.toml (`duckdb<2` cap kept, comment beside the floors) | the cap's reason holds: duckdb-1 readers share `/just-dna-cache`; lifting it is the lead's later call, not owed by this adoption |
| "0.12.3": RM631 (our F306) a multi-allelic rsID no longer fails gnomAD's rsID batch | yes | in the lock; F306's live re-run on a copy of `metaprs_cad` | carried: re-run live 2026-12-22 after the lock move, the pass completed (7861 rows, 688 covered, 293 missing, nothing unreachable) |
| "0.12.3": RM630 (our F305, S242) `alphagenome check` scores an rsID-only row through `resolution.csv` | yes | `unplaced` gave way to `VariantImpactReport.absent_rsid_only` (`checks._absent_rsid_only`): a row it cannot place still comes back `absent_from_snapshot` until S242 part 2 (their 0.13); `tests/test_checks.py::test_variant_impact_decides_authored_rows_and_rows_resolution_places`, `::test_variant_impact_names_an_rsid_only_row_it_never_looked_up_as_ambiguous` (the 0.13 guard); module-check/GUIDE.md, CLI.md | the old guard went red on the lock move, as designed; the first removal was too wide (the audit of f44513f) |
| "0.12.3": S244 the missing-AVI warning names `cache pull --only alphagenome_avi` first | yes (text passed through) | `check_variant_impact` carries upstream's warnings verbatim; its next step names `provision_caches(lanes=["alphagenome_avi"])` (RM178) | the RM178 hand-off to the liaison is answered by this |
| "0.12.3": RM617 a refused strict GWAS run no longer warns that it recorded rows | yes (text) | 3d8b3c5 already says the refusal comes before the write | nothing more |
| "0.12.3": RM618 `EnsemblReferenceError` / `ClinVarReferenceError` at open | yes | `tools/research.py` catches `EnsemblReferenceError`; no code of ours names `ClinVarReferenceError` (a `FileNotFoundError`, raised before 0.12.3 for a snapshot with no parquet) | not traced per tool which arm a damaged ClinVar snapshot now meets; upstream's message names the columns and the pull |
| "0.12.3": RM623 offline `lookup` anchors a history-lane indel on the local FASTA | yes (by the lock) | `lookup_variant` passes upstream's answer through | no text of ours said "needs a reference anchor" |
| "0.12.3": RM621 `conclusion_names_other_genotype` spares a named comparison group | yes (by the lock) | SYMPTOMS.md:463 (code and text unchanged upstream) | nothing to change |
| "0.12.3": RM619 `scaffold.COMPANION_KINDS` for `model_terms.csv` / `score_references.csv` | yes (generated) | `scaffold_module` reads `scaffold.companions_for` (tools/authoring.py) | generated, no list of ours |
| "0.12.3": RM622, RM626, RM627 `draft-model-terms`: workbook refused by name, U+2212, empty `--column` | yes | `tools/passes.py::_refuse_a_workbook` (F295) still refuses first and names the save; the rest pass through `draft_from_supplement` | ours kept: it says how to save the sheet, upstream's refusal does not |
| "0.12.3": `RELEASE_RECORDS["0.12.3"]` zero, `DERIVATION_RECORDS["0.12.3"]` names `resolution.csv` | yes (generic) | module-revise/SKILL.md (needs_rederive asked, never restated) | a module re-derives `resolution.csv` through `refresh_sidecar` |
| S236 `authority=dbsnp` alone does not mean live; read `source` | yes | skills/module-tables/references/resolution.md:261-263 (9d93da0) | carried before this patch; the id is new to the doc |
| RM543 (D5) drug lower-case in `content_signature`; `members_key` canonical | yes | meta.md:65 (members_key stamped) | drug case-folding / canonical members_key NONE FOUND |
| RM543: meta.csv / model_organisms.csv refuse a key spelled two ways | yes | SYMPTOMS.md:674-681 (1f5e47c) | |
| RM547 `resolution_loci` / `proxy_loci` gain `rsid_status`, `fetched_at`; reverse replays withdrawal | yes | NONE FOUND | resolution.md:80-94, :312-314 and module-enrich/GUIDE.md:232 say reverse drops `rsid_status` and nothing assigns `fetched_at`. Installed compiler/reverse.py:834,898 and enricher enrich/orchestration.py:1829,2743 contradict this (by grep of installed code; reverse not run on a withdrawal) |
| RM542 meta gains link, phenotype, phenotype_id, training_ancestry, versus, weight_coverage_floor | yes | meta.md:26-31 (HEAD) | |
| manifest gains `scoring` | yes | compare.py:646; tests/test_compare_published.py:606 | |
| `metaprs_cad`, `hirisplex` examples | yes | assets/reference_examples/metaprs_cad/; module-101/GUIDE.md:371 (HEAD ade2874) | `hirisplex` not in assets/reference_examples |
| RM550 stale parquet removed on recompile | yes (compile_module output_dir) | NONE FOUND | |
| needs_rederive True for resolution, sources, clinical tables | yes | audit.py:1033 (asks upstream) | generated |
| RM504, RM525 sequence reads | yes | passes.py:548 ("when it is in our lock") | stale comment |
| RM518 leftmost indel spelling | yes | tests/test_passes.py:2194; CHANGELOG.md:229 | done |
| RM534, RM526 | indirect / none | NONE FOUND | |
| Dossier columns: `model_terms.csv` (14 fields) | yes | model_terms.md names `model`, `coefficient`, `effect_allele_frequency` | dossiers carry no column list by design; describe_table serves all 14 (checked) |
| Dossier columns: `score_references.csv` (8) | yes | score_references.md names `ancestry`, `cohort`, `pmid`, `doi` | by design |
| Dossier columns: `catalog_score_terms.csv` (12) | yes | catalog_score_terms.md names none in backticks | by design; describe_machine_table serves all 12 (checked) |
| Dossier columns: `meta.csv` new six | yes | meta.md:26-31 names all six | |
| Dossier columns: `pgs.csv` `model`, `scoring_digest`, `weight_coverage_floor` | yes | pgs.md:30-33 (`model`, `scoring_digest`) | `weight_coverage_floor` absent from pgs.md, and pgs.md:292 says no such floor exists |
| §2 Upgrade order 1-3 floors + `uv lock` | yes | pyproject.toml:79-92 | done |
| §2 Upgrade order 4 release questions | yes | audit.py:1033; module-revise/SKILL.md:156 | generic |
| §2 Upgrade order 5 `cache pull --only clinvar` | yes | SYMPTOMS.md (different purpose, "cache pull --only clinvar") | not taught for the roles snapshot |
| Changes 1 history lane host | unclear: see RM514 row | NONE FOUND | |
| Changes 2 `rsid_status` / offline line | yes | routing.py:465-483; models.py:1295 | |
| Changes 3 `authority` gains `dbsnp` | yes | resolution.md:257 | see RM519 |
| Changes 4 `not_asked` vs `no_record` | yes | passes.py:1219-1226 | not projected |
| Changes 5 draft panels | yes | RM495/RM517 rows | partial |
| Changes 6 `_refseq` | no | n/a | |
| Changes 7 prediction models | yes (authoring side) | model_terms.md, score_references.md, catalog_score_terms.md, pgs.md:30-33; authoring.py:125-127; probes | module-consumer/GUIDE.md names none; module-weights/GUIDE.md:95,99,145 say per-variant PGS weights are not in the format |
| Changes 8 `match_rate_floor` deprecated | yes | SYMPTOMS.md:684-688 (1f5e47c) | pgs.md:72,168,210-220,292 unchanged |
| §3 registry, -lite, pipelines lists | no: theirs | n/a | module-install-local is opt-in |
| §3 jmc Change 1 `variants_in_region` | yes | research.py:708 | done |
| §3 jmc Change 2 `rsid_status=None` as withheld | yes | routing.py:468; models.py:1295 | done |
| §3 jmc Change 3 offer model_terms, score_references, meta model columns, pgs `model`/`scoring_digest`, `draft-model-terms` | yes | authoring.py:125-127; cli_map.py:62; passes.py:2571; module-draft/GUIDE.md:33,43-46; CLI.md:124; meta.md:26-31; pgs.md:30-33; create-module/SKILL.md:31; module-start/GUIDE.md:59; module-101/GUIDE.md:53,338,347,371; module-tables/GUIDE.md:71-72,94,152 (HEAD ade2874) | create-module stage-2 row names no `draft_from_supplement`; additive only, so a class model has no drafter |
| §3 jmc Check 4 draft-panel method citations | yes | passes.py:805 | no teaching |
| §3 jmc Check 5 `genes_unmatched` | yes | tests/test_panelspec.py:108-122 | SYMPTOMS not updated |
| §4 RM524 (O5, OP4) two rosters; `rsid_currency_disagrees` not in summary | yes (knowledge) | NONE FOUND | |
| RM530 (OP3) empty SPDI | no | n/a | |
| RM533 clinpgx `del` rows | yes (draft_from_clinpgx) | NONE FOUND | |
| RM545 DOI case / CURIE form in content_signature | yes | NONE FOUND | |
| RM549 reverse edges | yes | NONE FOUND | |
| RM551 / RM552 Catalog score fetched live, not bindable from a file | yes | catalog_score_terms.md:49 | not stated |
| RM510, RM388, RM390 carried | no / parked | n/a | |
| S198 (IrisPlex) | yes | NONE FOUND as id | content covered by routers |
| S168, S174, S186, S188 (ours) | yes | research.py:676 (S168) | others NONE FOUND as ids |
| S185, S187 | no: registry | n/a | |
| D4, D5, D9, D13, D15, D22 | n/a | our D15/D22 are our own ids | |

## Possible gaps

1. **SYMPTOMS entries for the 12 new codes are uncommitted** (WT, a concurrent session). Once committed this closes. `symbolic_allele_unusable` on model_terms (RM576) and `overlay_update_unmatched` (RM588) still have none.
2. **pgs.md is pre-0.12 on floors.** It teaches `match_rate_floor` as "the only floor that exists" (pgs.md:218, 292) and never names pgs.csv's `weight_coverage_floor`.
3. **module-weights/GUIDE.md:95,99,145 contradicts RM542.** It says per-variant PGS weights are not in the format and nothing resolves a PGS id against the Catalog.
4. **The resolution dossier is stale on RM547** (by grep of installed code). resolution.md:80-94 and :312-314, and module-enrich/GUIDE.md:232, say reverse drops `rsid_status` and nothing assigns `fetched_at`.
5. **enrich_module's withdrawn warning is stale on RM546** (passes.py:1230-1233). It says every withdrawn row is refused in best_effort; the filter does not exclude placed ones, which now only warn.
6. **C1 `not_asked` is not projected.** EnrichReport carries only compared and no_record, and `ClinicalAssertionResult.not_asked` is not surfaced either.
7. **RM495 step 3 is untaught.** Nothing says that draft_from_clinvar now omits method-only citations, what "kept unjudged" means, or that the box needs the re-pulled ClinVar lane `clinvar_2026-12-08`.
8. **The SYMPTOMS panel entry** does not reflect RM517's significance filter.
9. **resolution.md:257 `authority=dbsnp`** is tied to an archived withdrawal, where the doc says live placement (unverified).
10. **verification.md** does not name the `scoring_digest` check. `analytic_score_references` and the manifest `scoring` block are untaught, and `compile_module` does not surface `scoring`.
11. **hirisplex is not in assets/reference_examples**, so no test runs a multinomial class model. It does lint, validate, compile strict and reverse through our tools (probe).
12. **A class model has no drafter.** `draft_from_supplement` covers an additive score only, and the create-module stage-2 row does not name it.
13. **Not taught at all:**
    - RM543: a drug's case in `content_signature`.
    - RM550: a stale parquet left in a reused output dir.
    - RM507 / RM531: `resolution_misses` and `reverse_loss_notice`.
    - RM533: ClinPGx `del`.
    - RM551 / RM552: the Catalog score is fetched live on every run.
    - RM564: orphan findings withheld while a table fails to load.
14. **Stale comments:** passes.py:181 calls RM569 "unreleased", and passes.py:548 says RM504 is not in our lock. Both shipped in 0.12.0.
15. **Host-only arguments are undecided** (RM514/RM515 `dbsnp_history_cache`, RM495 `--vcv-xml*`). Neither is exposed or documented as deliberately left out.

## Heading index

Each heading of the doc at v0.12.1, verbatim, with the ledger rows that cover it.

- `# Integrating 0.12 — what changed against the 0.11 surfaces` — "Title / scope" and "The re-cut (D22)" rows
- `## 1. The surface delta` — a container heading; its items are the rows under it
- `### Old-reader breaks` — "§1 Old-reader breaks", the thirteen `warning ...` rows, and the `VALID_VERIFICATION_CHECKS`, `VALID_LINKS`, `VALID_COVARIATES`, `VALID_STATISTICS`, `VALID_SCORING_DIGEST_ALGORITHMS` rows
- `### RM542 piece C1 — consuming a bound score` — "RM542 piece C1 - consuming a bound score" and the RM548 row
- `### RM515: an rsID dbSNP serves without a placement is judged against the history snapshot` — the four RM515 rows (history snapshot, `lookup_variant` checked/snapshots, offline info line, `dbsnp_history_cache`)
- `### RM515 review round 1 — offline withdrawal over an Ensembl placement` — "RM515 review round 1 ... (RM546, D13)"
- `### RM495 step 2: ClinVar's citations table says which links are a submitter's assertion method` — the three "RM495 step 2" rows
- `### RM495 step 3: `draft-panel` leaves a submitter's assertion-method citation out of `studies.csv`` — "RM495 step 3", "RM495: hub snapshot", RM494
- `### RM517: `panel_provenance.genes_unmatched` counts only the rows under the block's significance (a corrected derivation)` — the two RM517 rows
- `### RM514: a host names the dbSNP history snapshot it supplies` — "RM515/RM514: ... `dbsnp_history_cache`" row
- `### RM519: `resolution.csv` credits dbSNP's history lane with a licence row` — "RM519" row
- `### RM516: the GRCh38 RefSeq accession map is in the format package` — "RM516" row
- `### RM489: Ensembl variants in a GRCh38 window` — "RM489" row
- `### Review round 1, C1` — the four "C1" rows
- `### Review round 2, K1: a recorded live dbSNP answer is carried by a lap that cannot ask dbSNP` — the two "K1" rows and "O5, OP3, OP4"
- `### The patches built after the first cut` — rows RM344, RM312/RM321, RM545 pt2/RM571, RM569, RM572, RM573, RM576, RM560-562, RM570, RM580-582
- `### Folded in from the `0.13` branch` — rows RM509, RM589, RM521, RM522, RM575, RM541, RM523, RM528, RM529, RM558, RM563
- `#### Reverse` — rows RM507, RM531
- `#### New members of sets that only the enricher holds` — row `VALID_RECOVERY_OUTCOME` + `place_unknown` (RM559)
- `#### Compiler warnings` — rows RM511, RM512, RM588, RM513, RM557 (and `population_without_ancestry`), RM584
- `#### Corrected derivations` — rows RM506, RM527/RM586, RM556, RM536
- `### The patches that landed after 0.11.0` — rows RM520, RM532/RM559 repair 1, RM538, RM540, RM564, RM566 (RM558 repair 1 under RM558)
- `### 0.12.1, the first patch (2026-12-21)` — rows RM577, RM578/RM604, RM579/RM590, RM596, RM585/591/592, RM595, RM597/RM606, RM612, `RELEASE_RECORDS["0.12.1"]`
- `### 0.12.2, the second patch (2026-12-21)` — rows "0.12.2": RM616 (S229), RM614, `DERIVATION_RECORDS`
- `### 0.12.3, the third patch (2026-12-22)` — rows "0.12.3": RM629, RM631, RM630, S244, RM617, RM618, RM623, RM621, RM619, RM622/RM626/RM627, the records; S236's row
- `### What a recompile and a re-derive move` — rows RM543 (both), RM547, RM542 meta columns, manifest `scoring`, `metaprs_cad`/`hirisplex`, RM550, needs_rederive, RM504/RM525, RM518, RM534/RM526, and the five "Dossier columns" rows
- `## 2. What to change` — a container heading; its items are the rows under it
- `### Upgrade order` — rows "§2 Upgrade order 1-3", "4", "5"
- `### Changes, by surface` — rows "Changes 1" to "Changes 8"
- `## 3. Per-consumer check / change lists` — a container heading; its items are the rows under it
- `### just-dna-registry (spec storage, catalog, serving)` — row "§3 registry, -lite, pipelines lists" (not ours); S185, S187
- `### just-dna-lite (reference consumer, the annotating engine)` — row "§3 registry, -lite, pipelines lists" (not ours)
- `### just-dna-pipelines (inside just-dna-lite)` — row "§3 registry, -lite, pipelines lists" (not ours)
- `### just-module-creator (the MCP authoring plugin)` — rows "§3 jmc Change 1-3", "§3 jmc Check 4-5"; S168, S174, S186, S188
- `## 4. Known issues` — rows RM524 (O5, OP4), RM530 (OP3), RM533, RM545, RM549, RM551/RM552, RM510/RM388/RM390, and the 0.12.1-fixed RM577/578/596 rows

## Calls (the lead, 2026-12-21)

The finder's table above locates evidence; these are the lead's calls on its possible gaps. Each owed row is built under RM162 in `docs/ROADMAP.md`, which names this ledger as its list; a row turns `carried` with the commit that carries it.

- gap 1 (SYMPTOMS entries for the 12 new codes are uncommitted) — carried: 1f5e47c (SYMPTOMS.md decodes all twelve codes)
- gap 2 (pgs.md is pre-0.12 on floors.) — carried: cf6f4d4 (pgs.md teaches `weight_coverage_floor`, blank as 1.0, `match_rate_floor` deprecated)
- gap 3 (module-weights/GUIDE.md:95,99,145 contradicts RM542.) — carried: 5358495 (module-weights sends a model's coefficients to `model_terms.csv` / `catalog_score_terms.csv`)
- gap 4 (The resolution dossier is stale on RM547) — carried: 9155568 (resolution.md, module-enrich and module-compile: reverse carries `rsid_status`/`fetched_at`, `fetched_at` dates a withdrawal)
- gap 5 (enrich_module's withdrawn warning is stale on RM546) — carried: f498372 (`passes._withdrawn_lines` splits placed (warns) from unplaced (refused); both measured on compiler 0.12.0)
- gap 6 (C1 `not_asked` is not projected.) — carried: 9d5000a (`EnrichReport.clin_sig_not_asked` and its warning; `refresh._assertions_not_asked` stops a `clinical_assertions.csv` refresh before classifying)
- gap 7 (RM495 step 3 is untaught.) — carried: 5ae1d4c `module-draft`'s warnings list: method-only citations left out, "kept unjudged", a lane pulled before 2026-12-11, the re-pull; our surface's half (naming and offering the re-pull) filed as RM165
- gap 8 (The SYMPTOMS panel entry) — carried: da1cc93 `SYMPTOMS.md`'s `panel_unmatched_has_rows` entry: the significance filter, the bracket, a row outside it, read from `compiler/validate.py`
- gap 9 (resolution.md:257 `authority=dbsnp`) — carried: 9d93da0 (measured offline on enricher 0.12.0: the history lane's withdrawn placement writes `authority=dbsnp`, `source=cache`; upstream's doc names only the live case, handed to the liaison)
- gap 10 (verification.md) — carried: 609bb9d (`CompileReport.scoring`, `tests/test_prediction_models.py`; `verification.md` names `scoring_digest`, the `scoring` block and `analytic_score_references.parquet`)
- gap 11 (hirisplex is not in assets/reference_examples) — carried: 609bb9d (`assets/reference_examples/hirisplex` from v0.12.1; validate, strict compile, reverse in `tests/test_prediction_models.py`)
- gap 12 (A class model has no drafter.) — not ours, half: no drafter for a class model is upstream's (`prs_supplement_draft`), a note for the liaison; our half is carried on build/integration-ledger: module-start no longer offers `draft_from_supplement` for a class model
- gap 13 (Not taught at all:) — carried: d2959d9 (RM531 `data.upstream_notice`; RM507 `CompileReport.resolution_misses`; RM543 `meta.md`; RM550 `module-compile`; RM533 `pharm_variants.md` gotcha 10; RM551/RM552 `catalog_score_terms.md`; RM564 `SYMPTOMS.md`)
- gap 14 (Stale comments:) — carried: 9d5000a (RM569: the note, drop warning, model text, `cli_map`, `module-enrich`, F299; RM504: `_unread_contigs`' online line)
- gap 15 (Host-only arguments are undecided) — carried: 10fd849 (`CLI.md`: both left out on the deployment ground, with the reason)
