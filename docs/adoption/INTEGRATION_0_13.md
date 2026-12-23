# Integration ledger: just-dna 0.13

Read at: `v0.13.0`

Source: `git -C /sources/just-dna-format show v0.13.0:docs/INTEGRATION_0_13.md` (409 lines), titled "Integrating 0.13 —
what changed against the 0.12 surfaces". Lock on branch `adopt-0.13`: format, compiler and enricher 0.13.0
(pyproject.toml:83, :84, :97; uv.lock:973, :988, :1015), registry 0.42.0 (pyproject.toml:146). Installed facts were read
from `.venv/lib/python3.14/site-packages/`, never the sibling checkout: the enricher's `derivation_records.py:226`
declares `"0.13.0": ()` (no table re-derives under 0.13.0), format's `release_records.py:2194` holds the compile record
for RM545, RM604, RM560, RM593 and RM605, `gwas.py:222` carries `GwasResult.unanswered`, and the registry's
`RECOGNIZED_SPEC_FILES` holds `draft_rows.csv` (checked in process). `pyright` on this branch reported 46 errors
(26 in `src/`, 20 in `tests/`), most of them `reportPrivateImportUsage` on names upstream now types as unexported
(RM544, see its row); RM183 brought it to 0. Line numbers below are at the working tree of `adopt-0.13` on 2026-12-23.

