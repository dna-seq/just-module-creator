# Integration ledger: just-dna-registry 0.39

Read at: `d555ff711058dbbb736763abcd1656633e8effe3`

# Ledger: upstream INTEGRATION_0_39.md (just-dna-registry, commit d555ff7) against just-module-creator

Source: `git -C /data/sources/just-dna-registry show d555ff7:docs/INTEGRATION_0_39.md` (430 lines). **The tag
`v0.39.0` lacks the note**: it was committed at `d555ff7` (2026-12-21 17:27 +0100), after the tag (03:52), on
`origin/main`, and no later commit touches it. Re-pin to a tag once one carries it. The liaison was told
(653716345). Checked with `scripts/integration_ledger.py 0.39 --upstream registry`, which counts the registry's
verified gaps (`V<n>`) as ids beside RM/S/D.

Lock (checked by `importlib.metadata` in this project's `.venv`): `just-dna-registry` 0.39.0, format 0.12.1. The 83
`RegistryClient` methods of §7 were diffed against `inspect.getmembers` of the installed client: identical. Call sites
were found by a search for `client.NAME`, `_client(...).NAME` and `client_for(...).NAME` in `src/`, each named by the
tool that encloses it; a name no search found was then searched by its bare name and read before it got a state.

States: **carried** (code, test or skill named), **not ours** (why, or whose), **owed** (an `RMn` in
`docs/ROADMAP.md`). A V gap is the registry's own, in its verified list (`docs/integration-ledger/verified.md` at the
same commit); its row says whether it reaches an answer of ours and through which tool.

## Sections 1 to 6: the delta against 0.38

