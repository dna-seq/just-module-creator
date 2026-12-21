# Integration ledger: just-dna 0.9

Read at: `v0.9.0`

# Ledger: upstream INTEGRATION_0_9.md (read at tag v0.9.0) against just-module-creator @ 99b50e1

Tree searched: `/data/sources/just-module-creator/.worktrees/integration-ledger` (src/, skills/, tests/, docs/CHANGELOG.md, docs/ROADMAP_HISTORY.md; plus docs/UPSTREAM_COMPILER.md and pyproject.toml where named). Paths below are relative to that tree. Supersession checked against INTEGRATION_0_10 (v0.10.0), _0_11 (v0.11.0), _0_12 (v0.12.1).

Our adoption commit summary: `docs/CHANGELOG.md:298` ("just-dna 0.9.0 ... floors move to `>=0.9.0,<0.10` ... a snapshot lane can now be `stale` ... `clinvar-gkm publish` and `opentargets publish` join the operator commands this server does not wrap. The reference examples are byte-identical at v0.9.0."). Pre-release trial record: `docs/UPSTREAM_COMPILER.md:25`.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree | note |
|---|---|---|---|
| Title / "What 0.9 is" (theme: enricher reads reference data wherever it lives) | yes (framing) | docs/CHANGELOG.md:298 | adoption line exists |
| Status: cut 0.9.0, all three packages 0.9.0 | yes | docs/CHANGELOG.md:298; docs/UPSTREAM_COMPILER.md:25 ("Before that: 0.9.0 ... released as 0.48.23") | |
| "Pin the release" `>=0.9.0` trio | superseded by: 0.12.1 pins | pyproject.toml:79,80,92 (`>=0.12.x,<0.13`); CHANGELOG.md:298 (`>=0.9.0,<0.10` at the time) | |
| `[compat]` extra for CPUs without AVX2 (also § 1.15) | yes (plugin installs on author boxes; launch.py builds the venv) | NONE FOUND (no `compat`/`rtcompat` in pyproject or launch; "compat" hits are `contract_compatible`) | no mention in README/skills of SIGILL on AVX-only CPU or the extra |
| Release record `RELEASE_RECORDS["0.9.0"]`, `needs_recompile(stamp,"0.9.0")` says no recompile | yes (module-revise teaches needs_recompile) | skills/module-revise/SKILL.md:156,167 (generic teaching); CHANGELOG.md:298 ("Nothing a compiled module carries moved") | generic; no 0.9-specific line needed |
| Consumer pre-integration (RELEASE_CYCLE step 6, desk #370) | yes | docs/UPSTREAM_COMPILER.md:25 (trial of branch 0.9 at d9c578ae, 2026-11-19) | |
| § 1 heading "The surface delta" | — | — | heading |
| § 1.0 "No old-reader break" | yes | CHANGELOG.md:298 | |
| § 1.0 bullet "No new warning code" (`VALID_WARNING_CODES` unchanged) | yes | CHANGELOG.md:298 (implicit) | nothing to sweep |
| § 1.0 bullet "No new manifest field, parquet, column, verification reason" | yes | CHANGELOG.md:298 | nothing to sweep |
| § 1.0 bullet "No new release-change kind" | yes | CHANGELOG.md:298 (implicit) | |
| § 1.0 `rsid_genotype_reads_as_two_events` not in 0.9 (RM460, for 0.10) | superseded by: INTEGRATION_0_10 § 1.6 (code added in 0.10; RM481 0.11, RM513 0.12) | skills/module-101/references/SYMPTOMS.md:181 (labelled 0.10), :184 ("Under 0.9 the variant ...") | carried under its 0.10 heading |
| § 1.1 `snapshot.parse_release` (RM430) | no: enricher's import; we call `read_release` only | src/just_module_creator/tools/passes.py:123,611 (`read_release`, now lenient via parse_release; our use reads `model_extra["dropped"]` and tolerates None) | behaviour change benign for our call |
| § 1.2 `just_dna_enricher.remote` module (RM430) | partly: host-side option for `lookup_variant` | docs/UPSTREAM_COMPILER.md:25 ("the `remote` (`RemoteSnapshots`) route, which we do not pass") | deliberately not wired; no written reason in docs/just-dna-format-pending-fixes.md |
| § 1.2 `RemoteSnapshots(proxy_url, proxy_token, huggingface, declared_use, hf_base_url)`; `$JUST_DNA_SNAPSHOT_PROXY_URL/_TOKEN` | partly (parity: a box with no snapshot could read lanes remotely in-process) | NONE FOUND in src/skills/tests | our remote route is the registry proxy (`registry_lane_lookup`, routing.py); see gaps |
| § 1.2 `lookup(lane, table, keys) -> RemoteAnswer`; `RemoteRoute(route, release, served_from, revision)` | yes (on the wire, via `VariantHint.routes`) | src/just_module_creator/routing.py:480,487-500 (`_remote_routes`); tests/test_routing.py:29,1119-1145 | RemoteAnswer itself not used |
| § 1.2 Eligible lanes `REMOTE_LANES` | no (only matters if we pass a holder) | NONE FOUND | |
| § 1.2 Proxy request shape (≤100 values, one chrom, halving, fallthrough codes) | no: enricher internals | — | |
| § 1.2 Hugging Face via duckdb `httpfs`, install ahead of time | no unless we pass a holder | NONE FOUND | would matter only with RemoteSnapshots |
| § 1.2 Errors `SnapshotRouteUnavailable`, `SnapshotRouteRetired` (410), `ValueError` for wrong request | no (no holder passed) | docs/UPSTREAM_COMPILER.md:25 (ValueError "cannot reach `lookup_variant` here today") | must be caught if holder is ever wired |
| § 1.2 `close()` waits; `remote.HOLDER_CLOSED` | no (no holder) | NONE FOUND | |
| § 1.2 `LookupClients.snapshots` field | no (we build LookupClients without it) | src/just_module_creator/net.py:39,420-424 | |
| § 1.2 `VariantHint.routes: dict[str, RemoteRoute] \| None` | yes | routing.py:480 (`"routes": _remote_routes(...)`); src/just_module_creator/models.py:1322-1327 (`VariantLookup.routes`); tests/test_routing.py:1119 | carried both sides of the seam |
| § 1.2 Remote Ensembl link withholds rsID placement | no (no holder; proxy side is registry's) | NONE FOUND | |
| § 1.2 `RemoteRoute.release_unreadable` (RM461) | yes (via registry proxy answers) | src/just_module_creator/tools/proxy.py:103,502; models.py:3881; tests/test_routing.py:1976-2013; CHANGELOG.md:331 | carried from registry 0.33 (our S34), not from the enricher holder |
| § 1.2 `lookup_variant` asks remote ClinVar twice at most (RM462) | no | — | enricher internals |
| § 1.2 `LookupClients`/`CLIENT_FIELDS` moved to `just_dna_enricher.clients` (old path still imports) | yes (we import it) | net.py:39 and tests/test_answer_usage.py:20 import from `just_dna_enricher.lookup` | still works (same objects); not moved to the new path |
| § 1.3 `key_compare.KEY_COMPARES` (RM430) | partly (registry's contract; we read `lane_compare`) | tests/test_routing.py:27,2020 (`lane_compare("mane","summary","symbol").described`) | KEY_COMPARES itself unused, fine |
| § 1.3 cpic gene compare now trims | no (behaviour widens; no action) | — | |
| § 1.3 `CpicSnapshotClient.partner_genes` no longer lists None | no (we don't call partner_genes) | NONE FOUND (no use) | |
| § 1.3 RM454: KEY_COMPARES covers local readers; constraint gene lookup case-insensitive (`BrCa1` → `BRCA1`) | yes-ish (gene_metrics pass via enrich) | src/just_module_creator/tools/checks.py:78,381 (`gene_key` used in our own checks) | no skill line that an authored gene in odd case now resolves; minor |
| § 1.4 Keyed functions (`opentargets.lookup_variants/lookup_consequences`, `civic_draft.lookup_genes/rsids`, `clinvar_gkm.lookup_variants/rsids`, `clinpgx.lookup_rsids/genes`, `drug_labels.lookup_genes`) (RM431) | no: reader API for remote holder / proxy hosts | NONE FOUND | parity: no authoring use identified |
| § 1.4 "An rsID is read as the local reader reads it" | no | — | |
| § 1.5 `ensembl_rsid_index` derived lane (RM431 ask 4) | yes (provision_caches reads CACHE_LANES generically) | tests/test_cli_map.py:53-56,71-86 (lane build maps to `provision_caches(lanes=["ensembl_rsid_index"])`); tests/test_verify_caches.py:121 | lane surfaced by generic roster |
| § 1.5 `CacheLane.named_only`, `RebuildRequest.named` | partly | NONE FOUND | provisioning may plan/offer the 6 GB, 42-min index like any lane; not checked whether `named_only` is honoured |
| § 1.5 index pins its core (`parents.ensembl`), refused if other core | no (enricher behaviour) | — | surfaces as `stale` (§ 1.6) |
| § 1.5 `$JUST_DNA_ENSEMBL_RSID_INDEX_CACHE`, `locations.*` names | partly (env var config) | NONE FOUND (.env.template, skills) | CacheLane.env_var passes through generically (provisioning.py:316) |
| § 1.5 `rsid_index=` on `lookup_loci`, `lookup_variant`, `enrich` | partly (parity) | NONE FOUND (enrich_module/lookup_variant don't pass it; env default applies) | |
| § 1.5 info log when scanning for want of an index | no | — | |
| § 1.6 `caches.LANE_STATES` gains `stale`; `LaneStatus.stale`, `CacheLane.stale_reason` | yes | src/just_module_creator/provisioning.py:318; models.py:4111-4123 (`CachePlanLane.state`/`stale_reason`); tests/test_provisioning.py:21,372-418; CHANGELOG.md:298 | done |
| § 1.6 `cache prepare` reports stale lane unavailable | yes (our provision offers stale like absent) | models.py:4113 ("offered again like an absent lane"); CHANGELOG.md:298 | we diverge deliberately (offer rebuild) |
| § 1.6 `lane_status(lanes=None, locations=None)` (S154) | partly | src/just_module_creator/tools/caches.py:63 (`lane_status(lanes=[lane])`, no `locations`) | we pass resolved dirs via `verify_lane`, not `locations` |
| § 1.6 URL in `locations` raises ValueError (RM461) | no (we pass no locations) | — | |
| § 1.7 Ensembl column groups: `ensure_snapshot(groups=, declared_use=)`, `cache pull --only ensembl --groups` (RM437, S150) | partly (provision_caches/registry_caches cannot pull groups) | NONE FOUND (only tests/test_passes.py:3517 stubs `ensure_snapshot`) | groups (consequence, clinical flags, frequencies, cadd) unreachable from the plugin; CLI.md silent |
| § 1.7 licensed per group, `CADD_TERMS`, `snapshot_group_terms` | partly | NONE FOUND | a non-commercial gate on `cadd` not taught |
| § 1.7 sticky re-pull of recorded groups | no | — | |
| § 1.7 `locations.ensembl_group_dir`, `EnsemblGroupReleaseError` | no (we don't read groups) | NONE FOUND | |
| § 1.7 unreadable pull record moved aside | no | — | |
| § 1.7 RM458 group judged against staged manifest | no | — | |
| § 1.7 `CacheLane.ensure_takes_declared_use`, `PULL_RECORD_DECLARED_AT_KEY`, `DECLARED_AT_UNRECORDED`, `locations.pulled_groups` | no | NONE FOUND | |
| § 1.8 `enrich(..., clients=, sequences=, rsid_index=)` (RM404, S133, S157) | yes | src/just_module_creator/tools/passes.py:1117,1632,2259 (`sequences=sequences`), :1115 (`grch37_client=services.grch37`) | `clients=` and `rsid_index=` not passed to `enrich`; server's shared LookupClients not handed over |
| § 1.8 offline outranks sequences (`OFFLINE_OUTRANKS_SEQUENCES` warning) | yes | passes.py:455,500 (offline handling of sequence_uri) | text not mapped in SYMPTOMS; minor |
| § 1.8 `ensembl.BatchResolver`, `RsidAnswer`; private `_BatchResolver` gone | no (we don't inject resolvers) | NONE FOUND (and no private name imported) | |
| § 1.8 `EnsemblSettings.batch_size`/`batch_timeout`; new refusals >200, <1, ≤0 | no (we don't build EnsemblSettings) | NONE FOUND | |
| § 1.8 `SequenceProxy` thread-safe, LRU; `sequences.held_by_one_run` (RM463) | partly | passes.py:119,452-533 (we build a SequenceProxy per call) | no sharing, so held_by_one_run not needed |
| § 1.8 new failed-build warning text "Could not reach the sequence service at <uri>..." | yes (reaches an author through enrich_module warnings) | NONE FOUND in SYMPTOMS.md | text not decoded in module-symptom |
| § 1.9 `download.ensure_opentargets_snapshot` public | no | — | |
| § 1.9 `opentargets publish`, `clinvar-gkm publish` | yes (cli_map coverage) | src/just_module_creator/cli_map.py:158-159 (`_PUBLISH`, abstained as operator); CHANGELOG.md:298 | done |
| § 1.9 partial snapshot refused at publish (`plan_reference_snapshot`, `SnapshotNotPublishable`) | no: operator | — | |
| § 1.9 `just_dna_format.snapshot.is_whole_build` (RM465); `short_reads` on read_release/parse_release | no | NONE FOUND | |
| § 1.9 four publish commands share one body; `--dry-run` "WOULD BE REFUSED" exits 0 (RM464) | no: operator | — | |
| § 1.9 `cache rebuild --dry-run --publish --rehearse-download` | no: operator (`cache rebuild` abstained) | tests/test_cli_map.py:87-88 (bare `cache rebuild` "has no tool here") | |
| § 1.10 "Names that are gone" (`_ensure_opentargets_snapshot`, `_BatchResolver`, `_resolve_rsids`, `_Answer`, key builders, `_held_by_one_run`, `_PART_COUNT_KEYS`) | yes (check we used none) | grep: no hit in src/tests | clean |
| § 1.11 `enrich` without new arguments writes 0.8.10's bytes (measured; RM466 goldens) | yes | CHANGELOG.md:298 ("reference examples are byte-identical at v0.9.0") | |
| § 1.12 new warning/log texts pinned, no code | partly (texts reach authors) | NONE FOUND (no SYMPTOMS entries for 0.9 texts) | see § 1.8 text |
| § 1.13 rescope (RM454, RM458, RM461–RM467) | — | — | heading; items mapped individually |
| § 1.13 `enrich(rederive_subjects=[...])`, `--rederive-subject KEY`, `EnrichmentResult.reasked` / `.rederived` / `SubjectDrift` (RM467, S160) | yes (parity: re-derive one subject without deleting the table is the plugin's refresh_sidecar domain) | tests/test_cli_map.py:121-125 (explicitly NOT mapped: "`--rederive-subject` is another option, not a match"); enrich_module signature passes.py:930-939 and refresh_sidecar refresh.py:944-951 have no subject arg | wrapper absent, no written reason in pending-fixes |
| § 1.13 `enrich(verify_written_only=True)`, `--verify-written-only` (RM467) | yes (parity) | NONE FOUND | not wrapped; detail prefix "Verification scoped to fresh resolution rows." not decoded |
| § 1.14 ClinVar-GKM `v1/1.2`, `CLINVAR_GKM_BASE_URL` (RM470) | partly (provision_caches can build clinvar_gkm) | NONE FOUND | upstream-internal; no action |
| § 1.14 `ClinVarGkmRetired` (subclass of `ClinVarGkmUnavailable`) | no (we catch no ClinVarGkm type) | NONE FOUND | |
| § 2 "Upgrade order" step 1: pins in tier order | yes | CHANGELOG.md:298 | |
| § 2 step 2: `uv lock` committed with floors | yes | CHANGELOG.md:298 (adoption commit; lock not separately cited) | |
| § 2 step 3: no recompile / re-derivation | yes | CHANGELOG.md:298 | |
| § 2 step 4: optional per box (httpfs, rsID index build, Ensembl groups pull) | partly | rsID index: tests/test_cli_map.py:82-86; httpfs: NONE; groups: NONE | |
| § 2 Changes 1: catch `SnapshotRouteUnavailable` with a holder | no (no holder) | docs/UPSTREAM_COMPILER.md:25 | |
| § 2 Changes 2: `LANE_STATES` closed set / `cache status` rendering → add `stale` | yes | provisioning.py:318; tests/test_provisioning.py:414-418 (description names every LANE_STATES member) | done |
| § 2 Changes 3: `EnsemblSettings` refusals | no | — | |
| § 2 Changes 4: private names moved | yes (checked) | no hits | clean |
| § 2 Changes 5: read Ensembl groups via `ensembl_group_dir` | no (we read no groups) | — | |
| § 2 Changes 6: cpic whitespace / partner_genes | no | — | |
| § 2 Changes 7: URL to `lane_status(locations=)` raises | no | — | |
| § 2 Changes 8: `publish --dry-run` exit code / WOULD BE REFUSED | no (we don't script publish commands) | cli_map.py:146-160 (abstained) | |
| § 2 Changes 9: constraint/gene-metrics found in another case | yes-ish (gene_metrics via enrich) | NONE FOUND in skills/module-tables/references/gene_metrics.md | behaviour widens; no teaching needed beyond a note |
| § 2 Changes 10: rebuild clinvar_gkm only on 0.9; `ClinVarGkmRetired` | no | — | |
| § 3 just-dna-registry items 1–9 (remote route, KEY_COMPARES, lane_status locations, enrich clients/sequences, rsid_index, /caches, contract_compatible, release_unreadable, scoped re-derive) | no: registry's | — | item 8's fields do reach us via proxy: proxy.py:502 |
| § 3 just-dna-lite items 1–2 (raise floors; digests valid) | no: lite's | — | |
| § 3 just-dna-pipelines items 1–2 (Ensembl groups, wrapped CLI gains) | no: pipelines' | — | |
| § 3 just-module-creator Change 1: `state == "present"` reads stale rsID index as not present; set check over LANE_STATES needs `stale` | yes | provisioning.py:260,318; models.py:4111-4123; tests/test_provisioning.py:372-418; CHANGELOG.md:298 | done |
| § 3 just-module-creator Change 2: repin trio; no authoring rule or table description moves | yes | CHANGELOG.md:298; dossiers re-stamped "Written 2026-11-28 against ... 0.9.0" e.g. skills/module-tables/references/consequences.md:3, meta.md:3 | done |
| § 4 Known issue RM459: proxy+HF-off gene lookups could-not-ask | superseded by: INTEGRATION_0_11 § 1.6 (RM459 built in 0.11) | NONE FOUND (none needed now) | |
| § 4 Carried RM385 offline left-align | superseded by: INTEGRATION_0_10 § 1.2 | CHANGELOG.md:260; passes.py:455,500; tests/test_passes.py:2482 | |
| § 4 Carried RM388 (placement readers bypass `usable_loci`), RM390 (enricher doesn't say what compile refuses) | no action (parked upstream; still carried in 0.12.1 § known issues) | NONE FOUND | upstream-parked |
| § 4 RM460 is a code 0.9 does not add | superseded by: 0.10 § 1.6 | SYMPTOMS.md:181 | |

## Possible gaps

Items marked yes/partly with NONE FOUND or weak evidence:

1. **§ 1.13 scoped re-derive (`rederive_subjects`, `--rederive-subject`, `reasked`/`rederived`/`SubjectDrift`, RM467)**: no tool argument on `enrich_module` or `refresh_sidecar`; `tests/test_cli_map.py:121-125` deliberately does not map the flag, and no written non-wrap reason exists in docs/just-dna-format-pending-fixes.md (CLAUDE.md §5 parity rule).
2. **§ 1.13 `verify_written_only` / `--verify-written-only`**: not wrapped; its `verification.json` detail prefix is not decoded anywhere.
3. **§ 1.7 Ensembl optional column groups (`groups=`, `--groups`, per-group licence incl. `cadd` non-commercial)**: provision_caches/registry_caches cannot pull a group; CLI.md and skills never mention them.
4. **§ 1.2 `RemoteSnapshots` holder / `LookupClients.snapshots`**: not wired into our `lookup_variant`/net.py; the only record is a "we do not pass" note in docs/UPSTREAM_COMPILER.md:25, not a parity reason in pending-fixes. Matters for an author box with no local snapshot and no registry proxy.
5. **§ 1.8 `enrich(clients=…, rsid_index=…)`**: enrich_module passes `sequences` and `grch37_client` but not the server's shared `LookupClients` bundle (the paced NCBI budget is the point of `ServiceGate`) nor an rsid index path.
6. **§ 1.5 `CacheLane.named_only`**: `provisioning._route_for` (src/just_module_creator/provisioning.py:208-224) ignores it and `_OFFER_CEILING_MB` is 20 GB (provisioning.py:86), so the ~6 GB / 42-min `ensembl_rsid_index` (≈11 GB staging) can be planned as `build` and offered like any lane; whether that lane exposes `rebuild` on the installed enricher is unchecked.
7. **§ 1.15 / pin `[compat]` extra**: nothing tells an author on an AVX-only CPU why the server SIGILLs, nor offers the extra.
8. **§ 1.8 / § 1.12 new warning texts** ("Could not reach the sequence service at <uri> …", offline-outranks-sequences): absent from skills/module-101/references/SYMPTOMS.md.
9. **§ 1.2 `LookupClients` import path**: we still import from `just_dna_enricher.lookup` (net.py:39), which upstream keeps as an alias; low risk, but the canonical home moved to `just_dna_enricher.clients`.
10. **§ 1.5 `$JUST_DNA_ENSEMBL_RSID_INDEX_CACHE`**: not in .env.template or skills; the lane's `env_var` passes through provisioning generically only.

## Heading and id index

### (a) Every heading, verbatim

- Integrating 0.9 — what changed against the 0.8 surfaces — rows "Title / "What 0.9 is"", "Status: cut 0.9.0", "Pin the release", "Release record", "Consumer pre-integration"
- 1. The surface delta — a container heading; its items are the rows under it (§ 1 heading row and every § 1.x row)
- 1.0 No old-reader break: nothing a compiled module carries moved — rows "§ 1.0 ..." (four rows) and "§ 1.0 `rsid_genotype_reads_as_two_events` not in 0.9 (RM460)"
- 1.1 Format: `snapshot.parse_release` (RM430, no break) — row "§ 1.1 `snapshot.parse_release`"
- 1.2 Remote reads: `just_dna_enricher.remote` (RM430, no break; off unless a caller holds one) — the twelve "§ 1.2 ..." rows
- 1.3 One key compare per column on every route: `key_compare.KEY_COMPARES` (RM430, no break) — the four "§ 1.3 ..." rows
- 1.4 Keyed functions on the whole-table readers (RM431 asks 5 and 6, no break) — the two "§ 1.4 ..." rows
- 1.5 The Ensembl rsID index, a derived local lane (RM431 ask 4, no break) — the six "§ 1.5 ..." rows
- 1.6 Cache status: a new lane state, `stale`, and explicit locations (RM431, RM443; a new vocabulary member) — the four "§ 1.6 ..." rows
- 1.7 The split Ensembl release's column groups are pulled by the lane (RM437, S150, no break) — the seven "§ 1.7 ..." rows
- 1.8 `enrich` takes the host's clients and sequence proxy (RM404, S133, S157; two new refusals) — the six "§ 1.8 ..." rows
- 1.9 The 0.8 line's private names made public, and two new publish commands (RM412, no break) — the six "§ 1.9 ..." rows
- 1.10 Names that are gone — row "§ 1.10 "Names that are gone""
- 1.11 `enrich` without the new arguments writes what 0.8.10 wrote (measured) — row "§ 1.11 ..."
- 1.12 New warning and log texts, pinned (no new code) — row "§ 1.12 ..."
- 1.13 What the rescope added (RM454, RM458, RM461–RM467; no break) — rows "§ 1.13 rescope", "§ 1.13 `enrich(rederive_subjects=...)`", "§ 1.13 `enrich(verify_written_only=True)`"; RM454 → § 1.3 row, RM458 → § 1.7 row, RM461 → § 1.2/§ 1.6 rows, RM462 → § 1.2 row, RM463 → § 1.8 row, RM464/RM465 → § 1.9 rows, RM466 → § 1.11 row, RM467 → § 1.13 rows
- 1.14 ClinVar-GKM's release line moved to `v1/1.2` (RM470, no break) — the two "§ 1.14 ..." rows
- 1.15 A `compat` extra for a CPU polars' default runtime refuses (no break) — row "`[compat]` extra for CPUs without AVX2 (also § 1.15)"
- 2. What to change — a container heading; its items are the rows under it (§ 2 rows)
- Upgrade order — rows "§ 2 "Upgrade order" step 1" through "§ 2 step 4"
- Changes, by surface — rows "§ 2 Changes 1" through "§ 2 Changes 10"
- 3. Per-consumer check / change lists — a container heading; its items are the rows under it (§ 3 rows)
- just-dna-registry (spec storage, catalog, serving) — row "§ 3 just-dna-registry items 1–9" (no: registry's)
- just-dna-lite (reference consumer, the annotating engine) — row "§ 3 just-dna-lite items 1–2" (no: lite's)
- just-dna-pipelines (inside just-dna-lite) — row "§ 3 just-dna-pipelines items 1–2" (no: pipelines')
- just-module-creator (the MCP authoring plugin) — rows "§ 3 just-module-creator Change 1" and "Change 2"
- 4. Known issues — rows "§ 4 Known issue RM459", "§ 4 Carried RM385", "§ 4 Carried RM388 ..., RM390", "§ 4 RM460 is a code 0.9 does not add"

### (b) Ids the first pass did not name

| ID | concerns us? | evidence path:line or NONE FOUND | note |
|---|---|---|---|
| RM412 | partly (second half: private names made public + `--rehearse-download`) | src/just_module_creator/cli_map.py:158-159 (new publish commands abstained); no private name imported (grep clean) | the § 1.9 rows; `--rehearse-download` is operator-only (`cache rebuild` abstained, tests/test_cli_map.py:87-88) |
| RM441 | superseded by: INTEGRATION_0_10 § 1.1 (record shipped in 0.10) | src/just_module_creator/audit.py:992-1023 (`derivations_changed_since`); tests/test_audit.py:623-686; docs/CHANGELOG.md:261 | 0.9 names it only as "a re-derive selected by a declared correction's reach waits for RM441" |
| RM443 | partly (`lane_status(locations=)`) | src/just_module_creator/tools/caches.py:63 (`lane_status(lanes=[lane])`, no `locations`) | the § 1.6 `lane_status` row; we resolve dirs ourselves and pass them to `verify_lane` |
| RM449 | yes (0.8.9 item, cited in § 1.0) | docs/CHANGELOG.md:328; src/just_module_creator/prune.py:5; src/just_module_creator/tools/provenance.py:303 | adopted under 0.8.9; 0.9 mentions it as background to RM460 |
| RM453 | yes (0.8.10 item, cited in § 1.0) | docs/CHANGELOG.md:310; skills/module-101/references/SYMPTOMS.md:184-185 | its sentences borrow `rsid_expanded_to_multiple_loci` / `rsid_no_hosting_locus` in 0.9; SYMPTOMS covers the latter, NONE FOUND for `rsid_expanded_to_multiple_loci` |
| RM469 | no: upstream test infra (warning-text walk over every module; built in 0.11) | NONE FOUND | § 1.12 row; superseded by INTEGRATION_0_11 "RM469's wider warning-text walk" (tests only) |
| S36 (registry's series) | no: registry reads `KEY_COMPARES` | NONE FOUND | our tree's "S36" hits (skills/module-tables/references/gwas_effects.md:41, module_spec.md:415) are the format repo's S36, a different series |
| S145 | no: registry's ask (remote route for proxy hosts) | NONE FOUND | § 3 registry item 1; our side of the remote route is the `routes` field rows (routing.py:480) |

### New possible gap the ids revealed

11. **`rsid_expanded_to_multiple_loci`** (named by § 1.0 via RM449/RM453): no hit in skills/ or src/; skills/module-101/references/SYMPTOMS.md decodes `rsid_no_hosting_locus` (:185) and `rsid_genotype_reads_as_two_events` (:181) but not this warning code. Unchecked whether it is still a live member of `VALID_WARNING_CODES` at 0.12.1.

## Calls (the lead, 2026-12-21)

The finder's table above locates evidence; these are the lead's calls on its possible gaps. Each owed row is built under RM159 in `docs/ROADMAP.md`, which names this ledger as its list; a row turns `carried`  with the commit that carries it.

- gap 1 (§ 1.13 scoped re-derive (`rederive_subjects`, `--rederive-subject`, `reasked`/`rederived`/`SubjectDrift`, RM467)) — carried: d8b2fdd (`refresh_sidecar`'s `subjects`, `tools/refresh.py::_scoped_rederive`; `SidecarRefreshReport.scoped_to`/`reasked`/`drift` (`SubjectDriftEntry`); `cli_map` `--rederive-subject`; tests in `test_refresh.py`)
- gap 2 (§ 1.13 `verify_written_only` / `--verify-written-only`) — carried: d8b2fdd (`enrich_module`'s `verify_written_only`, `EnrichReport.checks_scoped_to_written` and a warning; `cli_map` `--verify-written-only`; `SYMPTOMS.md` decodes the detail prefix; test in `test_passes.py` on a real offline enrich)
- gap 3 (§ 1.7 Ensembl optional column groups (`groups=`, `--groups`, per-group licence incl. `cadd` non-commercial)) — not ours: no authoring pass in the installed enricher, compiler or format reads a group (only `locations.ensembl_group_dir` and the pull touch one, checked 2026-12-21); the readers are just-dna-lite's annotation pipelines, on their host (§ 3 addresses the groups to just-dna-pipelines). `cli_map` maps `--groups` to that host step (3cf01cb); reason handed to the liaison for `just-dna-format-pending-fixes.md`
- gap 4 (§ 1.2 `RemoteSnapshots` holder / `LookupClients.snapshots`) — not ours, under desk #928's default: our routing (`routing.route_for`, the registry's hint and lane routes) is the remote half here, each answer labelled by `answered_by`; a holder's proxy would be a second path to the same registry, and its Hugging Face read adds an outside answerer and sends an `HF_TOKEN` from the environment, which is the person's call. Reversal recipe: build an HF-only holder (`proxy_url` unset) in `net.py`, close it at shutdown, hand it to `lookup_variant` only on the `local_online_after_registry_miss` path, add an `answered_by` state for it and pass `VariantHint.routes` through
- gap 5 (§ 1.8 `enrich(clients=…, rsid_index=…)`) — carried: 43f7dec (`clients`: `NetworkServices.enrich_clients`, used by `enrich_module` and `refresh._run_resolution`; tests in `test_passes.py` and `test_refresh.py`, one live run. `rsid_index` not ours: we pass no lane path, and a given one is the only place looked, which would bypass the variable gap 10 carried)
- gap 6 (§ 1.5 `CacheLane.named_only`) — carried: 802515b (`provisioning`: `CachePlanLane.named_only`, kept out of both offers, built only when `lanes` names it via `rebuild_lane(named=True)`; `tests/test_provisioning.py`)
- gap 7 (§ 1.15 / pin `[compat]` extra) — carried: 96ccea5 (`SYMPTOMS.md`: the SIGILL on a CPU without AVX2, upstream's `compat` extra, and why this plugin installs the default build)
- gap 8 (§ 1.8 / § 1.12 new warning texts) — carried: 96ccea5 (`SYMPTOMS.md`: "Could not reach the sequence service", and offline outranking a named service)
- gap 9 (§ 1.2 `LookupClients` import path) — carried: 96ccea5 (`net.py` imports `LookupClients` from `just_dna_enricher.clients`)
- gap 10 (§ 1.5 `$JUST_DNA_ENSEMBL_RSID_INDEX_CACHE`) — carried: 96ccea5 (`.env.template` names `JUST_DNA_ENSEMBL_RSID_INDEX_CACHE`; `provision_caches` prices and builds the lane by its own `env_var`)
- gap 11 (the warning code `rsid_expanded_to_multiple_loci` (§ 1.0) is decoded nowhere in skills/ or src/ (found by the index pass; whether it is still emitted at 0.12.1 is unchecked)) — carried: 96ccea5 (live in `VALID_WARNING_CODES` on 0.12.1; `SYMPTOMS.md`'s expansion entry now names the code)
