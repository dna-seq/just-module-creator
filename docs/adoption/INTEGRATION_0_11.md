# Integration ledger: just-dna 0.11

Read at: `v0.11.0`

# Adoption ledger: upstream INTEGRATION_0_11.md (read at tag v0.11.0)

Tree searched: `/data/sources/just-module-creator/.worktrees/integration-ledger` @ 99b50e1. Paths below are relative to it.
Installed symbols verified with `uv run` in `/data/sources/just-module-creator` (`.venv/.../site-packages`, format 0.12.1):
`LiteratureRow.supplementary_files` present (19 fields), `ResolutionRow.dbsnp_history_release` present,
`LANE_STATES` ∋ `unreadable`, `DRIFT_CASES` ∋ `lost_placement`, `VALID_WARNING_CODES` ∋ `rsid_ambiguous_one_variant`,
`CACHE_LANES` ∋ `dbsnp_history`.
The umbrella adoption line is `docs/CHANGELOG.md:205` (0.48.33, "just-dna 0.11 adopted"), plus F190 at `docs/CHANGELOG.md:206`.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| Intro "What 0.11 is" (odd minor, all three packages move) | yes | docs/CHANGELOG.md:205 | adopted in 0.48.33 |
| "Pin the release" (`>=0.11.0` ×3) | superseded by: 0.12 adoption (pyproject.toml:79-92, `>=0.12.x,<0.13`) | pyproject.toml:79,80,92; docs/CHANGELOG.md:205 | 0.11 floor was set in 0.48.33 |
| "Raise the format floor first" | superseded by: 0.12 floors | docs/CHANGELOG.md:205 | |
| "No consumers' preview ran" | no: informational | — | |
| §1 "The surface delta" (heading) | yes | — | container |
| §1.0 "What a 0.10 reader refuses" / "Old-reader breaks" | yes (we read manifests) | docs/CHANGELOG.md:205 (floor) | satisfied by being on ≥0.11 format |
| `VALID_WARNING_CODES` + `rsid_ambiguous_one_variant` | yes | skills/module-101/references/SYMPTOMS.md:588; skills/module-tables/references/resolution.md:274; docs/CHANGELOG.md:205 | no test pins it; no src reading of the code (dryrun reads no `rsid_ambiguous*`) |
| `ResolutionRow.dbsnp_history_release` (RM501) | yes | skills/module-tables/references/resolution.md:265 | taught one line; describe_table serves it live |
| "a recompile moves artifact.digest for every module with resolution loci" | yes | NONE FOUND (0.11-specific) | module-revise teaches `needs_recompile` generically (skills/module-revise/SKILL.md:156) |
| `LiteratureRow.supplementary_files` (RM496) | yes | NONE FOUND | literature dossier still says 17 fields (skills/module-tables/references/literature.md:61,70,96); installed model has 19 |
| "A 0.11 reader accepts rows an early 0.11 build wrote" (validator rewrite) | no: upstream internal | — | |
| `caches.LANE_STATES` gains `unreadable` | yes | src/just_module_creator/provisioning.py:262-266,509-515; src/just_module_creator/models.py:4111; tests/test_provisioning.py:335,417; docs/CHANGELOG.md:205 | pinned by test iterating LANE_STATES |
| `rederive_words.DRIFT_CASES` gains `lost_placement` | no: only "if you hard-code" the set; we do not | NONE FOUND (correctly) | grep for DRIFT_CASES/lost_placement/gained_rsid: nothing hard-coded |
| §1.1 "Offline placement of merged and unsupported rsIDs (RM501, S181)" | yes | skills/module-tables/references/resolution.md:255-265; src/just_module_creator/tools/passes.py:1421-1426 | |
| §1.1 merged rsID keeps spelling, `rsid_current`, `source_release` + `dbsnp_history_release` | yes | skills/module-tables/references/resolution.md:263-265; src/just_module_creator/models.py:1292 (`rsid_current` on lookup) | |
| §1.1 ambiguous merge among placed targets | yes | skills/module-tables/references/resolution.md:272-273 | |
| §1.1 unsupported → `withdrawn`, `authority=dbsnp` | yes | skills/module-tables/references/resolution.md:256-257; SYMPTOMS.md:574 | |
| §1.1 "Misses name their cause" (strict `unresolved_positions` history phrases) | yes | NONE FOUND | phrases "dbSNP may have merged or retired them…" / "dbSNP history was read and supplied no placement" are not in SYMPTOMS.md or src; 0.12 RM507 touches this further |
| §1.1 damaged/partial snapshot = `occupied`, misses = could-not-ask | yes (partly) | src/just_module_creator/routing.py:125-130 (lane presence, 0.12 wording) | no `occupied`-specific teaching found |
| §1.1 provisioning `cache pull --only dbsnp_history` | yes | skills/module-tables/references/resolution.md:260 (`provision_caches(lanes=["dbsnp_history"])`); lane listed by upstream CACHE_LANES read in src/just_module_creator/routing.py:52 | not named in skills/module-enrich/GUIDE.md (the offline-enrich stage) |
| §1.1 `JUST_DNA_DBSNP_HISTORY_CACHE` env | yes (minor) | NONE FOUND | not in .env.template/CLI.md; 0.12 adds `dbsnp_history_cache=` arg (INTEGRATION_0_12 l.138-140) |
| §1.1 CLI `dbsnp-history build` | yes | skills/module-101/references/CLI.md:142 | named as a group only |
| §1.1 CLI `dbsnp-history publish` (publisher only) | no: publisher | src/just_module_creator/cli_map.py:160 (abstained); docs/CHANGELOG.md:205 | |
| §1.1 `sources.csv` gets a `dbsnp` row | yes (minor) | NONE FOUND | licensing dossier not checked for a dbsnp row mention |
| §1.2 "a module citing a dbSNP-unsupported rsID refuses in both modes" | superseded by: 0.12 RM546 (placed withdrawal warns, INTEGRATION_0_12 l.80-81) | skills/module-tables/references/resolution.md:249-266; SYMPTOMS.md:567-578; src/just_module_creator/dryrun.py:488,502; tests/test_dryrun.py:508 | our text already carries the 0.12 split (placed warns / unplaced refuses) |
| §1.2 remedy "drop the rsID, keep the coordinates" | yes | resolution.md:262-263; SYMPTOMS.md:573; src/just_module_creator/tools/passes.py:1421 (`_withdrawn_lines`, F190); tests/test_passes.py:2224; docs/CHANGELOG.md:205-206 | jmc consumer item 1 — carried |
| §1.2 check reads every subject table incl. `proxy_rsid` (D1) | yes (minor) | NONE FOUND explicitly | SYMPTOMS does not say proxy_rsid/positional tables are checked |
| §1.2 `pathogenic@2.0.0` / rs2152382691 | no: registry's module | tests/test_routing.py:1272; resolution.md:252 (used as fixture) | |
| §1.3 "An ambiguous rsID keeps its recorded pick … strict names the overlay (RM502)" | yes | resolution.md:266-275; SYMPTOMS.md:580-586; docs/CHANGELOG.md:205 | overlay taught in resolution.md, not in skills/module-tables/references/overrides.md (no `resolution.csv`/`field=status` there) |
| §1.3 lowest rs-number pick on re-derive | yes (minor) | resolution.md:268 ("A re-derive keeps a recorded pick (0.11)") | lowest-number half not stated |
| §1.3 strict accepts position-authored row sharing one VRS allele | yes | resolution.md:273-275; SYMPTOMS.md:588-592 | |
| §1.3 "grepping rsid_ambiguous should also read rsid_ambiguous_one_variant" | yes | SYMPTOMS.md:592 ("A tool that reads only rsid_ambiguous misses these rows") | no src reader of either code found |
| §1.4 "A body miss settles a quote only when the article has no supplementary files (RM496)" | yes | NONE FOUND | skills/find-evidence/references/QUOTING.md:87-90 still says a supplement-located quote "also scores 0 … Nothing separates the two" — reads as pre-0.11 (unchecked whether `quotes_found` per row changed) |
| §1.4 `quotes_checked` counts hits from either text | yes | src/just_module_creator/models.py:2672; QUOTING.md:217; skills/module-tables/references/literature.md:64 | field carried; 0.11 semantics not taught |
| §1.4 0.10 rows blank flag; re-run literature + recompile to correct denominator | yes | NONE FOUND | no "re-run literature enrichment then recompile" for 0.11 in module-revise/refresh |
| §1.4 `hasSuppl=N` not trusted as negative | yes | skills/find-evidence/references/SUPPLEMENTARY.md:139,202 | ours predates and agrees |
| §1.4 only an authored `false` settles a body miss | yes | NONE FOUND | authoring `supplementary_files=false` is an author move nobody teaches |
| §1.5 "Cache lanes and readers report what they could not inspect" | yes | src/just_module_creator/provisioning.py:262-266,509-515; tests/test_provisioning.py:335 | |
| §1.5 unreadable lane in `cache status`/pull/prepare | yes | as above; docs/CHANGELOG.md:205 | |
| §1.5 HLA dir unreadable → enrich completes, verification says skipped | yes | SYMPTOMS.md:362-366 | |
| §1.5 `draft-panel`/`civic reproduce`/`hint variant` report unreadable table | yes (draft tools) | NONE FOUND | passthrough of upstream warnings presumably; not taught |
| §1.5 damaged IPD-IMGT/HLA snapshot (RM473) | yes (minor) | NONE FOUND specific | |
| §1.5 RM505 `EnsemblReferenceUnavailable` / `ClinVarReferenceUnavailable` | yes | src/just_module_creator/tools/research.py:49,809 (catches parent `EnsemblReferenceError`) | no `*Unavailable` name anywhere; ClinVar side not caught by name; repair ("remove file, cache pull --only ensembl") not taught |
| §1.5 RM508 ClinVar as only offline reference, `unreachable_rsids` | yes | src/just_module_creator/dryrun.py:244,516,533-536 | dryrun reads `unreachable_rsids` (registry check side) |
| §1.6 "Smaller changes" (heading) | yes | — | container |
| §1.6 RM459 gene lookups through the registry proxy | yes (partly: our routed drafters) | NONE FOUND | no mention of proxy gene lookups / could-not-ask with HF off |
| §1.6 RM500 CPIC `reference_unreadable` warning | yes (draft_from_cpic) | NONE FOUND | not in SYMPTOMS |
| §1.6 RM472 answer store replays anchored indels | no: upstream internal | — | |
| §1.6 RM475 HLA names in allele_function/haplotypes/diplotypes | yes | SYMPTOMS.md:365 | |
| §1.6 RM474 mismatch check reads `conclusion_lay`/`conclusion_concise`, "Register: {field}." | yes | SYMPTOMS.md:370-380; docs/CHANGELOG.md:201,205; tests/test_authored_checks.py:215 | **stale contradiction**: skills/module-voice/GUIDE.md:95-96 still says "the genotype-mismatch check reads `conclusion` alone (upstream RM474)" |
| §1.6 RM481 one fill warning per mirrored site (`rsid_genotype_reads_as_two_events`) | yes | SYMPTOMS.md:181 | tagged "0.10"; 0.11 per-site counting not stated; RM513 (0.12) lengthens it |
| §1.6 RM486 `Live lookups (answer store off)` | yes | src/just_module_creator/models.py:41; src/just_module_creator/tools/passes.py:971; skills/module-enrich/GUIDE.md:52; tests/test_answer_usage.py:82,99; tests/conftest.py:337 | |
| §1.6 RM479/RM480 FASTA reads withheld / re-hash | no: upstream internal | — | |
| §1.6 RM476 concurrency | no: upstream internal | — | |
| §1.6 RM477 sidecar permissions `0o666 & ~umask`, chmod 0600 sidecars | yes (minor: authors share spec dirs) | NONE FOUND | |
| §1.6 Removed `MirroredSettlement` | no: we never imported it | NONE FOUND (correctly) | |
| §1.6 Tests only (RM469, RM478, RM482, RM503) | no | — | |
| §1.7 "Names added, documented" | no: upstream docs | — | |
| §1.8 "What a recompile moves" (RELEASE_RECORDS["0.11.0"], `needs_recompile`) | yes | skills/module-revise/SKILL.md:156-168 (generic) | no 0.11 example; digest moves while content_signature holds is generic teaching |
| §1.8 `needs_rederive` True for resolution/sources/literature | yes | src/just_module_creator/audit.py:48,1033; docs/CHANGELOG.md:259; tests/test_audit.py:244 | consumes upstream's answer live, so 0.11 entries arrive automatically |
| §1.8 ClinVar-only read failure: `enrich --offline --rederive` | yes (minor) | NONE FOUND specific | |
| §2 "What to change" / "Upgrade order" 1-3 (floors, uv lock) | superseded by: 0.12 adoption | pyproject.toml:79-92 | |
| §2 Upgrade 4 "ask both release questions" | yes | audit.py:1033 (needs_rederive); module-revise SKILL.md:156 (needs_recompile) | |
| §2 Upgrade 5 "per box that enriches offline: pull dbsnp_history" | yes | resolution.md:260 | not in module-enrich GUIDE or provisioning offer text |
| §2 Changes 1 "If you enrich offline: pull dbsnp_history, re-derive" | yes | resolution.md:260-262 | weak routing (dossier only) |
| §2 Changes 2 "sweep under best_effort … refuses" | no: registry sweeps; superseded by RM546 | — | |
| §2 Changes 3 "settle ambiguous via overlay rows" | yes | resolution.md:266-271; SYMPTOMS.md:582-585 | |
| §2 Changes 4 "If you show quotes_checked: re-run literature + recompile" | yes (we show it) | NONE FOUND | models.py:2672 exposes it without the caveat |
| §2 Changes 5 "hard-code LANE_STATES or DRIFT_CASES" | partly | LANE_STATES read from upstream (tests/test_provisioning.py:21,417); DRIFT_CASES unused | |
| §3 just-dna-registry list (items 1-5) | no: registry | — | |
| §3 just-dna-lite list | no: -lite | — | |
| §3 just-dna-pipelines list (dbsnp-history CLI, unreadable) | no: pipelines (but we also wrap CLI) | CLI.md:142; cli_map.py:160 | carried anyway |
| §3 just-module-creator Change 1 "Teach the withdrawn remedy and the overlay remedy" | yes | resolution.md:249-275; SYMPTOMS.md:567-586; docs/CHANGELOG.md:205 | carried |
| §3 just-module-creator Check 2 "`conclusion_names_other_genotype` fires per register" | yes | SYMPTOMS.md:370-380; docs/CHANGELOG.md:201,205 | module-voice GUIDE.md:96 contradicts it |
| §4 "Known issues" (heading) | yes (awareness) | — | |
| §4 RM506 merge into unsupported target | superseded by: 0.12 RM506 (INTEGRATION_0_12 l.322) | NONE FOUND | |
| §4 RM512 ambiguous refusal reads variants.csv only | superseded by: 0.12 RM512 (l.291) | NONE FOUND | |
| §4 RM511 one_variant text not lap-stable | superseded by: 0.12 RM511 (l.288) | NONE FOUND | |
| §4 RM513 mixed-fill mirrored site | superseded by: 0.12 RM513 (l.298) | NONE FOUND | |
| §4 RM509 readers call `LaneResolver.__call__` | superseded by: 0.12 RM509 (l.217) | src/just_module_creator/routing.py:53 (`LaneInspectionError` imported) | |
| §4 RM510 two threads + FASTA replaced | no: upstream, parked in 0.12 (l.615) | — | |
| §4 RM507 strict after reverse names no history cause | superseded by: 0.12 RM507 (l.266) | NONE FOUND | |
| §4 Carried RM388 / RM390 | no: upstream parked | — | |

