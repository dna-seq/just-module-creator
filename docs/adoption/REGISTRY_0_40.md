# Integration ledger: just-dna-registry 0.40

Read at: `v0.42.0`

# Ledger: upstream INTEGRATION_0_40.md (just-dna-registry, tag v0.42.0) against just-module-creator

Source: `git -C /sources/just-dna-registry show v0.42.0:docs/INTEGRATION_0_40.md` (61 lines). Read at the tag our lock
installs; the note is byte-identical at `v0.40.1`, its own minor's latest tag (checked with `diff`). Checked with
`scripts/integration_ledger.py 0.40 --upstream registry`. The note names no RM, S, D or V id; every heading and every
bullet addressed to a client has a row.

Lock (checked by `importlib.metadata` in this worktree's `.venv`): `just-dna-registry` 0.42.0, `just-dna-format`,
`-compiler` and `-enricher` 0.13.0. The installed `RegistryClient` was read with `inspect.signature`: `check` takes
`repeat_bands`, `drug_labels`, `variant_impact`, `impact_threshold` and `litvar`; `hint_litvar(*, gene, limit=100)`
exists; `import_module` returns `ImportedManifest`. Built on branch `adopt-0.13` under RM180 (`docs/ROADMAP.md`); the
work is in `docs/CHANGELOG.md`'s `[Unreleased]` block, not yet released.

States: **carried** (code, test or skill named), **not ours** (why, or whose), **owed** (an RM in `docs/ROADMAP.md`).
None of this minor's rows is owed.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| Title: "Integrating registry 0.40 — what changed against 0.39" | yes | `docs/CHANGELOG.md:13-18` (the `[Unreleased]` RM180 entries naming registry 0.40) | carried: per row below |
| "What 0.40 is": the format contract stays 0.12, no recompile | no | `pyproject.toml:84` (`just-dna-format>=0.13.0,<0.14`) | not ours: superseded by registry 0.42, which floors format 0.13 (ledger `REGISTRY_0_42.md`) |
| "1. What you must change" | yes | per bullet below | carried |
| §1 `GET /caches`: a lane's `state` can be `stale`; treat it as held | yes | `src/just_module_creator/tools/proxy.py:178` (`HELD = ("present", "stale")`); `tests/test_routing.py:437` (`test_registry_caches_counts_a_stale_remote_lane_as_held`); `docs/CHANGELOG.md:24` (0.48.53) | carried: shipped on main in 0.48.53 |
| §1 `stale_reason` names both releases | yes | `src/just_module_creator/tools/proxy.py:84-89` (the lane fields read, `stale_reason` among them), `src/just_module_creator/tools/proxy.py:130` (it becomes `remote_reason`); `tests/test_routing.py:2579` (every lane field read or left out); `docs/CHANGELOG.md:18` | carried (RM180, 49b449e) |
| §1 `POST .../derived?passes=`: a pass's `status` can be `retired` (re-run never helps) | yes | `src/just_module_creator/tools/proxy.py:349` (`_PASS_STATUSES` holds `retired`); `tests/test_routing.py:2272` (held to the registry's `PassOutcome`s) | carried: `passes_report` passes the status and its `detail` through verbatim (`src/just_module_creator/tools/proxy.py:898`); nothing of ours tells the author to re-run on it. No sentence of ours adds "a re-run never helps" either |
| §1 `frequencies.missing` never held an error answer; `frequencies.unanswered` | yes | `src/just_module_creator/dryrun.py:155-160` (`unchecked` line, "Re-run to ask again"); `tests/test_dryrun.py:464` | carried: we never compute "asked minus missing"; the frequencies pass counts `covered` (`src/just_module_creator/dryrun.py:265`) |
| "2. Client surface" | yes | `src/just_module_creator/routing.py:183` (`PROXY_METHODS`, held against the installed client by `test_the_floor_buys_every_proxy_method_named_here`) | carried: no method we call lost or changed a parameter; the suite runs on the installed 0.42.0 client |
| §2 `import_module` returns `ImportedManifest` with `import_notes` | no | NONE FOUND (no call to `import_module` in `src/`) | not ours: we do not wrap `import_module` (0.39 ledger's row: `registry_publish` uploads a spec directory) |
| §2 `check` takes five more optional keyword arguments | yes | `src/just_module_creator/tools/registry.py:630-634` (`repeat_bands`, `drug_labels`, `variant_impact`, `impact_threshold`, `litvar`), passed at `src/just_module_creator/tools/registry.py:719-727` | carried (RM179, 40ca7f7) |
| §2 `hint_litvar(gene=, limit=)` is new | yes | `src/just_module_creator/tools/research.py:2291` (`lookup_litvar_gene`) | not ours as a route: `lookup_litvar_gene` asks LitVar directly through the enricher (one NCBI request), not through the hint; `hint_litvar` is not in `PROXY_METHODS` |
| "3. Read these before believing an empty list on `/check`" | yes | `tests/test_dryrun.py:296` (`test_every_field_of_the_always_run_tier_is_read_or_left_out_with_a_reason`) | carried: per row below |
| §3 `clin_sig_comparison` (`compared`, `no_record`, `not_asked`, `not_asked_reasons`) before `clin_sig_conflicts: []` | yes | `src/just_module_creator/dryrun.py:583` (`_clin_sig_comparison`), `src/just_module_creator/dryrun.py:752-757` (conflicts counted "of N compared"); `tests/test_dryrun.py:387` | carried (RM180, 49b449e): `not_asked` is left to the registry's own "partial" sentence in `notes`; `not_asked_reasons` also read by `enrich_module` (`src/just_module_creator/tools/passes.py:1601`) |
| §3 `literature.quotes_checked`, `quotes_unexamined`, `fulltext_misses` before `quotes_found` | yes | `src/just_module_creator/dryrun.py:95-115`; `tests/test_dryrun.py:434` | carried (RM180, 50323e5): misses counted out of `quotes_checked`, not `quotes_authored` |
| §3 `literature.doi_citations`, `citations_without_pmid`, `quotes_without_pmid` before `missing_pmids: []` | yes | `src/just_module_creator/dryrun.py:124-135`; `tests/test_dryrun.py:434` | carried (RM180, 50323e5) |
| §3 `hla_assignment.findings` (`0` vs `null` with `skipped`) | yes | `src/just_module_creator/dryrun.py:600` (`_hla_assignment`); `tests/test_dryrun.py:387` | carried (RM180, 49b449e) |
| §3 `stale_rsids[].live_asked`, `rsid_warnings[].live_asked` | yes | `src/just_module_creator/dryrun.py:577` (`_history_answered`); `tests/test_dryrun.py:474` | carried (RM180, 50323e5) |
| §3 `answer_usage[]` | yes | `src/just_module_creator/dryrun.py:628` (`_answer_usage`); `tests/test_dryrun.py:387` | carried (RM180, 49b449e) |
| §3 "None of them moves `would_publish`" | yes | `src/just_module_creator/dryrun.py:763-765` (each reading appends to `unchecked` or `non_blocking`, never the verdict) | carried |
| "4. What you may now use" | yes | per bullet below | carried |
| §4 four more `/check` legs: `repeat_bands`, `drug_labels`, `variant_impact` (`impact_threshold`), `litvar`; read `compared` before `findings` | yes | `src/just_module_creator/tools/registry.py:630-634`; `src/just_module_creator/dryrun.py:217` (`_lane_agreement`), `src/just_module_creator/dryrun.py:270-274` (`PASSES`, counted by `compared`); `tests/test_dryrun.py:58` (every optional pass projected) | carried (RM179, 40ca7f7), thinly: no test exercises `_lane_agreement` or `_litvar`'s readings or `registry_check` passing the four keywords (40ca7f7's message says so). The litvar leg's "online, at most 60 rsIDs a request" is not in `registry_check`'s description |
| §4 `GET /hint/litvar?gene=`; a `mention` node names no allele, never join on one | yes | `src/just_module_creator/tools/research.py:2296-2305` (`lookup_litvar_gene`: `without_identity` counts nodes no row can be joined on) | not ours as a route (asked directly, as the §2 row); the join rule is carried in `lookup_litvar_gene`'s description |
| §4 `/hint/variant`: `rsid_warning`, `rsid_warning_code`, `rsid_source_release`, `rsid_history_targets`; more than one target is a split | yes | `src/just_module_creator/routing.py:494-499`, `src/just_module_creator/tools/research.py:684-686`; `tests/test_routing.py:1310`, `tests/test_routing.py:2579`; `docs/CHANGELOG.md:17` | carried (RM180, 49b449e; closes the registry's V13 on our side). `rsid_warning`'s sentence reaches `findings` (`src/just_module_creator/routing.py:443`); we pass the targets as a list and pick none |
| §4 `POST /drafts` from ClinVar: `panel_provenance` to copy into `module_spec.yaml` | yes | `src/just_module_creator/tools/proxy.py:1125` (`panelspec.carry`); `tests/test_routing.py:1935` | carried (RM180, 391be63): written as `draft_from_clinvar` writes it, logged |
| §4 `unjudged_links` counts citations kept without ClinVar saying what they support | yes | `src/just_module_creator/tools/proxy.py:1150`, `src/just_module_creator/models.py:4389`; `tests/test_routing.py:1935`, `tests/test_routing.py:1981` (older instance: null) | carried (RM180, 391be63) |
| §4 `POST .../versions/import`: `import_notes` | no | NONE FOUND | not ours: `import_module` is not wrapped (see §2's row) |
| "5. For an operator" | no | n/a | not ours: operator/server |
| §5 `warm-caches --lane ensembl_rsid_index`; after an Ensembl pull `/caches` says `stale` | no | `src/just_module_creator/tools/proxy.py:178` (a `stale` lane counts as held) | not ours: operator step; what reaches us is the `stale` state, carried in §1's row |
| §5 `drop-caches` asks for `--force` on the AlphaGenome and drug-label lanes | no | n/a | not ours: operator CLI |
