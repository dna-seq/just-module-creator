# Integration ledger: just-dna 0.8

Read at: `v0.8.10`

# Adoption ledger: INTEGRATION_0_8.md (read at upstream tag v0.8.10)

Our tree: `.worktrees/integration-ledger`. Read from 99b50e1; peers committed during the run, so **every cited line was re-checked at ade2874**. `skills/module-101/references/SYMPTOMS.md` also carried uncommitted peer edits at that point, so its line numbers drift: anchor on the quoted entry title, not the number (installs format 0.12.1, compiler 0.12.0, enricher 0.12.x: `pyproject.toml:79-92`).
Paths below are relative to that worktree. Grep was over `src/`, `skills/`, `tests/`, `docs/CHANGELOG.md` and `docs/ROADMAP_HISTORY.md`. Matching was word-bounded where it mattered. Homonym hits are not cited.

Evidence classes used in the notes:
- **carried**: code that uses it, a test that pins it, or a skill line that teaches it.
- **generated**: a column, vocabulary or key that reaches the agent only through `describe_table` / `table_requirements` / `authoring_reference` / `describe_spec_file`, which pass upstream's live models through (`src/just_module_creator/tools/authoring.py:759-830`, `:1671-1685`). Correct by construction, but taught nowhere.
- **plan only**: named in `docs/UPSTREAM_COMPILER.md`'s "0.8 adoption map" (lines 177-240). That is a plan, not proof.