## Possible gaps

1. **`LiteratureRow.supplementary_files` (RM496)** — no mention anywhere; literature dossier still counts 17 columns (installed: 19).
2. **RM496 quote-settling semantics** — QUOTING.md:87-90 still teaches that a supplement-located quote is indistinguishable from a miss; the 0.11 flag, the "re-run literature then recompile" step for an overstated `quotes_checked`, and the authored-`false` route are untaught.
3. **module-voice GUIDE.md:95-96 stale** — says the genotype-mismatch check reads `conclusion` alone; 0.11 RM474 reads all three registers (SYMPTOMS already says so: two homes disagree).
4. **Strict history-miss refusal phrases** ("dbSNP may have merged or retired them…", "dbSNP history was read and supplied no placement") not decoded in SYMPTOMS.md.
5. **dbsnp_history routing** — taught only in the resolution dossier; skills/module-enrich/GUIDE.md (offline enrich stage) never names the lane or `provision_caches(lanes=["dbsnp_history"])`; `JUST_DNA_DBSNP_HISTORY_CACHE` absent.
6. **RM505 `EnsemblReferenceUnavailable` / `ClinVarReferenceUnavailable`** — no name, no repair recipe ("remove the file, then cache pull --only ensembl/clinvar") in SYMPTOMS; research.py catches the Ensembl parent only.
7. **`rsid_ambiguous_one_variant`** — skill-only; no test pins the code and no src reader of `rsid_ambiguous*` (weak).
8. **Overlay remedy home** — overrides.md dossier carries no `resolution.csv` `field=rsid`/`field=status` example; only resolution.md/SYMPTOMS do (weak, arguably one-fact-one-home).
9. **RM459 proxy gene lookups / RM500 `reference_unreadable` / unreadable ClinVar-CIViC-PubMind in drafters** — untaught in SYMPTOMS (minor).
10. **RM477 sidecar 0600 permissions**, **`sources.csv` `dbsnp` row**, **§1.2 proxy_rsid / positional tables checked** — not mentioned (minor).