| item (doc heading or id, quoted short) | state | evidence or reason |
|---|---|---|
| Title: "Integrating registry 0.39 — what changed against 0.38, and what 0.39 exposes" | carried | adopted in 0.48.46 (`docs/CHANGELOG.md`, the 0.12 adoption entry) |
| "1. The one break: the contract handshake" | carried | `pyproject.toml` floors `just-dna-registry>=0.39.0` and `just-dna-format>=0.12.1,<0.13`; a skew shows as `HTTP 409` (CLAUDE.md §11, `registry_health`'s `contract_compatible`) |
| §1 "move to `just-dna-registry>=0.39,<0.40` and `just-dna-format>=0.12.1,<0.13` together" | carried | one release, v0.48.46 (the note says so) |
| RM597 (0.12.0 drops a licence row a placement cites) | carried | the reason the format floor is 0.12.1, in `pyproject.toml`'s comment; the format 0.12 ledger's row |
| RM577, RM578 (keys spelled with `RS`) | carried | same floor; format 0.12 ledger |
| "2. Reading 0.12 output" (thirteen new warning codes, read through the pinned format package) | carried | `skills/module-101/references/SYMPTOMS.md` decodes them, `tests/test_skills.py` holds its codes to live `VALID_WARNING_CODES` members; ledger `INTEGRATION_0_12.md` |
| §2 the catalog sweep republished every module as a PATCH under 0.12.1 | carried | `compare_to_published` compares by `content_signature`, so a sweep's PATCH reads as the same data under another toolchain (CLAUDE.md §11); `module-revise` reads "toolchain differs" as normal |
| "3. Client surface": no signature changed | carried | the suite runs on the installed 0.39.0 client (full suite at v0.48.49) |
| §3 `lane_range` (asked as S37) | carried | `variants_in_region` routes to it with no local `ensembl` lane or `JMC_SNAPSHOT_ROUTE=registry` (RM156, `tools/research.py:825`; tests in `tests/test_region_search.py`) |
| "4. New response fields (additive; a reader that ignores them keeps working)" | carried | per row below; RM157 built them, each test red on HEAD at the time |
| §4 `/check` `rsid_warnings[]`, and `stale_rsids[].fatal` | carried | `dryrun.py:485-506` (`fatal` splits refusing from warning; `rsid_warnings` partitioned), SYMPTOMS' WITHDRAWN entry |
| §4 `/hint/variant[s]` `source`, `rsid_live_asked` | carried | `routing.variant_fields` (its `proxied` branch), `lookup_variant`'s registry route (RM157; run on the polygon 2026-12-22) |
| §4 `/hint/trait` `consider` | carried | `lookup_identifier` reports `consider` (`IdentifierStatus.consider` in `models.py`); our direct OLS4 call reads the same field the hint carries |
| §4 `/hint/old-assembly` `service_error`, `starting_here` | carried | `lookup_old_assembly` (`OldAssemblyRecovery.starting_here` and `.service_error` in `models.py`); asked directly, not through the hint |
| §4 `/caches` lane state `unreadable`, `unreadable_reason` | carried | `provisioning.py:263-322`, `registry_caches` |
| §4 `POST /drafts` `withheld`, `withheld_brackets` | carried | `remote_draft`'s `DraftArchiveReport` (`withheld`, `withheld_brackets` in `tools/proxy.py`), `null` kept apart from `{}` (RM157; run on the polygon 2026-12-22) |
| §4 `POST /drafts` `offline` | not ours | always `true` on `/drafts`; `remote_draft`'s description already says the server drafts from its snapshots |
| "5. Behaviour a consumer may notice" | carried | per bullet below |
| §5 a bound score needs its `catalog_score_terms.csv` uploaded by the author | carried | `skills/module-publish/SKILL.md` (the bound-score paragraph), `skills/module-tables/references/catalog_score_terms.md`; `enrich_module` fills it online |
| §5 `model_terms.csv`, `score_references.csv`, `catalog_score_terms.csv` carried through publish | carried | all three in the installed registry's `just_dna_registry.specfiles.RECOGNIZED_SPEC_FILES` (checked); `registry_publish` hands the spec directory to `client.publish`, which uploads that set |
| §5 `/derived?passes=frequencies` charges model terms against the gnomAD allowance, refusal with nothing spent | carried (RM171) | `remote_derive`'s description names the per-rsID and per-term charge and the refusal; `remote_derive` joined `CORPUS_SIZED` in `tests/test_surface_and_auth.py` (red on HEAD) |
| §5 ClinVar drafts come from the 2026-12-08 release, citation roles (RM495) | carried | `remote_draft` reads the server's lane; this machine's lane re-pulled to 2026-12-08 (RM165, 0.48.49); RM495's roles are the format 0.12 ledger's row |
| "6. Nothing else moved" (routes, parameters, rate limits, seqrepo naming) | carried | nothing to do; the suite on the 0.39 client |

## Section 7: client methods

| item (doc heading or id, quoted short) | state | evidence or reason |
|---|---|---|
| Baseline: what registry 0.39.0 exposes | carried | the tables below; parity is the default (CLAUDE.md §5) |
| "7. Client methods (`RegistryClient`)" | carried | 83 methods, one row each |
| D7 (the registry pm's baseline decision, amending D4) | not ours | the registry's own decision record; it is why sections 7 to 10 exist |
| D4 (in the note: the registry's D4) | not ours | the registry's id; ours of the same number is CLAUDE.md §8's |

| method | state and where |
|---|---|
| `add_member` | carried: `registry_members` (tools/registry.py:1948) |
| `add_org_member` | carried: `registry_members` (tools/registry.py:1956) |
| `admin_rename_account` | not ours: site admins only |
| `amend_changelog` | carried: `registry_amend_version` (tools/registry.py:2133) |
| `amend_logo` | carried: `registry_amend_version` (tools/registry.py:2142) |
| `amend_readme` | carried: `registry_amend_readme` (tools/registry.py:841) |
| `assert_compatible` | carried by upstream: the client runs it before every guarded call (`targets.client_for` builds every client, `expect_mode` beside it); `registry_health`'s `contract_compatible` reads `server_version` |
| `cache_status` | carried: `registry_caches` (tools/proxy.py:543) |
| `catalog_stats` | carried: `registry_stats` (tools/research.py:1290) |
| `check` | carried: `registry_check` (tools/registry.py:686) |
| `claim_namespace` | carried: `registry_claim_namespace` (tools/registry.py:915) |
| `close` | not ours: a client is built per call (`targets.client_for`) and dropped with its pool; no long-lived client to close |
| `content_signature` | carried: we call the compiler's `content_signature` directly (`compare.content_signature_of`, `compare.py:381`; `module_signature`), the same function the client wraps locally |
| `create_org` | carried: `registry_create_org` (tools/registry.py:1787) |
| `create_org_namespace` | carried: `registry_create_org_namespace` (tools/registry.py:1846) |
| `delete_module` | carried: `registry_delete_module` (tools/registry.py:1473) |
| `delete_review` | carried: `registry_review` (tools/registry.py:2341) |
| `delete_version` | carried: `registry_delete_version` (tools/registry.py:1420) |
| `deploy` | not ours: site admins only |
| `deploy_status` | not ours: site admins only |
| `derived` | carried: `remote_derive` (tools/proxy.py:674) |
| `download` | carried: `registry_download` (tools/advanced.py:283) |
| `draft` | carried: `remote_draft` (tools/proxy.py:900) |
| `gene_claims` | carried: `registry_claims` (tools/research.py:1203) |
| `get_module` | carried: `_read_owner` (tools/registry.py:97), `registry_get_module` (tools/research.py:1517) |
| `get_tarball` | not ours: `registry_download` fetches the files and verifies them against the manifest; one unverified tarball adds nothing an author needs |
| `groups` | carried (RM172, RM178): `registry_search` refuses an unknown `group` with the groups the instance defines, and `registry_health` lists them in `groups`, both read from `GET /modules/groups` (`tools/research.py`, `_read_groups`; `tests/test_registry_targets.py::test_an_unknown_group_is_refused_with_the_groups_the_instance_defines` and `::test_health_lists_the_groups_a_search_takes`, each red on HEAD) |
| `health` | carried: `registry_health` (tools/research.py:1658) |
| `highlight_review` | carried: `registry_review` (tools/registry.py:2342) |
| `hint_citation` | not ours: `lookup_citation` asks the same sources directly; no snapshot lane stands behind the hint (`docs/just-dna-format-pending-fixes.md`, the proxy table; `routing.PROXY_METHODS` keeps it on the roster test) |
| `hint_gene` | not ours: `lookup_identifier` asks HGNC directly; reason as `hint_citation` |
| `hint_old_assembly` | not ours: `lookup_old_assembly` asks Ensembl's GRCh37 service directly (`tools/research.py:1828`); no lane stands behind it |
| `hint_trait` | not ours: `lookup_identifier` asks OLS4 directly; reason as `hint_citation` |
| `hint_variant` | carried: `lookup_variant` (tools/research.py:573) |
| `hint_variants` | carried: `lookup_variant` (tools/research.py:595) |
| `import_module` | not ours: `registry_publish` uploads a spec directory; an archive an author holds is unpacked first (`create-module`'s handed-bundle entry) |
| `is_published` | carried: `registry_publish` (tools/registry.py:1117) |
| `issue_jwt_token` | not ours: the tools authenticate with the account's API key (`auth.resolve_api_key`) |
| `lane_range` | carried: `variants_in_region` (tools/research.py:825) |
| `lane_rows` | carried: `registry_lane_lookup` (tools/proxy.py:461) |
| `lane_tables` | carried: `registry_lane_lookup` (tools/proxy.py:459) |
| `list_modules` | carried: `registry_search` (tools/research.py:1116) |
| `logs` | carried through `registry_download` (`include_logs=True` by default); `review_logs` reads the local `logs/` before a publish |
| `lookup_by_digest` | not ours: identity across compilers is the content signature, not the digest (CLAUDE.md §11: the digest differs when the server's compiler differs); `registry_is_published` asks by signature |
| `lookup_by_digests` | not ours: as `lookup_by_digest` |
| `lookup_by_signature` | carried: `registry_is_published` (tools/research.py:1591) |
| `lookup_by_signatures` | not ours: the tools ask one module at a time (`registry_is_published`) |
| `manifest` | carried: `compare_to_published` (tools/comparison.py:223) |
| `members` | carried: `registry_members` (tools/registry.py:1941), `registry_members` (tools/registry.py:1945) |
| `merge_accounts` | not ours: site admins only |
| `namespace_available` | carried: `registry_namespace_available` (tools/research.py:1440) |
| `org_members` | carried: `registry_members` (tools/registry.py:1951) |
| `pubkey` | not ours today: both instances answer `signing_not_configured` (read 2026-12-22); `verify_artifact(public_key=)` and `registry_download` take a key when one exists. Reopen when an instance signs |
| `publish` | carried: `registry_publish` (tools/registry.py:1151) |
| `register` | carried: `registry_register` (auth.py:417) |
| `remove_member` | carried: `registry_members` (tools/registry.py:1943) |
| `remove_org_member` | carried: `registry_members` (tools/registry.py:1953) |
| `rename_account` | carried: `registry_rename_account` (tools/registry.py:1613) |
| `rename_namespace` | carried: `registry_rename_namespace` (tools/registry.py:1533) |
| `resolve_version` | carried: `compare_to_published` (tools/comparison.py:222) |
| `review` | carried: `registry_review` (tools/registry.py:2337) |
| `reviews` | carried: `registry_reviews` (tools/registry.py:2400) |
| `rotate_key` | carried: `registry_rotate_key` (tools/registry.py:1701) |
| `run` | not ours: site admins only |
| `run_log` | not ours: site admins only |
| `runs` | not ours: site admins only |
| `seqrepo_metadata` | carried by upstream's reader: the enricher's `SequenceProxy` reads the registry's `seqrepo+https` URI (`tools/passes.py:513`), never through these methods |
| `seqrepo_ping` | carried by upstream's reader, as `seqrepo_metadata` |
| `seqrepo_sequence` | carried by upstream's reader, as `seqrepo_metadata` |
| `server_version` | carried: `registry_rotate_key` (tools/registry.py:1697), `registry_search` (tools/research.py:1113), `registry_claims` (tools/research.py:1211), `registry_health` (tools/research.py:1658) |
| `set_org_role` | carried: `registry_members` (tools/registry.py:1955) |
| `set_short_description` | carried: `registry_set_subtitle` (tools/registry.py:2205) |
| `star` | carried: `registry_star` (tools/registry.py:2256) |
| `unstar` | carried: `registry_star` (tools/registry.py:2258) |
| `unyank` | carried: `registry_unyank` (tools/registry.py:1332) |
| `update_org_settings` | carried: `registry_profile` (tools/registry.py:2053) |
| `update_profile` | carried: `registry_profile` (tools/registry.py:2052) |
| `upgrade_status` | carried: `registry_upgrade_status` (tools/research.py:1341), `registry_upgrade_status` (tools/research.py:1347) |
| `validate` | carried: `registry_validate` (tools/registry.py:571) |
| `variant_claims` | carried: `registry_claims` (tools/research.py:1203) |
| `versions` | carried through `registry_get_module`: the module record (`ModuleDetail.versions`) lists them |
| `whoami` | carried: `check_token` (accountcheck.py:56), `_whoami` (tools/memory.py:149), `registry_whoami` (tools/registry.py:741) |
| `yank` | carried: `registry_yank` (tools/registry.py:1279) |

## Section 8: CLI commands

| item (doc heading or id, quoted short) | state | evidence or reason |
|---|---|---|
| "8. CLI commands" | not ours | the tools call the Python client, never a CLI; `skills/module-101/references/CLI.md` says what this server deliberately does not wrap |
| `registry-client` (`src/just_dna_registry/client_cli.py`), 36 commands | carried through the method rows | each command wraps a §7 method under a hyphenated name (`find-by-hash` → `lookup_by_digest`, `signature` → `content_signature`, `gene` → `gene_claims`, `variant` → `variant_claims`, `list` → `list_modules`, `version` → `server_version`, `lanes` / `lane-rows` → `lane_tables` / `lane_rows`); its state is that method's. `ui` opens a browser and has no method: not ours |
| `registry` ops (`src/just_dna_registry/cli.py`), 43 commands | not ours | operator commands, `server` extra; nothing an author runs. D12 (no `/drafts` source for `draft-model-terms`) is the registry's decision, read under §10.2 below |

## Section 9: the caching proxy

| item (doc heading or id, quoted short) | state | evidence or reason |
|---|---|---|
| "9. The caching proxy: routes, offline and online" | carried | `routing.py` decides per lane and labels who answered (`RouteInfo.answered_by`); a send is never automatic (CLAUDE.md §2) |
| §9.1 Routes | carried | per route below |
| `GET /caches` | carried | `registry_caches` (`tools/proxy.py:543`), with `proxy_live_legs` (`tools/proxy.py:583`) |
| `GET /lanes/{lane}`, `POST /lanes/{lane}/{table}` | carried | `registry_lane_lookup` (`tools/proxy.py:459-461`) |
| `POST /lanes/ensembl/homo_sapiens/range` | carried | `variants_in_region` (RM156) |
| `POST /modules/{namespace}/{name}/derived` | carried | `remote_derive`, author-called with an explicit `target` |
| `POST /drafts` | carried | `remote_draft`, author-called with an explicit `target` |
| `GET /hint/variant`, `POST /hint/variants` | carried | `lookup_variant`'s registry route (`tools/research.py:573-595`) |
| `GET /hint/citation`, `/hint/gene`, `/hint/trait`, `/hint/old-assembly` | not ours | asked directly by `lookup_citation`, `lookup_identifier`, `lookup_old_assembly`; reasons on the method rows |
| `GET /seqrepo/1/*` | carried by upstream's reader | `tools/passes.py:513` |
| §9.2 `/derived?passes=`: the 11 passes | carried | `remote_derive(passes=[...])` takes upstream's command names as given (`tools/proxy.py:606`); `passes_report` relays each pass's status. Each of the eleven also maps to a local tool in `cli_map.py` (checked one by one): `gwas` → `enrich_gwas_effects`; `frequencies`, `gene-metrics`, `dosage` → `enrich_facts`; `opentargets enrich`, `assertions`, `gene-validity`, `strchive-validity`, `ld-pairs` → `refresh_sidecar`; `literature` → `enrich_literature_pass`; `alphagenome expression` → `enrich_expression_effects` |
| §9.2 `catalog_score_terms.csv` not produced by `/derived` | carried | the author runs `enrich_module` online and uploads it (§5 row) |

## Section 10: the enricher wrap

| item (doc heading or id, quoted short) | state | evidence or reason |
|---|---|---|
| "10. The enricher wrap" | not ours | which enricher entry points the registry calls; our own parity with the enricher is accounted in `INTEGRATION_0_<minor>.md` (format's notes) and CLAUDE.md §5 |
| §10.1 What the registry calls, and for which surface | not ours | the registry's wrap; where its answer reaches us, the route rows above and the V rows below say so |
| §10.2 What it does not wrap, and why | not ours | the registry's buckets. Our own map of every enricher command is `cli_map.py` (held both ways by `tests/test_cli_map.py`): `draft-model-terms` → `draft_from_supplement`, `check-repeat-bands` → `check_repeat_bands`, `litvar coverage` → `check_literature_coverage`, `template` → `get_template`, `civic citations` and `clinvar-gkm currency` abstained with reasons; `clinpgx check-labels` → `check_drug_labels`, `alphagenome check` → `check_variant_impact`, `litvar gene` → `lookup_litvar_gene` (RM175, on the V19 row) |
| D12 (`/drafts` lends snapshots; `draft-model-terms` reads the author's own file) | not ours | the registry's decision; locally `draft_from_supplement` |

## The registry's verified gaps the note names

Each is the registry's to fix (their `verified.md` at `d555ff7`, filed in their roadmap's *Next registry version*).
"Reaches us" names our tool that relays the affected answer; nothing here works around it.

| id | state | reaches us |
|---|---|---|
| V1 offline `unreachable_rsids` advised as a live-Ensembl outage | carried (RM170) | `registry_check`: its reading (`dryrun.read_always_run`, which reads the registry's `/check` report only) told an offline check with an unreadable lane "live Ensembl did not answer ... Re-run", repeating V1. Now, on `offline: true`, it names the snapshot, says an offline re-run gives the same answer, and points at `offline=false` and `registry_caches`; `next_step` says re-run online (`tests/test_registry_targets.py::test_an_offline_check_sends_unreachable_rsids_to_an_online_rerun`, red on HEAD). The registry's own wording stays its fix |
| V3 CPIC drafter not handed the FASTA | not ours | `remote_draft(source="cpic")`: the withheld indel rows show in `withheld`; `draft_from_cpic` locally hands upstream this machine's sequences (`tools/passes.py:1756`, `_host_sequences`) |
| V4 `/check` drops gnomAD `unanswered` | carried (ours), not ours (the registry's) | `registry_check` relays the registry's report (theirs). The same drop was ours locally and is carried (RM173): `enrich_facts` reports `unanswered`, `uncovered` and the gene twin `unconsulted` per pass (`FactPassReport`, `tools/passes.py`), and `refresh_sidecar` restores its capture rather than reading such a subject as withdrawn (`tools/refresh.py` `_gnomad_did_not_answer`); tests `test_what_gnomad_left_unanswered_is_carried_per_pass`, `test_an_allele_gnomad_answered_with_an_error_restores_rather_than_reading_as_withdrawn`, `test_a_gene_no_constraint_route_answered_restores_rather_than_reading_as_withdrawn` |
| V5 a derived lane whose parent moved reads `present` | not ours | `registry_caches`; our local lane status reads upstream's `stale` (`provisioning.py:320`) |
| V6 lane proxy cannot key on `rs` | not ours | `registry_lane_lookup` on `dbsnp_history` |
| V9 `/check` has no HLA assignment result | not ours | `registry_check` |
| V11 `/drafts` drops `panel_provenance` | not ours | `remote_draft(source="clinvar")` cannot write the block; `draft_from_clinvar` does locally (`panelspec.py`) |
| V13 variant hint flattens `RsidStatus` | carried (ours), not ours (the registry's) | `lookup_variant`'s registry route carries `rsid_state`, `rsid_current`, `rsid_live_asked` only (theirs); the three new fields stay null there, each field's description naming V13. The same drop was ours locally and is carried (RM174): `routing.variant_fields` reads `warning` (its `code` as `rsid_warning_code`; the sentence was already in `findings`), `source_release` and `history_targets` off the enricher's `RsidStatus`, and `routing.RSID_STATUS_READ` / `RSID_STATUS_LEFT_OUT` partition its fields; tests `test_the_rsid_warning_code_release_and_merge_targets_cross_the_local_seam`, `test_every_field_of_the_enrichers_rsid_status_is_read_or_left_out` (both red on HEAD) |
| V14 `ipd_imgt_hla` cannot answer a keyed lookup | not ours | `registry_lane_lookup` |
| V15 `/derived` folds a retired source into `unavailable` | not ours | `remote_derive`'s `passes_report` |
| V16 `opentargets enrich` reports counts only | not ours | `remote_derive` |
| V17 `assertions` misreports an unusable ClinVar snapshot | not ours | `remote_derive` |
| V18 `enrich()` never handed `declared_use` | not ours | server-side enrich (`registry_check`, `registry_publish`) |
| V19 three upstream checks with no route | carried | locally `check-repeat-bands` is `check_repeat_bands`; RM175 wrapped the three `cli_map` had marked not yet: `clinpgx check-labels` → `check_drug_labels`, `alphagenome check` → `check_variant_impact` (`tests/test_checks.py`), `litvar gene` (V50's) → `lookup_litvar_gene` (`tests/test_litvar_gene.py`); `cli_map._NOT_YET` is gone |
| V21 `/hint/old-assembly` charged to `ncbi` | not ours | not reached: `lookup_old_assembly` asks directly |
| V22 `assertions` summary omits `not_asked` | not ours | `remote_derive` |
| V24 `/drafts` drops `unjudged_links` | not ours | `remote_draft(source="clinvar")` |
| V26 `rsid_index=` passed nowhere | not ours | server-side enrich |
| V29 `/hint/variants` one answer run per key | not ours | `lookup_variant` batch, cost only |
| V30 answer-store docs | not ours | registry docs |
| V31 `enrich()` gets no `clients=` | not ours | server-side enrich |
| V32 `enrich_expression` gets no `mane_cache` | not ours | `remote_derive(passes=["alphagenome expression"])` |
| V33 GWAS and LD clients paced per instance | not ours | server pacing |
| V34 `/hint/*` online without an enrichment permit | not ours | server capacity |
| V35 coverage guard passes a held lane with no keyable table | not ours | registry's test |
| V36 `ipd_imgt_hla` `route: pullable` with no reason | not ours | `registry_caches` |
| V37 `ipd_imgt_hla` tagged `proxy: lookup` only | not ours | `registry_caches` |
| V38 phantom `manifest` table on ensembl | not ours | `registry_lane_lookup` lists it |
| V40 no guard reads `DRAFT_PROVIDERS` | not ours | registry's test |
| V45 no recorded decision on upstream's keyed readers | not ours | registry's decision record |
| V49 resolver keeps `sequences=None` if built early | not ours | server-side enrich |
| V50 LitVar has no route | not ours | `litvar coverage` is wrapped here (`check_literature_coverage`), and `litvar gene` as `lookup_litvar_gene` (RM175) |
| V52 `/lanes/cpic` offers `chrom` on `genes` | not ours | `registry_lane_lookup` |
| V1 to V54 (the note's range for its verified list) | not ours | the ids the note names are the rows above; V54 (version card lacks `panel_provenance`) is the registry console's |
