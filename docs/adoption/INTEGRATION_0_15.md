# Integration ledger: just-dna 0.15

Read at: `v0.15.3`

Source: `git -C /sources/just-dna-compiler show v0.15.0:docs/INTEGRATION_0_15.md` (270 lines), titled "Integrating
0.15 — what changed against the 0.14 surfaces". Lock on branch `adopt-0.15`: format, compiler and enricher 0.15.0
(floors `>=0.15.0,<0.16`; all three `>=0.15.2` since 0.48.69), registry 0.45.1, read by
`importlib.metadata` in the worktree's `.venv` (`.venv/lib/python3.14/site-packages/`) on 2026-12-27.
The floors themselves landed in `0cbee744` (released as 0.48.66, not called adopted).

States: carried (where it lives), not ours (whose, why), or owed (what is missing; each names RM187, the roadmap
item that builds the rest of this adoption).

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree | note |
|---|---|---|---|
| Title: "Integrating 0.15 — what changed against the 0.14 surfaces" | yes | this ledger; pyproject.toml floors | carried: this ledger is the account |
| Preamble: branch opened with RM687, RM688; D25; the preview at 11806eca | no | n/a | not ours: upstream's release process. Our own D-series ids are unrelated |
| "1. The surface delta" | yes | rows below | item by item |
| "Old-reader breaks" (upgrade format first) | yes | pyproject.toml (`just-dna-format>=0.15.0,<0.16`, compiler and enricher the same; registry `>=0.45.0`) | carried: floors raised together in `0cbee744` |
| Old-reader: `breed_on_human_module` (RM687) | yes | skills/module-101/references/SYMPTOMS.md (`breed_on_human_module` entry) | carried |
| Old-reader: `sv_extent_describes_nothing` (RM688) | yes | skills/module-101/references/SYMPTOMS.md (`sv_extent_describes_nothing` entry); skills/module-tables/references/sv_extents.md | carried |
| Old-reader: `no_credential` (RM689) | yes | tools/checks.py (`NO_CLIENT_CAUSES`, the client factory); tests/test_checks.py::test_an_online_run_with_no_atlas_key_records_no_credential; skills/module-101/references/SYMPTOMS.md (the `no_credential` / `no_client` / `unreachable` entry under Checks) | carried |
| Old-reader: `resolution_off_primary` (RM707) | yes | skills/module-101/references/SYMPTOMS.md (`resolution_off_primary` entry) | carried: recompile for a new version, `refresh_sidecar(sidecar="resolution")` |
| Old-reader: `no_client` (RM711) | yes | tools/checks.py (`ClientAbsence(skip="no_client")`); skills/module-101/references/SYMPTOMS.md (the skip entry under Checks) | carried |
| Old-reader: `haplotype_multiple_bases` (RM716) | yes | skills/module-101/references/SYMPTOMS.md (`haplotype_multiple_bases` entry) | carried: recompile; keep the rows until consumers read `haplotype_open_positions.csv` |
| `VALID_ERROR_CODES` gains `sv_extent_start_outside_range`, `sv_extent_start_contradicts_variant`, `sv_extent_chrom_contradicts_variant` (RM688) | yes | skills/module-101/references/SYMPTOMS.md (one entry titled by the three codes); skills/module-tables/references/sv_extents.md | carried |
| Compiler result only (RM693): `not_utf8`, `csv_malformed` | yes | skills/module-101/references/SYMPTOMS.md (`not_utf8`, `csv_malformed` entry); `errors_summary` passed through (models.py `ValidationReport.errors_summary`); tests/test_errors_summary.py | carried |
| `sv_extents.SV_CALL_REASONS` (RM688), function result only | no | n/a | not ours: a consumer's matching verdict (just-dna-lite); we read no sample |
| RM687/RM688 surface: `StudyRow.breed`, `sv_extents.csv`/`.parquet` for a 0.14 reader | yes | rows below | the floors make every reader of ours 0.15 |
| Enricher result only (RM691): `SUMMARY_STATS_UNREAD_REASONS` on `SummaryStatsResult.unread_reasons` | yes | tools/passes.py `enrich_gwas_summary_stats`; models.py `GwasSummaryStatsReport.unread_reasons`; tests/test_gwas_014.py `test_each_unread_study_carries_its_reason` | carried: the report carries upstream's reason word per accession beside `unread`'s sentence, and the warning names each |
| Enricher exception only (RM728): `species_unstated`, `taxon_outside_coverage` in `SPECIES_MISMATCH_CAUSES` | yes | species.py `declined_message` (branches on `cause`); tests/test_species.py::test_an_animal_build_with_no_species_is_asked_for_the_line_not_told_to_skip | carried: an unstated species asks for the `species:` line and a rerun, never "skip this step" |
| "Measured": neither item moves an existing module | yes | n/a | carried: nothing to do; our reference examples are copied from the tag |
| "New authored table: structural-variant extents (RM688)" | yes | tools/authoring.py `_SUBJECTS["sv_extents.csv"]`; skills/module-tables/references/sv_extents.md | carried in `0cbee744`; router reach: see the D4 part 3 row |
| RM688 router reach (D4 part 3) | yes | skills/create-module/SKILL.md (Step 0 row: a structural variant's extent), skills/module-101/GUIDE.md (the structural row), skills/module-tables/GUIDE.md (dossier table) | carried |
| C3: join by non-null `variant_key` and `keys.key_allele` | no | n/a | not ours: a consumer's join (just-dna-lite) |
| "New public names and fields" | yes | rows below | item by item |
| RM721: `CPIC_DEFINITION_TERMS`, `CacheLane.table_terms`, `terms_for_table` | yes | tools/proxy.py (`remote_table_terms` on lane answers); skills/module-tables/references/licensing.md (`cpic_definitions`); tools/passes.py `draft_from_cpic` docstring | carried in `0cbee744` |
| RM714: `rehearse_reference_snapshot(report=)`, `publish_reference_snapshot(report=)` | no | n/a | not ours: an operator's snapshot publish |
| RM700: `SpeciesPlacement.ref_mismatch`, `.ref_unreadable` | yes | skills/module-enrich/GUIDE.md ("since 0.15 (RM700) a species placement withholds a substitution whose `ref` disagrees") | carried: the reason is not in the answer until 0.16 (RM731), said |
| RM711: `ClientAbsence(skip=, detail=)`, `check_variant_impact(client_factory=)` | yes | tools/checks.py (the factory); tests/test_checks.py::test_an_online_run_with_no_atlas_key_records_no_credential, ::test_a_failed_handshake_records_unreachable | carried in `0cbee744` |
| RM693: `compiler.load.spec_csv_reader`, `drafting.draft_digest(error=)` | no | `spec_csv_reader`: NONE FOUND in src | not ours: we read authored CSVs through upstream's loaders, which raise the coded refusal |
| RM682: `pgs.scoring_digest_columns` | no | n/a | not ours: a pin helper for a score consumer; our score tools pass upstream's answer |
| RM680: `catalog_scores.effective_terms`, `EffectiveScore`, `EffectiveTerm`, `term_locus` | no | n/a | not ours: a consumer's replay of a bound score |
| RM687: `StudyRow.breed` | yes | skills/module-tables/references/studies.md (`breed`) | carried: free text, split on `;` or `\|`, never a comma; context, never a filter; a per-breed estimate is its own row; enters the signature only when stated; `breed_on_human_module` |
| RM688: `sv_extents.SvExtentRow` and § 9's four refusals | yes | skills/module-tables/references/sv_extents.md | carried in `0cbee744`; `lint_rows` reads the model |
| RM688: `sv_call_verdict`, `SvCallVerdict`, `StructuralCall`, `sv_call_matches`, `sv_any_call_matches`, `SV_CALL_REASON_ANSWERS`, the thresholds | no | n/a | not ours: a sample-matching verdict; we read no sample |
| RM688: `SV_EXTENTS_CSV`, `SV_EXTENTS_PARQUET`, `ARTIFACT_PARQUETS`, `_INPUT_FILES` | yes | compiler.spec_tables / `RECOGNIZED_SPEC_FILES` read from upstream | carried by the lock: no copied list of ours |
| RM688: `sv_extent_checks.check_sv_extents`, `described_variants`, `sv_extent_frame` | yes | `validate_module`, `compile_module` call upstream's validate/compile | carried by the lock |
| RM691: `unread_reasons`, `SummaryStatsUnavailable` raised on a strict refusal by client errors alone | yes | tools/passes.py `enrich_gwas_summary_stats` (one `SummaryStatsError` arm, `isinstance` inside it; the AST guard in tests/test_passes.py holds) | carried: a strict refusal made of outages alone says the Catalog's side failed and a later run, not strict=false, is the remedy |
| RM691: `enrich_gwas_summary_stats(run_seconds=, study_seconds=, stop=)` | yes | tools/passes.py `enrich_gwas_summary_stats` (`run_seconds`, `study_seconds` tool args at upstream's defaults; `stop` set when the call is cancelled); tests/test_gwas_014.py `test_a_run_limit_reaches_upstream` | carried: cancellation itself not exercised by a test |
| RM686: `EnrichmentResult.subjects` | yes | dryrun.py `ALWAYS_RUN_READ` (registry); models.py `EnrichReport.subjects`, tools/passes.py `enrich_module`; tests/test_passes.py `test_enrich_module_counts_subjects_even_when_it_resolves_none` | carried: `None` kept as not counted |
| RM728: `SpeciesMismatch.cause`, `SPECIES_MISMATCH_CAUSES` | yes | species.py `declined_message` | carried (as the RM728 row above) |
| R2-2: `SpeciesMismatch.advice` | yes | species.py `declined_message` (appends `advice` when upstream gives one) | carried: shown only on a refusal, as upstream asks |
| RM724: `CacheLane.dataset_card`, `dataset_card=` on snapshot publish | no | n/a | not ours: an operator's Hub card |
| RM704: `GwasDraftResult.without_association_flank` | yes | tools/passes.py `draft_from_gwas` (the flank note says the cell is empty and that 0.14 drafts keep the nearest gene; `without_association_flank` counted beside `without_association`) | carried |
| RM675: `overrides.NON_OVERRIDABLE_TABLE_REASONS` | yes | skills/module-tables/references/overrides.md (tables outside the overlay) | carried: names the dict, `clin_sig_authority_calls.csv` → `clin_sig_concordance.csv`, a licence edited in `sources.csv` |
| "Behaviour changes" | yes | rows below | item by item |
| RM747: run `enrich --rederive` once before a strict compile of a module enriched with 0.14.4 | yes | skills/module-101/references/SYMPTOMS.md ("A strict compile refuses a symbolic deletion's spelling on a module enriched with 0.14.4"): `refresh_sidecar(sidecar="resolution")` | carried |
| RM693, B1-b: `content_signature` raises `SpecError` on an unreadable spec | yes | tools/authoring.py `module_signature`, tools/research.py `registry_is_published` (a `ToolError` naming the diagnosis); tests/test_pipeline.py `test_a_spec_that_does_not_load_has_no_signature_and_says_why` | carried |
| C2: `sv_call_verdict` refuses another allele's extent | no | n/a | not ours: consumer verdict |
| RM687 behaviour: `breed_on_human_module` in both modes | yes | see the old-reader row; skills/module-tables/references/studies.md (`breed`) | carried there |
| RM688 behaviour: `duplicate_row_key`, the three start/chrom codes, `sv_extent_describes_nothing` | yes | skills/module-tables/references/sv_extents.md; skills/module-101/references/SYMPTOMS.md | carried in the dossier and SYMPTOMS |
| RM675 behaviour: the refusal names why | yes | see the RM675 row | carried there |
| RM690: `net.stream_to_file` resumes a cut body | no | n/a | not ours: upstream's transport; our `provision_caches` calls it |
| RM699: a non-human module asks again for another build's answers | yes | skills/module-enrich/GUIDE.md (bullet "A `resolution.csv` holding another build's answers is asked again") | carried |
| RM686 behaviour: no subjects reads `fully_resolved: True (nothing needed resolving ...)` | yes | models.py `EnrichReport.fully_resolved` read beside `resolution_subjects` (CLAUDE.md §2) | carried: the flag is never read alone |
| RM697: one error for `species_name` with an invalid `species` | no | n/a | not ours: we write no `species_name` |
| RM701: the species pass drops machine rows for unnamed variants | no | n/a | not ours: upstream's sidecar hygiene; `refresh_sidecar` captures first regardless |
| RM696: a stamp that cannot be ordered reads the species from the assembly | no | species.py states species at scaffold | not ours: our specs state the species |
| RM703: `enrich_clinpgx` warns on a genotype the deletion cannot host | yes | skills/module-check/GUIDE.md ("Since 0.15 (RM703) a genotype the cited ClinPGx deletion cannot host") | carried: the known issue is gone from the guide |
| RM702: `prepare_catalog_terms` refuses a non-human taxon | yes | species.py `declines` wraps every tool | carried: the refusal reaches the agent as a species decline |
| RM710: no resolver exports `.env` any more | yes | userconfig.py `load_env` (`load_dotenv(..., override=False)` exports the cwd `.env` and the user config at start, server.py `_load_env`); `userconfig.origin`'s docstring | carried: a key in a cwd `.env` still reaches upstream through our own load (checked 2026-12-27); the docstring says upstream's export stopped in 0.15 |
| RM719: `${VAR}` interpolation follows `load_dotenv(override=False)` | no | n/a | not ours: we interpolate nothing ourselves |
| RM721 behaviour: CPIC curation CC0, definitions only under non-commercial, `cpic_definitions` row, `pgx --no-pharmvar` | yes | tools/passes.py `draft_from_cpic` docstring; skills/module-tables/references/licensing.md; tools/checks.py `check_pgx` (docstring; a commercial refusal names `pharmvar=false`); tests/test_checks.py::test_a_commercial_use_is_refused_by_both_pgx_checks | carried |
| RM706: an animal build with no `species` raises `SpeciesMismatch(declined=None)` | yes | species.py `declined_message`; tests/test_species.py::test_an_animal_build_with_no_species_is_asked_for_the_line_not_told_to_skip (red on 0.48.66's code) | carried: names the line to add and says to rerun; the advice in 0.48.66 said to skip the step |
| RM715: `model_frequencies` refuses a non-human module | yes | species.py `declines` | carried: reaches the agent as a decline |
| RM692: `lane_compare` declarations for `gwas_catalog` and `gtex_eqtl` | no | n/a | not ours: the remote holder's matching; answers pass through |
| RM689/RM711/RM727 behaviour: `verification.json` records `no_credential`/`no_client`/`unreachable`, never `offline` for a missing key | yes | tools/checks.py; tests/test_checks.py (two tests named above) | carried in `0cbee744` |
| RM698: `field_first_seen` answers 0.14.0 | no | n/a | not ours: model metadata |
| RM704 behaviour: `--include-flank` writes an empty `gene` | yes | skills/module-draft/GUIDE.md ("with an empty `gene` cell since 0.15 (RM704 ...)"); tools/passes.py `draft_from_gwas`; tests/test_gwas_014.py `test_a_flank_stub_says_its_gene_is_only_the_nearest` (the written cell is empty) | carried: earlier drafts' cells named for review |
| RM705: `gtex-eqtl build`, `cache rebuild --source` | no | n/a | not ours: an operator's build |
| R2-1: a 416 / 408 maps to `mismatch` / `unreachable` | yes | the unread reason is upstream's member | carried: the reason reaches the report as `unread_reasons` (the RM691 rows) |
| L1: the rsID index found through `.env`; `cache rebuild --dry-run --publish` | no | n/a | not ours: upstream's lane lookup and an operator command |
| "Corrected derivations" | yes | rows below | item by item |
| RM707: GRCh38 placements off primary contigs dropped from `weights.parquet` | yes | skills/module-101/references/SYMPTOMS.md (`resolution_off_primary` entry: recompile, a new version, `refresh_sidecar(sidecar="resolution")`); `compare_to_published` reads `content_signature` beside `artifact_digest` | carried |
| RM708, RM717, B1-a: `diplotype_ambiguities` compares claims, not conclusion text | yes | skills/module-tables/references/haplotype_open_positions.md (how a group forms, from 0.15) | carried: the compared claims, `phase`/`identical` vs `open`, a recompile refreshes groups and counts |
| RM285: MITOMAP `[VUS*]` maps to `uncertain_significance` | yes | skills/module-draft/GUIDE.md (the `draft_from_mitomap` bullet) | carried: rebuild `mitomap` then `mitomap_miss`, or pull the refreshed snapshot |
| RM695: no `gwas_summary_stats.csv` row for a mirrored indel | yes | skills/module-tables/references/gwas_summary_stats.md ("Since 0.15 (RM695) an indel is matched only in the study's other-then-effect order") | carried: a pre-0.15 table is captured outside the spec directory, deleted and re-run with the same studies (`refresh_sidecar` refuses this table) |
| RM713 (no-integration: printed lists only) | no | n/a | not ours: upstream says no surface moved |
| RM718 (no-integration: same SQL from the key registry) | no | n/a | not ours: no answer moves |
| RM709 (no-integration: canceled) | no | n/a | not ours |
| "0.15.1, the first patch (2026-12-27)" | yes | rows below | item by item |
| 0.15.1: the enricher alone moves; no `RELEASE_RECORDS` entry, no closed member, no reader break | yes | pyproject.toml (the enricher floor `>=0.15.1`; format and compiler stay `>=0.15.0`) | carried |
| 0.15.1: `CpicClient.recommendation_scope`, `CpicSnapshotClient.recommendation_scope` | no | n/a | not ours: the drafter calls it. A snapshot built before the fix answers "no partner gene" for the very rows the fix is about, so no check of ours may key on it |
| 0.15.1 RM754: a CYP2C9-and-HLA-B recommendation drafts no drug row and names the partner gene | yes | tools/passes.py `draft_from_cpic` docstring; skills/module-draft/GUIDE.md; skills/module-101/references/SYMPTOMS.md (the "nothing drafted for 'phenytoin'" entry) | carried: our 0.48.65 hand guard (`_shared.refuse_cpic_withheld_drugs`, `tests/test_cpic_rm754.py`) is removed with it. Measured on this lock: 0 rows for phenytoin and fosphenytoin, live and from either snapshot; celecoxib unchanged |
| 0.15.1 RM754: "a module that already holds phenytoin or fosphenytoin rows keeps them ... delete those rows and re-draft" | yes | authored_checks.py `other_gene_advice_findings`; tools/provenance.py `prune_rows` (`""` under `key_column`); tests/test_f335_withdrawn_rows.py; skills/module-101/references/SYMPTOMS.md, module-refresh, module-curate | carried (our F335): `lint_rows` and `validate_module` warn on advice naming an allele of a gene the row does not carry, and the deletion that sentence needs now keeps the rows naming no drug |
| 0.15.1 RM754: `conflicting CPIC advice`, `no matching activity score` warnings | yes | skills/module-101/references/SYMPTOMS.md (both entries) | carried: the first is what a snapshot built before the fix says for the same cells, so it is not a second defect |
| 0.15.1 RM753: `cpic build`, `cache rebuild --only cpic` and live CPIC drafts work again | yes | skills/module-101/references/SYMPTOMS.md (the failure's entry goes with it) | carried: measured live on this lock, CYP2C9/celecoxib and CYP2D6/tamoxifen draft 6 rows each |
| 0.15.1: the `cpic` snapshot rebuilt and republished, one row per `lookupkey` gene in `gene_count` | yes | `provision_caches`, `registry_caches` | carried: a lane built before the fix withholds those cells rather than writing them |
| 0.15.1: `DERIVATION_RECORDS["0.15.1"]` examined and empty, `needs_rederive` false for every table | yes | n/a | carried: nothing to re-derive |
| "0.15.2, the second patch (2026-12-28)" | yes | rows below | item by item |
| 0.15.2: all three packages move; no closed member, no public name, no reader break | yes | pyproject.toml (floors `>=0.15.2`) | carried |
| 0.15.2 RM758: `derived_row_orphan` for a module whose tables name no variant | yes | skills/module-101/references/SYMPTOMS.md (`derived_row_orphan`) | carried: a warning passed through as upstream words it |
| 0.15.2 RM756, RM760: a rejected or restricted Atlas key records `skipped: no_credential`; a record written before says the check ran | yes | tools/checks.py `NO_CLIENT_CAUSES`; tests/test_checks.py `test_an_online_run_with_no_atlas_key_records_no_credential`; skills/module-101/references/SYMPTOMS.md | carried: the liaison measured a fake key on this lock (`no_credential`, no finding). The `refused` reading stays for a disabled key |
| 0.15.2 RM759: several `faf95` on one allele are legitimate | yes | skills/module-tables/references/frequencies.md | carried |
| 0.15.2 RM752 part 1: structural thresholds measured for every type; duplications match at 0.6 in 0.16 | yes | skills/module-tables/references/sv_extents.md | carried: no verdict moves now |
| 0.15.2: `DERIVATION_RECORDS["0.15.2"]` examined and empty, `needs_rederive` false for every table | yes | n/a | carried: nothing to re-derive |
| "0.15.3, the third patch (2026-12-28)" | yes | rows below | item by item |
| 0.15.3 RM734: a partial draft refuses a row longer than its header, where it dropped the extra cell | yes | uv.lock | carried by the lock: the drafters pass upstream's refusal on. Run on the installed 0.15.3 (2026-12-29): refused dry and real, file unchanged. `SYMPTOMS.md` carries the message |
| 0.15.3 RM733, RM765, RM737: scoring digest errors and cost, `field_first_seen` corrections | no | n/a | not ours: no code here calls them by name |
| 0.15.3 RM735: the `gwas-summary-stats` line reads `N of M` | no | n/a | not ours: a CLI line nothing in src or skills matches |
| 0.15.3 RM736, RM738, RM739: joined `efo_id` match, resumed downloads, CPIC's CC0 tables named | yes | uv.lock | carried by the lock: upstream behaviour, no text of ours names it |
| 0.15.3 RM740: `ClientAbsence` refuses an unknown `skip` | yes | tools/checks.py (the client factory: `no_credential`, `unreachable`, `no_client`) | carried: the words it passes are the published ones |
| 0.15.3 RM749: `~/` in a cache variable is the home directory everywhere | yes | uv.lock | carried by the lock |
| 0.15.3: `DERIVATION_RECORDS["0.15.3"]` examined and empty | yes | n/a | carried: nothing to re-derive |
| "2. Per-consumer check / change lists" | yes | rows below | item by item |
| "Module authors and compiler operators (including just-module-creator)" | yes | rows below | carried unless noted |
| Authors: `breed` separated by `;` or `\|` | yes | see the RM687 row | carried there |
| Authors: a structural row can carry an `sv_extents.csv` row | yes | skills/module-tables/references/sv_extents.md | carried |
| Authors: teach `cpic` commercially usable, `cpic_definitions`, ClinPGx, PharmVar no-sale; re-draft, never edit the row | yes | skills/module-tables/references/licensing.md | carried in `0cbee744` |
| "just-dna-registry (spec storage, catalog, serving)" | no | n/a | not ours: the registry's list; its consequences for us are in REGISTRY_0_45.md |
| "just-dna-lite (the reference consumer)" | no | n/a | not ours: -lite matches samples |
| "3. Known issues" | yes | rows below | item by item |
| Human facts survive a change of species | yes | skills/module-enrich/GUIDE.md (bullet "State `species` before the first enrich": delete what human runs wrote through `refresh_sidecar`, rerun checks, `close_module` again) | carried |
| RM748: `spec_tables` and `content_signature` disagree on a broken spec | yes | compare.py `spec_error`, `authored_tables`; tools/comparison.py `_compare` (an `unknown` per side); tests/test_compare.py `test_a_spec_that_does_not_load_is_compared_unfolded_and_says_so` | carried: rows are still compared (F67: both sides read) but never as folded, and the report says so |
| RM750: `phase`/`identical` warnings overstate a silent pair | yes | skills/module-tables/references/haplotype_open_positions.md | carried: read the group's pairs before calling it a contradiction |
| Residuals: RM688 describes `variants.csv` only; thresholds unmeasured | yes | skills/module-tables/references/sv_extents.md ("the table describes `variants.csv` rows only") | carried |
| "4. What changed since the preview" | yes | rows below | item by item |
| The version: all three 0.15.0 | yes | pyproject.toml | carried |
| Built after the preview: RM711's connect arm, RM714, RM728, RM727, RM724 | yes | rows above | accounted above |
| Review round 1: B1-a, B1-b, C2, C3, species 1 (`advice`), GWAS A (`no_study`, `refused`), L1, L3 | yes | rows above | accounted above |
| Review round 2: R2-1, R2-2, RM747's symbolic half, `--strip-identity` named on validate and compile | yes | rows above | accounted above; `--strip-identity` is a CLI flag of upstream's, our tools never strip identity |
| RM723: CPIC reference examples re-drafted under 0.15's terms | yes | assets/reference_examples/ (all four re-copied from `v0.15.0`; only `cyp2c19_star_alleles` moved), tests/test_checks.py `_name_cpic_release` | carried |
| From `main`: 0.14.2, 0.14.3, 0.14.4 (RM643, RM644, RM681, RM712, RM725, RM726, S280, RM729, RM730, RM732) | no | docs/adoption/INTEGRATION_0_14.md | not ours here: patches of the 0.14 line, accounted with that minor or carried by the lock |
| RM28, RM652, RM666 (cited by the 0.14 note's history) | no | docs/adoption/INTEGRATION_0_14.md | not ours here |
| D25 | no | n/a | not ours: upstream decision |
| S280 | no | n/a | not ours: upstream's GWAS Catalog builder |