## Heading and id index

### (a) Headings, verbatim

- Integrating 0.11 — what changed against the 0.10 surfaces — rows "Intro 'What 0.11 is'", "Pin the release", "Raise the format floor first", "No consumers' preview ran"
- 1. The surface delta — a container heading; its items are the rows under it (§1.0 through §1.8)
- 1.0 What a 0.10 reader refuses — rows "§1.0 'What a 0.10 reader refuses' / 'Old-reader breaks'", `VALID_WARNING_CODES`, `ResolutionRow.dbsnp_history_release`, "a recompile moves artifact.digest", `LiteratureRow.supplementary_files`, "A 0.11 reader accepts rows…", `LANE_STATES`, `DRIFT_CASES`
- Old-reader breaks — rows "§1.0 … / 'Old-reader breaks'" and `VALID_WARNING_CODES` + `rsid_ambiguous_one_variant`
- 1.1 Offline placement of merged and unsupported rsIDs (RM501, S181) — rows "§1.1 'Offline placement…'" through "§1.1 `sources.csv` gets a `dbsnp` row"
- 1.2 Behaviour change: a module citing a dbSNP-unsupported rsID refuses in both modes — rows "§1.2 …refuses in both modes" (superseded by 0.12 RM546), "§1.2 remedy", "§1.2 check reads every subject table", "§1.2 pathogenic@2.0.0"
- 1.3 An ambiguous rsID keeps its recorded pick, and strict names the overlay (RM502) — rows "§1.3 …" (four rows)
- 1.4 A body miss settles a quote only when the article has no supplementary files (RM496) — rows "§1.4 …" (six rows); possible gaps 1-2
- 1.5 Cache lanes and readers report what they could not inspect — rows "§1.5 …" (seven rows)
- 1.6 Smaller changes — rows "§1.6 …" (RM459, RM500, RM472, RM475, RM474, RM481, RM486, RM479/RM480, RM476, RM477, MirroredSettlement, tests-only)
- 1.7 Names added, documented — row "§1.7 'Names added, documented'" (no: upstream docs)
- 1.8 What a recompile moves — rows "§1.8 'What a recompile moves'", "§1.8 `needs_rederive`…", "§1.8 ClinVar-only read failure"
- 2. What to change — a container heading; its items are the rows under it ("Upgrade order", "Changes, by surface")
- Upgrade order — rows "§2 Upgrade order 1-3", "§2 Upgrade 4", "§2 Upgrade 5"
- Changes, by surface — rows "§2 Changes 1" through "§2 Changes 5"
- 3. Per-consumer check / change lists — a container heading; its items are the rows under it (the four consumer headings below)
- just-dna-registry (spec storage, catalog, serving) — row "§3 just-dna-registry list (items 1-5)": no, the registry's
- just-dna-lite (reference consumer, the annotating engine) — row "§3 just-dna-lite list": no, -lite's
- just-dna-pipelines (inside just-dna-lite) — row "§3 just-dna-pipelines list": no, pipelines' (CLI carried anyway: CLI.md:142, cli_map.py:160)
- just-module-creator (the MCP authoring plugin) — rows "§3 just-module-creator Change 1" and "§3 just-module-creator Check 2": both carried; Check 2 contradicted by skills/module-voice/GUIDE.md:95-96
- 4. Known issues — rows "§4 'Known issues'" and "§4 RM506" through "§4 Carried RM388 / RM390"

