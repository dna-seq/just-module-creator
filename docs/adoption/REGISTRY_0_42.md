# Integration ledger: just-dna-registry 0.42

Read at: `v0.42.0`

# Ledger: upstream INTEGRATION_0_42.md (just-dna-registry, tag v0.42.0) against just-module-creator

Source: `git -C /sources/just-dna-registry show v0.42.0:docs/INTEGRATION_0_42.md` (50 lines), the minor's own and
only tag, which our lock installs. Checked with `scripts/integration_ledger.py 0.42 --upstream registry`. Ids named:
`RM560` and `RM545` (upstream format's), and the registry's `S44` (our F278).

Lock (checked by `importlib.metadata` in this worktree's `.venv`): `just-dna-registry` 0.42.0, `just-dna-format`,
`-compiler` and `-enricher` 0.13.0. Built on branch `adopt-0.13` under RM180 (`docs/ROADMAP.md`), in
`docs/CHANGELOG.md`'s `[Unreleased]` block, not yet released.

**The catalog sweep.** The 0.42 sweep republishes the catalog under format 0.13 on 2026-12-24 03:00 CET, on both instances, with registry 0.40.1, 0.41.0 and 0.42.0 deployed the same night (the registry's correspondence, 5e94f16, relayed by our liaison in 654405079; it corrected the earlier 12-25/12-26 dates, which `docs/CHANGELOG.md`'s 0.48.53 entry still carries as released text). A client below 0.42 with a 0.12 format cannot read a swept
module's verification records, so every installed plugin release before this branch's is affected from the sweep on.

States: **carried** (code, test or skill named), **not ours** (why, or whose), **owed** (an RM in `docs/ROADMAP.md`).
None of this minor's rows is owed.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| Title: "Integrating registry 0.42 — what changes against 0.41" | yes | `docs/CHANGELOG.md:13-14` (the registry 0.42 entries under RM180) | carried: per row below |
| "1. What you must change" | yes | per bullet below | carried |
| §1 "Move to format 0.13 first, then to this release, in one step" | yes | `pyproject.toml:84` (`just-dna-format>=0.13.0,<0.14`), `pyproject.toml:146` (`just-dna-registry>=0.42.0,<0.43`) | carried: one lock, one release (RM180) |
| §1 RM560: a 0.12 reader refuses `drafted_copies` | yes | `pyproject.toml:84`; `src/just_module_creator/tools/comparison.py:684-685`; `tests/test_compare.py:389` | carried: the format floor reads it, and we show it (see §2's row) |
| §1 the four new warning codes (`haplotype_site_without_ref`, `citation_not_open_access`, `symbolic_deletion_spellable`, `study_effect_units_disagree`) | yes | `skills/module-101/references/SYMPTOMS.md:114`, `:384`, `:393`, `:855`; `docs/CHANGELOG.md:8` | carried (RM180, 6231322) |
| §1 "Upstream's own list: their `docs/INTEGRATION_0_13.md`" | yes | NONE FOUND in `docs/adoption/` on this branch | not this ledger's: the compiler 0.13 note gets its own ledger, which RM180 names; this branch does not hold it yet |
| §1 RM545: `content_signature` moves for some modules with no authored edit (a DOI or ontology term not in its key form); ask again after the sweep | yes | `src/just_module_creator/tools/comparison.py:419-420` (`compare_to_published` recomputes ours and reads the published one live) | carried: `skills/module-diff/GUIDE.md` ("a signature that moves with no edit") tells the author a 0.12-era published signature can differ from a 0.13 recompile with no authored change until the registry's `rederive-signatures` runs; we store no signature of the registry's, so there is nothing of ours to re-ask |
| "2. New in answers you already read" | yes | per bullet below | carried |
| §2 `verification.checks[].written_here` (`true`, `false`, `null` = cannot say, never `false`) | yes | `src/just_module_creator/tools/research.py:1556-1558` (`registry_get_module`'s description); the payload passes through whole | carried (RM180, 2cab5f0) |
| §2 the same entries carry `drafted_copies` | yes | `src/just_module_creator/tools/comparison.py:684-685`, `src/just_module_creator/models.py:3787`; `tests/test_compare.py:389` | carried (RM180, 2cab5f0): beside the counts, outside the verdict, null not reported |
| §2 `/hint/*`: each finding has a `code`; match it, never the message | yes | `src/just_module_creator/tools/_shared.py:251` (`to_findings` reads `code`); `docs/CHANGELOG.md:20` | carried (RM180, 9f5f36d) |
| §2 `draft-report.json`: `repeated_in_batch` per table | yes | `src/just_module_creator/models.py:4325`; `tests/test_routing.py:1935` | carried (RM180, 391be63) |
| §2 `other`, a map of row statuses this release does not know | yes | `src/just_module_creator/tools/proxy.py:1062`; `tests/test_routing.py:1935` | carried (RM180, 391be63): counted and named, never dropped |
| §2 CIViC's `folded_variants`, `folded_studies` (`null` for a source that folds none) | yes | `src/just_module_creator/tools/proxy.py:1151-1152`, `src/just_module_creator/models.py:4394`; `tests/test_routing.py:1935`, `tests/test_routing.py:1981` | carried (RM180, 391be63) |
| §2 `POST .../derived`: the `gwas` pass's `detail` says how many rsIDs the GWAS Catalog never answered | yes | `src/just_module_creator/tools/proxy.py:898` (`passes_report` passed through verbatim) | carried: pass-through, no reading of ours |
| §2 `plan_only=true` with `alphagenome expression`, status `planned`; read an unknown status as did not run | yes | `src/just_module_creator/tools/proxy.py:349` (`_PASS_STATUSES`), `src/just_module_creator/tools/proxy.py:727` (refused without the pass), `src/just_module_creator/tools/proxy.py:871-887` (unknown read as not run, `planned` named); `tests/test_routing.py:2272`, `tests/test_routing.py:2286` | carried (RM180, 2cab5f0) |
| "3. Uploading" | yes | per bullet below | carried |
| §3 send `draft_rows.csv` when your drafter wrote one | yes | `.venv/lib/python3.14/site-packages/just_dna_registry/client.py:153` (`gather_spec_files` sends every non-parquet file); `registry_publish` and `registry_check` upload through the client (`src/just_module_creator/tools/registry.py:1185`, `src/just_module_creator/tools/registry.py:719`); `src/just_module_creator/tools/proxy.py:381` (`remote_draft` keeps it: it is in the installed `RECOGNIZED_SPEC_FILES`, checked) | carried: every upload of ours goes through upstream's client |
| §3 a download does not include it (`info` says so), keep your own copy | yes | `src/just_module_creator/tools/registry.py:426` (`registry_validate` and `registry_check` pass upstream's `info` through verbatim; the installed registry's `normalize_spec` puts the note there) | carried: the author's spec directory keeps its copy and no tool of ours deletes it. NONE FOUND in `registry_download`'s description or a skill saying `draft_rows.csv` will be missing from a download |
| "4. Operators" | no | n/a | not ours: operator/server |
| §4 `registry rederive-signatures` (dry run, then `--apply`; `--allow-merges`) | no | n/a | not ours: operator; it is what ends RM545's window (§1's row) |
| §4 the catalog sweep, the same night, every module compiled before 0.13 | no | n/a | not ours: operator. What reaches us: a swept module is a PATCH under 0.13, read through the 0.13 floor; `compare_to_published` reads it by `content_signature` (see the head's date note) |
| §4 `registry warm-caches --verify` | no | n/a | not ours: operator; our own `verify_caches` is upstream's `caches.verify_lanes` (`docs/CHANGELOG.md:10`) |
| "5. What changed since the preview" | yes | per bullet below | carried |
| §5 0.41.0 merged in, so `start` alone on MITOMAP's tables with no `chrom` (S44) is here too | yes | `src/just_module_creator/tools/proxy.py:502-504`; `docs/previous_issues.md:427` (our F278) | carried: ledger `REGISTRY_0_41.md`'s S44 row |
| §5 `rederive-signatures` names a split only where two modules shared a signature | no | n/a | not ours: operator |