States: carried (where it lives), not ours (whose, why), or owed with an RM to be filed.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| Title: "Integrating 0.13 — what changed against the 0.12 surfaces" | yes | docs/CHANGELOG.md:8-20 (the `[Unreleased]` 0.13 lines) | carried: this ledger is the account |
| Preamble: "reopened ... after the 0.12.0 re-cut (D22)" | no | n/a | not ours: upstream release process. Our `D22` hits (src/just_module_creator/tools/registry.py:204, tests/test_registry_targets.py:696) are our own unrelated id |
| Preamble: "It runs the consumers' preview (D25)" | no | n/a | not ours: upstream's decision to preview a fix minor; we consumed the preview on throwaway branches (commits 568963fa, 675d8e98) |
| "1. The surface delta" | yes | rows below | carried, item by item |
| "Old-reader breaks" (raise format first) | yes | pyproject.toml:84 (`just-dna-format>=0.13.0,<0.14`) | carried: floor raised with compiler and enricher |
| Old-reader: `haplotype_site_without_ref` (RM593) | yes | skills/module-101/references/SYMPTOMS.md:384; tests/test_pipeline.py:415 (`test_a_haplotype_site_with_no_reference_base_is_named_by_its_code`), :447 | carried |
| Old-reader: `RowOutcome.status` `repeated_in_batch` (RM562) | yes | src/just_module_creator/tools/passes.py:797; src/just_module_creator/models.py:2702; tests/test_passes.py:200 (`test_a_key_this_draft_repeated_is_counted_apart_from_one_the_spec_held`) | carried: counted apart from `already_present` |
| Old-reader: `VerificationRecord.drafted_copies` (RM560) | yes | src/just_module_creator/tools/comparison.py:684-685; src/just_module_creator/models.py:3787, :3793; tests/test_compare.py:389 | carried: shown beside counts, outside the verdict |
| Old-reader: `citation_not_open_access` (RM634) | yes | skills/module-101/references/SYMPTOMS.md:855; src/just_module_creator/quotes.py:144, :161 | carried |
| Old-reader: `symbolic_deletion_spellable` (RM601) | yes | skills/module-101/references/SYMPTOMS.md:114 | carried as a symptom entry. The enricher only logs it; no result field carries it, so no tool of ours can surface it. Filed upstream by our liaison (2026-12-23) |
| Old-reader: `study_effect_units_disagree` (RM605) | yes | skills/module-101/references/SYMPTOMS.md:393 | carried |
| "New members of sets that only the enricher holds" | yes | rows below | carried |
| `VariantImpactResult.unanswered` reason `unplaced` (RM630) | yes | src/just_module_creator/tools/checks.py:614-617, :668; tests/test_checks.py:1459 (`test_variant_impact_says_an_rsid_only_row_it_never_looked_up_is_unplaced`); skills/module-check/GUIDE.md:141 | carried: our `absent_rsid_only` removed (docs/CHANGELOG.md:19) |
| `PRS_SUPPLEMENT_GROUP_KINDS` members `drafted`, `stub`, `refused`, `dropped`, `note` | yes | src/just_module_creator/tools/passes.py:2926-2929 (reads `result.group_kinds`) | carried: kinds read from upstream, no hand-held names |
| "Corrected derivations" | yes | rows below | partly: see RM601 |
| RM562 corrected derivation: CIViC folds evidence; re-drafting in place leaves matched rows | yes | src/just_module_creator/tools/passes.py:797 (counts only) | carried: drafters are upstream's; our wrappers pass the rows through and never rewrite matched rows. No skill line names the fold; nothing reads `folded_variants`/`folded_studies` from the local CIViC drafter (the registry route reads them, docs/CHANGELOG.md:14) |
| "RM545 part 1" `content_signature` hashes the DOI and CURIE key form | yes (we compare signatures) | NONE FOUND for `doi_key`/`key_curie`; skills/module-diff/GUIDE.md:29, :44 explain `content_signature` | carried by reading upstream's signature, never recomputing it. A module may read as changed on recompile with no authored edit; module-diff does not name this cause. Unsure whether it needs a line |
| "RM601, coordinate-only haplotypes": run `enrich --rederive`, `resolution.csv` gains ALTs | yes | src/just_module_creator/audit.py:1033 (`needs_rederive`), :992 (`derivations_changed_since`); src/just_module_creator/tools/passes.py:1605 (`_checks_awaiting_a_rederive`) | not ours: upstream's record. Read from this section of the note, not from the record: installed `derivation_records.py:226` has `"0.13.0": ()`, so `needs_rederive("0.12.3","0.13.0","resolution.csv")` is False with no unknown releases (checked), and `audit_module(enriched_with=0.12.x)` reports `resolution.csv` clear where the note says re-derive. Fixed upstream for 0.13.1; our signal follows the record and needs no change. `_checks_awaiting_a_rederive` only scans `verification.json` for skipped records naming `--rederive` and does not see RM601 |
| "RM605, study effect units": `weights.parquet.effect_unit` filled | no (consumer of parquet) | skills/module-101/references/SYMPTOMS.md:393 | not ours: just-dna-lite reads `weights.parquet`; the warning is carried |
| RM639 (`study_effect_units_disagree` twice on the deprecated `ensembl_cache` path) | no | src/just_module_creator/tools/_shared.py:124, :135 (`compile_pinned` passes `ensembl_cache=None`) | not ours: our only compile never takes that path |
| "Built surfaces a consumer calls" | yes | rows below | carried item by item |
| RM646: catch the client's own error, not `TypeError`/`AttributeError` | yes | src/just_module_creator/tools/refresh.py:554 (`LdError`), :609 (`GwasError`); tests/test_old_assembly.py:211 | carried: no catch of ours around an upstream client relies on `TypeError`/`AttributeError`. The catches that exist (src/just_module_creator/tools/research.py:896, src/just_module_creator/expression.py:155, src/just_module_creator/discovery.py:1450) read registry rows, sidecar rows or our own `parse_bioc`. `ClinVarGkmError`, `UnexpectedJsonShape`: NONE FOUND, no wrapped call of ours names them |
| RM638 (test-only, no-integration comment) | no | n/a | not ours: upstream test change |
| RM544 slice 3: strict mypy; public `placed_withdrawals`, `TABLE_KINDS`, `bin_groups` ...; `_TABLE_KINDS` alias kept | yes | skills/module-tables/references/allele_function.md:43, :48; skills/module-tables/references/pharm_variants.md:44 (dossiers name `compiler._TABLE_KINDS`) | carried for code (no import of `_TABLE_KINDS`). The dossiers still name the private alias; `TABLE_KINDS` is the public name. Prose only, alias kept until the next major |
| RM544 slice 2: format strict; `Vocabulary`, `AuthoringReference` typed dicts | yes | src/just_module_creator/bench.py `_column_census(vocabulary: Vocabulary | None)`; src/just_module_creator/tools/authoring.py `_spec_blocks(described: Mapping[str, object])`; src/just_module_creator/discovery.py `record: EuropePmcRecord | None` | carried (RM183): `uv run pyright` reports 0 errors |
| RM544 slice 1: all three ship `py.typed`; `HintReport` by keyword | yes | `HintReport(`: NONE FOUND (we build only the registry's `VariantHintReport`, tests/test_routing.py:1175); every name pyright called private is imported from the module that defines it (`read_verification` from `just_dna_format.verification`, `AtlasUnavailable`/`connect` from `just_dna_enricher.atlas_client`, `PanelProvenance` from `just_dna_format.manifest`, `RsidStatus`/`TraitStatus` from `just_dna_enricher.identifiers`, ...); none needed a private name | carried (RM183): `uv run pyright` reports 0 errors |
| RM562 built surface: `DraftReport.repeated_in_batch`, `RowOutcome.covered`, CIViC `folded_*` | yes | src/just_module_creator/tools/passes.py:768 (`_tables`), :797; src/just_module_creator/tools/proxy.py:1055-1058 | carried for `repeated_in_batch`; `RowOutcome.covered` and the local CIViC `folded_*` counts NONE FOUND (not projected) |
| RM560 built surface: local `draft_rows.csv` (`DraftRow`), `drafted_copies` | yes | skills/module-tables/references/LAYOUT.md ("`draft_rows.csv` stays behind"); `drafted_copies` carried (rows above) | carried (8bdb67b9): the guide says the drafter writes it into the spec directory, an upload carries it, no artifact or download does, so the author keeps a copy; nothing of ours reads `DraftRow`, since the check that uses it is upstream's |
| RM561 repair 3: `LaneStatus.built_at`, `builder_version` | partly | src/just_module_creator/provisioning.py:252; src/just_module_creator/routing.py:150 (read named fields only); `built_at`: NONE FOUND in src | carried: nothing breaks (we never serialise the dataclass whole). Not surfaced by `verify_caches`/`provision_caches`; unsure whether parity wants it |
| RM606 minor half: `GwasResult.unanswered` | yes | src/just_module_creator/models.py (`GwasReport.unanswered`); src/just_module_creator/tools/passes.py (`enrich_gwas_effects`); tests/test_passes.py::test_an_rsid_the_catalog_never_answered_is_unchecked_not_missing | carried (bc48a1f4): listed in `unanswered` with a warning, unchecked not absent; red on HEAD |
| RM604: `studies.parquet.variant_loci`; `artifact.digest` moves on every module with studies | partly | `variant_loci`: NONE FOUND; src/just_module_creator/tools/advanced.py:159 (`reverse_module` wraps upstream's reverse) | not ours: a parquet column -lite reads. Reverse gains it through upstream. A `compare_to_published` on a recompile shows digest moved, signature same, which CLAUDE.md §11 already explains |
| RM593 built surface: `haplotype_site_without_ref` in `warnings_summary` | yes | tests/test_pipeline.py:415, :447 | carried |
| RM601 built surface: enricher warning `symbolic_deletion_spellable` | yes | skills/module-101/references/SYMPTOMS.md:114 | carried as symptom; log-only upstream (filed by our liaison) |
| RM610 (S224): `enrich_expression(plan_only=True)`, `ExpressionResult.planned`, `estimated_*` | yes | src/just_module_creator/tools/passes.py:3436, :3449; tests/test_passes.py:3387 (`test_an_interval_dry_run_prices_and_asks_nothing`) | carried (commit 40c47983). We read `interval`, `skipped`, `estimated_snvs`, `estimated_seconds`, not `planned`; unsure whether a plan that is not skipped and has no interval needs `planned` |
| RM616 minor half (S229): `enrich_gwas(client=GwasClient)` | yes | tests/test_passes.py:956-984 (`FakeGwasClient`: `release`, `association_pages`, `follow`, `study_ancestries_url`, `size_refusals`, `close`) | carried: our only stand-in is the test fake, all six members. Optional `page_requests` not offered |
| RM616: `LdClient.endpoint`/`release()`, `AtlasClient.iter_interval` | no | src/just_module_creator/tools/refresh.py:393 (`enrich_ld_pairs` with no client); tests/test_passes.py:3633 (upstream's own `AtlasClient`) | not ours: we inject no LD or expression client in product code |
| RM613 (S227): `EnrichmentResult.own_verification_records` | no | NONE FOUND | not ours: just-dna-registry's (host telling its own records from an upload's) |
| RM611 (S225): `SupplementDraftResult.report` for `model_terms.csv` | yes | src/just_module_creator/tools/passes.py:2994 (`tables=_tables(result, ...)`), tests/test_passes.py:3830 (`test_draft_from_supplement_withholds_only_what_it_did_not_write`) | carried. Our code comment and docs/CHANGELOG.md:12 label this RM615 (S228); the note pairs `report` with RM611 (S225) |
| RM615 (S228): `SupplementDraftResult.group_kinds` | yes | src/just_module_creator/tools/passes.py:2926-2929 | carried. Our comment says RM611 (S225); the note pairs `group_kinds` with RM615 (S228) |
| RM612 minor half (S226): `caches.verify_lanes` | yes | src/just_module_creator/tools/caches.py:21, :37, :47; tests/test_verify_caches.py:43 | carried (commit 853ffdf0) |
| RM624 (S237): ClinVar, MITOMAP, PubMind write `direction` and `stat_significance=unknown` beside a definite `state`; CIViC too | yes | skills/module-tables/references/variants.md (drafter line, "Since 0.13 (RM624)"); skills/module-curate/GUIDE.md (the `direction` cell) | carried (8bdb67b9): the dossier says which drafters write `direction` and `stat_significance=unknown`; module-curate says a drafted `direction` is the call's sign, kept only if the author's model agrees |
| RM640 and RM641: `pathogenic`/`benign` mirror the row's `clin_sig`, not ClinVar's | yes | skills/module-tables/references/variants.md:210-213 | carried (6231322d), checked live on HFE: 15 PubMind rows `pathogenic=true`, `clinvar` blank |
| RM634 (S246): match `citation_not_open_access` on `CodedWarning.code` | yes | src/just_module_creator/quotes.py:141-161; src/just_module_creator/tools/_shared.py:241; tests/test_write_quote.py:232, :261 | carried (9f5f36d8): `LintFinding.code` carries upstream's code |
| "2. What to change" | yes | rows below | carried except the owed rows |
| "Upgrade order" step 1: format first | yes | pyproject.toml:84 | carried |
| Upgrade order step 2: compiler and enricher `>=0.13.0` | yes | pyproject.toml:83, :97 | carried |
| Upgrade order step 3: `uv lock` committed with the floors | yes | uv.lock:973, :988, :1015 | carried |
| Upgrade order step 4: ask `needs_recompile` and `needs_rederive` | yes | src/just_module_creator/audit.py:1033 (`needs_rederive`); skills/module-revise/SKILL.md:156-168 (`needs_recompile`); skills/module-refresh/GUIDE.md:127 | carried; RM601 is missed by the 0.13.0 record (see its row) |
| Upgrade order step 5: strict type checker meets new findings (`py.typed`) | yes | pyright: 0 errors (was 46 before RM183) | carried (RM183) |
| "Changes, by surface" 1: match a finding by its code (RM634) | yes | src/just_module_creator/quotes.py:161 | carried |
| Changes 2: catch the client's own error (RM646) | yes | see RM646 row | carried: nothing of ours catches the bare types around a client |
| Changes 3: build `HintReport` by keyword (RM544) | no | `HintReport(`: NONE FOUND | not ours: we never construct it |
| Changes 4: inject a `GwasClient`-shaped client (RM616); `iter_interval` optional | yes | tests/test_passes.py:956 | carried |
| Changes 5: read `clinvar` for membership, flags mirror `clin_sig` (RM640, RM641) | yes | skills/module-tables/references/variants.md:210-213 | carried |
| Changes 6: result dataclasses read whole gain keys | yes | src/just_module_creator/routing.py:546 (`asdict` only on `RemoteRoute`); src/just_module_creator/tools/passes.py:3635 (`asdict` on nearby genes) | carried: none of `GwasResult`, `ExpressionResult`, `EnrichmentResult`, `SupplementDraftResult`, `LaneStatus` is serialised whole |
| Changes 7: handle `unplaced` (RM630) | yes | src/just_module_creator/tools/checks.py:617, :668 | carried |
| "3. Per-consumer check / change lists" (D24 holds 0.13 until consumers integrate 0.12.0) | partly | rows below | D24 is upstream's release gate: not ours |
| "just-dna-registry (spec storage, catalog, serving)" items 1-5 (format floor, `own_verification_records` RM613, drafted direction and `needs_upgrade` RM624, RM640, `content_signature` RM545, `_TABLE_KINDS` RM544) | no | n/a | not ours: just-dna-registry's. Registry 0.42 is in our lock (pyproject.toml:146) |
| "just-dna-lite (reference consumer, the annotating engine)" items 1-4 (floors, release questions, `variant_loci` RM604, `effect_unit` RM605) | no | n/a | not ours: just-dna-lite's |
| "just-dna-pipelines (inside just-dna-lite)" items 1-2 (`alphagenome expression --plan` RM610, client errors RM646) | no | n/a | not ours: just-dna-pipelines' |
| "just-module-creator (the MCP authoring plugin)": built for RM593 (S221), RM610 (S224), RM611 (S225), RM612 (S226), RM615 (S228), RM616 (S229), RM630 (S242), RM634 (S246) | yes | rows 1-8 below | carried except as noted |
| jmc change 1: match `citation_not_open_access` on the code, Python result of `lookup_citation` (RM634) | yes | src/just_module_creator/quotes.py:144, :161; tests/test_write_quote.py:232 | carried |
| jmc change 2: stand-in GWAS client provides the `GwasClient` protocol (RM616) | yes | tests/test_passes.py:956-984 | carried |
| jmc change 3: plan an expression run with `plan_only=True` (RM610) | yes | src/just_module_creator/tools/passes.py:3449 | carried |
| jmc change 4: read `group_kinds` and `report` (RM611, RM615) | yes | src/just_module_creator/tools/passes.py:2926-2929, :2994 | carried (RM ids swapped in our comments, see RM611/RM615 rows) |
| jmc change 5: call `verify_lanes` (RM612) | yes | src/just_module_creator/tools/caches.py:21, :47 | carried |
| jmc check 6: `check_variant_impact` files an rsID-only row nothing places under `unplaced` (RM630) | yes | tests/test_checks.py:1459 | carried |
| jmc check 7: a null-`ref` site named in `haplotype_site_without_ref` (RM593) | yes | tests/test_pipeline.py:415 | carried |
| jmc check 8: `repeated_in_batch` (RM562); fresh PubMind draft carries `pathogenic`/`benign` (RM640) | yes | tests/test_passes.py:200; skills/module-tables/references/variants.md:210-213 | carried: RM640 checked live on HFE (15 rows) |
| "just-dna-curation": built for RM601 (S222) and RM605 (S223); checks 1-2 | no | n/a | not ours: just-dna-curation runs the enricher over its own modules. Our symptom entries for both codes are carried above |
| "4. Known issues" | partly | rows below | upstream's to fix |
| RM637: after reverse, manual coordinate-only placement indistinguishable from RM601's copied ALTs | no | NONE FOUND | not ours: upstream open item |
| RM642: live CPIC carries the whole activity-score map | no | `activity_score`: NONE FOUND in src | not ours: we do not read the field |
| RM643: `placement.locus_key` reads missing `ref`/`alts` as text `None` | no | NONE FOUND | not ours |
| RM647: `dbsnp_history` declares no rsID compare (parts 2, 3 for 0.14); part 1 bare-number fix in 0.13 | no | NONE FOUND | not ours: part 1 is upstream's fix and nothing of ours depended on the old reading |
| RM633: `RsidStatus.live_asked` reads True for a replayed rsID | partly | src/just_module_creator/routing.py:521; src/just_module_creator/dryrun.py:577-580 | not ours: upstream, planned for 0.14. We pass `live_asked` through, so a replayed answer reads as live until then |
| RM651: one malformed gnomAD or E-utilities reply loses the call's answers (first patch after 0.13.0) | no | NONE FOUND | not ours: upstream, first patch |
| "5. What changed since the preview" | yes | rows below | carried |
| RM646 finished (review round 1, K1, C2, C3): every value inside a JSON reply read | yes | see RM646 row | carried: nothing of ours relied on a stringified value |
| RM624, CIViC too (review round 1, C4) | yes | see RM624 row | carried with the RM624 row (8bdb67b9: CIViC's `stat_significance=unknown` named there) |
| No `assert` in shipped code (review round 1, C5) | no | n/a | not ours: upstream internal |
| From `main`: RM647 part 1 and S249's reworded `conclusion_lay`/`conclusion_concise` descriptions | no | skills/module-voice/GUIDE.md:90 (registers named, descriptions not copied) | not ours: we pass `describe_table` text through, no value or check moved |
| Review round 2: no blocker, three classes to the first patch (RM651) | no | n/a | not ours |