### (b) Ids not given their own row above

ID | concerns us? | evidence path:line or NONE FOUND | note
---|---|---|---
D1 | yes (minor) | NONE FOUND | round 2's D1: the withdrawn check reads every subject table incl. `proxy_rsid` (§1.2); its ambiguous half is RM512 (§4, superseded by 0.12 RM512). Same as row "§1.2 check reads every subject table"
D2 | superseded by: 0.12 RM506 (INTEGRATION_0_12 l.322) | NONE FOUND | round 2's D2, the merge-into-unsupported chain case (§4, RM506). docs/CHANGELOG.md:35's "D2" is 0.12's own D-series, a different item
D6 | no: upstream internal | NONE FOUND (correctly) | round 2's D6: `MirroredSettlement` removed and not restored (§1.6); we never imported it
RM207 | yes | docs/CHANGELOG.md:1405-1408; SYMPTOMS.md:567-578; resolution.md:249-254 | withdrawn refuses in both modes (RM207's rule, cited by §1.2). 0.12 RM546 narrows it: a placed withdrawal warns
RM388 | no: upstream, parked | — | §4 carried
RM390 | no: upstream, parked | — | §4 carried
S181 | yes | resolution.md:255-265 | the registry's request behind RM501; covered by the §1.1 rows

## Calls (the lead, 2026-12-21)

The finder's table above locates evidence; these are the lead's calls on its possible gaps. Each owed row is built under RM161 in `docs/ROADMAP.md`, which names this ledger as its list; a row turns `carried`  with the commit that carries it.

- gap 1 (`LiteratureRow.supplementary_files` (RM496)) — carried: cd28234 (`literature.md`: the column and its producer; counts asked of the model)
- gap 2 (RM496 quote-settling semantics) — carried: cd28234 (`QUOTING.md`: a body miss settles only when `supplementary_files` is false; re-run then recompile for an overstated `quotes_checked`)
- gap 3 (module-voice GUIDE.md:95-96 stale) — carried: 1f5e47c (`module-voice` says the check reads each register since 0.11)
- gap 4 (Strict history-miss refusal phrases) — carried: ebde825 (`SYMPTOMS.md`: both strict history-miss phrases, with the lane and the re-derive)
- gap 5 (dbsnp_history routing) — carried: a39abfa (`module-enrich`: the lane, `provision_caches(lanes=["dbsnp_history"])`, `JUST_DNA_DBSNP_HISTORY_CACHE`; `.env.template`)
- gap 6 (RM505 `EnsemblReferenceUnavailable` / `ClinVarReferenceUnavailable`) — carried: 9229106 (`SYMPTOMS.md`: the unreadable-lane message and its host-step repair; `research.py` catching the parent is one arm, and the subclass's message carries the repair)
- gap 7 (`rsid_ambiguous_one_variant`) — carried: `tests/test_skills.py::test_the_symptom_table_names_warning_codes_upstream_still_emits` holds every titled code, this one among them, to `VALID_WARNING_CODES`; no src reader is needed (we pass codes through)
- gap 8 (Overlay remedy home) — carried: eafb34e (`overrides.md` points at the worked overlay in `resolution.md`, one fact one home)
- gap 9 (RM459 proxy gene lookups / RM500 `reference_unreadable` / unreadable ClinVar-CIViC-PubMind in drafters) — carried: e3fd87b (`SYMPTOMS.md`: RM500's `reference_unreadable` line, RM459's proxy gene lookups and could-not-ask)
- gap 10 (RM477 sidecar 0600 permissions) — carried: e3fd87b (`LAYOUT.md` file permissions; `resolution.md` point 5: the `dbsnp` sources row, the subjects read)
- gap 11 (round 2's D1 (§ 1.2): nothing teaches that the withdrawn check also reads `proxy_rsid` and the positional tables (found by the index pass)) — carried: e3fd87b (`resolution.md` point 5: the withdrawn check reads positional tables and `proxy_rsid`)