Supersession was checked by keyword greps of `INTEGRATION_0_9/0_10/0_11/0_12.md` (at v0.9.0, v0.10.0, v0.11.0, v0.12.1) for the 0.8 terms, and per item for the §4 rows marked superseded. None of the four removes a 0.8 table, column or code; they extend them. So the check is thin, not exhaustive.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| Title / status: "cut as 0.8.0 … current release is 0.8.10" | superseded by: 0.12.1 pins | `pyproject.toml:79-92`; `docs/CHANGELOG.md:413` (0.8 adopted, `>=0.8.3`); `docs/CHANGELOG.md:310` (0.8.10 floors, 0.48.21) | adopted on 0.8 and moved on |
| "Pin the release, not the branch, and floor on the latest patch" | superseded by: 0.12 pins | `pyproject.toml:79-92` | — |
| "The release record says what a recompile moves" (`needs_recompile`, `RELEASE_RECORDS`) | yes | `src/just_module_creator/audit.py:48-49` (imports `needs_rederive`, `newest_rederive_release`); `docs/UPSTREAM_COMPILER.md:51` | the audit reads the release records' re-derive half; the `needs_recompile` reading was not traced, which is weak |
| "toolchain_differs is the normal case … compare content by content_signature" | yes | `src/just_module_creator/tools/comparison.py:584-615`; `tests/test_compare_published.py:246`; `docs/CHANGELOG.md:371` | carried |
| "What landed after 1007a26d" (RM380, RM373 amendment, RM381–RM395) | no: upstream history | — | per-item rows below |
| "Consumer pre-integration was skipped for 0.8" | no: process note | — | — |
| §1 "The old-reader break: new warning codes" (closed `VALID_WARNING_CODES`) | yes | `tests/test_skills.py:288-308` (the symptom table's codes must be live members); `docs/CHANGELOG.md:410` | carried |
| §1 code `conclusion_names_other_genotype` (RM308, RM279) | yes | `skills/module-101/references/SYMPTOMS.md:391` | carried |
| §1 code `qual_floor_on_reference_evidence` (RM313) | yes | `skills/module-101/references/SYMPTOMS.md:406`; `skills/module-tables/references/variants.md:284` | carried |
| §1 code `log_file_not_shipped` (RM337) | yes | `skills/module-101/references/SYMPTOMS.md:413`; `skills/module-tables/references/logs.md:94` | carried |
| §1 code `fact_rows_contradict` (RM275) | yes | `skills/module-101/references/SYMPTOMS.md:288` | carried |
| §1 code `vrs_version_differs` (RM304) | yes | `skills/module-101/references/SYMPTOMS.md:283` | carried |
| §1 code `meta_selector_matches_nothing` (RM28) | yes | `skills/module-101/references/SYMPTOMS.md:420`; `skills/module-tables/references/meta.md:113` | carried |
| §1 code `phenotype_class_unrecognized` (RM326) | yes | `skills/module-101/references/SYMPTOMS.md:402` | the code is carried; the column itself is taught nowhere (see §1.6) |
| §1 code `paired_field_half_stated` (RM366) | yes | `skills/module-101/references/SYMPTOMS.md:368-371` | carried |
| §1 code `meta_member_allele_ambiguous` (RM28/RM327) | yes | `skills/module-101/references/SYMPTOMS.md:420`; `skills/module-tables/references/meta.md:113` | carried |
| §1 code `meta_member_drug_disagrees` (RM363) | yes | `skills/module-101/references/SYMPTOMS.md:420`; `skills/module-tables/references/meta.md:113` | carried |
| §1 code `rsid_placements_disagree` (RM374) | yes | `skills/module-101/references/SYMPTOMS.md:275`; `tests/test_skills.py:302` | carried |
| §1.1 retired `quality_floor_inverted` (RM57), `RETIRED_WARNING_CODES` | yes | `skills/module-101/references/SYMPTOMS.md:410`; `tests/test_skills.py:32,305-308` | carried |
| §1.2 `stats.clin_sig_counts`, `stats.clin_sig_variant_counts` (RM300) | yes (lever) | NONE FOUND | not surfaced by `compile_module` and taught nowhere. Upstream calls it a lever, so this is low priority |
| §1.2 `compilation.toolchain` (RM342) | yes | `src/just_module_creator/tools/authoring.py:1601`; `src/just_module_creator/models.py:974-977`; `src/just_module_creator/tools/comparison.py:584-590`; `docs/CHANGELOG.md:371` | carried |
| §1.2 `literature.quotes_checked` (RM256) | yes | `src/just_module_creator/models.py:2670-2672`; `tests/test_passes.py:303-314`; `skills/find-evidence/references/QUOTING.md:217`; `skills/module-publish/SKILL.md:176`; `docs/CHANGELOG.md:141` | carried |
| §1.2 `compilation.vrs_version` (RM304) | yes (lever) | NONE FOUND | not surfaced or taught; only the derived warning code is carried |
| §1.2 `tier_scale` (manifest, from `module_spec.yaml`) (RM324) | yes | `skills/module-tables/references/meta.md:56,111` | taught in meta.md; absent from `skills/module-tables/references/module_spec.md`, so it is generated only via `describe_spec_file` |
| §1.2 `meta_selectors` (RM28) | yes | `skills/module-tables/references/meta.md:117-120` | carried |
| §1.2.1 new authored table `meta.csv` (RM28, RM323, RM324, RM327, RM330) | yes | `src/just_module_creator/tools/authoring.py:143-146` (list_tables subject); `skills/module-tables/references/meta.md`; `skills/module-tables/GUIDE.md:73`; `skills/module-draft/GUIDE.md:44`; `tests/test_authoring.py:294`; `docs/CHANGELOG.md:418` | dossier exists. Reachable from routers only through `create-module` → `module-tables` GUIDE (`skills/create-module/SKILL.md:31,62,71`). `module-curate` never sends an author to it |
| §1.2.1 `meta.parquet` / `meta_resolved.parquet`, `replaces`, `withheld` | yes (author-facing) | `skills/module-tables/references/meta.md:66-85`; `skills/module-101/references/SYMPTOMS.md:426` | carried |
| §1.2.1 key `(members_key, trait_efo_id, sex, drug)`; sex/drug scopes | yes | `meta.md` (the scopes); `src/just_module_creator/tools/authoring.py:145` | carried |
| §1.2.1 `tradeoff` computed; moves to `MISPLACED_COLUMN_REASONS` | yes | `skills/module-tables/references/meta.md:21,67`; `skills/module-tables/references/licensing.md:183` (MISPLACED_COLUMN_REASONS) | carried |
| §1.2.1 `authoring_reference()` gains `misplaced_columns` | yes | `src/just_module_creator/tools/authoring.py:1678-1684` (pass-through of upstream's dict) | generated; no text names the key |
| §1.2.1 `RESERVED_NAMES_0_4` shrinks to three names | yes | `skills/module-tables/references/variants.md:314` | dossier text predates; not re-checked against the three names |
| §1.2.2 new authored table `model_organisms.csv` (RM335), `concordance` vocabulary | yes | `src/just_module_creator/tools/authoring.py:147-150`; `skills/module-tables/references/model_organisms.md:46,66,80,101,105`; `skills/module-tables/GUIDE.md:74`; `tests/test_authoring.py:294` | dossier carried; reachable only via `module-tables` GUIDE |
| §1.2.3 derived `locus_to_gene.csv` (RM333) | yes | `src/just_module_creator/compare.py:432,668`; `skills/module-tables/references/locus_to_gene.md:33,87-88`; `tests/test_refresh.py:282`; `tests/test_skills.py:738` | dossier and compare are carried. **No local tool** (`src/just_module_creator/cli_map.py:122`, `_NOT_YET`); the dossier teaches `remote_derive(passes=["opentargets enrich"])`, which uploads the spec |
| §1.2.3 derived `colocalisations.csv` | yes | `src/just_module_creator/compare.py:428,658`; `skills/module-tables/references/colocalisations.md`; `tests/test_skills.py:739` | the same gap: no tool |
| §1.2.3 derived `consequences.csv`, `VALID_IMPACTS` | yes | `src/just_module_creator/compare.py:429`; `skills/module-tables/references/consequences.md`; `tests/test_skills.py:740` | the same gap: no tool |
| §1.2.3 `gwas_effects` `posterior_probability`, `fine_mapping_method`, `with_posterior` (RM239) | yes | `skills/module-tables/references/gwas_effects.md:68-79`; `docs/CHANGELOG.md:288` | taught; the pass that fills them is not wrapped |
| §1.2.3 `VALID_SOURCE_LAYERS` gains `locus_to_gene`, `colocalisation`, `consequence` | yes | NONE FOUND in `skills/module-tables/references/licensing.md` | the dossier carries a 0.7.0 banner (`skills/module-tables/references/licensing.md:3`) and names no new layer |
| §1.2.3 rsID-and-no-ALT answered; `allele_supplied` / `allele_unstated_*`; snapshot `rs_ids` | yes (only if wrapped) | NONE FOUND | moot until `opentargets enrich` is wrapped |
| §1.2.4 derived `ld_pairs.csv` (RM331), `VALID_LD_PAIR_STATUS`, layer `ld_pair`, command `ld-pairs` | yes | `src/just_module_creator/compare.py:431,665`; `skills/module-tables/references/ld_pairs.md`; `skills/module-101/references/CLI.md:59,130`; `src/just_module_creator/cli_map.py:123` (`_NOT_YET`); `src/just_module_creator/tools/refresh.py:591-605` | dossier carried. **No tool**, and no written reason in `docs/just-dna-format-pending-fixes.md` |
| §1.3 `literature.csv` `fulltext_status` (RM258) | yes | NONE FOUND by name | generated via `describe_machine_table`; `retrieved/absent/unreachable` is not taught in `skills/module-tables/references/literature.md` (not re-read line by line) |
| §1.3 `fetch_fulltext`, `FulltextUnavailable` (RM258) | yes | `src/just_module_creator/discovery.py:46,1602-1603`; `tests/test_fulltext_pmid_join.py:15,46`; `docs/CHANGELOG.md:415` | carried |
| §1.3 `vrs_spec` read; `MINTER_VRS_VERSION` (RM304) | yes | `skills/module-101/references/SYMPTOMS.md:285`; `skills/module-compile/GUIDE.md:150` | carried enough |
| §1.4 `archive_last_modified` in ClinPGx `release.json` (RM283) | no: operator/snapshot | — | — |
| §1.5 RM336 `pmid` refuses a DOI-only cell (tightening) | yes | `skills/module-101/references/SYMPTOMS.md:359` | carried in the symptom table. **Contradicted** by `skills/module-tables/references/studies.md:267-292`, which teaches that `doi:10.1038/…` parses as PMIDs, as live |
| §1.5 `pmid = NONE` + `doi` names the work | yes | `skills/module-101/references/SYMPTOMS.md:359` | **Contradicted** by `skills/module-tables/references/studies.md:374-377`: "No DOI-only citation … unauthorable … parked". `find-evidence` never mentions `NONE` |
| §1.5 `doi` column on the binning kinds, `pharm_variants.csv`, `gwas_effects.csv` | yes | generated only | not taught in `pharm_variants.md` or the binning dossiers (not re-read line by line) |
| §1.5 `spec.CitationPair`, `check_citation_pair`, `validate_doi_cell`, `PMID_NONE`, `cited_as`, `doi_key` | no: library names; we do not re-implement the rule | — | — |
| §1.5 RM349 DOI-only citation: Crossref existence, `doi_citations`, `CrossrefWork.agency`, `record_for_doi` | yes | `docs/CHANGELOG.md:409` (F113's Crossref read gone; `lookup_citation(doi=…)` reads the enricher) | carried for `lookup_citation`; `LiteratureResult.doi_citations` is not surfaced by `enrich_literature_pass` (unchecked) |
| §1.6 `studies.csv` `sample_size`, `sample_unit`, `n_cases` (RM325) | yes | `skills/module-tables/references/studies.md:384-385` (`sample_size` named once) | `sample_unit`/`n_cases` NONE FOUND. Generated only; who fills it, and the refusal rule, are not taught |
| §1.6 `studies.csv` `phenotype_class` (RM326), `RECOMMENDED_PHENOTYPE_CLASSES` | yes | `skills/module-101/references/SYMPTOMS.md:402` (the warning only) | not in `studies.md` or `module-curate` |
| §1.6 `studies.csv` `ancestry` (RM328), `VALID_SUPERPOPULATIONS` | yes | `skills/module-tables/references/studies.md:384-386`; `skills/module-tables/references/ld_pairs.md:43-45` | taught |
| §1.6 `studies.csv` `age_min`, `age_max`, `age_of` (RM329) | yes | NONE FOUND | generated only |
| §1.6 `studies.csv` `stratum`, `stratum_level` (RM330) | yes | `src/just_module_creator/quotes.py:84` (used as a quote "tell") | not taught in skills |
| §1.6 `studies.csv` `proxy_rsid` (RM331) | yes | `skills/module-tables/references/studies.md:385`; `ld_pairs.md`; `skills/module-101/references/CLI.md:130`; `skills/module-refresh/GUIDE.md` | carried |
| §1.6 `studies.parquet` `proxy_loci` (compiler-filled) | no: consumer side | — | — |
| §1.6 `studies.csv` `effect_unit` (RM332) | yes | `skills/module-tables/references/studies.md:385`; `skills/module-weights/GUIDE.md:10,60-69`; `src/just_module_creator/tools/passes.py:2024` | carried |
| §1.6 `weights.parquet` `effect_unit`, `eur_only_evidence`, `outcome_*` (derived) | no: reader detail | — | `skills/module-consumer/GUIDE.md` covers the join contract, the `*` allele, float comparison and expansion rows, not per-column parquet reading; `outcome_*` "true or null, never false" would fit its three-valued section. Optional |
| §1.6 `diplotypes.csv` `negatives`, `category` (RM322) | yes | NONE FOUND in `skills/module-tables/references/diplotypes.md` | generated only; `negatives` is taught for variants (`skills/module-curate/GUIDE.md:179`) |
| §1.7 RM334 HLA allele grammar on `allele_function.csv` | yes | `skills/module-101/references/SYMPTOMS.md:362-363` | carried |
| §1.8 RM253 CPIC drafter spells `DEL`/`INS`/`UNIT(n)`; `sequences` argument | yes | `src/just_module_creator/tools/passes.py:1598-1600,1632` (`sequence_uri` → `sequences`) | the tool is carried. **Stale**: `skills/module-tables/references/allele_function.md:252-264` still has a 🚧 ROADWORKS block saying DPYD, RYR1, CACNA1S and MT-RNR1 draft 0 rows |
| §1.8 CPIC client warnings: "not spelled — …" | yes | NONE FOUND | nothing of ours matches the old sentence, so no action |
| §1.9 RM303 `just_dna_format.snapshot`, `SnapshotRelease`, `read_release` returns a model | yes | `src/just_module_creator/tools/passes.py:123,611-612`; `tests/test_checks.py:26,679` | carried (attribute access) |
| §1.9 release.json canonical keys; `CacheLane.release_label`; RM369 write order | no: snapshot builders | `tests/test_routing.py:1979` (reads `release_label`) | — |
| §1.10 RM348: a symlinked or oversize `*.log` stays behind; `LOG_MAX_BYTES` | yes | `skills/module-tables/references/logs.md:94`; `src/just_module_creator/logscan.py` (`discover_logs`) | carried |
| §1.11 RM352 release-change kind `toolchain`, `RecompileAnswer.toolchain_moves` | no: release-sweep readers | — | we serialize no release record |
| §1.12 RM351 `star_allele_undefined` keyed on `(gene, allele)` | no: no sentence matching | NONE FOUND | nothing of ours matches its text |
| §1.13 RM292 `VerificationRecord` gains `checked_source`, `witness_source`, `independence`, `undecided` | yes | `src/just_module_creator/compare.py:44,464-515` (reads the records through upstream's model, so it parses) | **Not taught**: zero hits for `self_consistent`, `checked_source`, `witness_source`. `skills/module-tables/references/verification.md` has a 0.7.0 banner. §2 step 10 asks consumers not to count a self-consistent agreement as evidence, and our publish/suggest-to-catalog judgement reads checks |
| §1.14 RM305 cache lane `clinvar_gkm`; `PROBE_SOURCES`; `TERMS_BY_SOURCE` | yes | `src/just_module_creator/cli_map.py:24,139` and `src/just_module_creator/provisioning.py:56` (walk upstream's `CACHE_LANES`); `skills/module-101/references/CLI.md:142` | lane carried by walking. `clinvar-gkm lookup` is `_NOT_YET` (`src/just_module_creator/cli_map.py:124`) |
| §1.15 RM28/RM362 `study_variant_orphan` reads every locus table; runs with no `variants.csv` | yes | `tests/test_prune.py:130` (pins the prefix only, as the doc advises); `src/just_module_creator/prune.py:164` | carried |
| §1.16 RM356 two genes' allele on one variant are two `haplotypes.csv` rows; `haplotypes.parquet` not unique | yes | NONE FOUND in `skills/module-tables/references/haplotypes.md` (0.7.0 banner) | weak |
| §1.16 `hints.TableKey.distinct_when_stated` / `describe_table(...)["key"]` | yes (§3 agents block) | `src/just_module_creator/tools/authoring.py:805` (`key=jsonable(described.get("key", {}))`) | generated; `TableDescription.key`'s description (`src/just_module_creator/models.py:505-510`) does not name it |
| §1.16 `draft.append_rows`, `hints.inspect_rows` use `same_row` | yes | `lint_rows` wraps `inspect_rows` (unchecked) | no action |
| §1.17 RM359 under strict an escalated finding is in `errors` only | no action | pass-through of upstream lists (unchecked) | — |
| §1.18 RM267 placement compared with a second authority; withhold on disagreement | yes | `src/just_module_creator/dryrun.py:273-387` (registry dry run's placement block); `skills/module-refresh/GUIDE.md:40`; `skills/module-diff/GUIDE.md:180` | the local `enrich_module` surfaces no `EnrichmentResult.placement` (only upstream warnings); weak |
| §1.18 `resolution.csv` `placement_witness`, `placement_verdict` | yes | `src/just_module_creator/tools/passes.py:1462`; `tests/test_passes.py:2153-2154` | carried in code; **not** in `skills/module-tables/references/resolution.md` |
| §1.18 `VALID_VERIFICATION_CHECKS` gains `placement_agreement` | yes | `skills/module-tables/references/verification.md:67`; `src/just_module_creator/tools/passes.py:1398`; `tests/test_passes.py:2283-2291` | carried |
| §1.18 `enrich(clinvar_gkm_cache=)`, `--clinvar-gkm-cache` | yes | NONE FOUND | `enrich_module` passes no path. Upstream falls back to `$JUST_DNA_CLINVAR_GKM_CACHE`, so it may work by env; unchecked |
| §1.18 Ensembl REST witness; `EnsemblResolver.resolve_rsid_rest`, `RestWitness`, pacing, `Retry-After` | no: in-process enricher detail | — | — |
| §1.18 GraphQL endpoint removed; `source` is always `ensembl-rest` | yes | **Contradicted**: `skills/module-tables/references/resolution.md:62,196-204` say the live link "tries the V2 GraphQL endpoint and falls back to REST" | stale teaching |
| §1.18 "What to do": `--rederive`, record the spelling in `overrides.csv` | yes | `src/just_module_creator/cli_map.py:193-205` (`--rederive` maps to `refresh_sidecar`) | carried |
| §1.19 RM270 `vrs_id`/`vrs_spec` on every variant parquet; a filled coordinate written left-aligned (the `bcftools norm -m -any` spelling) | yes (weak): `module-consumer` claims "join to a VCF" (`skills/module-consumer/GUIDE.md:9,23-40`) | NONE FOUND in `module-consumer` | the guide teaches the three-valued join but not that a join needs the normalized spelling, or that `vrs_id` is the spelling-independent key |
| §1.19 `resolution.csv` `left_aligned`; fills written left-aligned | yes | `src/just_module_creator/dryrun.py:285` ("respelled") | not in `resolution.md`; weak |
| §1.19 `EnrichmentResult.spelling`, `SpellingCheck`, `SubjectDrift.respelled` | yes | `src/just_module_creator/dryrun.py:565-566` (registry path only) | the local `enrich_module` does not surface it |
| §1.19 `reference_examples/shox_par1` re-derived | no | — | our copies come from upstream tags (`assets/reference_examples/README.md:4-5`) |
| §1.20 RM365 `DERIVED_PRODUCERS[...].checks` complete | no action | NONE FOUND | we do not read it |
| §1.21 RM366 paired columns refused half-stated; one message shape | yes | `skills/module-101/references/SYMPTOMS.md:368` (`is set and … is empty`) | carried |
| §1.22 RM363 `spelling.gene_key`/`drug_key`/`doi_key`, `ChromCell`, `spec.citation_key` | yes (lever) | `src/just_module_creator/tools/checks.py:78,381` (`gene_key`) | partially carried; `drug_key`/`citation_key` unused |
| §1.22 `chrom` stored bare on positional parquets | no: reader detail | — | the author-facing half (a `chr`-prefixed study now meets its variant) needs no action |
| §1.22 `meta_resolved` matches across case; `stats.genes` by `gene_key`; `duplicate_study_citation` keyed on `citation_key` | yes (author-visible) | NONE FOUND | no action needed beyond the symptom table |
| §1.22 duplicate-row refusal folds case on `meta.csv`/`model_organisms.csv` | yes | NONE FOUND | later widened by 0.12 (INTEGRATION_0_12:408-411); see the 0.12 ledger |
| §1.23 RM367 `validate_spec` reaches the compile's verdict; `--resolve/--no-resolve`, `--ba1-threshold` | yes | `src/just_module_creator/tools/authoring.py:1164` (validate with defaults, as compile); `src/just_module_creator/tools/_shared.py:117-118` (compile pin); `skills/module-compile/GUIDE.md:36-39`; `skills/module-101/references/SYMPTOMS.md:346`; `docs/CHANGELOG.md:410` | carried |
| §1.23 a refused compile creates no output dir | no action | no partial-output cleanup in `src` (grep `rmtree`) | — |
| §1.23 `close_module` runs the same pre-flight | yes | `close_module` wraps upstream (unchecked) | — |
| §1.24 RM370 a pass that answered nothing leaves no table | yes | NONE FOUND | untaught. `skills/module-status/SKILL.md:78` (presence → "that pass ran once") stays true; what absence means is not said |
| §1.24 `layout.nothing_to_write` | yes (lever) | NONE FOUND | our sidecar writers do not use it |
| §1.25 RM362 orphan checks read every gene- or locus-bearing table; `compiler.subjects.module_subjects` | yes (lever) | NONE FOUND for `module_subjects` | `check_identifiers`' own no-variants path (`docs/CHANGELOG.md:294`, F174) may hand-roll the subject set (unchecked) |
| §1.26 RM361 `retired` in `VALID_VERIFICATION_SKIPS` / `VALID_FULLTEXT_STATUS`; lane `*Retired` | yes | `src/just_module_creator/alleles.py:247` (`could_not_ask_reason` → RETIRED); `src/just_module_creator/dryrun.py:190`; `src/just_module_creator/tools/passes.py` (`GwasRetired`) | carried in code; `skills/module-tables/references/verification.md:217` names the vocabulary without the member |
| §1.26 `coordinate_key` drops `:None` | yes | `src/just_module_creator/prune.py:8,24` (uses upstream `coordinate_key`) | **Stale**: `skills/module-tables/references/studies.md:309` says a row "keys as `banana:1:None`" |
| §1.26 `quotes_found` null when the regex could not run; `fulltext_status` `absent` narrowed | yes | NONE FOUND | not taught |
| §1.27 RM368 publisher refusal family (`PublishRefused`), `UploadPlan.sha256`, `rehearse_upload` | no: HF publisher; we publish through the registry | — | — |
| §1.28 RM364 `reverse` copies provenance and logs; `resolution_loci` on positional parquets | yes (we wrap reverse: `reverse_module`) | `src/just_module_creator/tools/advanced.py:183-188` (reverse reports lost check records) | `resolution_loci` NONE FOUND; consumer-side column. The plan says "unless a tool wraps it", and one does |
| §1.29 RM372 Ensembl snapshot moved to `ensembl_variations_split`; resolutions move as data | yes | `src/just_module_creator/provisioning.py:74,412` (Ensembl priced at 14 GB via upstream lanes); `docs/UPSTREAM_COMPILER.md:203-214` (plan: this machine's cache already moved) | carried by walking upstream lanes; the "resolutions move as data on re-derive" warning is not taught in `module-refresh` (weak) |
| §1.30 RM374 `rsid_placements_disagree`; strict refuses; new third reading on `*_allele_not_at_locus` | yes | `skills/module-101/references/SYMPTOMS.md:275` | carried (the code) |
| §1.31 RM375 `authored_event`, `judged_coordinate`; compiler trusts a `same_event` verdict | yes | `src/just_module_creator/models.py:2155-2157`; `src/just_module_creator/tools/passes.py:1455-1486`; `tests/test_passes.py:2135-2166`; `skills/module-101/references/SYMPTOMS.md:176` | carried |
| §1.31 `SubjectDrift.respelled` is `bool \| None`; `just_dna_enricher.events` | no: in-process | — | — |
| §1.32 RM373 `resolution.csv` `source_release` | yes | `skills/module-tables/references/resolution.md:264` (mention only) | weak: "empty means not recorded, never current" is not taught |
| §1.32 licence `dataset` on derived layers relabelled each run; `clinvar_unknown` → `clinvar` | yes | NONE FOUND in `licensing.md` | weak; the dossier carries a 0.7.0 banner |
| §1.32 `rsid_coordinate_agreement.release` null when the table mixes releases | yes | `skills/module-draft/GUIDE.md:214` (names the check only) | weak |
| §1.33 RM379 `clin_sig_authority_call` layer (14 layers) | yes | `src/just_module_creator/compare.py:426,654`; `tests/test_compare_published.py:335` | the table is carried; the layer is not in `licensing.md` |
| §1.34 RM380 `reverse` gives back every resolution column; struct by name | yes (wraps reverse) | NONE FOUND | no action unless we parse a reversed `resolution.csv` positionally (we read through upstream) |
| §1.35 RM381 a multi-ALT fill is written ALT by ALT | yes | NONE FOUND | not taught; offline `left_aligned` empty (also §4 RM385) |
| §1.36 RM382 a rejected answer leaves no row, never `not_found`; `allele_mismatches.links`, `superseded_answers` | yes | `src/just_module_creator/tools/passes.py:1292-1293,1512-1518` (`links`/`loci`); `src/just_module_creator/models.py:2146`; `skills/module-101/references/SYMPTOMS.md:122-139`; `tests/test_passes.py:1261-1269`; `docs/CHANGELOG.md:414` | carried. `superseded_answers` NONE FOUND. **Stale**: `skills/module-tables/references/resolution.md:244-248` says a missing row means *unchecked*, with only three causes; RM382 adds a fourth |
| §1.37 RM383 re-derive retires an unnamed licence row; `answered_every_row` | yes | NONE FOUND | weak; it touches hand-written `resolution`-layer rows (`licensing.md`) |
| §1.38 RM387 `resolution.csv` `source_loci` | yes | NONE FOUND | generated only |
| §1.39 RM384 `SNAPSHOT_REPO_IDS` | no: we pass no `ensembl_reference` | — | — |
| §1.40 RM386 publish pinned to revision | no: HF publisher | — | — |
| §1.41 RM395 `keygen --out` creates parent; `draft-repeats` reads the provisioned STRchive lane; `cache pull` line | yes | `docs/CHANGELOG.md:416` (F129 mitigation removed); `src/just_module_creator/cli_map.py:61,76,81,101` | carried |
| §1.42 RM393 re-derive keeps a recorded back-fill | yes | NONE FOUND | covered implicitly by `refresh_sidecar`'s capture/restore; no action |
| §1.43 RM394 `SubjectDrift.case`, `DRIFT_CASES`, carry/currency warnings | yes (lever) | NONE FOUND | `refresh_sidecar` classifies by its own diff; `docs/UPSTREAM_COMPILER.md:175` lists it as "the lead's call at adoption", undecided |
| §1.44 `just_dna_format.base` `Companion`, `PairedFields` | no: library | — | — |
| §1.44 `consequences.ConsequenceRow`; `locus_genes.*Row`; `ld_pairs.LdPairRow` | yes | `consequences.md`, `locus_to_gene.md`, `colocalisations.md`, `ld_pairs.md` | carried |
| §1.44 `integrity.*_signature` (4) | yes | `src/just_module_creator/compare.py:428-432` | carried |
| §1.44 `manifest.TOOLCHAIN_DIFFERS`, `toolchains_differ` | no | — | we compare toolchains ourselves (`src/just_module_creator/tools/comparison.py:584`) |
| §1.44 `meta.*` (`META_MEMBER_TABLES`, `MetaRow`, `parse_members`, …) | yes | `meta.md` | carried |
| §1.44 `model_organisms.ModelOrganismRow`, `VALID_MODEL_ORGANISM_CONCORDANCE` | yes | `model_organisms.md` | carried |
| §1.44 `overrides.VINDICATING_OVERLAY_TABLES` | yes | `compare.py` | carried |
| §1.44 `pgx.HLA_ALLELE_PATTERN`; `snapshot.clinvar_release_label`; `spelling.COMPARISON_KEYS`/`doi_token`; `vocab.*` (4) | partial | `discovery.py` (`doi_token`); `consequences.md` (`VALID_IMPACTS`) | `VALID_AGE_OF`, `VALID_SAMPLE_UNITS`, `RECOMMENDED_QTL_STUDY_TYPES` NONE FOUND (generated) |
| §1.44 compiler names (`load_authored_table`, `discover_logs`, `build_meta`, `unplaced_refusal`, `MODEL_ORGANISMS_CSV`, the phrases, sweep phrases) | partial | `src/just_module_creator/logscan.py:32` (`discover_logs`); `dryrun.py` (`unplaced_refusal`); `meta.md` (`build_meta`) | the rest are not used; no need |
| §1.44 enricher names (`ld_pairs.*`, `opentargets.*`, `download.ensure_clinvar_gkm_snapshot`, `net.*`, `*Retired` per client) | partial | `alleles.py` (`could_not_ask_reason`); `net.py` (`env_value`); `expression.py` (`genes_covering`); `src/just_module_creator/tools/passes.py` (`GwasRetired`) | `ld_pairs.*` and `opentargets.*` unused, which is the wrapping gap above |
| §2 Upgrade 1: pins in tier order | superseded by: 0.12 pins | `pyproject.toml:79-92` | — |
| §2 Upgrade 2: `uv lock` | superseded | `docs/CHANGELOG.md:413` | — |
| §2 Upgrade 3: move the shared Ensembl cache | yes (machine) | `docs/UPSTREAM_COMPILER.md:203-214` | done on this machine per the plan; not a code item |
| §2 Upgrade 4: recompile, re-pin stored digests | yes | `src/just_module_creator/tools/comparison.py:584-615` (compare by `content_signature`) | carried |
| §2 Upgrade 5: re-enrich with `--rederive`, read the drift arms | yes | `src/just_module_creator/cli_map.py:193-205`; `skills/module-refresh/GUIDE.md` | drift arms not surfaced (§1.43) |
| §2 Upgrade 6: validate with the compile's switches | yes | `src/just_module_creator/tools/authoring.py:1164`; `skills/module-compile/GUIDE.md:36-39` | carried |
| §2 Surface 1: parse manifests with format 0.8 | superseded by: 0.12 | `pyproject.toml:80` | — |
| §2 Surface 2: new codes in `warnings_summary` | yes | `tests/test_skills.py:288-308`; `src/just_module_creator/tools/authoring.py:1167-1174` | carried |
| §2 Surface 3: `ToolchainDiffersError` (RM342) | no: HF publisher | — | — |
| §2 Surface 4: release-sweep readers | no | — | — |
| §2 Surface 5: validators accept `pmid=NONE`, `doi`, new optional columns | yes | `skills/module-101/references/SYMPTOMS.md:359` | see the studies.md contradiction |
| §2 Surface 6: `release.json` readers | yes | `src/just_module_creator/tools/passes.py:611-612` | carried |
| §2 Surface 7: read `meta.parquet` for findings (`replaces` within its sex/drug scope) | yes (weak) | `skills/module-tables/references/meta.md:66-85` (author side) | the reader is -lite. Our `module-consumer` ("how is this read") does not say a matching combination replaces its members' findings |
| §2 Surface 8: release-record readers (`toolchain` arm) | no | — | — |
| §2 Surface 9: derive artifact/CSV lists from `ARTIFACT_PARQUETS`, `table_bindings()`, `AUTHORED_NON_KIND_TABLES` | yes | `src/just_module_creator/tools/authoring.py:39` (`RECOGNIZED_SPEC_FILES`), `skills/module-tables/references/model_organisms.md:105` | lists are derived. A counted claim rots: `skills/module-tables/references/LAYOUT.md:68` says `ARTIFACT_PARQUETS` is "**23** on this install"; installed 0.12 has 35 (measured) |
| §2 Surface 10: verification readers; don't count `self_consistent` agreement | yes | NONE FOUND | gap (§1.13) |
| §2 Surface 11: `PublishRefused`, `RemoteMovedError` | no: HF publisher | — | — |
| §2 Surface 12: match by code or pinned phrase, never by sentence | yes | `tests/test_prune.py:130` (prefix); `tests/test_skills.py:288-308` (codes) | carried |
| §2 Surface 13: callers of validate/compile: refusals new in 0.8 | yes | `skills/module-101/references/SYMPTOMS.md:275,359,341,368`; `docs/CHANGELOG.md:410` | carried |
| §2 Surface 14: `resolution.csv` readers: seven new columns, no `:None`, ALT by ALT | yes | `src/just_module_creator/tools/passes.py:1455-1486` (two of the seven read) | `resolution.md` teaches none of the seven; `skills/module-tables/references/studies.md:309` stale on `:None` |
| §2 Surface 15: parquet readers (vrs_id, resolution_loci by name, haplotypes key + gene, bare chrom, outcome_* never false, no header-only parquets) | no, except the VCF-join half (see §1.19 row) | — | `module-consumer` covers the join contract only |
| §2 Surface 16: attestation readers: `retired`, `placement_agreement` independence, mixed release, no sidecar ≠ not run | yes | `src/just_module_creator/alleles.py:247`; `skills/module-tables/references/verification.md:67` | independence and "no sidecar" not taught (§1.13, §1.24) |
| §2 Surface 17: licence-table readers: 14 layers, dataset relabel, retirement | yes | NONE FOUND in `licensing.md` | weak |
| §2 Surface 18: hosts calling the enricher in process (`clinvar_gkm_cache=`, `EnrichmentResult.placement/spelling`, `respelled is True`, `*Retired`, `fetch_fulltext`) | yes | `src/just_module_creator/discovery.py:1602`; `src/just_module_creator/alleles.py:247`; `src/just_module_creator/tools/passes.py:1292` | `clinvar_gkm_cache` not passed; `placement`/`spelling` not surfaced locally |
| §2 Surface 19: drafting tools (CPIC DEL/INS, second gene's row `added`, gene/drug keys) | yes | `src/just_module_creator/tools/passes.py:1598-1632` | `skills/module-tables/references/allele_function.md:252-264` stale |
| §2 Surface 20: spec tree and logs | yes | `skills/module-tables/references/logs.md:94`; `src/just_module_creator/logscan.py:32` | carried |
| §2 Surface 21: readers of a reversed `resolution.csv` | yes (wraps reverse) | NONE FOUND | read through upstream models; no action seen |
| §2 Surface 22: levers (`spelling`, `module_subjects`, `nothing_to_write`) | yes (lever) | `src/just_module_creator/tools/checks.py:78` (`gene_key` only) | partial |
| §2 Surface 23: RM382 readers of `resolution.csv` | yes | `skills/module-101/references/SYMPTOMS.md:122-139`; `docs/CHANGELOG.md:414` | carried; `skills/module-tables/references/resolution.md:244` stale |
| §2 Surface 24: modules enriched before RM387 | yes (operational) | NONE FOUND | operational, not code |
| §2 Surface 25: `SNAPSHOT_REPO_IDS` | no | — | — |
| §3 just-dna-registry block, Change 1–6 and Check 7–11 (M1–M11, S129, S130) | no: registry | — | the registry's own adoption |
| §3 just-dna-lite block, Change 1–2 and Check 3–6 | no: -lite | — | `module-install-local` only routes there |
| §3 just-dna-pipelines block, Change 1–4 and Check 5–7 (RM437) | no: pipelines | — | — |
| §3 just-dna-agents 1: regenerate member lists from constants (codes, 14 layers, ARTIFACT_PARQUETS 30); `misplaced_columns`; `distinct_when_stated` | yes (the block says its items apply to this plugin) | `tests/test_skills.py:32,288-308` (codes); `src/just_module_creator/tools/authoring.py:1684,805` (pass-through) | codes carried. `skills/module-tables/references/LAYOUT.md:68` hand count is stale; the layer list is absent from `licensing.md` |
| §3 just-dna-agents 2: new things an author can be told about (`meta.csv`+`tier_scale`, `model_organisms.csv`, new studies/diplotypes columns, `pmid=NONE`+`doi`) | yes | `meta.md`, `model_organisms.md`, `skills/module-101/references/SYMPTOMS.md:359`, `skills/module-tables/references/studies.md:384-386` | `meta`/`model_organisms` carried. Studies columns are partial; diplotypes columns not taught; `pmid=NONE` contradicted by `skills/module-tables/references/studies.md:374` |
| §3 just-dna-agents 3: repin at the cut | superseded by: 0.12 | `pyproject.toml:79-92` | — |
| §3 just-module-creator 1: correct F85 (our record of S85) against §1.36 | yes | `docs/just-dna-format-pending-fixes.md:150,1079` (F85 CLOSED 2026-11-13, "RM382 partly reverses") | done |
| §3 just-module-creator 2: correct the compile guide's `not_found` reading | yes | `skills/module-101/references/SYMPTOMS.md:122-139`; `docs/CHANGELOG.md:414` | done in SYMPTOMS. `skills/module-tables/references/resolution.md:244-248` still lists only three no-row causes |
| §3 longevity-loci 1–3 (pin through the plugin; what a v2 author must know) | yes, indirectly (it lists what our skills must teach) | see the §1.2.1, §1.2.2, §1.5, §1.6, §1.21, §1.30, §1.32, §1.43 rows | `age_*`, `stratum*`, `sample_unit`/`n_cases`, `phenotype_class` and `source_release` semantics are untaught |
| §4 RM385 offline enrich cannot left-align | superseded by: INTEGRATION_0_10 §1.2 (offline left-alignment against a local GRCh38 FASTA; 0.9 §"Carried from 0.8" line 505 still open) | `src/just_module_creator/cli_map.py:220` (`sequence_uri`) | — |
| §4 RM376 offline and online fills differ | yes (known) | NONE FOUND | — |
| §4 RM388, RM390 (parked) | no | — | — |
| §4 RM400 `lost_allele` on patch contigs (fixed 0.8.1) | superseded by: fix | `docs/UPSTREAM_COMPILER.md:126` | — |
| §4 RM417 gene-metrics `gnomad_v2.1.1_constraint` label (fixed 0.8.2) | yes | `docs/CHANGELOG.md:419` (`gnomad_api_constraint`) | carried |
| §4 RM410/RM420 constraint snapshot 4.1.2; `cache pull` re-pulls (fixed 0.8.3) | superseded by: fix | — | — |
| §4 RM445 a pull labelled an old cache (fixed 0.8.8) | yes (machine) | `docs/UPSTREAM_COMPILER.md:27` (repairing pull run 2026-11-17) | done |
| §4 RM449 mirrored indel claim on both events (fixed 0.8.9); RM453 (fixed 0.8.10) | superseded by: INTEGRATION_0_10 line 12 (RM460 adds `rsid_genotype_reads_as_two_events`; INTEGRATION_0_9:69-71 says 0.9 still borrowed the old codes) | `docs/CHANGELOG.md:310,328` | — |
| §4 RM448 multi-allelic indel site lost placement (fixed 0.8.9) | superseded by: fix | — | — |
| §4 RM422 orphan `resolution.csv` rows silent (fixed 0.8.3: `derived_row_orphan`) | yes | `skills/module-tables/references/locus_to_gene.md:105`; `skills/module-tables/references/consequences.md:82`; `skills/module-enrich/GUIDE.md:271` | carried |
| §4 RM423 stale verification records (fixed 0.8.3) | yes | `docs/CHANGELOG.md:392` (audit drops `checks_older_than_the_last_edit`) | carried |
| §4 RM428 GWAS pass filled nothing (fixed 0.8.4) | yes | `docs/CHANGELOG.md:407` | carried |
| §4 RM438 back-filled rsID ignored genotype (fixed 0.8.5); RM440 | superseded by: fix | `docs/CHANGELOG.md:395` | — |
| §4 RM436 tenacity vs google-genai (fixed 0.8.5) | superseded by: fix | — | — |
| §4 RM432 snapshot readers raise `FileNotFoundError` (0.8.5) | no: we call neither directly | `docs/CHANGELOG.md:395` | — |
| §4 RM386 publish pinning untested live | no: HF | — | — |
| ids named only in passing: RM31, RM47, RM57, RM236, RM279, RM323, RM338, RM377, RM378, RM389, RM391, RM392, RM446, RM451, RM455, S117, S158 | no / covered by rows above | — | context ids, not changes addressed to us. RM378 (S129, error codes) was placed in 0.9 |

## Possible gaps

Items marked yes with NONE FOUND, weak evidence, or a skill that now contradicts 0.8. The most important come first.

1. **`pmid=NONE` + `doi` (§1.5) contradicted in the studies dossier.** `skills/module-tables/references/studies.md:374-377` says a DOI-only citation is "unauthorable … parked", and `:267-292` teaches the pre-0.8 DOI-in-`pmid` parse as live. Only `skills/module-101/references/SYMPTOMS.md:359` teaches `NONE`, and `find-evidence` never does.
2. **Verification witness fields (§1.13, §2 step 10).** `checked_source`, `witness_source`, `independence` and `self_consistent` appear nowhere in skills or src. Nothing tells the agent that a self-consistent agreement is not evidence, which matters when it judges checks before publishing or suggesting a module for the catalog.
3. **Open Targets and LD passes have no local tool (§1.2.3, §1.2.4, §1.14).** `src/just_module_creator/cli_map.py:122-124`: `opentargets enrich`, `ld-pairs` and `clinvar-gkm lookup` are `_NOT_YET`, with no written reason in `docs/just-dna-format-pending-fixes.md` and no ROADMAP item. The only route is the registry: installed registry 0.38 serves both through `remote_derive(passes=[…])` (`.venv/…/just_dna_registry/services/passes.py:40-44`, `SERVED_PASSES`), and `locus_to_gene.md:88` and `ld_pairs.md:72` teach that call. But it uploads the whole spec. `module-enrich` (the stage) does not route an author there, and `clinvar-gkm lookup` has no route at all.
4. **Stale resolution teaching (§1.18, §1.36, §2 step 14).** `skills/module-tables/references/resolution.md:62,196-204` says the live link tries GraphQL then REST, but 0.8 removed GraphQL. `skills/module-tables/references/resolution.md:244-248` lists only three causes of a missing row, and RM382 adds "every link answered and none could host". The seven new provenance/verdict columns (`placement_witness`, `placement_verdict`, `left_aligned`, `authored_event`, `judged_coordinate`, `source_release`, `source_loci`) are not explained there. The banner is still 0.7.0.
5. **Stale CPIC roadworks (§1.8).** `skills/module-tables/references/allele_function.md:252-264` says DPYD, RYR1, CACNA1S and MT-RNR1 draft zero rows; RM253 fixed that, and our tool passes `sequences` (`src/just_module_creator/tools/passes.py:1598-1632`). Not re-measured on 0.12.
6. **New `studies.csv` columns untaught (§1.6).** `sample_unit`, `n_cases`, `age_min`/`age_max`/`age_of`, `stratum`/`stratum_level` and `phenotype_class` are only generated through `describe_table`. No dossier or `module-curate` line says who fills them or what refuses them. `diplotypes.csv` `negatives`/`category` are the same.
7. **What a missing sidecar means is untaught (§1.24).** `skills/module-status/SKILL.md:78` reads a sidecar's presence as "that pass ran once", which 0.8 leaves true. Nothing says that since 0.8 a pass that answered nothing writes no table, so absence no longer means "never ran". The evidence is the check's record in `verification.json`. Not a contradiction; untaught.
8. **Licensing dossier pre-0.8 (§1.2.3, §1.32, §1.33, §1.37).** It names none of the five new layers, nor the per-run relabelling of derived-layer `dataset` (`clinvar_unknown` → `clinvar`), nor RM383's retirement of a hand-written `resolution`-layer row on re-derive.
9. **`meta.csv` / `model_organisms.csv` thinly routed.** Both dossiers exist. `create-module` reaches `meta.csv` through `module-tables` and, since ade2874, through the prediction-model entry (`skills/create-module/SKILL.md:31`). No stage guide (`module-curate`) routes an author to a combination, a per-trait tier or model-organism evidence. `tier_scale` is absent from `module_spec.md`.
10. **Haplotype key widened (§1.16).** `haplotypes.md` does not say two genes' rows on one `(name, variant, allele)` are legal, and nothing names `distinct_when_stated`.
11. **Re-derive drift arms (§1.43, §2 step 5).** `SubjectDrift.case` (`respelled`, `gained_allele`, `moved`, `lost_allele`, …) is not surfaced. `refresh_sidecar` diffs on its own, an open lever (`docs/UPSTREAM_COMPILER.md:175`).
12. **`clinvar_gkm_cache` not passed by `enrich_module` (§1.18, §2 step 18).** It may work through `$JUST_DNA_CLINVAR_GKM_CACHE`; unchecked.
13. **Small stale counts and keys.** `skills/module-tables/references/studies.md:309` keys as `banana:1:None` (RM361 dropped `:None`). `skills/module-tables/references/LAYOUT.md:68` says `ARTIFACT_PARQUETS` is 23 "on this install" (35 installed).
14. **Levers not surfaced (low).** `stats.clin_sig_counts`, `compilation.vrs_version`, `fulltext_status` semantics, `source_release` "empty is never current", `layout.nothing_to_write`, `compiler.subjects.module_subjects`, `spelling.drug_key`/`citation_key`.
15. **The consumer guide predates 0.8's join changes (§1.19, §2 steps 7 and 15).** `skills/module-consumer/GUIDE.md` claims "join to a VCF" but says nothing about the left-aligned (`bcftools norm -m -any`) spelling a filled coordinate now uses, nothing about `vrs_id` as the spelling-independent key, and nothing about a `meta.csv` combination replacing its members' findings within its sex/drug scope. Weak: the reader is -lite, but this is the guide an author reads to know how their module will be read.

## Heading index

- `Integrating 0.8 — what changed against the 0.7 surfaces` — rows "Title / status", "Pin the release…", "The release record says what a recompile moves", "toolchain_differs is the normal case…", "What landed after 1007a26d", "Consumer pre-integration was skipped"
- `1. The old-reader break: new warning codes` — rows "§1 'The old-reader break'" and the eleven "§1 code …" rows
- `1.1 A retired code: `quality_floor_inverted`` — rows "§1.1 retired `quality_floor_inverted` (RM57), `RETIRED_WARNING_CODES`"
- `1.2 New manifest fields (no break)` — rows "§1.2 `stats.clin_sig_counts`, `stats.clin_sig_variant_counts` (RM300)"; "§1.2 `compilation.toolchain` (RM342)"; "§1.2 `literature.quotes_checked` (RM256)"; "§1.2 `compilation.vrs_version` (RM304)"; "§1.2 `tier_scale` (manifest, from `module_spec.yaml`) (RM324)"; "§1.2 `meta_selectors` (RM28)"
- `1.2.1 A new authored table and its two parquets (no break)` — rows "§1.2.1 new authored table `meta.csv` (RM28, RM323, RM324, RM327, RM330…"; "§1.2.1 `meta.parquet` / `meta_resolved.parquet`, `replaces`, `withheld…"; "§1.2.1 key `(members_key, trait_efo_id, sex, drug)`; sex/drug scopes"; "§1.2.1 `tradeoff` computed; moves to `MISPLACED_COLUMN_REASONS`"; "§1.2.1 `authoring_reference()` gains `misplaced_columns`"; "§1.2.1 `RESERVED_NAMES_0_4` shrinks to three names"
- `1.2.2 A new authored table: model-organism evidence (no break)` — rows "§1.2.2 new authored table `model_organisms.csv` (RM335), `concordance`…"
- `1.2.3 Three derived tables, three parquets, and RM239's two columns (no break)` — rows "§1.2.3 derived `locus_to_gene.csv` (RM333)"; "§1.2.3 derived `colocalisations.csv`"; "§1.2.3 derived `consequences.csv`, `VALID_IMPACTS`"; "§1.2.3 `gwas_effects` `posterior_probability`, `fine_mapping_method`, …"; "§1.2.3 `VALID_SOURCE_LAYERS` gains `locus_to_gene`, `colocalisation`, …"; "§1.2.3 rsID-and-no-ALT answered; `allele_supplied` / `allele_unstated_…"
- `1.2.4 The computed LD pair: one derived table, one parquet (RM331, no break)` — rows "§1.2.4 derived `ld_pairs.csv` (RM331), `VALID_LD_PAIR_STATUS`, layer `…"
- `1.3 New derived column and client method (no break)` — rows "§1.3 `literature.csv` `fulltext_status` (RM258)"; "§1.3 `fetch_fulltext`, `FulltextUnavailable` (RM258)"; "§1.3 `vrs_spec` read; `MINTER_VRS_VERSION` (RM304)"
- `1.4 A new `release.json` key (no break)` — rows "§1.4 `archive_last_modified` in ClinPGx `release.json` (RM283)"
- `1.5 The pmid/doi pair on every citing table (RM336)` — rows "§1.5 RM336 `pmid` refuses a DOI-only cell (tightening)"; "§1.5 `pmid = NONE` + `doi` names the work"; "§1.5 `doi` column on the binning kinds, `pharm_variants.csv`, `gwas_ef…"; "§1.5 `spec.CitationPair`, `check_citation_pair`, `validate_doi_cell`, …"; "§1.5 RM349 DOI-only citation: Crossref existence, `doi_citations`, `Cr…"
- `1.6 New optional authored columns (no break)` — rows "§1.6 `studies.csv` `sample_size`, `sample_unit`, `n_cases` (RM325)"; "§1.6 `studies.csv` `phenotype_class` (RM326), `RECOMMENDED_PHENOTYPE_C…"; "§1.6 `studies.csv` `ancestry` (RM328), `VALID_SUPERPOPULATIONS`"; "§1.6 `studies.csv` `age_min`, `age_max`, `age_of` (RM329)"; "§1.6 `studies.csv` `stratum`, `stratum_level` (RM330)"; "§1.6 `studies.csv` `proxy_rsid` (RM331)"; "§1.6 `studies.parquet` `proxy_loci` (compiler-filled)"; "§1.6 `studies.csv` `effect_unit` (RM332)"; "§1.6 `weights.parquet` `effect_unit`, `eur_only_evidence`, `outcome_*`…"; "§1.6 `diplotypes.csv` `negatives`, `category` (RM322)"
- `1.7 A new refusal: HLA allele names on `allele_function.csv`` — rows "§1.7 RM334 HLA allele grammar on `allele_function.csv`"
- `1.8 The CPIC drafter's output (no break)` — rows "§1.8 RM253 CPIC drafter spells `DEL`/`INS`/`UNIT(n)`; `sequences` argu…"; "§1.8 CPIC client warnings: "not spelled — …""
- `1.9 The reference-snapshot contract moves into `just-dna-format` (RM303)` — rows "§1.9 RM303 `just_dna_format.snapshot`, `SnapshotRelease`, `read_releas…"; "§1.9 release.json canonical keys; `CacheLane.release_label`; RM369 wri…"
- `1.10 A behaviour narrowing: what a `*.log` ships (no new code)` — rows "§1.10 RM348: a symlinked or oversize `*.log` stays behind; `LOG_MAX_BY…"
- `1.11 A new release-change kind: `toolchain` (an old-reader break)` — rows "§1.11 RM352 release-change kind `toolchain`, `RecompileAnswer.toolchai…"
- `1.12 Which alleles `star_allele_undefined` reports (no new code)` — rows "§1.12 RM351 `star_allele_undefined` keyed on `(gene, allele)`"
- `1.13 Every verification record names its witness (RM292) — an old-reader break` — rows "§1.13 RM292 `VerificationRecord` gains `checked_source`, `witness_sour…"
- `1.14 A new cache lane, `clinvar_gkm` (RM305, no break)` — rows "§1.14 RM305 cache lane `clinvar_gkm`; `PROBE_SOURCES`; `TERMS_BY_SOURC…"
- `1.15 Which study rows `study_variant_orphan` reports (RM28, no new code)` — rows "§1.15 RM28/RM362 `study_variant_orphan` reads every locus table; runs …"
- `1.16 Two genes' allele on one variant are two `haplotypes.csv` rows (RM356, no new warning code)` — rows "§1.16 RM356 two genes' allele on one variant are two `haplotypes.csv` …"; "§1.16 `hints.TableKey.distinct_when_stated` / `describe_table(...)["ke…"; "§1.16 `draft.append_rows`, `hints.inspect_rows` use `same_row`"
- `1.17 Under `strict`, an escalated finding is in `errors` only (RM359, no new code)` — rows "§1.17 RM359 under strict an escalated finding is in `errors` only"
- `1.18 A placement is compared with a second authority, and two new `resolution.csv` columns (RM267) — an old-reader break` — rows "§1.18 RM267 placement compared with a second authority; withhold on di…"; "§1.18 `resolution.csv` `placement_witness`, `placement_verdict`"; "§1.18 `VALID_VERIFICATION_CHECKS` gains `placement_agreement`"; "§1.18 `enrich(clinvar_gkm_cache=)`, `--clinvar-gkm-cache`"; "§1.18 Ensembl REST witness; `EnsemblResolver.resolve_rsid_rest`, `Rest…"; "§1.18 GraphQL endpoint removed; `source` is always `ensembl-rest`"; "§1.18 "What to do": `--rederive`, record the spelling in `overrides.cs…"
- `1.19 An indel's spelling-independent id on every variant parquet, and a filled coordinate written left-aligned (RM270) — an old-reader break` — rows "§1.19 RM270 `vrs_id`/`vrs_spec` on every variant parquet; a filled coo…"; "§1.19 `resolution.csv` `left_aligned`; fills written left-aligned"; "§1.19 `EnrichmentResult.spelling`, `SpellingCheck`, `SubjectDrift.resp…"; "§1.19 `reference_examples/shox_par1` re-derived"
- `1.20 `DERIVED_PRODUCERS` names every check its passes write (RM365, no break)` — rows "§1.20 RM365 `DERIVED_PRODUCERS[...].checks` complete"
- `1.21 Paired columns are refused half-stated (RM366, one new code)` — rows "§1.21 RM366 paired columns refused half-stated; one message shape"
- `1.22 One value, one comparison: gene, drug, DOI, PMID and contig (RM363)` — rows "§1.22 RM363 `spelling.gene_key`/`drug_key`/`doi_key`, `ChromCell`, `sp…"; "§1.22 `chrom` stored bare on positional parquets"; "§1.22 `meta_resolved` matches across case; `stats.genes` by `gene_key`…"; "§1.22 duplicate-row refusal folds case on `meta.csv`/`model_organisms.…"
- `1.23 `validate` and `compile` reach one verdict; `--no-resolve` reads no table (RM367, no new code)` — rows "§1.23 RM367 `validate_spec` reaches the compile's verdict; `--resolve/…"; "§1.23 a refused compile creates no output dir"; "§1.23 `close_module` runs the same pre-flight"
- `1.24 A pass that answered nothing leaves no table (RM370, no new warning code)` — rows "§1.24 RM370 a pass that answered nothing leaves no table"; "§1.24 `layout.nothing_to_write`"
- `1.25 The orphan checks read every table that names a gene or a locus (RM362, no new code)` — rows "§1.25 RM362 orphan checks read every gene- or locus-bearing table; `co…"
- `1.26 A failed or retired request is never recorded as an answer (RM361) — an old-reader break` — rows "§1.26 RM361 `retired` in `VALID_VERIFICATION_SKIPS` / `VALID_FULLTEXT_…"; "§1.26 `coordinate_key` drops `:None`"; "§1.26 `quotes_found` null when the regex could not run; `fulltext_stat…"
- `1.27 The publisher's refusal family, and what a publish sends (RM368, no break)` — rows "§1.27 RM368 publisher refusal family (`PublishRefused`), `UploadPlan.s…"
- `1.28 `reverse` gives back what the compile carried, and the positional parquets carry `resolution_loci` (RM364, no break)` — rows "§1.28 RM364 `reverse` copies provenance and logs; `resolution_loci` on…"
- `1.29 The Ensembl snapshot moved repos, and resolutions move as data (RM372, no new code)` — rows "§1.29 RM372 Ensembl snapshot moved to `ensembl_variations_split`; reso…"
- `1.30 One rsID, one placement set in `resolution.csv` (RM374, one new code)` — rows "§1.30 RM374 `rsid_placements_disagree`; strict refuses; new third read…"
- `1.31 Two spellings of one event: the enricher judges, the compiler trusts (RM375, no new code)` — rows "§1.31 RM375 `authored_event`, `judged_coordinate`; compiler trusts a `…"; "§1.31 `SubjectDrift.respelled` is `bool \"
- `1.32 Every resolution row names the release that answered it; licence rows are labelled by the table (RM373, no new code)` — rows "§1.32 RM373 `resolution.csv` `source_release`"; "§1.32 licence `dataset` on derived layers relabelled each run; `clinva…"; "§1.32 `rsid_coordinate_agreement.release` null when the table mixes re…"
- `1.33 The concordance record's authorities have licence rows (RM379, no new code)` — rows "§1.33 RM379 `clin_sig_authority_call` layer (14 layers)"
- `1.34 `reverse` gives back every `resolution.csv` column a parquet carries (RM380, no new code)` — rows "§1.34 RM380 `reverse` gives back every resolution column; struct by na…"
- `1.35 A filled multi-ALT site is written ALT by ALT, offline too (RM381, no new code)` — rows "§1.35 RM381 a multi-ALT fill is written ALT by ALT"
- `1.36 A rejected resolution answer asks the next link, and is never a `not_found` row (RM382, no new code)` — rows "§1.36 RM382 a rejected answer leaves no row, never `not_found`; `allel…"
- `1.37 A re-derivation retires a licence row no resolution row names (RM383, no new code)` — rows "§1.37 RM383 re-derive retires an unnamed licence row; `answered_every_…"
- `1.38 RM374's placement check reads the source's whole answer, recorded beside the narrowed one (RM387, no new code)` — rows "§1.38 RM387 `resolution.csv` `source_loci`"
- `1.39 Every pulled lane's repository has a public name (RM384, no break)` — rows "§1.39 RM384 `SNAPSHOT_REPO_IDS`"
- `1.40 A publish is pinned to the revision it read, and a snapshot to the bytes it hashed (RM386, no break)` — rows "§1.40 RM386 publish pinned to revision"
- `1.41 The commands the user guides run do what the guides say (RM395, no break)` — rows "§1.41 RM395 `keygen --out` creates parent; `draft-repeats` reads the p…"
- `1.42 A re-derivation with no position→rsID map keeps the recorded back-fill (RM393, no new code)` — rows "§1.42 RM393 re-derive keeps a recorded back-fill"
- `1.43 The re-derivation's report names what happened, and the remedy that case needs (RM394, no new code)` — rows "§1.43 RM394 `SubjectDrift.case`, `DRIFT_CASES`, carry/currency warning…"
- `1.44 Public names the reference docs document and the sections above do not name (no break)` — rows "§1.44 `just_dna_format.base` `Companion`, `PairedFields`"; "§1.44 `consequences.ConsequenceRow`; `locus_genes.*Row`; `ld_pairs.LdP…"; "§1.44 `integrity.*_signature` (4)"; "§1.44 `manifest.TOOLCHAIN_DIFFERS`, `toolchains_differ`"; "§1.44 `meta.*` (`META_MEMBER_TABLES`, `MetaRow`, `parse_members`, …)"; "§1.44 `model_organisms.ModelOrganismRow`, `VALID_MODEL_ORGANISM_CONCOR…"; "§1.44 `overrides.VINDICATING_OVERLAY_TABLES`"; "§1.44 `pgx.HLA_ALLELE_PATTERN`; `snapshot.clinvar_release_label`; `spe…"; "§1.44 compiler names (`load_authored_table`, `discover_logs`, `build_m…"; "§1.44 enricher names (`ld_pairs.*`, `opentargets.*`, `download.ensure_…"
- `2. What to change` — a container heading; its items are the rows under it ("§2 Upgrade 1–6", "§2 Surface 1–25")
- `Upgrade order` — rows "§2 Upgrade 1" to "§2 Upgrade 6"
- `Changes, by surface` — rows "§2 Surface 1" to "§2 Surface 25"
- `3. Per-consumer check / change lists` — a container heading; its items are the rows under it (the "§3 …" rows)
- `just-dna-registry (spec storage, catalog, serving; formerly just-dna-marketplace)` — row "§3 just-dna-registry block" (no: registry's)
- `just-dna-lite (reference consumer, the annotating engine)` — row "§3 just-dna-lite block" (no: -lite's)
- `just-dna-pipelines (compiler / discovery; inside just-dna-lite)` — row "§3 just-dna-pipelines block" (no: pipelines')
- `just-dna-agents (MCP surface)` — rows "§3 just-dna-agents 1", "2", "3"
- `just-module-creator (the MCP authoring plugin)` — rows "§3 just-module-creator 1", "2"
- `longevity-loci (a module author: the longevitymap v2 re-curation)` — row "§3 longevity-loci 1–3"
- `4. Known issues` — rows "§4 …" (RM385, RM376, RM388/RM390, RM400, RM417, RM410/RM420, RM445, RM449/RM453, RM448, RM422, RM423, RM428, RM438, RM436, RM432, RM386)

## Calls (the lead, 2026-12-21)

The finder's table above locates evidence; these are the lead's calls on its possible gaps. Each owed row is built under RM163 in `docs/ROADMAP.md`, which names this ledger as its list; a row turns `carried` with the commit that carries it.

- gap 1 (`pmid=NONE` + `doi` (§1.5) contradicted in the studies dossier.) — carried: ac9bc1b (`studies.md` gotcha 2 measured on 0.12.1: `NONE` + `doi`, a DOI in `pmid` refused; the parked line removed; `find-evidence` routes a preprint there)
- gap 2 (Verification witness fields (§1.13, §2 step 10).) — carried: 2a90dfd (`verification.md`: `checked_source`, `witness_source`, `independence`; `module-publish`: a self-consistent green is unchecked)
- gap 3 (Open Targets and LD passes have no local tool (§1.2.3, §1.2.4, §1.14).) — carried: be94871 (`refresh_sidecar` rosters the three Open Targets tables and `ld_pairs.csv`, `tests/test_refresh.py` runs the real pass; `cli_map` maps both commands and writes why `clinvar-gkm lookup` stays out; the four dossiers' *Running it*)
- gap 4 (Stale resolution teaching (§1.18, §1.36, §2 step 14).) — carried: 877689b (`resolution.md`: no GraphQL leg, the seven provenance columns, RM382's fourth missing-row cause, banner re-dated; CLAUDE.md's GraphQL line)
- gap 5 (Stale CPIC roadworks (§1.8).) — carried: e657588 (`allele_function.md` re-measured on enricher 0.12.0 offline: DPYD 84 and RYR1 347 rows draft; G6PD still drafts none, with its guard)
- gap 6 (New `studies.csv` columns untaught (§1.6).) — carried: 01b9c1e (`studies.md`: the 0.8 columns, their refusals measured on 0.12.1; `diplotypes.md`: `negatives`, `category`)
- gap 7 (What a missing sidecar means is untaught (§1.24).) — carried: b695534 (`module-status`: an absent sidecar is unknown since 0.8; the record says whether the pass ran)
- gap 8 (Licensing dossier pre-0.8 (§1.2.3, §1.32, §1.33, §1.37).) — carried: 18f5280 (`licensing.md` gotcha 0: the layers asked of `VALID_SOURCE_LAYERS`, RM373's relabelling, RM379, RM383)
- gap 9 (`meta.csv` / `model_organisms.csv` thinly routed.) — carried: f549acd, f2c52c0 (`module-curate` routes to combinations, tiers and model organisms; `module_spec.md` names `tier_scale`)
- gap 10 (Haplotype key widened (§1.16).) — carried: f549acd (`haplotypes.md`: `gene` under `distinct_when_stated`, RM356)
- gap 11 (Re-derive drift arms (§1.43, §2 step 5).) — not ours, decided against for now: `refresh_sidecar` deletes and re-derives (to guard `source=manual` rows behind a verified capture) and never runs `--rederive`, so upstream's `SubjectDrift` labels are never computed on our path; our own diff classifies added, withdrawn and changed rows. Revisit if refresh moves onto `--rederive` (`docs/UPSTREAM_COMPILER.md`'s lever row)
- gap 12 (`clinvar_gkm_cache` not passed by `enrich_module` (§1.18, §2 step 18).) — not ours: verified on enricher 0.12.0 that `enrich` with no `clinvar_gkm_cache` resolves the lane itself (`locations.resolve_clinvar_gkm_reference`: `$JUST_DNA_CLINVAR_GKM_CACHE`, else the default lane dir), as for every other lane `enrich_module` leaves unpinned
- gap 13 (Small stale counts and keys.) — carried: eb6838d (`studies.md` key `banana:1` measured; `LAYOUT.md` count dated and asked of the constant)
- gap 14 (Levers not surfaced (low).) — carried in part, the rest not ours: `fulltext_status` (`literature.md`, 2f21773) and `source_release`'s empty-is-never-current (`resolution.md`, 877689b) are taught; `stats.clin_sig_counts` already reaches `CompileReport.stats` verbatim. `layout.nothing_to_write`, `compiler.subjects.module_subjects` and `spelling.drug_key`/`citation_key` are library functions an author never calls, and `compilation.vrs_version` is read by consumers, not authors
- gap 15 (The consumer guide predates 0.8's join changes (§1.19, §2 steps 7 and 15).) — carried: d2a4064 (`module-consumer`: left-aligned fills and `bcftools norm`, `vrs_id` as the join key, a `meta.csv` combination that replaces)
