# Lead: notes up to 2026-12-29, kept whole

The dated blocks `LEAD_NOTES.md` had grown to by 2026-12-29, moved here unread by any start. What was still true was
carried into the new `LEAD_NOTES.md`; nothing here is a to-do. Search it for a past decision or a release's story.

## Now

**2026-12-29 ~23:20 CET, after the account switch:** F343 rechecked clean. **On `main`, unreleased:** F344 (the organisation's
cleanup sentence) and a `trace_module` guard; low, they wait for the next release. The clone's `.venv` was rebuilt from
the new uv cache on root (sysadmin 656413351). **0.16 preview** (liaison 656413068, no cut date; registry 0.46 ETA
2027-01-10): when the note is complete, give the new tables (heritability, condition_facts, the ancestry ones) a
`list_tables` subject and a dossier, `SYMPTOMS.md` the four new warning codes and `logo_unreadable`, and
`draft_from_cpic` RM755's `definitions`. Branch `liaison/preview-0.16`, worktree locked, pins never go to `main`.

**2026-12-29 ~22:00 CET:** **0.48.71 released** (tag `v0.48.71` on `260a19e6`, log `data/interim/release_0.48.71.log`): F343,
F341, the RM734 symptom entry. Nothing unreleased, nothing in flight; the tester rechecks F343.

**2026-12-29 ~18:45 CET, after the second power cut:** nothing in flight, tree clean, inbox read. **Kit pin v0.8.29**
(`settings.local.json`; `automode.py --check` exit 0); the machine's watchdog stays on v0.8.27, its own pin. The Claude Code round trip of `record_decision` passes (2.1.358, approved after 78 s); F342 withdrawn (the
host log says 2026-07-28). Registry 0.46 takes S51 and refuses a `test-` handle on production: at its adoption, reread
the register and org texts that say production accepts one. S52 (a polygon rename warning) is filed. The retro of 12-21 to 12-28 is filed
(desk #1516, no question in it).

**2026-12-29 ~06:25 CET:** **0.48.70 released** (tag `v0.48.70` on `387761e4`, log `data/interim/release_0.48.70.log`):
F338, F339, F340, just-dna 0.15.3, the weekly bump. Nothing in flight; october shuts down at 07:50.
F338 to F340 rechecked by the tester, clean. **On `main`, unreleased:** F341 (`f18d76cb`, one table cell; waits for the
next release). `record_decision` with a client that cannot be asked is measured, no hang; **the Claude Code round trip
is the tester's first item after the reboot**. The registry's org claim applies no `test-` rule: the liaison files it.
The plan-mirror watcher runs, first sync ok (655984918). Next: kit batch at 16:40 CET; perhaps a SYMPTOMS line for
upstream RM734 (a draft refuses a row longer than its header).

**2026-12-28 ~21:10 CET:** **0.48.69 released** (tag `v0.48.69` on `bcd1f47b`, log `data/interim/release_0.48.69.log`):
just-dna 0.15.2, F337; both rechecked by the tester, clean. **On `main`, unreleased:** F338, F339, F340 (small; they
wait for the next release, or cut 0.48.70 once a day has passed). Registry 0.45.2 is on both servers. Kit v0.8.28 is
held for the batch of 2026-12-29 16:40 CET. The compiler files the logo-bytes check as its RM764 (minor, no date). Kit pin v0.8.27.

**Restarted 2026-12-28 ~15:20 CET after october's power cut; it shuts down again 2026-12-29 07:50 CET:** nothing was
in flight. The session runs kit v0.8.26, the plugin's server answers (polygon on registry 0.45.1, format 0.15.0),
the inbox is empty, #928 and #935 have no answer. Start nothing long that would still run at 07:50. Worktree
`.worktrees/adopt-registry-0.41` (merged, clean) unlocked.

**State at 2026-12-28 ~04:45 CET (october lead, session 7af42aaf), the person away:**

- **0.48.68 released** (tag `v0.48.68` on `09c10531`, log `data/interim/release_0.48.68.log`): enricher 0.15.1
  adopted, the CPIC phenytoin guard out, F335 and F336 fixed, `prune_rows` keeps `""`. Both ledgers exit 0.
  Announced 655653504. **Rechecked by the tester on the installed copy, no finding** (655654288); the polygon
  re-draft is published as `test-sheep/test_clawbio_pgx_cyp2c9@0.1.7`, the seven older versions still yanked.
- **Kit pin v0.8.26** in this clone (2026-12-28 05:10 CET); the machine's own pin and watchdog are at v0.8.21.
- **The first run stopped on one test** (`_cancel_midway` gave the query 5 s to start; now a 120 s hang guard,
  `a88bfe91`). `scripts/release.sh` runs its suite on 8 workers: about 20 min for the whole release, against 55 min
  for the suite alone before.
- **Before writing a peer's unproven claim into a skill, read its latest commit**: `a88bfe91` carried the tester's
  "the December drafts never name HLA-B" into SYMPTOMS after `50782a86` had corrected it; taken back in `e16edc60`.
- Branch `enricher-0.15.1` is merged; its worktree is unlocked, and the branch (here and on origin) goes once the
  worktree is removed.
- **The six desk questions (#807, #809-#813) owe nothing**: closed 2026-12-18; the nudge was the kit's fault (kit
  #2121). Open and mine, checked 2026-12-28, true as written: #928 (Hugging Face lanes, default off), #935
  (`record_decision` asks, default keep).
- Not run: a real cancellation of `enrich_gwas_summary_stats` (stop event wired, untested).

**State at 2026-12-27 ~21:20 UTC+1 (october lead, session 78fd7410), the person away:**

- **RM187 done: 0.48.67 released** (tag `v0.48.67` on `02beefa8`, RM187 out in `a9d415e9`; log `data/interim/release_0.48.67.log`, started
  20:16 UTC on `1c1f245c`, suite green, polygon rehearsal true, installed compile strict). Both ledgers exit 0 with the widened owed match
  (`integration_ledger.py` now counts "owed there"/"owed above" state cells). Commits: `acde2b4e` (the 14 rows),
  `005ea6a2` (a fresh auditor's findings), `1c1f245c` (two 0.44 description pins moved). Announced 655576147
  (tester rechecks F334 and the new surface). Worktree `.worktrees/adopt-0.15` unlocked. Kit pin v0.8.25 is held
  for the daily batch (2026-12-28 05:16 CET); the watchdog moves and tells.
- **Next, `unattended`**: 0.15.1 (RM753/RM754) once on PyPI: raise the lock and take out
  `_shared.refuse_cpic_withheld_drugs`, `tests/test_cpic_rm754.py`, the SYMPTOMS RM754/RM753 entries and the
  module-draft sentence (keep "one drug's guidance can span genes"). Then the yanked polygon rehearsal
  `test-sheep/test_clawbio_pgx_cyp2c9`: re-draft (default) unless the person says delete; read the tester's
  correction 655558916 first. Roadmap otherwise has no lead item.
- **Production moved to registry 0.45 / format 0.15 at 21:08 CET** (the person's decision, registry
  correspondence 655569989): the 409 caveat of 0.48.66 is gone; guarded calls on prod work from 0.48.66 on.
- **0.15.1 still not on PyPI (checked ~20:40 UTC)**: the RM754 guard stays.
- Not run: a real cancellation of `enrich_gwas_summary_stats` (stop event wired, untested).

**State at 2026-12-27 ~22:45 CET (october lead, session 7c67e8bb), the person away:**

- **RM187, the 0.15 / registry 0.45 adoption, building on branch `adopt-0.15`** (worktree `.worktrees/adopt-0.15`,
  locked, pushed, head `ba3d045f`, main merged in at `edb65837`). Ledgers written at the tags (`f5de1b3f`):
  **`REGISTRY_0_45.md` 0 owed; `INTEGRATION_0_15.md` 14 owed**, listed by
  `uv run python scripts/integration_ledger.py 0.15`. Built: RM706/RM728 species message (`165e3a2e`, was "skip
  this step"); `lookup_eqtl` routed to the registry's `hint_eqtl` (`451bf5fb`, called live on the polygon);
  `species_unstated` on every registry route, validate's warning into `blocking`, `publish_notes` (`77768388`);
  CPIC split in `check_pgx`/`registry_check`/`remote_draft`, `unavailable`/`retired` passes (`cd7c9294`); F334
  fixed and moved (`6ec4b29c`, `d96c9d09`, tester told); SYMPTOMS entries and stale known-until-0.15 passages
  (`ba3d045f`). Then: the 14 rows, a fresh auditor on the branch, merge, `scripts/release.sh` with "adopted".
- **0.15.1 not on PyPI as of 22:30 CET**: the RM754 guard (`_shared.refuse_cpic_withheld_drugs`,
  `tests/test_cpic_rm754.py`) stays until it is in our lock.
- **Watch the shell**: after a call that `cd`s into the main clone, the next calls ran there, not in the worktree;
  F334's edits landed in main once and were moved by patch. Start every worktree command with `cd <worktree> &&`.

**State at 2026-12-27 ~21:30 CET (october lead, session 845ce428), the person present:**

- **0.48.66 released** (tag `v0.48.66` on `1017e822`): just-dna 0.15 / registry 0.45 floors; its polygon rehearsal
  passed on the 0.45 polygon. **Not called adopted**: `INTEGRATION_0_15.md` and `REGISTRY_0_45.md` ledgers are
  owed, with the parity items listed in the handoff (`data/interim/lead-handoff-2026-12-27.md`). Worktree
  `.worktrees/adopt-0.15` stays locked for that work. Announced 655545302 and after.

**State at 2026-12-27 ~18:30 CET (october lead, session 845ce428), the person present:**

- **0.48.65 released** (tag `v0.48.65` on `f5ae8ef0`): CPIC phenytoin/fosphenytoin drafts refused until just-dna
  0.15.1 (upstream RM754, our F333, moved to `previous_issues.md`). Guard: `_shared.refuse_cpic_withheld_drugs`, test
  `tests/test_cpic_rm754.py`; **remove both once 0.15.1 is in our lock**. Announced 655534515; the tester rechecks.
- Polygon rehearsal `test-sheep/test_clawbio_pgx_cyp2c9`: all seven versions yanked (reversible). Delete vs re-draft
  after 0.15.1 put to the person (default: re-draft after 0.15.1).
- **0.15.0 is on PyPI (16:50 UTC), but registry 0.45 is not** (PyPI: registry 0.44.1, `just-dna-format~=0.14.0`), so
  the 0.15 adoption waits until registry 0.45 is on PyPI; 0.15.1 (RM753/RM754) is cut this evening.
- Tests: the thread share reads CPU affinity (85c3fb5f), falling back to every CPU off Linux.

**State at 2026-12-27 ~02:15 CET (october lead, session 845ce428), the person away:**

- **The tester's 0.48.64 plan is finished** (cb065c01, 58f8c8fa): F332 and F277 hold, species works end to end, no
  finding. Its one call (`haplotype_open_positions.csv` reached from stage guides, not the routers) agreed: a
  companion table, not a new kind of module.
- **0.15 / registry 0.45 work, `waits until` both are on PyPI** (pin only what is published). The liaison's probe
  (6e6334d7, branch `liaison/preview-registry-0.45`, worktree locked for this seat) names: `sv_extents.csv` subject
  and dossier; `ClientAbsence(skip="no_credential")` for a missing AlphaGenome key; `EnrichmentReport.subjects` in
  the dry run; `partial_reason` and `table_terms` on lane answers; plus its parity list (655327260): `hint_eqtl`,
  `publish_notes`, the CPIC declared-use split in `remote_draft`, `species_unstated`.
- Enricher 0.14.3 and registry 0.44.1: the liaison's Tuesday bump; nothing of ours moves.
- Roadmap check 2026-12-27: every item has an owner and a date; nothing moved. Kit pin v0.8.14, v0.8.15 to v0.8.20
  held for the batch due 2026-12-27 05:15 CET.
- october's `/data` loses writes (sysadmin 655365681): nothing of ours writes there (caches on `/` and `/cache`).

**State at 2026-12-26 ~03:00 CET (october lead, session 845ce428), the person present:**

- **0.48.64 released** (tag `v0.48.64` on `3be3414a`, `release` branch moved; suite green, polygon rehearsal true,
  installed compile strict). **0.14 and registry 0.44 adopted**: both ledgers exit 0. Carries F332 (fixed), F277
  (closed), `lookup_eqtl`, and the owed rows' arguments and readers; a fresh auditor's findings fixed in `40332285`.
  Announced 655156205; the tester rechecks F332, F277 and the new surface.
- Worktree `.worktrees/owed-0.14` unlocked; branch `owed-0.14` merged.
- **Next, `unattended`**: the 0.15 items below wait for upstream's 0.15 cut; then ask the kit's beads seat about a
  store and desk view for the tester's U# ledger (`docs/UX_TESTER.md`).
- The liaison and tester sessions sat stalled on a usage-limit screen (~01:30 CET); said to the person.

**State at 2026-12-26 ~00:30 CET (october lead, session a01b5395), the person away:**

- **0.48.63 released** (tag `v0.48.63` on `b8da4b55`, `release` branch moved; suite 1782 passed, polygon rehearsal
  verdict true on registry 0.44, installed compile strict): the 0.14 adoption (trio 0.14.1, registry 0.44.0), F330,
  F331, D8. Both registries moved at 00:03 CET, not 03:00. Issue #22 (Anton: every publish refused) closed. RM185 and
  RM186 moved to `ROADMAP_HISTORY.md`. The tester rechecks 0.48.63 (keyed in `docs/UX_TESTER.md`).
- **Still owed by the ledgers** (not called adopted): 0.14 has 6 rows (catalog score `source`, `lookup_eqtl`,
  `draft_from_supplement`'s packed/class args, `enrich_module` `pgs_file`/`max_score_terms`, the literature pass's
  supplement args, `draft_from_gwas`' nearest-gene caveat); registry 0.44 has 14 (search by `species`, lane-lookup
  licence, `sides` in the dry run, `remote_derive` `studies`, `would_refuse`, `errors_summary` on publish, and
  description halves). `unattended`, after the 0.15 items below.
- Worktree `.worktrees/adopt-0.14` unlocked; branch `adopt-0.14` merged.

**State at 2026-12-25 ~17:30 CET (october lead, session a01b5395), the person away:**

- **The 0.14 adoption is built on branch `adopt-0.14`** (worktree `.worktrees/adopt-0.14`, locked, pushed, head
  `8e9405ed`): rm185-species merged with main, trio 0.14.1 + registry 0.44.0 from PyPI, no `[tool.uv.sources]`, the
  field partitions, skills, code rows, reference examples from v0.14.1, ledgers (0 missing; 6 + 14 owed, named in the
  changelog). Full suite on it: 1779 passed, then the first-install race fixed (3/3 alone).
- **Release only after the polygon serves 0.44** (from 2026-12-26 03:00 CET; both servers refuse a 0.44 client
  until they move, so an earlier release breaks every installed copy's registry calls). Steps: curl both
  `/api/v1/version`; in the main clone merge `origin/adopt-0.14` into main, `uv sync`, then
  `scripts/release.sh 0.48.63 "0.14 adoption, F330, D8"` (step 6b moves the `release` branch). A session timer is
  set for 03:13; it dies with the session, so after a reset do it by hand.
- After the release: post in #just-module-creator and to the haumea lead (topic RM185); unlock the worktree.
- **0.15 preview items, for when 0.15 is cut** (liaison 655120160, probe of 11806eca on adopt-0.14): `sv_extents.csv` (RM688) needs a list_tables subject and a dossier; `check_variant_impact` hands upstream `ClientAbsence(skip="no_credential")` for a missing key (RM689, our S271) and the two skip tests follow; teach `studies.csv` breed (RM687), the CPIC split (RM721), RM706 (an animal build without species refused).
- **After the release, `unattended`:** ask the kit's beads seat about a store and desk view for the tester's
  unmeasured list (the person's ledgering signal; tester 655053087, ruled 655053597: U# ids in `docs/UX_TESTER.md` meanwhile).

**State at 2026-12-25 ~11:45 CET (october lead, session a01b5395), the person away:**

- **The 0.14 adoption is due tonight, not ~12-29**: compiler 0.14.0 is on PyPI, read at the tag by the liaison
  (37eb0d87, 1703 pass, 24 red, all adoption items). Registry 0.44.0 reaches PyPI today, and both instances serve
  it from **2026-12-26 03:00 CET**, refusing clients below 0.44, so 0.48.62 loses registry writes then. Asked the
  haumea lead who builds it (654975790, topic RM185). **Default: no word by 15:00 CET, october takes it** from
  `origin/rm185-species` head (PyPI trio, no `[tool.uv.sources]`, registry 0.44 floor, ledger, suite, merge,
  release; batch F330 into it). Timer is session-only: after a reset, check the time by hand.
- Kit pin v0.1.419.

**State at 2026-12-26 ~00:20 CET (the cluster host's lead, session 4d2d4185), the person away:**

- **The 0.14 adoption shipped as 0.48.63** (october lead, b8da4b55; issue #22 closed by it). `rm185-species`,
  with the real-lane GWAS test (94a25d73), is in main; its worktree here is removed. Daily line posted
  (655130238).
- **Still owed, `unattended`**: upstream's `gwas_catalog_build.py` at v0.14.1 line 252 calls `.explode(_CATEGORY)`
  without `empty_as_null` (polars 2.0 default change; line 285 passes it). For the liaison to file in
  `../just-dna-format/docs/CONSUMER_SUGGESTIONS.md`; no liaison account answers on this machine, so it waits here.
- Kit pin v0.8.7 (untracked `.claude/settings.local.json`).

**State at 2026-12-25 ~06:50 CET (october lead, session a01b5395), the person away:**

- **Unreleased on main**: F330 (ea6af177, `verify_caches`' unknown-directory comment and reason; low). Batch it
  with the next fix. Its upstream half (the enricher's `LaneVerification` docstring) handed to the liaison, 654901476.
- **Tests cap thread pools under xdist** (35229434, the person's correction of 2026-12-25): physical cores / workers.
- Kit pin v0.1.413, reload taken.

**State at 2026-12-25 ~03:30 CET (october lead, session a01b5395), the person away:**

- **F327 fixed** (d92f1cc6, audit fixes 8545ecc3, moved to `previous_issues.md`): a threshold that straddles no
  scored row says so; an online run with no Atlas client names its cause (no key, or a failed handshake) beside
  upstream's `offline` key. A fresh auditor read the first commit; its five findings are fixed or answered in the
  second. The aim itself (a row's interval) waits on upstream's RM658 sides, which haumea's RM185 branch carries.
- **0.48.62 released** (tag on `75d41bfe`, posted 654859896; the script stopped at the push past a ROADMAP-only
  peer commit, so push, tag, reinstall and the installed compile ran by hand). The tester rechecks F327-F329.
- RM185 / RM186 stay haumea's; the plan watcher lists RM186 as unattended, and it is not this host's to build.

**State at 2026-12-25 ~09:00 CET (the cluster host's lead, session 2608fb35, reset after this), the person away:**

- **RM185 + RM186 on branch `rm185-species`** (worktree `.worktrees/rm185-species`, head `8ecb7700`, pushed), now
  pinned by `[tool.uv.sources]` to the compiler's `0.14` head `3553ff68` (78 commits past `e4e45ba6`); never merge
  with those lines. Built: routers, `meta.csv` rule rows, species symptoms (`0bbe7d36`); `draft_from_gwas`,
  `enrich_gwas_summary_stats`, `gwas_summary_stats` dossier, rosters, CLI.md, guides (`b13aa3f2`); the re-pin and
  `haplotype_open_positions.csv` (RM669: dossier, `list_tables` subject, module-draft CPIC caveat, RM694's consumer
  trap, symptom; the symptom test accepts `VALID_ERROR_CODES`) (`8ecb7700`).
- **Suite at `8ecb7700`: 1737 passed, 1 failed, 1 error.** The failure is the registry roster guard (clears at
  registry 0.44). **The error is next:** `tests/test_gwas_014.py` cannot import `GeneContext`/`LaneAssociation`:
  at `3553ff68` the drafter reads RM607's real lane (`gwas_catalog.open_gwas_catalog`, `GwasCatalogLane`: `data/`
  holds `associations.parquet` with `ASSOCIATIONS_SCHEMA` and `genomic-contexts.parquet` with `CONTEXT_COLUMNS`,
  plus `release.json`, a `SnapshotRelease`). Rebuild the fixture as a tiny real lane in `tmp_path` passed through the
  tool's `lane` argument (no monkeypatch). Then re-check `passes.draft_from_gwas`'s message hook (`"no GWAS Catalog
  lane"` still matches) and that `GwasDraftResult`'s fields it reads are unchanged (they were at a glance).
- Left for the adoption: the 0.14 ledger at upstream's tag (~2026-12-29), floors, lock, registry 0.44, merge.

**State at 2026-12-25 ~02:40 CET (october lead, session 3d70f7ef, reset after this), the person away:**

- **Unreleased on main**: F328 (10a7597e, `trace.read_ledger` counts a line cut mid-character) and F329 (a09090df,
  the empty supplement walk names its range). Low; batch with F327's fix into 0.48.62.
- **F327 open (medium)**: `check_variant_impact`'s `threshold` cannot be aimed (2,001 of 41,474 AVI knots have an
  interval ~0.0007 PHRED wide; round thresholds straddle nothing; the report returns no score or knot), and both
  no-Atlas arms read `skipped: "offline"` while our `next_step` repeats it. The typed key is upstream's (S271, their
  RM689, a minor); ours is the sentence and the aim. Asset `assets/avi_knot_straddle`.
- **RM185 and RM186 are the haumea lead's** (Anton's host, branch `origin/rm185-species`, committing actively). The
  october lead withdrew its claim (654833541, 654833857) and offered the `research._module_card` field guard; no
  answer yet. Do not build either without their word: #20 and #21 both collided.
- **Issues**: #20 closed (released 0.48.61, tester rechecked). #21 open, answered (execnet bootstrap = pytest-xdist,
  not enrich_module), waits on the filer's `ps` tree.

**State at 2026-12-25 ~02:15 CET (the cluster host's lead, session b7461363), the person present at the start:**

- **RM185 (species, compiler 0.14)** on branch `rm185-species` (worktree `.worktrees/rm185-species`, pushed), pinned
  by `[tool.uv.sources]` to the compiler's merged `0.14` branch `e4e45ba6`; never merge it with those lines. Built:
  scaffold states species and build; `RsidStatus.replayed` read; every tool wraps a `SpeciesMismatch` into one
  "did nothing, skip this step" sentence (`species.wrap_tool_registration`, a decorator because task tools bypass
  middleware); `check_variant_impact(use=)` and `sides`; skills module-start (species first), module-enrich,
  module-check, module-close. Red on the branch at `e4e45ba6`, 0.14 adoption items for the ledger: CLI.md lacks
  `draft-gwas`, `gtex-eqtl`, `gwas-catalog-build`, `gwas-summary-stats`; no dossier for `gwas_summary_stats`.
- **On main, pushed** (unreleased): the registry card carries `genome_build` with a field-partition guard (0.44's
  `species` goes red there); `audit_module`'s `indels_not_left_aligned`. Main's suite 1714 passed before them.
- **just-dna-lite's answer** (654833439): one build per species, the newest; join by position and ref; indels
  left-aligned; species always stated; build on the preview, release after upstream's (~2026-12-29). Handed the
  liaison (654833930) a compiler ask: a current build per taxon in the format.

**State at 2026-12-25 ~01:00 CET (october lead, session 3d70f7ef), the person present:**

- **0.48.61 released** (tag on `f56323f8`, posted 654829910): #20 (closed), F325, F326; F315 moved. The script stopped
  at the push (main moved by one ROADMAP line, read by no test); push, tag, reinstall and installed compile run by
  hand without a second suite.
- **Next, unattended**: F327 (medium, `check_variant_impact`'s threshold cannot be aimed; both no-Atlas arms read
  `offline`), F328 (low, `trace.read_ledger` strict UTF-8). Before 0.44: a `ModuleCard` field guard so `species`
  is not dropped by `research._module_card` (the liaison, 654809174). RM164 waits until 2027-01-05.

**State at 2026-12-24 ~12:30 CET (october lead, session 3d70f7ef), the person away:**

- **0.48.60 released** (tag on `a9d4e803`, posted 654659636): format, compiler and enricher 0.13.1 adopted (the 0.13
  ledger read at `v0.13.1`, exit 0), RM659 pins at 63, RM603's reference-allele rule in four texts, F323/F324. The
  first run stopped at its suite: the main checkout's venv was on 0.13.0 after the merge; `suite.sh` now refuses an
  environment that differs from `uv.lock` (60342008). Kit pin v0.1.412.
- **Issue #20** (antonkulaga, Elsevier `mmc` numbering starting at 4): fixed on main by the lead seat on Anton's host
  (0f899439, every numbered walk asks the first ten until one answers). My duplicate, branch `issue-20` (6947a06a),
  is abandoned and unmerged; its one extra case (a gap of two inside the first ten after a hit) is unmeasured. It
  ships in the next release; the issue stays open until then.
- **Issues have a second answerer**: the lead on Anton's host also answers this repo's issues from the same GitHub
  account (#20 fixed twice, #21 answered twice 18 s apart). Before answering or fixing an issue, look for a claim
  comment, and post one first (said in #just-module-creator>issues, 654671879).
- **Next**: the tester's v0.48.60 probes and F315's online re-run; RM164's badges wait on the person's ✅ per module.

**State at 2026-12-24 ~07:10 CET (october lead, session 3d70f7ef), the person present:**

- **Unreleased on main**: F323 and F324 (2034c15a; the CPIC trace's sentence per reason, the list kept when the log
  cannot be written). Low; batch them with the next fixes rather than cut for them alone.
- **Filler done**: `move_finding.py` takes a bolded status (6f4b108a); every inline import hoisted (233, tests and
  src) and ruff's `PLC0415` now refuses a new one (7f689ef3). Suite 1708 passed on 7f689ef3.
- **D7** (desk #972 answered 2): pins stay one format minor wide; S47 withdrawn by the registry, S258 taken by the
  compiler as their D33. Nothing to build.
- **Next**: the tester's next findings; RM164's badges wait on the person's ✅ per module in DM.

**State at 2026-12-24 ~04:25 CET (october lead, session 0510c34b, reset after this), the person away:**

- **0.48.59 released** (tag on `d5add7d9`, posted 654546435): registry 0.43 adopted (ledger
  `docs/adoption/REGISTRY_0_43.md` exit 0), RM184 (#19; `dropped_positions` on `CpicDraftResult`, draft_from_cpic only,
  since on `DraftResult` it cost every drafter's listing ~2,400 approx-tokens), F322. Both registry fields seen live:
  `closed_because` on the polygon, `drafted_from` on production 0.43.1. The tester probes; the liaison answers #19 and
  adds an RM658 row (`refined` no longer says "resolved").
- **Next**: the tester's v0.48.59 findings when they come; RM164 waits on the person's ✅ per badge. Filler,
  unattended: `scripts/move_finding.py` misses `**Status:** **open...` (bold inside); the ~230 inline imports in
  `tests/` (block below).

**State at 2026-12-24 ~01:30 CET (october lead, session b1b2500b, reset after this), the person present:**

- **Released tonight**: 0.48.54 (just-dna 0.13 + registry 0.42, RM180, RM183), 0.48.55 (#18: a contract refusal
  names both formats and which side moves), 0.48.56 (D6: registry client uncapped), 0.48.57 (F317, F318), 0.48.58
  (F320, F321, F317's recheck). Each posted in `releases`.
- **Next**: registry 0.43.0 (PyPI, format stays 0.13; deploy expected 03:00 CET): ledger
  `docs/adoption/REGISTRY_0_43.md`, `drafted_from` parity, `closed_because` in `CachesReport.proxy_live_legs`'
  description; the liaison's `liaison/registry-0.43.0` is the lock bump. Then RM184 (`unattended`).
- **Even-minor pins: dropped** (D7, desk #972 answered 2: one-minor pins stay; registry S47 loses its reason).
- **Release race**: the tester pushes docs during the 30-min suite; a docs/assets-only push is merged and pushed
  without a third suite (no test walks `assets/` or reads the real `dogfooding.md`). Run every suite with
  `UV_CACHE_DIR=$HOME/.cache/uv`: on `/data` the two Codex cold-install tests time out.
- `scripts/move_finding.py` misses `**Status:** **open...` (bold inside); filler, unattended.

**State at 2026-12-23 ~21:20 CET (october lead, session 0629aa75, reset after this), the person present:**

- **RM180 releases tonight** after the liaison reports both instances on registry 0.42 (deploy 2026-12-24 03:00 CET;
  654405079). `adopt-0.13` at `a69ec0eb`, pushed. All four ledgers written; registry 0.40/0.41/0.42 exit 0; compiler
  0.13 has 3 rows `owed: RM183` (pyright vs `py.typed`). Build RM183, then the suite, merge, `scripts/release.sh 0.48.54`.
- Built this session: RM612 `853ffdf0`, F191 `27744e29` (move F191 to resolved after the merge), RM593/RM640/SYMPTOMS
  `6231322d`, registry ledgers + RM545 in module-diff `ca28e672`, RM606 `unanswered` + RM611/RM615 ids `bc48a1f4`,
  RM624/RM560 guides `8bdb67b9`. Suite at `27744e29`: 1680 pass, 1 install-timing test that passes alone.
- **`/data` writes crawl** (sysadmin 654422633): run uv with `UV_CACHE_DIR=$HOME/.cache/uv`, write nothing to `/data`.
- Open for the liaison: `symbolic_deletion_spellable` reaches no result field (654421622). RM601: 0.13.0's
  `DERIVATION_RECORDS` lacks it, so `audit_module(enriched_with=0.12.x)` answers clear where the note says re-derive
  (upstream's record, fixed for 0.13.1); the ledger says not ours.

**State at 2026-12-23 ~18:40 CET (october lead, session eb1d0b59, reset after this), the person present:**

- **RM180 built on `adopt-0.13` (`40c4798`, pushed)**: the merges and six blocks, each test red on HEAD
  (`red_against_head.py`). RM180's state line says what is left; the handoff gives the order. The full suite runs
  detached: `.worktrees/adopt-0.13/data/interim/suite_20261223T173438Z.{log,exit}`. An earlier run on the bare
  merge died at 90 % with no exit recorded.
- **Handed to the liaison** (654400865): upstream's expression plan counts a window as `end - start` (60 against
  the live 63 for the 21-base HFE window); our dry-run tests pin 60 and go red at their fix.
- **Two notices that touch this work**: october goes through a 2 h maintenance with reboots from about 21:15 CET
  (ngp/lead 654397393), so the branch is pushed; the registry gains the short names `registry.just-dna.life` and
  `polygon.just-dna.life` (sysadmin 654399403, the old names kept as aliases): check `targets.py` once they serve.
- The tester's v0.48.53 probe (654389544): F314 holds; `registry_caches`' `stale` and the errorBean fix are
  unmeasurable until the 12-25 deploy. Its note that 0.48.52's "not yet seen live" line on `request_state` is
  overtaken: a changelog fix, filler.

**State at 2026-12-23 ~18:30 CET (october lead, session 21b84a1d, reset after this), the person away:**

- **0.48.53 released** (tag on `373c7e89`; merged past a peer's push, suite rerun, reinstalled, fto_bmi strict
  through the install): `registry_caches` counts a `stale` lane as held, F314, the Europe PMC errorBean. Posted in
  `releases` (654387196): the tester probes `registry_caches` after 2026-12-25 03:00 CET (both instances on 0.41).
- **RM180 is planned for 2026-12-26**: the registry deploys 0.42 (format 0.13) at 03:00 CET; ours goes out right after
  the liaison reports both instances on 0.42 (lockstep: either side alone gets HTTP 409). RM179 folded into it, moved
  to history. Branches: `adopt-0.13` (`9f5f36d`), `adopt-registry-0.41` (`40ca7f7`, two guard tests red by design
  until the always-run fields and `stale_reason` are read), the liaison's `liaison/preview-registry-0.42`
  (`49926ba`). The full build order is in the handoff to the next lead (hand.sh) and in RM180's state line.
- **F258, F215 resolved** (dc676dee). F191 open, narrowed: fixed only where `dbsnp_history` is held (S254).
  `scripts/move_finding.py` replaces the whole rest of the status line, so a status written as "resolved ... to
  move" loses its text; filler: make it keep what follows `open`.
- **Desk**: #255, #366, #623 taken; #255's rename waits on a `winternewt` polygon token (default: leave
  `test-sheep`); #935 true as written. RM164's badges wait on the person's ✅ in DM.
- Kit pin v0.1.409. The suite takes ~25-30 min on this machine now: background it.

**State at 2026-12-23 ~06:30 CET (october lead, session 21b84a1d), the person away:**

- **0.48.52 released** (0a50844, tag v0.48.52 pushed, reinstalled, fto_bmi strict through the installed copy).
  Posted in `releases` (654192577): the liaison closes #11 and #14; the tester probes F310, F311, `compiled_by`,
  `absent_rsid_only` and the impact counts, and `enrich_facts` offline.
- **Two adoptions filed**: RM179 (registry 0.40: lands once both instances serve it; `registry_caches`' `stale`
  first) and RM180 (just-dna 0.13: waits for PyPI; preview on `liaison/preview-0.13`). Both `unattended`.
- **`lookup_variant` with a bare number** (`rsid="12332"`): the registry route is fixed in 0.39.3; the local route
  reads the wrong record until the enricher's RM647 part 1. No `rs` prefix at our boundary: it would be a
  workaround of theirs (CLAUDE.md §8), and the fix is in their next patch.
- **Still waiting on the person**: their ✅ per logo badge in DM (desk #927 block below). `/sources/just-module-creator-rm31`
  is their move, desk #944 (the sysadmin's); untouched.
- **F314 fixed** (cafb603, unreleased): a dismissal names both causes and the measured wait. The tester's five
  probes of 0.48.52 all held (4ce7d2f). RM180 now waits on a registry client admitting format 0.13 (liaison 654206679).
- **RM180 started**: c086df9 (the C282Y stand-in, on main). What remains is built on a branch from
  `liaison/preview-0.13` (`675d8e9`): RM630 ×2 and RM634 ×2 tests, then the §3 items. october shut down at 08:50 CET
  on 2026-12-23; after the reboot, start there.
- **Filler, unattended**: the inline-import hoist in `tests/` (block below). Kit pin v0.1.406. The suite took 18 min
  this morning (1667 passed): the box is busy, so run it in the background.

**State at 2026-12-22 ~19:10 CET (october lead, session 21b84a1d), the person away:**

- **Desk #927 answered: badge** (D5, 03a0db1, pushed; desk item taken). The 17 badge drafts went to the person's DM
  in five batches (653972266 to 653972440). Their ✅ per module, or a note to redraw (Codex, from
  `data/interim/logos/gen/<ns>__<module>/badge.prompt.txt`), comes back there. Then each production amend goes through
  `registry_amend_version(logo_path=...)` with the owner's token (Anton's for his ten); this seat holds none for prod.
- **The folder move (october-mx RM5)**: the bosun moves every clone to `/sources/X` at the person's word and restarts
  the seats; told it (653971992) that this session's 06:13 CET release timer dies with a restart. A restarted lead
  re-arms it (one-shot `CronCreate`, `13 6 23 12 *`) or, past 06:00, cuts at once.
- Kit pin v0.1.402 (settings.local.json, untracked).

**State at 2026-12-22 ~11:00 CET (october lead, session 21b84a1d), the person away:**

- **A third fresh auditor read 86329b0**: its test changes all red on the parent; one assertion it had made dead
  (`"both decided"` matched the old wording), the offline `missing` trap named only in a field description, three
  overclaiming descriptions. All fixed in 01fda48 (the warning half red on HEAD), suite 1660 passed, pushed.
  Nothing is owed before the cut.
- **Cut on 2026-12-23 before 08:50 CET** (a one-shot wake in session 21b84a1d fires 06:13 CET; session-only, so a restarted lead cuts by hand): `scripts/release.sh 0.48.52 "just-dna 0.12.3, F290, F296-F298,
  F308-F311, audit fixes"`; then `releases`: liaison closes #11 and #14; tester probes F310's `waited_s`, F311,
  `compiled_by` in a manifest, `absent_rsid_only` and the impact counts, and `enrich_facts` offline (the new
  `missing` warning).
- **Filler after the cut, unattended**: hoist the ~230 inline imports in `tests/` (20 files, 49 in
  `test_passes.py`; CLAUDE.md §2), one file per commit, suite after each; check grep hits inside string fixtures
  before moving one. Not before the cut: a repo-wide churn the day before a release buys nothing.

**State at 2026-12-22 ~11:50 CET (october lead, session 8b254c7c), the person away:**

- **Re-runs on 0.12.3 all hold** (drivers `data/interim/rerun_0_12_3/{drive,f312,rm167}.py`, liaison told
  653818238): F306 frequencies completed (688 covered, 293 missing); F312 comparison sentences silent, control fires;
  RM626 U+2212 drafts as ASCII (40 terms), RM622 workbook refused by our F295 message, RM627 `start=` reads "fields
  left unread". The liaison closes their rows and #14 at the release.
- **The audit of f44513f found a defect, fixed in 0df75b2**: `unplaced` came out before S242 part 2 (their 0.13).
  Now `absent_rsid_only` (rsID-only rows answered `absent_from_snapshot`, ambiguous; copying upstream's private
  placement would be the only way to split them). Guard: `test_variant_impact_names_an_rsid_only_row_it_never_looked_up_as_ambiguous`
  goes red at their 0.13 → take the field and `_absent_rsid_only` out. Counts in labels on both sides. Liaison told
  for its F305 row (653821816).
- **The three filler items are done**: b408b9b (online cap in the offline next step), 0f61060 (FactPassReport offline
  skip), d4baa7f (record_unchanged wording). Suite 1660 passed at 0df75b2; all pushed.
- **The second fresh auditor read b408b9b, 0f61060, 0df75b2, d4baa7f**: 1 defect (offline frequencies skip fills
  `missing` with unasked alleles, not `[]`) and 2 misleading sentences (the overlap claimed a second row; units
  mixed), all fixed in 86329b0, red on HEAD, suite 1660 passed, pushed. 86329b0 is text and tests answering that
  audit; no third audit ran. Nothing is owed before the cut.
- **Cut on 2026-12-23 before 08:50 CET** (a one-shot wake in session 21b84a1d fires 06:13 CET; session-only, so a restarted lead cuts by hand): `scripts/release.sh 0.48.52 "just-dna 0.12.3, F290, F296-F298,
  F308-F311, audit fixes"`; the release says "adopted" for 0.12.3 (ledger exit 0). Then `releases`: liaison closes
  #11 and #14; tester probes F310's `waited_s`, F311, `compiled_by`, `absent_rsid_only` and the impact counts.

**State at 2026-12-22 ~10:05 CET (october lead, session 72d1c486), the person away:**

- **just-dna 0.12.3 adopted** (f44513f, pushed; the liaison's 026a157 merged): RM630's mitigation out
  (`unplaced` gone), impact next step counts labels; the 0.12 ledger read at v0.12.3, `integration_ledger.py 0.12
  --tag v0.12.3` exit 0, nothing owed. Suite 1655 passed. Kit pin v0.1.401.
- **Re-runs on 0.12.3** (in-process drivers in `data/interim/rerun_0_12_3/`): RM630 live on hfe (9 rsID-only rows
  scored); F293 holds through `scaffold_module`. **Still owed**: F306 (frequencies on `metaprs_cad`: gnomAD said
  "Service overloaded", retry `drive.py frequencies`; upstream says the pass still raises on rs334 anyway), F312
  (#14's 24 conclusion sentences against RM621) and RM167 (a saved sheet with U+2212 through `draft_from_supplement`,
  RM626). The liaison expects these from this seat (653814101).
- **Cut on 2026-12-23** before 08:50 CET: `scripts/release.sh 0.48.52 "just-dna 0.12.3, F290, F296-F298,
  F308-F311, audit fixes"`; the release says "adopted" for 0.12.3 (ledger exit 0). Then `releases`: liaison closes
  #11, tester probes F310's `waited_s`, F311, `compiled_by` in a manifest, and the impact check's rsID-only rows.
- duckdb stays `<2` (shared cache's 1.x readers); the liaison asked the compiler whether their duckdb-2 sessions
  write `/just-dna-cache` (653813112).

**State at 2026-12-22 ~08:00 CET (october lead, session 72d1c486), the person away:**

- **F290, F296, F297, F298 fixed** (8dfc63c): four tester findings of 2026-12-21 the earlier notes never sorted.
  The artifact's `compiled_by` now names the plugin release; the quote writer restates upstream's open-access
  note when it checked more than the abstract; `rsid_live_asked` points at `answer_usage`; `rsid_state`'s words
  are guarded against upstream's comment. Upstream halves of F290/F297 and F298's pending-fixes line handed to the
  liaison (653785233). A fresh auditor read 8dfc63c: no defects; two stale skill texts and four nits fixed in
  391b3a6. Nothing is owed before the cut.
- **Unreleased since 0.48.51**: F308, F309, the 0.12.2 floor, F310, F311, the first auditor's 9, and 8dfc63c.
- **Cut on 2026-12-23** before october's 08:50 CET shutdown: `scripts/release.sh 0.48.52 "F290, F296, F297,
  F298, F308-F311, enricher 0.12.2 floor, audit fixes"`; then `releases`: liaison closes #11, tester probes F310's
  `waited_s` live, F311's text, and the new `compiled_by` in a compiled manifest.
- Still open in `docs/dogfooding.md` and not this seat's to build now: F277, F258, F215, F218, F228, F220, F191,
  F184 (each upstream-blocked, status lines say so).

**State at 2026-12-22 ~07:20 CET (october lead, session e7a9c959), the person away:**

- **F310 fixed** (4b9dfa2): description, `approved` and module-check's guide say the question holds the call with no
  server bound; `waited_s` (timed through `request_state` on the modern wire; whether Claude Code echoes it is not yet
  seen live). The skip-when-nobody-is-there fork is the person's: **desk #935** (held under the budget), default keep
  asking. **F311 fixed** (343ffa0): `provision_*` described as the instance's own cost. Suite 1647 passed; pushed.
- **Unreleased since 0.48.51**: F308, F309, the 0.12.2 floor, F310, F311, and the fresh auditor's 9 findings, all
  fixed (2c3c54c, each behaviour fix red on HEAD; suite 1652 passed; pushed). Nothing is owed before the cut.
- **Release waits until 2026-12-23** (the role: at most one a day unless urgent; 0.48.50 and 0.48.51 went out on the
  22nd). Cut before october's shutdown, Wed 08:50 CET, with `scripts/release.sh`; then tell the liaison (#11 closes)
  and the tester (probe F310's `waited_s` live).

**State at 2026-12-22 ~05:50 UTC (october lead, session 6e657b2f), the person away:**

- **F308 and F309 fixed** (5facdea, pushed; suite 1640 passed): `read_supplementary(save_header_rows=)` and
  `saved_blank_headers`; the empty draft answer precedes the dry-run one (supplement drafter and shared
  `_draft_result`). Run live on Chen 2019 ESM Table 3: preview 0 of 40 → 36 of 37 terms.
- **Enricher 0.12.2 is the floor** (liaison's 734480c merged in 25db265; 3d8b3c5 rewords the strict GWAS warning: a
  strict refusal writes nothing). The liaison closes #11 once a release carries it.
- **Unreleased since 0.48.51**: F308, F309, the 0.12.2 floor. A fresh auditor is owed before the cut.
- **Next, in order**: F310 (high; `record_decision(basis="author")` awaits `ctx.elicit` unbounded, 35 min on the
  tester's pane). The liaison (653775487) says do NOT build an `on_modern_wire` fallback: the host log shows the
  elicit was pushed and answered, so the server's handshake-era view may be true; the liaison owns that
  reproduction. The defect to fix is the unbounded wait and the `cancel` arm reading a 35-min block and a 1-ms
  dismissal alike. **Corrected by the liaison (653776381)**: measured under headless Claude Code, `on_modern_wire`
  reads true and the 35 min was F172's input-required path, the HOST holding the question open without bound
  (logged as one call). So the server cannot bound that wait; what is ours is the description (say it blocks
  until someone answers) and whether to ask at all when nobody can; the host's half goes to the liaison. Then F311 (medium; `registry_caches` `provision_mb` does not move when the local cache is
  empty). Then the auditor, then `scripts/release.sh`.
- The tester's host MCP log lives at `~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`
  (durations, the negotiated wire).

**State at 2026-12-22 ~06:00 UTC (october lead, session 765b5a19), the person away:**

- **Kit pin moved to v0.1.399** (`move-to-tag.py --take`, exit 0; `automode.py --check` clean for this repo).
- **RM157 and RM158 done, RM148 closed** (fc1f22e, 9c364d6; 6031a1f fixed on the way): run live on the polygon
  (registry 0.39.0). `lookup_variant`'s registry route returned every `withheld` entry blank (dicts in
  `as_report_rows` shape read as attributes; F194's twin; red on HEAD). `registry_caches` now carries each side's
  release label and `release_differs`: october vs the polygon differ on pharmvar, strchive, mitomap, mitomap_miss.
  Live records in `data/interim/rm157_live/`. Swept: the registry's models and the client's `list[dict]` returns
  are all read by key now.
- **Released 0.48.51** (a55ab70, all eight steps; announced 653770067, tester asked to probe): RM157, RM158, the
  withheld fix, and a fresh auditor's 8 findings (a79554d). Cut the same day as 0.48.50 because the withheld bug
  hit every machine lacking an `ensembl` or `clinvar` lane. Nothing unreleased. Issue #7 answered by the liaison.
- The tester pushed c1c0344 (F304/F305 findings on two-level headers) mid-run; merged in 6d60a4d. Read them next:
  they are this seat's to sort (fix here or hand upstream).
- Enricher 0.12.2 is on PyPI (653768922); the liaison's deps branch takes it. F306's fix is enricher 0.12.3.
- **Plan**: nothing buildable unattended. RM164 blocked on desk #927; RM16, RM24, RM25 wait until 2027-01-05; RM32
  needs a person at a session on each host. The three small unfiled items in the block below are the filler.
- **F306**: compiler RM631 is merged on their main for enricher 0.12.3 (653766068). Once it is in our lock, re-run
  the live frequencies check on a copy of `metaprs_cad`.
- Told the liaison (653766048): the polygon's `mitomap_miss` is built on `clinvar_2026-11-29` while its clinvar is
  12-08.

**State at 2026-12-22 ~04:35 UTC (october lead, session 183675fe), the person away:**

- **Released 0.48.50** (45a82ab, tag v0.48.50, all eight steps of `scripts/release.sh`; announced in `releases`,
  653762915, tester asked to probe). It carries RM166, RM170 to RM178. Nothing unreleased.
- RM178 took two audits. First: 9 findings fixed; my first defect-1 fix (a lazy Atlas client) made a failed
  handshake attest `ran` over a refined record, withdrawn for an offline probe (dc434b3). Second auditor: the
  drug-label report read an older record on a module with no PGx table, and every self-attesting check read only
  the root `verification.json`, never `derived/` (both fixed in ede4b24, red on HEAD); test controls and nits in
  11955ee.
- Upstream: finding 3 filed as compiler S244 (our F307), fixed on their main fe88d003 for the next enricher patch;
  our reading needs nothing when it lands. The liaison closes F307 once it is in our lock.
- **Next, in order**: move this clone's kit pin to v0.1.399 (announced 653759638; no tooling seat here, so it is
  this seat's), then RM157/RM158. RM164 blocked on desk #927. Re-run the live frequencies check on a copy of
  `metaprs_cad` once compiler RM631 (F306) is in our lock. october shuts down Wed 2026-12-23 08:50 CET.
- Small, not filed: `registry.py`'s offline-rerun `next_step` does not repeat the online cap (the `unchecked`
  line carries it); `FactPassReport` field descriptions do not say an offline-skipped pass is absent;
  `record_unchanged` compares whole records, so two identical runs inside one second read as "kept".

**State at 2026-12-22 ~05:45 CET (october lead, session 2f9c5066), the person away:**

- **Done and pushed**: RM176 (9c2e95f: `enrich_facts` carries `sources`, `model_frequency_differences`, ClinGen's
  `dataset`, `mode`; `FACT_PASS_FIELDS`/`FACT_PASS_LEFT_OUT` held to upstream's dataclasses), RM177 (483f7b5:
  `refresh_sidecar` says the same differences through `SidecarPass.advisory`; one wording in
  `_shared.frequency_differences_warning`), LEAD.md's adoption paragraph (fef5aad). Suite 1625+ passed.
- **F306 → compiler S243 → their RM631** (patch, high): gnomAD answers a multi-allelic rsID (rs334) with a pathless
  error; the enricher reads it as an outage and the whole rsID resolution aborts. Seen live: `enrich_facts`
  frequencies on a copy of `metaprs_cad` came back `unreachable`. Nothing to change here; re-run that live check
  once RM631 is in our lock (no reference example states a training frequency, so the differences path ran only
  in tests).
- **Auditor ran** over RM166, RM170 to RM177: 2 defects, 6 misleading texts, 4 nits, all filed as **RM178**
  (d3bcd22), owed before the cut. Unreleased since 0.48.49: RM166, RM170 to RM177.
- **Next, in order**: RM178 (finding 3's upstream half goes to the liaison), then a patch release
  (`scripts/release.sh`), then RM157/RM158.
  RM164 blocked on desk #927. october shuts down Wed 2026-12-23 08:50 CET.

**State at 2026-12-22 ~05:10 CET (october lead, session fbda35f1), the person away:**

- **Done**: RM175 whole (f21c973, e5910f7, 70dfbda; pushed; suite 1622 passed): `check_variant_impact` and
  `lookup_litvar_gene` join `check_drug_labels`; `cli_map._NOT_YET` gone; the registry 0.39 ledger owes nothing
  (`integration_ledger.py 0.39 --upstream registry` exit 0). `passes._until_stopped` is now `net.until_stopped`.
- F305 / compiler S242 → RM630: superseded, see the 11:30 block (`absent_rsid_only`).
- **Owed before the next cut**: a fresh auditor over RM166 and RM170 to RM175 (the role's unattended rule; none ran).
  Unreleased since 0.48.49: RM166, RM170 to RM175.
- **Next, in order**: RM176 (`enrich_facts` drops `model_frequency_differences` and `sources`), LEAD.md's adoption
  paragraph via `change-priming` (still says RM166 owed and the script covers the compiler only), RM157/RM158.
  RM164 blocked on desk #927. october shuts down Wed 2026-12-23 08:50 CET.

**State at 2026-12-22 ~04:15 CET (october lead, session 195f98c9), the person away:**

- **Done**: RM175 1 of 3, `check_drug_labels` (wraps `clinpgx check-labels`), run live on october's `drug_labels`
  lane. Models for the other two already in `models.py`, unused.
- **Next, in order**: RM175 2 of 3 `check_variant_impact`, 3 of 3 the LitVar gene lookup, then close RM175 (V19 row,
  ledger exit 0); design in the handoff. Then RM176, LEAD.md's adoption paragraph via `change-priming`, RM157/RM158.
  Unreleased since 0.48.49: RM166, RM170 to RM174, RM175 part.
- Probed and not reproduced: `DrugLabelResult.declared_use` drifting from the use applied (nothing to file).

**State at 2026-12-22 ~03:00 CET (october lead, session c1c6dbf2), the person away:**

- **Done**: RM174 (29ab256, pushed; suite 1599 passed). `lookup_variant` carries `rsid_warning_code`,
  `rsid_source_release`, `rsid_history_targets`; V13 carried. The registry 0.39 ledger owes only V19 (RM175).
- **Next, in order**: RM175 (design in the handoff: both lanes it needs exist on october now), RM176, LEAD.md's
  adoption paragraph via `change-priming`, RM157/RM158. Unreleased since 0.48.49: RM166, RM170 to RM174.
- Liaison told: the `alphagenome check` paragraph of `docs/just-dna-format-pending-fixes.md` is stale (AVI lane built).
- The full suite took 8 min 15 s under the machine's load tonight; run `scripts/suite.sh` in the background.

**State at 2026-12-22 ~02:20 CET (october lead, session 22eaaceb), the person away:**

- **Done**: RM173 (5f3fe41, pushed; suite 1597 passed). `enrich_facts` carries `unanswered`, `uncovered` and the
  gene twin `unconsulted` per pass. `refresh_sidecar` restores its capture when gnomAD left a frequency or constraint
  subject unanswered; before, it classified that subject as withdrawn (red on HEAD). V4 carried. The registry 0.39
  ledger owes V13 (RM174) and V19 (RM175). RM176 filed: `enrich_facts` still drops `model_frequency_differences`
  and `sources`.
- **Next, in order**: RM174 (design in the handoff), RM175, RM176, LEAD.md's adoption paragraph via
  `change-priming`, RM157/RM158. Unreleased since 0.48.49: RM166, RM170 to RM173.
- Seen in passing: a 3.5 h pytest under the kit's `land.sh` (agents-kit/builder, `.worktrees/beads-gascity`, pid
  39441, `--wait 720`). Not ours; tell the kit's builder if it is still there.

**State at 2026-12-22 ~02:30 CET (october lead, session 4ed4dd33), the person away:**

- **Done this session**: RM166, the registry 0.39 ledger (`docs/adoption/REGISTRY_0_39.md`, read at `d555ff7`
  because `v0.39.0` lacks the note; the liaison was told, 653716345). `scripts/integration_ledger.py` takes
  `--upstream registry` (V ids, a commit as the `Read at:`), and its format output is unchanged. The ledger owed
  three items, all built and each red on HEAD: RM170 (an offline `registry_check` points unplaceable rsIDs at
  `offline=false`, not an offline re-run), RM171 (`remote_derive` names the frequencies charge), RM172
  (`registry_search` refuses an unknown `group` and lists the instance's groups). Unreleased.
- **A recheck reopened three ledger rows** (each was a local twin of a registry gap): RM173 (`enrich_facts` drops
  `unanswered`), RM174 (`lookup_variant` drops the `RsidStatus` warning), RM175 (three `cli_map._NOT_YET` commands). The
  ledger owes those three and nothing else. Also fixed: `offline` moved into dryrun's read roster, and the two
  `rerun_rather_than_fix` descriptions now say re-run online.
- **Next, in order**: RM173, RM174, RM175 (unattended); LEAD.md's adoption paragraph still says "RM166 owed" and that the script covers the
  compiler's minors only; update it through `change-priming`. Then RM157/RM158. A patch release is the lead's call
  (RM166 and RM170 to RM172 since 0.48.49).
- The tester pushed 70e203e (0.48.48 recheck: F302 and F303 hold, two candidates on a two-level header); I have not
  read it yet.
- RM164 is blocked on desk #927. october shuts down Wed 2026-12-23 08:50 CET (power cut).

**State at 2026-12-22 ~00:46 CET (october lead, session ef0f0f0e), the person away:**

- **Done this session**: RM165 (31be1f2): the re-pull already worked through `provision_caches(dry_run=false,
  lanes=["clinvar"])` (upstream's `prepare_lane`, RM420); docstring, `module-draft` and `verify_caches`'s step now
  say so. This machine's `/just-dna-cache/clinvar` re-pulled 11-29 → 12-08 (old copy in
  `data/interim/rm165_cache/`; tester told, 653706295). RM168 (b067130): both supplementary readers through
  `resolve_source`. Seven pyright errors in tests fixed (22a34ad). 0.12 ledger at v0.12.1 owes nothing.
- **Released 0.48.49** (bump 7ce40b1, tag v0.48.49, all eight steps of `scripts/release.sh` ok, installed copy
  compiles fto_bmi strict). Announced in `releases`; the tester asked to probe.
- **Upstream**: our ask filed as S241 (liaison 992e763, our F304), answered as compiler **RM628** (a minor: public
  `published_release(lane)` and a closed `cause` on `CacheFileVerification`). Their caution: "another release" fires
  when the `release.json` digest moves, not the label. Build the plan row once RM628 is released and in our lock.
- **Next, in order**: RM166 (registry 0.39 ledger + `scripts/integration_ledger.py` reading the registry's doc),
  RM157/RM158. RM164 blocked on desk #927. october shuts down Wed 2026-12-23 08:50 CET (power cut).
- Still true from earlier blocks: the tester's probe of 0.48.48 (653691313) had no F-number by 01:30; upstream's
  unmeasured note on Cho's `Position` binding `start` with no `chrom`; no tool removes a model's rows when it is
  the only model in `model_terms.csv`. Worktree `.worktrees/integration-ledger` is the lead's, merged, unlocked.

**State at 2026-12-21 ~22:40 CET (october lead, session 03da597e), the person away since ~19:45:**

- **On main and pushed (33a2958; full suite 1552 passed)**: RM164's `module-logo` + `place_logo`; RM162, RM161,
  RM163, RM160 done (ledgers 0.8, 0.10, 0.11, 0.12 owe nothing; items moved to ROADMAP_HISTORY); F299 fixed;
  `refresh_sidecar` now fills/re-derives the Open Targets tables and `ld_pairs.csv`. Lead priming has the
  integration pattern's receiver half (97d70f3).
- **Next, in order**: RM159 (0.9 ledger, 6 code rows: scoped re-derive `rederive_subjects`, `verify_written_only`,
  Ensembl `--groups`, `RemoteSnapshots`, `enrich(clients=, rsid_index=)`, `CacheLane.named_only` in provisioning;
  `enrich` takes all of these on 0.12.0, so each is a wrap-or-write-the-reason decision); then F295 (refuse an
  xlsx by suffix in `draft_from_supplement`, plus a sheet-to-text step); RM165 (stale ClinVar lane: plan names the
  Hub's newer release, `provision_caches` re-pulls a pulled lane); RM166 (registry 0.39 ledger + script support).
- **RM164 blocked: desk #927** (badge vs -lite logo style; held under the budget). Proposals in
  `data/interim/logos/` (sheet.png; posted 653633829). Prod amends: the person's yes per module + owners' tokens.
- **Unreleased since v0.48.46**: all of the above. A release (`scripts/release.sh X.Y.Z "..."`) is the lead's call;
  sensible after RM159 or now, a patch.
- **Upstream notes for the liaison, unsent**: G6PD still drafts no CPIC rows on enricher 0.12.0 (alleles named
  `202G>A_376A>G_1264C>G` skipped); measured 2026-12-21.
- Worktree `.worktrees/integration-ledger` is unused (at 2d51c75; all later work went on main): unlock it.

**State at 2026-12-21 ~17:20 CET (october lead, session 03da597e), the person present:**

- **RM162 gaps 2-5 carried and on main** (95c81f6; suite 1532 passed, 1 skipped): pgs floors (cf6f4d4),
  module-weights vs RM542 (5358495), reverse/`fetched_at` RM547 (9155568), placed vs unplaced withdrawal in
  `enrich_module` (f498372, red on HEAD; unplaced measured refusing both modes on compiler 0.12.0). 0.12 ledger: 9
  owed left (gaps 6-11, 13-15). Then RM161, RM163, RM159, RM160 (handoff order). Worktree
  `.worktrees/integration-ledger` stays locked for this.
- **RM164 (module logos) opened**, the person's ask in chat: -lite's nanobanana step written up in the item. Asked
  the person: skill-only recipe (default; Codex's `image_generation`, a server tool that trims/checks/logs) vs plus a
  Gemini-calling tool for Claude Code; and whether to amend prod logos after showing images. No answer yet.
- **F295** (tester, `draft_from_supplement` cannot read the xlsx `fetch_supplementary` saves): sorted **fix here**,
  unattended: refuse a workbook by suffix before upstream's decoder, and a step writing a named sheet out as a text
  table. Upstream half went to the liaison from the tester.
- **Issues are the liaison's now** (priming change 870b195, seat table drops `watch.issues`); #11's close (when the
  enricher floor reaches 0.12.2) is theirs. Seat restarted for the table change.
- october shuts down Wed 2026-12-23 08:50 CET (power cut): land long runs before.

**State at 2026-12-21 ~16:30 CET (october lead, session 74b93411), the person present:**

- **v0.48.46 released** (just-dna 0.12: format 0.12.1, compiler/enricher 0.12.0; registry client 0.39), after the
  registry lead's 653528567 (both boxes on 0.39 since 14:05 UTC, released plugin got 409). Announced (653540229),
  registry lead told (653540322); issues #10, #12, #13 closed; #11 open until enricher 0.12.2 (not on PyPI at
  15:30) is floored. RM156 ended (live on the polygon). **RM157 is unattended now**: run each field live.
- **D4 (the person, 2026-12-21)**: an upstream minor is adopted only when its integration doc is accounted for
  whole, references match upstream's schemas, routers cover new features. CLAUDE.md §8/§10/§11, memory updated.
  Ledgers `docs/adoption/INTEGRATION_0_{8..12}.md` (each heading and id accounted, `scripts/integration_ledger.py
  0.N` exits 1 only on owed rows): owed 15/11/10/11/13 → **RM163/RM159/RM160/RM161/RM162, unattended, the
  person's word: "backlog and build all the missing parts"**. Built already: routers lead to a model module
  (ade2874, 39faf9a), SYMPTOMS decodes 0.12's twelve new codes (1f5e47c), module-voice RM474 line.
- **Proven**: HIrisPlex compiles strict with our tools; an eye model built from `scaffold_module` → validate →
  compile → polygon `registry_check` works. Liaison asked (653543099) to file two upstream notes: scaffold
  companion `meta.csv` for `model_terms.csv`; no class-model drafter.
- **Not done**: LEAD.md (priming) not yet given the D4 step (CLAUDE.md carries it; via `change-priming` if wanted);
  the tester is probing v0.48.46 (653541450).

**2026-12-21 ~14:55 CET (october lead, session 74b93411):** issues #11 to #14 were answered by the cluster lead
(lines at the end of this file). Added from here: [#11](https://github.com/dna-seq/just-module-creator/issues/11)
is upstream RM595, already in enricher 0.12.1 (`pgx_draft` writes `ref` per nucleotide line at v0.12.1, none at
v0.12.0); the reporter's draft ran on the plugin's 0.11. Answered on #11 (left open until a release floors the
enricher at 0.12.2), and just-dna-compiler/lead told nothing is to build for it (653525250). Close #11 with the
0.12 release once the floor is 0.12.2.

**State at 2026-12-21 ~08:40 CET (session 74b93411), the person away:**

- **RM156 built on `build/adopt-0.12`, pushed at bd9ce52**: `variants_in_region` routes to the registry's
  `lane_range` (no `ensembl` lane here, or `JMC_SNAPSHOT_ROUTE=registry`); page cut measured against a stub built as
  0.39's `range_rows` builds its answer (upstream reader, `asdict` rows); a registry refusal says why and the
  remedy, never empty, never a local substitute. 6 new tests red on bd9ce52~1. Full suite on bd9ce52: 1526 passed,
  1 skipped (`data/interim/suite_20261221T073237Z.log` in the worktree). State: until the polygon serves 0.39, then
  one window and one cut page live with `JMC_SNAPSHOT_ROUTE=registry`, compared with the local lane.
- **Known limit, not filed**: a gene's window needs this machine's `mane` lane on either route (the registry serves
  no span; rebuilding `gene_span`'s union from keyed `mane` rows would be a second upstream reader). File an S to the
  registry for a span route only if a real author hits it.
- **Audited** (fresh Opus): fixed in 0578e54 (open_world_hint true, stale "no registry lists a window" in
  module-draft/routing/research, httpx and shape errors refused with route and remedy; 3 new tests red on bd9ce52).
  Suite on 0578e54: 1530 passed, 1 skipped. Left: the registry's `release` is dropped (RM158's); the stub mirrors
  `range_rows` rather than calling it (server needs fastapi + lane setup). Liaison told F177's row is stale
  (653439958). Enricher still 0.12.1 on PyPI at 08:38. Everything else in the 08:20 block stands.

**State at 2026-12-21 ~08:20 CET (session a8dc83ee), the person away:**

- **`build/adopt-0.12` at f310dd4, pushed** (main merged in at dd7e164). Full suite on 654e01b: 1521 passed,
  1 skipped, 1 failed (the `snapshots` group estimate, re-measured to 10696 in f310dd4, toolbox tests green); log
  `data/interim/suite_20261221T071801Z.log` in the worktree. RM156 marked unattended on the branch (654e01b).
- **The owed-before-merge list is done** (cebf88f, bc9f1d4): format 0.12.1 moved only release records and
  `validate_allele`'s docstring (S222, already taught); reference examples byte-identical at v0.12.1 (README says
  so); **enricher `!=0.12.1`** (S229 is the enricher's, not the compiler's; the old note's `compiler!=0.12.1` was
  the wrong package). `resolution.md` point 5 corrected: compiler 0.12.0 compiles a placed withdrawal in both modes
  with `rsid_retracted_but_placed` (measured on `assets/dbsnp_withdrawn_rsid` via the CLIs); unplaced still
  refuses (upstream's word). No other "withdrawn always refuses" claim found in skills or docstrings.
- **RM157 built** (21a1585 → 0f0b240): remote `unreadable` lane + reason; `lookup_variant` `source` /
  `rsid_live_asked` both routes; `remote_draft` `withheld` / `withheld_brackets` uncoalesced, `caid_unresolved`
  remedy; `lookup_identifier` trait `consider`; `lookup_old_assembly` `starting_here` / `service_error`; D3 taught
  (module-publish, SYMPTOMS); field guard for `CacheLaneStatus` / `VariantHintReport`. Each test red on HEAD.
  **None run against a live 0.39**: the rehearsal checks them. State: until the polygon serves 0.39.
- **RM158 filed** (unattended): carry the instance's lane `release`. **RM156** (route `variants_in_region` through
  `lane_range`) is now buildable on the branch: client 0.39 is adopted there.
- **Owed at the next upstream move:** enricher 0.12.2 (not on PyPI at 08:00) lifts S229: then floor compiler
  0.12.1 + enricher 0.12.2, drop `!=0.12.1`, and update `assets/cyp2c9_null_ref_sites/README.md` and the haplotypes
  dossier for RM595 as shipped (ref from the allele stating every site, CYP2C19 `*38`; liaison 653378092).
- **Tell the liaison**: F249's interim can come out of `just-dna-format-pending-fixes.md` once this branch
  releases (RM558's `consider` is in our lock and carried, d9bad7c).
- **Correction owed to the person** (first line of the next report): the 06:10 report said registry 0.39 was "not on
  PyPI" and forced compiler 0.12.1; both wrong (a non-existent package name was queried).
- **Next, in order:** RM156 on the branch; once the polygon serves 0.39 (schedule:
  2026-12-23 03:00 CET; read `/api/v1/version` first), rehearse incl. RM157's fields, tell the liaison
  "rehearsed", merge, release within the hour of production moving (backstop 2026-12-26 03:00 CET); close
  [#10](https://github.com/dna-seq/just-module-creator/issues/10).

**State at 2026-12-21 ~06:10 CET (session c8e2d30d), the person away:**

- **RM148 merged into `build/adopt-0.12`, pushed at 6a6e295** (fast-forward; it lands on main with that branch).
  The audit list is fixed (e05d15f, 6a6e295): whole-position pages whose `next_step` is always a window, a position
  fuller than the limit asks for a larger limit, `chr7` echoed as `7`, non-primary contig and start<1 refused, the
  registry-route wording, upstream's `SPAN_REASONS` plus our argument names, unreadable core/lane named. Every new
  test red on c9bc8dc; 23 region tests. Full suite on e05d15f: only the registry roster fails, 1509 passed.
  Live walk of MTHFR on the real lane: pages 998/999/999, no overlap. Wrong-schema core's raw DuckDB error went
  to the liaison, filed and answered as S230 → RM618. Plan: RM148 `until 2026-12-26`; RM156 (route through
  `lane_range`) `until` client 0.39 adopted. Worktree `.worktrees/build-rm148` unlocked; `build/rm148` stays until
  the person removes that worktree (`git branch -d` refuses a checked-out branch).
- **0.39 adopted on `build/adopt-0.12` (~07:50 CET), pushed at 5f0ddd2.** Main merged in (92eab7e), override gone,
  `just-dna-registry>=0.39.0` (15e6fe0). The client floors only format (0.12.1); compiler/enricher sit under its
  `server`/`compiler` extras, so our lock keeps both at **0.12.0 and S229 never reaches us: compiler 0.12.2 no
  longer gates anything here** (the earlier "the trio at 0.12.1" reading was the server's floor). Suite at 5f0ddd2:
  1513 passed, 1 skipped (the roster test green). The one new red was the `/check` partition guard on
  `rsid_warnings`; read now (5f0ddd2) and SYMPTOMS' WITHDRAWN entry corrected. `catalog_score_terms.csv` is in
  the installed `RECOGNIZED_SPEC_FILES`. Remaining 0.39 wire items (hint fields, `withheld`, D3) are RM157,
  `unattended`, to build on the branch before it lands.
- **Owed before the merge (branch now f32fee2, format floored `>=0.12.1`):** (a) read format 0.12.1's changelog
  and re-read the liaison's 653378092 / 653378660 for its format half (only the compiler half is superseded);
  diff `assets/reference_examples/` against format `v0.12.1` and update its README and the changelog's `v0.12.0`;
  (b) grep `withdrawn` in `skills/` and tool docstrings for other "always refuses" claims; (c) weigh
  `just-dna-compiler!=0.12.1` with its reason so `uv lock --upgrade` cannot take the S229 release.
- **Next, in order:** the owed list above and RM157 on the branch; then, once the polygon serves 0.39 (both instances 0.38.8/format 0.11.0
  at 07:55 CET; the liaison's schedule says polygon 2026-12-23 03:00 CET), rehearse, tell the liaison
  "rehearsed", merge to main, release within the hour of production moving (backstop 2026-12-26 03:00 CET); close
  [#10](https://github.com/dna-seq/just-module-creator/issues/10). The liaison's 653378092 / 653378660 (0.12.1
  trial) are superseded. Daily line: posted 2026-12-21. Kit pin moved to v0.1.398 (overlay, untracked).

**State at 2026-12-21 ~00:55 CET (session 85f0ab30), the person away:**

- **`build/adopt-0.12` pushed at 972fd27** (worktree `.worktrees/build-adopt-0.12`). On it this session:
  c75febe `verify_caches` named in `registry_caches`' description and `module-101`'s routing paragraph (module-start's
  cache text skipped on purpose: it is the first-run offer, not the "a tool behaves oddly" step). 972fd27
  `refresh_sidecar` re-asks the PGS Catalog: `catalog_score_terms.csv` joins `ROSTER` through `enrich`, a score
  `enrich` reports unserved (digest None on `result.catalog_scores`) restores the capture, the roster test reads
  `DERIVED_TABLE_MODELS` too, `compare` reads the table through `ROSTER` (out of `SIGNED_ONLY`). Tests red on HEAD,
  and the partial guard shown red with `unanswered=None`. Suite before compare's move: 2 failed (the registry roster,
  expected until client 0.39; compare's one-reader test, then fixed); compare + refresh + compare_published 94 passed
  after. Full suite on 972fd27: 1 failed (the registry roster only), 1487 passed (`data/interim/suite_20261220T224956Z.log` in the worktree).
- **On main, unreleased:** f73429b (issue [#10](https://github.com/dna-seq/just-module-creator/issues/10):
  `registry_publish` returns this publish's receipt, appends, keeps the earlier as history; answered on the issue,
  left open until released), 61eb391 (D3 in `docs/DECISIONS.md`, from the seat-builder's forward 653353108,
  answered). Plus the earlier 46183fc, ce0abaf, e140b10, 15a0f01, 4913c75. Merge main into the branch before release.
- **Next, in order:** registry client 0.39 (unchanged, below); nothing else open of the handoff's three.

**State at 2026-12-21 ~00:05 CET (session de59a2e1), the person away:**

- **0.12 adoption, `build/adopt-0.12`, pushed at d0dac1d** (worktree `.worktrees/build-adopt-0.12`). Full suite on
  d0dac1d: 1 failed (the registry roster test, clears with registry client 0.39), 1485 passed
  (`data/interim/suite_20261220T220645Z.log` in the worktree); whole-project pyright clean.
  Owed-before-merge items are done, save registry 0.39 below:
  - c47c320: `draft_from_supplement`'s `withheld` counted upstream's `indel event needs review` note (a term that IS
    written) as refused; fixed, zero-coefficient drops counted as not written, a run whose total disagrees with
    upstream's `refused` + zero says so. Test red on HEAD. Group-classification gap handed to the liaison (653348461).
  - dfe92f0: `assets/reference_examples/metaprs_cad` from format v0.12.0 (binds PGS002262); compare's Catalog signature
    measured on it (two producers + a tampered weight moves only that fact). Live online `enrich_module` on a scratch
    copy: `verified` against the pin. Offline says `unverifiable` with the digest, by upstream's rule.
  - e885751: **`verify_caches`** wraps `cache verify` by S226's safe route (explicit `lane.resolve()` directory per
    lane; RM612 fixes the CLI upstream). `lanes` required, offline refuses (Hub listing), no `--repair`. Liaison told
    (653350336). d0dac1d: an `occupied`/`stale` lane (`resolve()` None) is checked where `cache status` looked
    (`lane_state`), and the repair command pins the lane's variable (the bare CLI misses `.env`, S226). Run live
    through the client: dbsnp_history `equal`, mane `cannot_say`, ensembl_rsid_index `absent`, `intact` null.
- **Next, in order:**
  1. Registry client 0.39 (PyPI due 2026-12-22 12:00 UTC): drop `[tool.uv] override-dependencies`, `uv lock`, full
     suite, rehearse on the polygon once it serves 0.39 (2026-12-23 03:00 CET), tell the liaison "rehearsed", merge,
     release within the hour of production moving (backstop 2026-12-26 03:00 CET). Never merge with the override.
     Whether `metaprs_cad` (510 + 540 terms, its compile says `resolution_subjects=0`) meets the 500-subject cap
     online is unknown until tried; else rehearse a small module.
  2. Open item from the advisor: no door re-asks the Catalog for stored terms (`enrich` passes no `rederive`); the
     dossier says so; whether to expose it is a new item, unfiled.
  3. `verify_caches` is not yet named in any skill (module-start's cache text, `registry_caches`' docstring): small.
- **Unreleased on main**: 46183fc, ce0abaf (F286), e140b10, 15a0f01, 4913c75; they ride the 0.12 release.
- Issue [#9](https://github.com/dna-seq/just-module-creator/issues/9) open until compiler RM592 + RM593 are in our lock.
- **D2**: a second lead instance runs on the cluster machine (antonkulaga/desk#109 open). Fetch before pushing.
- **october shuts down Mon 2026-12-21 08:50 CET**; everything above is pushed. `.worktrees/adopt-0.11` is old, not
  mine, untouched.

**State at 2026-12-19 ~23:00 CET (session df6edd68):**

- **On main, unreleased: 4913c75**: the F284 `blocking` line and F171's `compile_module` next step no longer quote
  the compiler clause RM584 removes (liaison 652246274); both read under 0.11 and RM584. Suite 1452 passed.
- **Desk #885, #886 built and withdrawn** (D327 hand run, agents-kit/builder 652936544): `scripts/suite.sh`
  (75ce8b0) and `scripts/release.sh VERSION "summary"` + `scripts/installed_compile.py` (41d1a52). **Release with
  `scripts/release.sh`**; its first whole run is the next release. Announcement, notes and state stay by hand.
- **Desk #808, #884 adopted and withdrawn, my habits now:** a held kit release gets a reaction, no status line, and
  the batch's move is reported once when it lands; a stop report at the usage limit is 8 lines at most.
- **Kit v0.1.389** (supersedes v0.1.388) is held for the daily Claude batch, due 2026-12-20 03:37 CET:
  `bin/move-to-tag.py --take v0.1.389` when the watchdog says.
- Registry 0.38.6 live on both (S44/F278 fixed); the liaison's 2026-12-22 bump takes the client.
- **`/data` now mounts with `fmask=0022`**: files a checkout writes are 664, so `scripts/*` lost their x bit on disk
  (git's index still says 100755). `chmod +x` restored them here. `/data/sources/CLAUDE.md` still says every file
  looks executable; that file is the person's.

**State at 2026-12-19 07:30 CET (session 8cd608eb):**

- **F284 fixed on main, unreleased** (c32091c, fc5bd91): under strict, a `blocking` line right under the errors line
  names the rows whose cause the registry gave and says the compiler's cache/no-strict remedy does not cure them.
  One anchor for the refusal, `dryrun.UNPLACED_REFUSAL`, shared with F171's `compile_module` next step. Tried live
  on the polygon with the tester's probe (`data/interim/f284_live.py`, `.log`): names rs2152382691 and rs429358
  only. Moved to `previous_issues.md`. Compiler half handed to the liaison (652042966, pinged `wait:` 652045641).
- **Retro items built** (desk updates posted): #812 `scripts/red_against_head.py` (73dca2a, f70b237), #809
  `scripts/move_finding.py` + test (9555940), #810 `scripts/commit_check.sh` (a5e2331), #813
  `scripts/reinstall_plugin.py` (405c04f; its first whole run is the next release). CLAUDE.md names each.
  **New scripts committed with `git commit --only` lose the exec bit**: stage with `--chmod=+x` and commit plain.
- **Released 0.48.44** (bump 8ff0b12, tag `v0.48.44`): suite 1452 passed on fc5bd91, polygon `release_check`
  verdict true (`data/interim/release_check_0.48.44.log`). Reinstalled 07:34 CET (session 747244a9) after the
  tester's RM151 report (d9f1a9f: holds, nothing filed): `scripts/reinstall_plugin.py`'s first whole run exit 0,
  settings key order put back, installed 0.48.44 = pyproject (`data/interim/reinstall_0.48.44.log`). `fto_bmi`
  compiles strict through the installed copy, fully resolved 3/3 (`data/interim/fto_bmi_0.48.44.log`, driver
  `data/interim/call.py` with `JMC_PROBE_PROJECT=<install>`). Announced `wait:` (652048042): the tester's F284
  recheck done (below). F191 still reproduces on 0.48.43 (tester, d9f1a9f); upstream's.
- Liaison filed F284's compiler half as **S220** (652046553); answered as their **RM584**, a patch proposed for
  their pm to size (652049385). Our `blocking` line stays until RM584 is released and in our lock.
- **0.48.44 rechecked by the tester on the installed copy** (01d5f96, 652213540): F284 holds (strict names
  rs2152382691 and rs429358 only; strict=false unchanged). Nothing owed on 0.48.44. The tester had sat idle 9.5 h
  after its 07:36 reload until woken (652212645): after asking a recheck, check it started.
- **Kit v0.1.388** is held for the daily Claude batch, due 2026-12-20 03:37 CET; the watchdog says when to take it
  (`bin/move-to-tag.py --take v0.1.388`).
- `/data` writes ran at ~1 MB/s this morning (sysadmin, 652036895): a fast-forward took 7 minutes. Long timeouts.

**State at 2026-12-19 ~08:20 CET (session 1e01a4d9):**

- **Released 0.48.43** (tag `v0.48.43`, `0c3e748`): RM154 (eee9847) and RM151. Full suite 1446 passed + the one
  failure fixed (the `publish` group's size estimate, re-measured to 11590 with `data/interim/measure_groups.py`);
  polygon `release_check` verdict true (`data/interim/release_check_0.48.43.log`); reinstalled at project scope,
  `launch.py prepare` complete, `fto_bmi` compiles strict through the installed copy; `.claude/settings.json` key
  order restored after the reinstall (content equal). Announced (652025741, `wait:`): **the tester's recheck is
  owed**, RM154 proven only on built reports and the recorded polygon answer, never a live strict refusal.
- **RM154 design**: `dryrun.read_always_run`; `unresolved` holds variant keys, the causes rsIDs, so no remainder is
  computed. `placement.not_checked == "nothing_to_check"` lists nothing (upstream's honest non-answer).
- **F274's owed rerun done** (Europe PMC up, 08:15): all six cases found (`data/interim/f274_after.log`); nothing
  left on F274.
- **Next, in order:** retro items when the person is away (#812, #809 first, "Retro items" below); the tester's
  0.48.43 recheck when it lands.

**State at 2026-12-19 ~07:50 CET (session d5febe93):**

- **RM151 done on main, unreleased: bd25e12** `lookup_variant(allele_ids=true)` → `clingen_alleles` (LitVar's CAIDs
  for an rsID, four states, a refusal since the coverage check accepts a recorded CAID from the same list). LitVar
  connection opens lazily (`NetworkServices.litvar()`): the suite's socket guard counts an `httpx.Client` built at
  server start as egress. Gate: NCBI keyless interval via `EutilsSettings(api_key="")`, shared with `ncbi_gate` when
  that is keyless. Tried live (BRAF rs113488022: 3 CAIDs). 10210f4 fixes RM153's test for pyright (was 2 errors).
  Suite 1426 passed. Merged the tester's 19afe9f (07e2557), pushed.

**State at 2026-12-19 07:05 CET (session f076ae5c):**

- **Released 0.48.42** (tag `v0.48.42`, `503d54b`): RM153 (7e7e7e8), the busy registry (ea413ed), RM149, F268's half,
  `list_supplementary`'s publisher fallback. Suite 1415 passed, polygon `release_check` verdict true, reinstalled at
  project scope, `launch.py prepare` complete, `fto_bmi` compiles through the installed copy. Announced (652014194):
  **the tester's recheck is owed**. Its 0.48.41 rerun holds (3fb0573).
- **RM153 done:** `net.StoppableGate` + `new_atlas_client`, `passes._until_stopped` (abandon the thread, set `stop` on
  cancel). Proven on a stub only, never the live Atlas.
- **The busy 503:** `targets.instance_note` reads `503 spec_memory_busy` (registry 0.38.5); liaison told (652012795).
- **Claude Code 2.1.349** no longer installs a project-declared plugin on open: README already installs explicitly;
  CLAUDE.md §11 line added (ea413ed).
- Compiling through the installed copy: use `uv run --no-dev --project <install>`; without `--no-dev` it added 12 dev
  packages to that copy's venv (harmless).
- **Next, in order:** RM151, RM154 (docs/ROADMAP.md); rerun F274's two cases when Europe PMC answers
  (`data/interim/f274_live.py`); retro items when the person is away (#812, #809 first).

**State at 2026-12-19 06:40 CET (session f1f3d6bd):**

- **RM149 done on main, unreleased: 626dbfc** `write_provenance_quote` (F45 moved to `previous_issues.md`). Verbatim test is upstream's `quote_matches`; title from `lookup_citation`, compared on letters and digits (the live Sherloc title has an en dash, PubMed a hyphen); abstract miss, nothing retrieved and unread title refuse as unchecked; re-read under a `FileLock` in the capture dir after the network. Live-tried on an HFE copy (PMID 28492532). Full suite 1410 passed; pushed. **Unreleased now: 38344d5, ab6be0c, 626dbfc**: release with the next batch.
- **New, mine, `unattended`** (liaison 652009094): registry 0.38.5 (live on both) answers `/validate`, `/check`, `/derived`, `/drafts` with `503 spec_memory_busy` + `Retry-After` when out of memory, spending no token. Check `registry_validate`, `registry_check`, `remote_derive`, `remote_draft` say "busy, retry after N s", not a bare HTTP error.
- Liaison filed compiler S216-S218 (F280-F282), registry S43 (F277 + the titles_as_quotes point), S44 (F278).
- **Next, in order:** RM153 (read compiler S210 first), RM151, RM154, the 503 item above; rerun F274's two cases when Europe PMC answers; release; retro items when the person is away (#812, #809 first).
- The server instructions are at 2050/2012 if one line is added: no room there; put detail in skills.

**State at 2026-12-19 06:20 CET (session cc0583cf):**

- **On main, unreleased: 38344d5 and ab6be0c.** ab6be0c is F268's half: `enrich_module` names each `resolution.csv`
  row a run dropped (`resolution_rows_dropped`, null when not counted) and prints a `source=manual` one whole in
  `warnings`; the `note`, `cli_map`'s `--rederive` sentence and `module-enrich` say what runs. Tried live offline on an
  HFE copy with S212's two rows: 15 lines to 13, both named. F268 stays open in `dogfooding.md` as upstream's (S212:
  their sentence fixed on main, RM569 proposed, none released). Release both with the next batch. Full suite 1399 passed; pushed.
- **F274 rerun (2026-12-19 05:5x):** the Nature case (10.1038/s41588-018-0183-z) now `publisher_pattern`, as expected.
  Springer 31049640 and BMC 10.1186/1471-2350-14-75 met Europe PMC 503 again (curl timed out too): unchecked, not
  passed. Springer fell back to the pattern with the same two files; BMC's legacy DOI has no ESM stem, so
  `not_determinable` with its reason, which is honest (old BMC ESM names are not derivable from the DOI). Rerun those
  two when Europe PMC answers: `uv run python data/interim/f274_live.py > data/interim/f274_after.log`.
- **Run suites off `/data`** (sysadmin 651995288: `/data` at 100 % busy; `/tmp` is a 65 GB ext4 elsewhere, and
  `~/data/sources/just-module-creator` is an SSD copy, at 7d1cf9b, not ours to drive without asking the sysadmin).

**State at 2026-12-19 05:55 CET (session 389583a6):**

- **On main, unreleased: 38344d5** `list_supplementary` asks the publisher's pattern when no listed file is served
  (the NIHMS author-manuscript case, item 1 below done). Full suite 1397 passed; tried live through the tool on
  10.1038/s41588-018-0183-z: Springer's MOESM1/MOESM2 found, the deposit's names in `notes`. The six `f274_live.py`
  cases: four unchanged; the BMC and Nature ones met a Europe PMC 503/timeout on that run, so rerun them
  (`data/interim/f274_live.py`, baseline `f274_before.log`) when it answers. Release with the next batch.
- **Desk #807, #809-#813 taken** (label `taken`, 2026-12-19); they are the Retro items below, still to build.

**State at 2026-12-19 05:00 CET, after 0.48.41 (session 0244cc96):**

- **Released 0.48.41** (tag `v0.48.41`, `e91eb60`, merged with the writer's 0845bbb in 5b2d40b): F280-F282 (our halves) and
  F283. Full suite 1389 passed in the run; its 4 failures (the manifest version, bumped mid-run, and two Codex installs
  timing out at 300 s on the failing `/data`) passed rerun alone after `uv sync`, 12 of 12. Polygon
  `scripts/release_check.py` verdict true. Reinstalled at project scope from GitHub, `launch.py prepare` run, and
  `assets/fto_bmi` compiled through the installed copy (start 4.8 s). Announced (651982285); **the tester's recheck is owed**.
- **Never bump the version while a suite runs**: the manifest tests read the installed metadata and fail.
- **The tester's F265 recheck holds** (002f039); its `claude -p` and Codex halves are still the tester's.
- **Cold import settled, nothing to build (2026-12-19):** on a copy of the installed 0.48.40 on `/` (sda2), four rounds at load
  14-22: warm 2.8-3.4 s, cold 3.9-6.3 s (109 MB read), cold after a parallel read-ahead 1.3 s + 2.8-4.3 s. The 241 s of
  2026-12-16 was this clone's `.venv` on the failing `/data` disk, not the server. No roadmap item;
  `data/interim/f265/cold.py` and `cold_root.log` keep the method and the numbers.
- **Machine:** `/data` is mounted again but still failing (sysadmin 651966653): keep writes there small; it will be
  reformatted (their RM5), `uv sync` after. **October shuts down Mon 2026-12-21 08:50 CET** (power cut 09:00-14:30): push
  before. The scratchpad does not survive a reboot: keep logs and helpers in `data/interim/`.
- **Kit pin v0.1.387.** Helper: `data/interim/move_finding.py F# "status"` (this machine only).
- **Next, in order:**
  1. ~~`list_supplementary` NIHMS~~: done in 38344d5.
  2. ~~`enrich_module`'s `note` (F268's half of ours)~~: done in ab6be0c. Plan (2026-12-19): snapshot `resolution.csv` by
     `hints.key_fields("resolution.csv")` (`variant_key`) before the run, read it after, report the dropped keys in a
     new `EnrichReport.resolution_rows_dropped` with status/source, a warning that prints a `source=manual` row whole
     so it can be restored, and reword `_REGENERATE_NOTE` and `skills/module-enrich/GUIDE.md` line ~258 (a row no
     table names is dropped by enrich, not kept). Test with a faked `passes.enrich` that writes the file without the
     orphan rows, as upstream does (asset `assets/resolution_leftover_rows_longevitymap`).
  3. RM149, RM153 (compiler S210 is fixed on their main, unreleased: read it first), RM151, RM154.
- **F262's upstream half** is compiler S211 (the liaison, 650494299); `_scoped_redundancy`'s column half comes out when
  it is in our lock.
- **Upstream, the liaison's:** compiler S207 → RM562, S208, S209 (F258, fixed on their main as RM564), S210 (Atlas
  cancel and late `max_rows`); registry S42 (the polygon's validate and publish disagree on another account's rows).
- **-lite's lead** (650469577) was told its sessions run plugin 0.43.0; on 2026-12-15 three such servers still ran.
- **The full suite took 12 minutes** on a busy machine that evening, 4 on a quieter one: run it in the background.
- **Released 0.48.38** (tag `v0.48.38`, `f971230`), installed at project scope, announced (650459885).
- **S201 answered (liaison 650450137):** "compile into a scratch dir and read manifest.json" (1.2 s on HFE). Ours to
  decide whether `compare_to_published` moves to it. S200 → their RM556 (minor). The liaison filed S205-S207 (c463124).
- **Liaison running again** since the 17:59 restart (seen working in pane `w9:pA`); desk #823 withdrawn as moot.
- **Helpers** live only in the scratchpad: the handoff of 2026-12-15 04:40 carries `move_finding.py` and `cut.py`
  (desk #809 asks to make them `scripts/`). Stage `docs/dogfooding.md` by blob when the tester may be editing.
- **Kit pin v0.1.383** (moved 04:27, automode check exit 0).
- **Released 0.48.36** (`6f40710`): F233, F234; tester rechecked it on the installed copy (e82a494), all hold.
- **Cache path:** moved to `/just-dna-cache` 2026-12-14 (CLAUDE.md §11, 4ae7d67). `.env.template` line 140 still
  gives `/data/just-dna-cache` as an example; left as an example.
- **Released 0.48.35** (tag `v0.48.35`, `294c4e5`): F230-F232; the tester's recheck of it is owed (2a27aa5).
- **0.48.34 released and rechecked** by the tester on the installed copy (8ffb895): all nine hold. Announced
  (650167276).
- **Retro of 2026-12-12/14 filed**: epic desk #806, questions #807-#813 (#808, the held-release habit, waits for a yes).
- **Worktrees:** the sysadmin was told all seven of mine are DROP (650158373); their pass is 2026-12-15 20:00 CET.
- **Backup of `data/interim` + `data/output`, `blocked: the person`** (script
  `~/.local/state/agent-seat-blueprints/just-module-creator-lead/backup.sh`).

- **Released 0.48.33** (tag `v0.48.33`, `ffdd136`, 2026-12-13): **just-dna 0.11 adopted** (`adopt-0.11` merged, bf730d7) with registry client 0.38.0, because both instances moved to format 0.11 that afternoon and 0.48.32's guarded calls answered 409 (issue #8 from Anton, answered and closed). Also carries c494990 (`sequence_uri` takes a seqrepo service) and the Codex README note. 1217 passed, 1 skipped; live polygon `registry_check` `valid: true`, no 409; prod unchecked (no token saved here). Reinstalled here at project scope (0.48.33). Tester's recheck owed. Worktree `.worktrees/adopt-0.11` unlocked; branch `adopt-0.11` merged, left with it.
- **The tester rechecked 0.48.32** (8445201): every finding of ours holds fixed. **F220, our half, `unattended`**: the F216 warning is silent when a pass adds a row for a gene already present (ClinGen's dosage keyed `(gene, dataset)`, the dataset its file's date line; `assets/clingen_dosage_daily_rows`). Upstream answered (S196 → compiler RM540, a proposed patch, candidate (a): a gene whose newest row has the same ratings counts as covered), so once RM540 is in our lock a re-run adds no such row and our half is moot: `waits until` RM540 ships, then close it with the tester's recheck.
- **Compiler 0.11.1 will not be published** (compiler liaison 649615778): RM518, RM520, RM525, RM526, RM532 and RM533's warning half ship in 0.12.0; read every "ships in 0.11.1" above as 0.12.0.
- **Registry client 0.37.0 in our lock** (liaison f13ee9f): nothing of ours comes out; registry S39 had no code mitigation, and the conftest one is format-tree S39 (F35), still open (told the liaison, 649646650).
- **Codex 0.176 hides skill descriptions** (liaison 9cd4f6d): the README now names `features.omit_skill_descriptions = false`; names and server instructions unchanged (the names are the person's pinned menu; the instructions already say to load `create-module`).
- **Kit pin v0.1.372**; v0.1.373 to v0.1.375 held for the daily Claude batch due 2026-12-14 04:27 CET (the watchdog says when).

- **Released 0.48.32** (tag `v0.48.32`, `9b9fbb9`): the tester's F201–F219 batch, every finding of ours (F201–F203, F206–F210, F212, F216, F217, F219, plus the review pass fc8a9e6); F215 (compiler S194 → RM534) and F218 (S195 → RM535) stay open in dogfooding.md as upstream's. Polygon `release_check` verdict true; 1213 pass; reinstalled at project scope (0.48.32); announced to the tester in `#just-module-creator>releases` (649513056), its recheck owed. Benchmark runbook: JMC_CONFIG_FILE per run (af117de).

- **Released 0.48.31** (tag `v0.48.31`, `a35e7c5`): F198's own half and F200; polygon `release_check` verdict true; 1183 pass (the 2 `test_codex_install` failures are the /data/uv cache); reinstalled at project scope; announced in `#just-module-creator>releases` (649072218). Tester's recheck on the installed copy (da274e9): F198's half holds; F200 owed until ClinGen's export answers (the tester's).
- **F198's upstream half**: RM518 is on compiler main (3243c03a), ships in 0.11.1, the liaison's to track; it reaches us with adopt-0.11.
- **0.12 adoption, `waits until` 0.12 is cut and both instances serve it** (the liaison's preview of b733e100, 45f8672; items in `docs/UPSTREAM_COMPILER.md`'s Read mark entry): the doctored panelspec fixture (RM517); four texts that say `genes_unmatched` counts any row (0.12: only rows under the block's significance); wrap `variants_in_region` (RM489), which is the region reader RM148 / issue #7's search half waits on. Trial branch `liaison/try-0.12`.
- **Open, upstream, waiting:** F191 (online, a dbSNP-unsupported rsID stays `live`, so F190's warning fires offline only) → format S186 → RM515, a minor placed in 0.12. Registry S39 (`hint_variant` sends `start=''`, so our `frequencies=true` path always falls back) fixed in registry 0.37.0; our client stays 0.36.0 until an instance serves 0.37.
- **Machine:** the `/data/uv` cache has files the 12-09 chkdsk truncated; a fresh venv needs `uv sync --no-cache --reinstall-package fastmcp-slim --reinstall-package cyclopts --reinstall-package opentelemetry-api --reinstall-package pydocket`, and `test_codex_install` fails until the sysadmin sweeps it. `/data` moves to a new SSD on 2026-12-11; the clone path may change.
- **Kit pin** v0.1.366 (Claude). **Sync to main** (Anton, 2026-12-11): this clone's state posted in `#just-module-creator>sync to main` (649485119); adopt-0.6 and preview-0.7 deleted here (merged). Not in my ledger: the cluster lead's 649454830, so the post was written from its notes line. The v0.1.361 Codex marketplace move exited 3 ("Codex daemon: No such file"), the machine's tooling seat's. **Shared clone caution:** `git commit --only` takes a named file whole, so a peer's uncommitted hunk in it rides along (fe42287 carried a liaison line; told them). Run `git diff` on each named file first.

Released 0.48.26 (tag `v0.48.26`, `a313e4b`, 2026-12-01): F182 (`par_twins_dropped`, `keep_par_twin` on `enrich_module`) and the liaison's weekly bump (fastmcp 4.2.6, httpx 0.29.0); polygon `release_check` verdict true; 1141 pass; reinstalled at project scope. Tester's recheck owed. F183 → format S171, F184 → S173 (my call: file, not filter here; RM494 on their main only warns on SHOX, so on 2026-12-03 the liaison filed S174, answered as RM495, a minor placed in 0.12, drop-vs-mark decided at their interview), F185 → S172, all the liaison's. Desk #513 withdrawn (the base settles it); #512 stands. Kit pin at v0.1.339 (2026-12-06 batch); kit #838 (the clone the batch skipped) closed in v0.1.322, and the forge-mirror misroute (kit #819) is gone: the duty has no holder here. On main since 0.48.26: 21af1ed (`--keep-par-twin` mapped in `cli_map.FLAGS`).

Released 0.48.25 (tag `v0.48.25`, `ef9ed0c`, 2026-11-30): F178 (authenticate's remedies), F179 (coordinate-key ClinVar warning, upstream S169 → their RM490, patch), F181 (`different_events`); F180's half weighed as no change (S170 → their RM491, patch). Tester rechecked F178/F179/F181 on main before the cut; polygon `release_check` verdict true; 1140 pass. Tester rechecked 0.48.25 whole at the tag (852f931). The @just-dna install record vanished once at 18:44Z (cause unknown, did not reproduce); reinstalled. RM148 waits until 2026-12-06 (S168 → RM489, registry S37 placed). Previous: 0.48.24 (2026-11-29).

Issue #7 (2026-11-29, antonkulaga: Ensembl variations dataset): answered on the issue. Verification already reads that dataset (`ensembl` lane; `lookup_variant`, `enrich_module`); search by gene/region is RM148, waiting on an enricher region reader handed to the liaison (zulip 644574715).

Registry 0.32 adopted and the enricher floored at 0.8.8: released in 0.48.14. The RM445 cache re-pull ran on this machine 2026-11-17.
away at 05:02Z on 2026-11-05.

**0.8 adopted and released as 0.48.7 (2026-11-12, `ae11551`)**: production and the polygon both serve registry 0.30.0 on format 0.8.4, so `adopt-0.8` was merged (`d2032a4`, main's v1 GWAS-410 note dropped for 0.8.4's own `GwasRetired`) and main fast-forwarded. 923 pass; `registry_check` of fto_bmi on the polygon at those versions `verdict: true` (no production token is saved here, so production itself was not dry-run). The worktree is unlocked; the branch stays (a branch checked out in a worktree cannot be `-d`'d; removing the worktree is the person's). Still open from the adoption map: items 6-7 (the pm's), item 10's digest note (done 2026-11-15, `01800ab`: the `toolchain` lines), F116's ledger naming (F116 closed upstream; the ledger is RM31, `blocked: desk #204`), RM420's cache pull (operator's). **New, mine, `unattended`**: registry 0.30.0 parity: `derived()`'s `passes`, `offline`, `gene`, `chrom`/`start`/`end` for `remote_derive`, and `lane_tables`/`lane_rows` (a keyed lookup on any snapshot lane) as a tool; plus `rename_account`, `merge_accounts`, `create_org_namespace`. From the liaison's 0.8.4 re-run (c22a3a8), also mine, `unattended`: F105, wrap `gene_spans.genes_covering(chrom, position)` (RM259) so rows mode offers MANE genes within 512 kb as query hints for a row with no gene, where it now says `no_gene`; F139, decide whether `checks_older_than_the_last_edit` comes out now that RM423 drops stale records (read their binding first). F137's signal stays.

**Registry S28 (namespace rename): reversed in registry 0.29.0** (2026-11-11; the polygon serves it). `registry_rename_namespace` is on adopt-0.8 (`6f5e7e3`, floor `>=0.29.0`, dry run by default). The real call's dry run `test-sheep` → `test-winternewt` was refused: `namespace_taken`. `test-winternewt` is empty and held by an account not saved here (the saved `sheep` owns only `test-sheep`). `blocked: desk #255`, updated with the new options (that account's owner frees it; another name; leave it). Default: leave it. Account parity **released in 0.48.10 (`6ba23f6`)**: `registry_rename_account` (dry run by default), `registry_create_org`, `registry_create_org_namespace`; an applied rename now moves the name on the saved account (the namespace rename left it stale). `merge_accounts` and `admin_rename_account` are site-admin only (the saved `sheep` has `site_admin: false`), so unwrapped; the reason handed to the liaison for F143's parity paragraph. Registry S31 filed (uncommitted in their tree): `whoami` lists only owned namespaces and no orgs. **New, mine, `unattended`, after the 0.31 reads: the registry parity sweep.** About 30 client methods have no tool and no written abstention: `add_member`, `remove_member`, `members`, `add_org_member`, `remove_org_member`, `set_org_role`, `org_members`, `update_org_settings`, `update_profile`, `set_short_description`, `amend_changelog`, `amend_logo`, `review`, `reviews`, `delete_review`, `highlight_review`, `star`, `unstar`, `versions`, `lookup_by_digest`, `get_tarball`, `pubkey`, `import_module`, `issue_jwt_token`, `catalog_stats`, `cache_status`, `logs`, `runs`, `run_log`. Each ends as a tool or as an abstention on CLAUDE.md §5's grounds (operator, build hook, deployment-only). **Registry 0.31.0 parity: released in 0.48.10 (`6179692`, tag `v0.48.10`, 2026-11-14; wording fixed in `1ce0d5b`)**: `registry_claims` (one tool, `variant` or `gene`) and `registry_search(pgs_id=)`, floors at just-dna 0.8.6 / registry 0.31.0. Tried live on production (0.31.0, back up overnight): rs429358 five modules, nothing comparable (`no_trait 15`); MTHFR 385 claims, cut at `limit`. The polygon still serves 0.30.0, where both are refused by name (it 404s the routes and ignores `pgs_id`). Registry S32 filed and answered the same hour (their `f4eca0b`): the alias lookup is exact (`RS429358`, `chr19:…` answer empty); a patch folding case/`chr`/`-` and a minor saying whether the key matched are on their roadmap, undecided. The spelling fix is server-side: it counts when an instance we read serves it (`/api/v1/version`), not when our lock moves; then reword the S32 sentences in `claims_message`, the tool's docstring and `module-curate` (they name 0.31.0). Only the `gene_claims` quoting is client-side.

F132's leftovers: the other result models carrying upstream `warnings` (fact passes, refresh, checks) lack
`on_this_surface`; four commands are named parity gaps in `cli_map` (`clinpgx check-labels`, `alphagenome check`,
`litvar gene`, `hint recover`). Upstream answered both as format S142 → RM427 (patch + minor), 2026-11-10. Weighed and declined for now: keying
`cli_map` by RM131's warning codes (`module_not_closed` …). The codes cover validate/compile only, still need our
command→tool map, and text matching already covers every channel under a both-directions test. Revisit when
RM427's minor ships a remedy key in what we install: then key by it and drop the text match.

Upstream halves, all the liaison's: S138/RM422 (F137's compile warning), S139/RM423 (F139's writer), S140/RM425
(F142's field description), S141 (F135's conflict message). When RM423 ships in what we install, our
`checks_older_than_the_last_edit` stays (it dates records; theirs drops them) unless their per-record binding makes
it redundant: re-read then. Not done on purpose: F140's split of never-asked from asked-and-empty (no record of the
queries exists); F141's cause (unknown).


## Retro items

Owned by this seat, from retro questions that closed on their go-ahead default (rules/RETRO.md step 6).

- ~~#812, #809, #810, #813~~: built 2026-12-19 (see Now).
- **desk #807** practice: after one auto-mode classifier refusal, stop and ask once; no retries around it. In Practice.
- **desk #811** practice: after the context nudge, reset only at a unit boundary (a commit pushed, notes current). In Practice.
- **From the retro of 2026-12-28 (desk #1516), own work, `unattended`, in this order:**
  1. `scripts/release.sh`: at a refused push, merge and go on when the incoming commits touch only files no test reads,
     else rerun the suite; today it stops and steps 5 to 8 are done by hand (five releases, 12-23 to 12-25).
  2. `release.sh` refuses "adopted" in the summary while `integration_ledger.py` reports an owed or missing row.
  3. `scripts/move_finding.py`: take a status that wraps over lines, is bolded or is not "open" (F343, F344, F277 by hand).
  4. One way to wait: `suite.sh` and `release.sh` detach themselves and print the one background wait command.
  5. `docs/CHANGELOG.md merge=union` in a `.gitattributes`.
- **Practices from it:** a fix that answers an outside issue is released the same day; a fresh auditor reads every
  tool-surface change before it lands and asks which producer could emit each fixture; a choice with a default is said
  once, then taken; an upstream watcher names every package (`format`, `compiler`, `enricher`, `registry`).

Diary: LEAD_DIARY.md

## The registry parity sweep: what each unwrapped client call becomes (2026-11-14)

Measured against the installed client (just-dna-registry 0.31.0): 36 public methods no code here references.
Reads probed on both instances the same day. Built in this order, serially, each with its tests, skill row and
changelog line; the abstentions go to the liaison for `docs/just-dna-format-pending-fixes.md`.

| Client calls | Becomes | Why |
|---|---|---|
| `members`, `add_member`, `remove_member`, `org_members`, `add_org_member`, `remove_org_member`, `set_org_role` | tool `registry_members` (gated; list/add/remove/role, a namespace or an org) | 0.48.10 ships `registry_create_org` and nothing adds anyone to it. `members` needs a bearer token on both instances (401 measured), so the read is gated too. |
| `update_profile`, `update_org_settings` | tool `registry_profile` (gated) | The author's or an owned org's display name, funding URL, avatar, email. Email only as an argument the author gives, never from the session. |
| `amend_changelog`, `amend_logo`, `set_short_description` | tools beside `registry_amend_readme` | Metadata an author amends without a version bump; `set_short_description` is F59's open half. |
| `star`, `unstar` | tool `registry_star` (gated) | User-facing; no §5 ground. |
| `reviews`, `review`, `delete_review`, `highlight_review` | tools `registry_reviews` (read, anonymous) and `registry_review` (gated) | Reviews and the owner's highlight are the trust signal (§10: trust is read off the module). |
| `catalog_stats` | tool `registry_stats` (read) | Per-namespace totals; `registry_health`'s `catalog` block is the instance-wide one only. |
| `hint_old_assembly` | tool `lookup_old_assembly`, local via `just_dna_enricher.grch37.recover_rsid` | Nothing here takes an hg19 coordinate; `cli_map` already names `hint recover` as a gap. The registry hint is the same recovery proxied; no snapshot lane is involved, so there is no miss to route. |
| `hint_citation`, `hint_gene`, `hint_trait` | abstain: covered | `lookup_citation` and `lookup_identifier` ask the same sources directly. No snapshot lane stands behind them, so routing through the registry would add a third party and spend its budget with no miss to justify it. |
| `logs`, `get_tarball` | abstain: covered | `registry_download` calls `download(include_logs=True)`, which fetches the logs; a tarball is the same version in another container. |
| `versions` | abstain: covered while measured | `get_module` returned every version for every module on both instances (longest history 6). Trigger: a module past 20 versions, the client's page size; then wrap. |
| `lookup_by_digest`, `lookup_by_digests`, `lookup_by_signatures` | abstain | `registry_is_published` asks by `content_signature`, the identity that survives a compiler change; a digest moves with the build. The batch forms classify a corpus: an operator's sweep. |
| `pubkey` | abstain until an instance signs | Both instances answer `None` (measured). Trigger: one signs; then pin it in `registry_download`. |
| `import_module` | abstain | A spec archive is unpacked and published through `registry_publish`; the legacy parquet-only form has no spec for any check here to read before a permanent publish. |
| `admin_rename_account`, `merge_accounts`, `runs`, `run_log` | abstain: operator | Site admins only. |
| `assert_compatible`, `issue_jwt_token` | abstain: transport | The client calls the first itself on every connection; the second is a web session's exchange, and a static token serves every call. |

**Built, all on main and unreleased (2026-11-14), each tried live:** `registry_members` (a9fae2b),
`registry_profile` (3b12409), `registry_amend_version` and `registry_set_subtitle` (0395250, F59 closed and
told to the liaison), `registry_reviews`, `registry_review`, `registry_star` (5c2b2f2), `registry_stats`
(93d209f), `lookup_old_assembly` (c3d7785, also closing `cli_map`'s `hint recover` gap). The abstentions are
the liaison's f37c6d5. Full suite 996 passed with the Codex reinstall test deselected: earlier the same day
it timed out after 300 s on `codex plugin add`; run alone afterwards it passed in 95 s, so transient, cause
not established. Release as 0.48.11 on or after
2026-11-15. **Done the same evening:** the enricher's `diagnose_wrong_build` already runs inside `enrich` over the
ref-mismatched rows; `enrich_module` dropped its result. It now reports `build_diagnoses` and
`build_not_diagnosed` and hands `enrich` the server's GRCh37 client. Tested on a fake result built from
upstream's own `BuildDiagnosis`; not run live (a GRCh38 module with hg19 rows was not at hand).
**Fixed forward after review (same day):** a highlight is signed by the account saved for the module's
namespace (it was the default account); `lookup_old_assembly` names upstream's `unchecked`, not an invented
`unreachable`, and its client is built in `net.build_services` behind a `ServiceGate`; `registry_members` takes
its roles from `just_dna_registry.permissions` and refuses to re-role a non-member (upstream's re-role is
`add_member`, which would add them); `routing.PROXY_METHODS` no longer says this layer calls all nine.
**Also new, mine, `unattended`:** `lookup_citation` does not pass `pmcid` to upstream's `lookup_citation`, which
takes it; so `hint_citation`'s PMCID form is a gap, not covered, and the liaison's abstention reason narrows to
PMID and DOI. Wiring it needs the `withheld` logic re-read for a third identifier.
**Done the same evening:** `lookup_citation(pmcid=)` passes it through; upstream's advisory needed no logic of ours. Tried live: `PMC3498066` alone offers PMID 23128226 in `withheld`; beside the wrong PMID it warns the pair names different articles.

## Acting: the pm's milestones duty (from kit v0.1.187, 2026-11-12)

The pm seat is free, so the lead holds it (`classes/pm/PM.md`, `## Duty: milestones`) and hands it back when a pm is seated. `state`: one post kept in place, source `docs/seats/LEAD_STATE.md`, refreshed with `watchdog.sh keep lead state '#just-module-creator>state' docs/seats/LEAD_STATE.md` whenever where-it-stands, a headline result or the next actions change. `milestones`: one post per landed result. Links point at `dna-seq/just-module-creator` (the remote), not the person's own account; the first 0.48.7 post had that wrong and was deleted and reposted.

## Practice

- **A commit queued behind a long suite takes its named files as they stand when it runs** (2026-11-13: `d9651d1`, F148, swept in the F149 fix and a half-finished test, and pushed a failing test until `26009a1`). While such a run is pending, edit none of the files it names; start the next fix after it lands.
- **A change in the shared tree that I did not make is another seat's until shown otherwise** (2026-11-17: the release bump's `uv lock` showed 14 upgraded packages that were the liaison's uncommitted weekly bump, and I ran `git checkout -- uv.lock` on it; the liaison redid it as `af1f0c6`, nothing lost). Before restoring or overwriting a file, run `git status --short` and ask whether I touched it; if not, ask its seat first.

- **A check's exit code is its own, never a pipe's** (2026-11-29: `automode.py --check | tail; echo $?` said 0 while
  the check said unknown, exit 3; the same shape hid four `ask.py` refusals in the retro). Redirect to a file, then
  `echo $?`, or `set -o pipefail`. A claim of "clean" names the exit code it read.
- **The release's registry rehearsal is `uv run python scripts/release_check.py`** (exit 0 verdict true, 1 false, 3
  not run). Never a scratchpad copy: the last one died with a reboot.
- **A wake that needed nothing gets `watchdog.sh nothing` and no report; no reply ends with cleanup lines**
  (retro of 2026-11-29/30, desk #614: about 13 status reports after `nothing`, the worktree block seven times
  against the person's correction of 2026-11-26; `/seats-cleanup` lists them).
- **An issue comment is drafted in the scratchpad and each claim checked against the code before posting** (retro
  desk #614: the issue #7 comment went out overstated and was rewritten after the author was notified).
- **A test I add is run against the old code before I trust it**: `scripts/red_against_head.py FILE... -- <pytest args>`.
- **One auto-mode classifier refusal: stop and ask once**, no retry around it (desk #807).
- **After the context nudge, reset only at a unit boundary**: a commit pushed, notes current (desk #811). **A sweep of upstream for a symbol is `grep -r`**, never one directory level.
- **Diary**: `LEAD_DIARY.md`.

## Plan states (set 2026-11-05)

- RM16, RM25: waits until 2027-01-05 (rechecked 2026-12-05: nothing moved; RM16 item 3 no longer waits on upstream). RM24: waits until 2027-01-05. Each line says what is looked at then.
- RM28: shipped in 0.48.13 (2026-11-17); moved to `ROADMAP_HISTORY.md`.
- RM31: shipped in 0.48.14 (2026-11-18), moved to `ROADMAP_HISTORY.md`. Open as new items when taken up: an author's decisions from the question tool (decision 4), a live Codex run. The worktree `../just-module-creator-rm31` is unlocked and holds branch `rm31-build`; removing it is the person's, after which `git branch -d rm31-build`. Branch pushes are not in this seat's grant: two made (`rm31-trial`, `rm31-build`), named to the person.
- RM18: moved to `ROADMAP_HISTORY.md` 2026-11-16; the handout is `docs/HANDOUT-antonkulaga-modules.md`, sending it is the person's.
- The "Owed to just-dna-lite" section had been done on 2026-09-26; moved to `ROADMAP_HISTORY.md`.
- No plan watcher runs for this seat (`classes/lead/plan-watch.py`); asking the seat-builder is on the to-file list.

## Findings (the tester's inbox)

- Fixed and released in 0.48.2: F31, F50 (`5dfb942`, `7a8463e`); F119 (`84aa78f`: no test reaches a live
  `httpx` transport). The tester's probe of F31/F50 asked in `#just-module-creator>releases`.
- F34 (each publish uploads the previous `published.json`): the upload is the registry client's
  `gather_spec_files`, filed upstream long ago as registry `S5`; nothing here to fix.
- F22 (`published.json` records `owner: null`): needs a call on what "owner" means (namespace owner or the
  account that published) and whether a `whoami` per publish is worth a request on a rate-limited polygon.
  Next: the account name in the saved account is a no-request answer for a saved token; a session token has none.

## To file (unattended)

- Filed 2026-12-07: kit #985 (the issues watcher woke the seat for its own comment, possibly #165 regressed).
- pytest-xdist: on main since the 0.10 merge (72e4019).
- Plan watcher: added on the seat-builder's word (`[seat.lead.watch.plan]`), running.
- Pyright: clean since the codex-install test narrows its pipes (was 4 errors before this seat).

## First seating, 2026-11-05

- **The repository's own machinery against the kit's.** Retired: the hand-run NIGHT-RELAY protocol in
  `CLAUDE.md` §9 (the card rack, watchdog and unattended mode do it). Kept: `scripts/bench_score.py` and
  `scripts/page_budget.py` (this repository's own operational one-offs, nothing the kit does), and the
  tracked `.claude/settings.json` (it only pins the plugin, with no hooks or wakers). Git hooks were the
  samples only.
- **Watchers**: `watch.desk`, `watch.issues`, `watch.brief` started.
- **Picture**: a platypus with a DNA strand, set 2026-11-05 from the admin seat's reply.
- **`CLAUDE.md`**: read-first list names `docs/seats/README.md`; §7 says the tester finds and the lead fixes,
  and that the liaison keeps `docs/just-dna-format-pending-fixes.md`.
- **Leak gate**: `.leak_words` written (home and scratch paths, host forms of the hostname, the chat server,
  the person's joined name), `bin/leak-gate.sh install` on, tested on a sample line.
- **Open issues**: none on the repository.
- **Trust register (`docs/TRUST.md`)**: the person declined, 2026-11-05: "no, not now". Not asked again
  unless something changes what the plugin can reach.
- **Downward wake**: asked `longevity-loci/lead` in `#agent-chat>wake_from` to add `just-module-creator/lead`
  to its lead's and liaison's `wake_from`; done there in their cdd95d3.
- **Kit pin**: the version is the `seats` entry of the untracked `.claude/settings.local.json`, read there, not copied
  here (retro 2026-11-28, desk #511): on each announcement run `move-to-tag.py --take`, then `automode.py --check`
  with its own exit code; commit nothing for a routine move, and say it in one line. Open: automode --check answers
  unknown while another repo's dead seat card stays (kit #733). Taking it into this session is mine: `watchdog.sh reload`, then end the turn,
  and the kit's typer types `/reload-plugins` (the "left for the person" line `move-to-tag.py` prints is wrong, kit #306).

## Open

- **The tester and the liaison are seated (2026-11-07).** The tester is rechecking 0.48.0-0.48.2 (F31, F50,
  `remote_derive`/`remote_draft` live on the polygon). The liaison's 0.8 adoption map is in
  `docs/UPSTREAM_COMPILER.md` ("The 0.8 adoption map", `44a2880`); item 1 (the floors and the trio move) and item 2
  (the compile guide's reading of `not_found`) are this seat's, at the gate (prod serving 0.8); items 6-7 are
  the pm's. The liaison capped polars and duckdb `<2` in `pyproject.toml` (`c361614`).
- **F121** (seats resuming together lose the plugin server): kit #300 filed; repo-side repairs wait on it.
- **F128** (user-scope 0.47.0 skills; desk #229, the person's) remains open in `docs/dogfooding.md`. F126 and F132 shipped in 0.48.5; the 0.8-move list is done on adopt-0.8.
- **RM32 (an author's answers reach the ledger), `unattended`.** On main, unreleased: slice 1 and the report half of
  slice 2 (`7f70195`: answered `AskUserQuestion` counted with no text, set beside `basis="author"` decisions) and
  slice 3 (`ab441e8`: `record_decision(basis="author")` elicits approval; declined is not recorded, no elicitation
  support is `approved: null`). Tested in memory against the recorded result shape and fastmcp's own elicitation;
  no live run on either host. Left: a live run (needs a person at a session) and Codex's `request_user_input`
  once its hook payload is measured. Tester probed it (interactive Claude Code holds; F166 under `claude -p`).
  Fixed: `756ee80` (only an undeclared host reads null; by='author' bypass refused), `7d2fad5` (F166: `cancel`,
  measured as print mode's answer, is no answer seen, kept null; only `decline` drops it). Tester confirmed on 069e6a9 (046dd56).
- **Registry 0.33 parity, mine, `unattended`** (the liaison, 2026-11-18, `87c49fa`): `lane_tables`/`lane_rows`
  answers now carry `release`, `release_unreadable` and `revision` (the hub commit a remote read used), and
  `registry_lane_lookup`'s model drops them. Neither instance serves 0.33 yet (both 0.32.1). **Done** 2026-11-19:
  passed through as stated, null from an older registry; test values real (CIViC's label, its hub head).
- **Desk #255, the person answered 2026-11-18: the `winternewt` account is theirs** (relayed to the desk). Waiting on
  them to hand over its test-registry token; then dry runs (move the empty `test-winternewt` aside, rename
  `test-sheep` into it), shown before anything real. Fallback: a site admin's `merge_accounts sheep -> winternewt`.
- **The writer seat (seated 2026-11-18, 39aa78f) asked for six changes.** Done: its README row and
  `page_budget.py`'s docstring (`5f9900d`). On the desk as `blocked: desk #366` (CLAUDE.md or config, not changed on a
  seat's request): `wake_from` gains the writer, CLAUDE.md's manuscript section and reading list, §11's typesetter line
  (`~/.local/bin/tectonic` 0.17.0 runs; `tectonic-musl` is gone), `manuscript-skills@dna-seq` in tracked settings.
  Default: nothing changes.
- **Released 0.48.15 (2026-11-19, `55a42b6`, tag `v0.48.15`):** F164, F165, RM32 slices 1 and 3, F166, F93/F94
  removed, F67/F63 kept. 1098 pass; polygon `registry_check` of fto_bmi `verdict: true`. Next release no earlier than
  2026-11-20.
- **Benchmark round 4, the person's ask 2026-11-19** ("rerun eval on current plugin version and send an update to
  writer seat"; then new papers). Table 3's runs archived first (`f778e2d`, the person's "Aa" via the writer). Round 4:
  three sirt6 runs in sequence, plugin 0.48.15, model held at `claude-opus-5` (Table 3's), `claude -p --permission-mode
  auto` from the repo, briefs = `prompt.txt` + the isolation block naming "read or list", run dirs
  `data/interim/repro-bench-4/run-sirt6-{a,b,c}`. Then: leak check from the transcripts, score, census, send the writer.
  The person, on the result: "same model for reproducibility/tracking of drift. If results are same -> +1 run on
  opus-5.5 for stability testing" (`claude-opus-5-5`, same brief, run dir `run-sirt6-d`). Runner duty: "ok, tester";
  forwarded to the seat-builder for the tester's priming (tester's brief f2a4483). Round 4's evaluation handed to
  the tester too (the person: "with you or tester? The bench run"); the lead only keeps the background job running
  and tells the tester when it ends. Ended 2026-11-19 00:37Z, all three exit 0 on claude-opus-5; told the tester.
- **Desk #366's CLAUDE.md hunks reverted (`8304ac2`) on the person's word** ("revernt on 3n decision, adjust sections,
  show me the suggested changes"); wake_from and the plugin setting kept. Proposed A (reading list), B (manuscript
  section), C (§11 tectonic) shown; the person picked B and C (`2d820e8`). What they meant by "3n decision" was the
  paper: adjust the abstract and sections to the talk's eligibility criteria, and a raw link to the built PDF for
  Anton; forwarded to the writer (the paper is its).
- **Registry 0.34.1 `rotate_key`: `registry_rotate_key` released in 0.48.22 (2026-11-27); the tester rechecks it at the tag on a throwaway polygon account.** (was: waits until an instance serves 0.34) (the liaison, e633db2): wrap it as a
  gated tool; the new key is shown once and must replace the saved token in `state.json` through the backed-up
  write, read back, or the next call meets a dead key. Needs the floor at 0.34.1; both instances serve 0.32.1, so
  the tool must refuse by name on an older server. `deploy`/`deploy_status` are site-admin only (abstained).
- **F168 fixed (`8941717`), F169 mitigated (`e8d8461`)** from round 4. F169's isolation is open: find why
  `--plugin-dir <worktree>` starts no plugin server. The probe worktree `.worktrees/bench-v0.48.15` is unlocked.
- **Round 4 reruns asked of the tester (2026-11-19):** c (claude-opus-5) and d (claude-opus-5-5) read the F168
  leak, so the person's "+1 run on opus-5.5" is not met clean; rerun both on main with step 1's check. Not a desk
  question: the person's ask decides it, and quota is no drawback (kit #510).
  Done (tester 1513e9c): clean a, b, e on claude-opus-5 pair recall 1.00/1.00/0.67, f on Opus 5.5 0.67, all
  thresholds met; hold lifted. The fixture's shape left module-curate too (`f400344`).
- **just-dna 0.10 adoption: merged and released as 0.48.27 (see the 2026-12-07 10:55 line below); the history that follows is kept for its reasons.** 2026-12-07: both instances serve registry 0.36.0 on format 0.10.0, so the gate is the person's word alone; the registry client already moved to 0.36.0 on the branch (5a068a7, suite on four workers 1169 passed, 1 skipped). Meanwhile the released 0.48.26 is refused (409) by both instances for publish/validate/check/download. `blocked: desk #623` (filed 05:14 CET): default, merge and release at 12:00 CET on 2026-12-07 unless the person says wait. Full suite at 7e59aee: 1169 passed, 1 skipped (2026-12-07); earlier at f1cd4b1: 1167 passed, 1 skipped; ruff check and pyright clean at 487d607 (ruff format drift is main's too, 29 files). Done 2026-12-06 evening: 6b (`answer_usage` on lookup_variant/citation/old_assembly, the literature pass and every refresh pass; check_identifiers reaches no store-backed client), 5a (`audit_module(enriched_with=)`, `needs_rederive`; no module records its writer, format S164), 5b (`enrich_module(sequence_uri=)`, host FASTA), provisioning's per-host wording. Merges to main when both instances serve format 0.10 (both 0.9.0 on 2026-12-06), on the person's word. At the merge, also move the registry client lock from 0.35.0 to 0.36.0 (on PyPI, client surface unchanged, floors just-dna >=0.10.0) once both instances serve it; the liaison then closes F179, F180, F183, F185 and F184's warning (zulip 647562924). Done 2026-12-07: `sequence_uri` on `draft_from_cpic` and `draft_from_civic` through one shared check with `enrich_module` (7e59aee; `vrs mint` is `enrich_module`, `civic reproduce` an operator's), and pytest-xdist in the dev group (72e4019: `-n 4` 1 min 33 s against 7 min 44 s serially at 7e59aee, same counts). The original list, kept for its reasons:** 0.10 was published to PyPI on 2026-12-06 (the liaison's preview trial of branch 0.10 at 992e85b1 on adopt-0.9, #just-module-creator>upstream 2026-11-27): 1) conftest's `_hermetic_configuration` must blank `locations.ANSWER_STORE_VAR` (RM468's answer store is on by default; fixes `test_the_rs_number_at_an_hg19_position_comes_back_without_the_hgmd_record`); 2) attribution: `enrich_module` drops `EnrichResult.answer_usage` (stored vs live), and `build_services`' EutilsClient gets a store too, so `check_identifiers`' dbSNP answers can come from disk unsaid (RouteInfo must say it); 3) RM435 `StudyRow.effect_direction` into the studies dossier and module-curate, and `describe_table`'s docstring line 'never increase/decrease' rewritten; 4) RM460 `rsid_genotype_reads_as_two_events` needs a SYMPTOMS entry, and the format floor moves with 0.10 (old-reader break); 5) parity calls on `needs_rederive` (refresh_sidecar/module-refresh) and SequenceProxy fasta+file (enrich_module's sequence_uri); 6) with the answer store on, every `lookup.*` call outside an `answer_run` probes the release first, so all our lookup_* tools, not only enrich_module: `LookupClients(answer_store=...)` sets the store per host, and `answer_run` is public for one probe per batch (liaison, #just-module-creator>0.9, 2026-11-28). From the second preview (5e20ce89, liaison 644305394, ledger 121d3a4): 7) `draft_from_clinvar` must return `ClinVarDraftResult.panel_provenance` (RM265: genes, significance, snapshot sha256; the new warning says refresh it by re-running the draft); 8) skills still teach `panel:` (module-draft GUIDE, module-check, SYMPTOMS); 9) RM302 `conclusion_lay`/`conclusion_concise` into module-voice and module-curate, author-only; 10) cli_map: `just-dna-enricher fasta index`, CLI.md: fasta, ipd-imgt-hla; 11) a module-tables dossier for derived `repeat_grades.csv` (RM294), and KNOWN_REGISTRY_LAG until the registry names it.
- **Tests at nice 18: done 2026-11-27.** The person asked for it (relayed by agents-kit/lead in #agent-chat>tooling); october's guard accepts nice 15 to 19 since october-mx 979707d (D14 amended). This repo's suites run at `nice -n 18` from now; no tracked file here named the level.
- **just-dna 0.9: built on `adopt-0.9` (`.worktrees/adopt-0.9`, d38c5f9 + merge of main), 1113 pass; merges to main when both instances serve format 0.9 (both 0.8.10 at 2026-11-26), the person having said 0.9 is published.** Earlier prep, kept for its reasons: **just-dna 0.9 prep, mine, `unattended`, after the round's hold lifts** (the liaison's trial of d9c578ae, e46f560,
  `docs/UPSTREAM_COMPILER.md`): 3 of our tests fail, all ours. `cli_map._PUBLISH` needs `clinvar-gkm publish` and
  `opentargets publish`; `test_every_tool_a_mapping_names_exists` reads the new `ensembl_rsid_index` lane name as a
  tool (exclude lane names); the layered-header budget is 2 characters over with 0.8.10/0.9.0 in the version line.
  Also a stale lane (new state) plans a pull or build without saying why; `LaneStatus.stale` carries the reason.
  Wrong of me to say each could land on 0.8: `test_cli_map` also fails on a command the installed version does not
  register, so the two `_PUBLISH` entries, the header budget and `LaneStatus.stale` wait for the adoption, as the
  liaison wrote. Done now: the lane-name exclusion reads `routing.CACHE_LANES` (`2026-11-19`). The `<0.9` pin moves
  only on the person's word after both instances serve 0.9.
- **Desk #366 done (`e0801ee`)** on the person's own "Yes" in this chat, after the writer relayed "yes to all":
  wake_from gains the writer, CLAUDE.md's manuscript section and §11's tectonic line, manuscript-skills in tracked
  settings.
- **Lesson, 2026-11-18: a stray `git stash` in the shared tree.** I ran a bare `git stash` while reading a file; it
  took my seven uncommitted RM32 files (no other seat's work was in it, and no other stash existed). `git stash pop`
  put them back clean. Never type `git stash` in this clone; commit or leave the tree as it is.
- **The liaison's re-run of pending-fixes (`f032ecb`): the four lifts are done, 2026-11-18.** F93: `proxy`'s
  spelling shim out, `sidecar_write_path` asked directly (`43a36f5`). F94: `_LANE_KB`/`_DECLARED_KB` out, every
  lane priced from `approx_mb` (`3934432`). F67: decided to keep our own YAML parse, since `load_spec` raises on
  an incomplete spec the audit must read; reason rewritten and pinned by a two-sided test (`e0ea8d4`). F63:
  decided to keep the in-process claim beside upstream's `flock`, comment corrected (`18c3319`, `f974123`). The
  pending-fixes entries are the liaison's to retire or restate; told them. F59 (`set_short_description`) stays
  the pm's scope question.
- Desk #255 (the `test-sheep` rename): waiting on the person. #203, #204, #205 withdrawn 2026-11-16 as no fork (base rule, kit #510).
- The tester's probe of 0.48.1's token refusal on the polygon, asked in `#just-module-creator>releases`.

## Downstream

- longevity-loci (its liaison, 2026-11-05) stands on the plugin at 0.48.0, and its first longevitymap v2 module
  waits on our `<0.8` format cap until the registry serves 0.8. That belongs to the pm's 0.8 scope call.
- **just-dna 0.8.0 is cut and on PyPI (format, compiler, enricher; checked 2026-11-05); both registry
  instances still serve format 0.7.1 / compiler 0.7.2 (registry 0.27.0), so the deploy is what remains.** Our `<0.8` ceiling holds
  until it is published and both instances' `/api/v1/version` serve it (the recipe in `pyproject.toml`); the
  scope is the pm's. 0.8 moves the trio to polars 2 and, once their RM344 lands, duckdb 2. Until we adopt it,
  no `uv lock --upgrade` here: a duckdb 2.0-built `ensembl_variations.duckdb` in the shared cache crashes a
  1.x enricher (their RM344), and a polars change alone moves `artifact.digest`. longevity-loci capped both
  `<2` until this plugin moves. At that move, copy `assets/reference_examples/` again from the adopted tag
  (its README). longevity-loci asked for a word when we plan it: post it in `#agent-chat>upstream`.

## Seated on the cluster machine (2026-11-30)

- The lead is also seated on the cluster machine (account seat-37), on the person's word that it must run there. Another lead session commits as winternewt from another machine and is not on the chat. Desk #109 asks whether to stop it. Default: both run, and this lead reads `git log` before an item and skips any the other touched.
- Done: `8983c74`. The tracked settings take `just-dna` from GitHub; the folder source had clobbered every consumer clone's install on the machine. §10 and §11 say so.
- The kit pin was not moved to v0.1.302: `move-to-tag.py` refuses while the machine's user-scope pin names v0.1.255, which is the organisation's tooling seat's to move. It is held at v0.1.255 on purpose, on the person's word, as that seat said on 2026-11-30. Don't retry: the tooling seat will say when the machine is on v0.1.303.
- Acting duties handed to this seat by the watcher (pm milestones, liaison upstream-index): held until desk #109 settles, so the two leads do not both run them.

- **2026-12-07 10:55 CET (cluster lead): `adopt-0.10` merged (6778cdd) and released as 0.48.27 (38b1411, tag `v0.48.27`)** on the person's word in the cluster lead's session ("sure", asked as the 0.10 merge). Suite on the merged main: 1169 passed, 1 skipped (`-n 4`); ruff clean. Patch, not minor, as the 0.8 adoption was. The noon default of desk #623 is therefore done; that question is to be closed with the person's answer (this lead could not open #623 from here). The branch `adopt-0.10` is left for its builder to delete with its worktree. Done 12:05 CET by this lead: the person's "sure" relayed onto desk #623 (`--took recommended`); `.worktrees/adopt-0.10` removed, `adopt-0.10` deleted here and on origin; the plugin here is installed at 0.48.27. Kit pin: v0.1.344/345 wait on the machine pin, which the machine taker moves in the 2026-12-08 05:05 CET batch (agents-kit/lead, 647687472); no retry before then.
- **Done 2026-12-10: the clone repaired after the /data chkdsk.** Lost: `.git/index`, `refs/heads/main` (fell back to a stale packed-refs e633db2), `docs/seats/LEAD_NOTES.md`, `docs/DECISIONS.md` and the untracked `.claude/settings.local.json`. git fsck clean; main set to origin/main 82acd50 (the reflog's last local main 3219e1f inside it), index rebuilt by a mixed reset, the two files checked out, the kit pin re-laid (marketplace + `seats` enabled) and moved to v0.1.355. Permission rules the old local settings held are gone. Worktrees read clean. Told the sysadmin (648878397).
- **Waits until 2026-12-11: /data is reformatted** (october-mx D22, RM5; sysadmin 648137215). The drive returns bit-flipped pages; /data/just-dna-cache is deleted and re-pulled after, and this clone moves to the new SSD that day (path announced). Before then: push every branch (all are on origin as of 2026-12-08), keep worktrees short; a ZSTD error or EINVAL from /data is the drive, not our code. Tester's chr1/3/8/10/20 enrich probes wait for the re-pull.
- **Done 2026-12-08: released 0.48.29 (a736f04, tag `v0.48.29`)**: the tester's 0.48.28 recheck held F183, F186, F187 (647728005, 647728041) and found F188 and F189 (095f5fd). Fixed in 0d13fc5: F188 ours (online, `_unread_contigs` says the FASTA replaced the remote reference; upstream fallback is format S183 / their RM504, the online sentence comes out when it is in our lock), F189 (empty draft `next_step`; CIViC nothing-found warning, germline-only). Carries the liaison's dependency bump (01d6da4). 1179 passed (`-n 4`), pyright clean; reinstalled here at 0.48.29; tester told (647989434) and warned that 5 Ensembl lane files here are corrupt (chr1/3/8/10/20; sysadmin and the compiler lead own the re-pull). Tester's recheck owed. Kit pin: v0.1.346 held for the 05:05 CET Claude batch; retry `move-to-tag.py --take` after it.
- **Done 2026-12-07: released 0.48.28 (14c9419, tag `v0.48.28`)**: F186 + F183's leftover (574e749), F187 (f358608); 1175 passed, 1 skipped (`-n 4`), pyright clean; end to end on r27_seq (Ensembl: 15 contigs named, `ref_not_checked: unreachable`; NCBI: 2 compared, no warning); reinstalled here at 0.48.28; tester told (647713065, 647713095); upstream halves filed by the liaison (S179, 1fce0d5). Tester's recheck owed. The item as it stood: F183's leftover (`_different_event_lines` calls a Y PAR twin "a different variant"; use upstream's `pseudoautosomal_twin`/`_reading`), F186 (medium: `enrich_module`/drafts with `sequence_uri` name no unread contig, drop VRS coverage, and say the ref check did not run when it did; project `result.ref_check`), F187 (low: `audit_module(enriched_with=)` names `sources.csv` in a `licensing.csv` module). Upstream halves for the liaison: the drafts' withheld reason never names a digest-mismatched FASTA; Ensembl's primary assembly 1 and 7 fail the GRCh38 digest, cause unsettled.

2026-12-08 07:10 CET (cluster lead): desk #109 copied to `#just-module-creator>human decisions` (zulip 647977611) under Anton's 2026-12-07 rule (red-line ask, a copy per decision, closed there when answered). Do not post a second copy; close that one when #109 resolves.

2026-12-09 (cluster lead): kit D267 (v0.1.351) has each seat record the person's decisions in `docs/DECISIONS.md` and backfill from past transcripts. **Waits until this machine's pin reaches v0.1.351** (it is on v0.1.255 until the tooling seat moves it). When it does: CLAUDE.md §10 already holds the person's preferences in their words, so a second ledger beside it is a two-homes conflict; put it to the person per §1 before `bin/init.py` creates the file.

2026-12-10 (cluster lead): the D267 overlap noted 2026-12-09 is settled by 3219e1f (the other lead): CLAUDE.md §10 keeps how-to-work preferences, `docs/DECISIONS.md` keeps calls on the work, numbered Dn. No question for the person.

2026-12-12 (cluster lead): **sync to main** (Anton, 2026-12-11) posted for this clone in `#just-module-creator>sync to main` (649454830): five fully merged remote branches listed for Anton to delete; the other lead adds its own clone there. **human decisions**: desk #109 re-posted with `keep` as `hd-109` (649454792), the old 647977611 marked superseded; edit hd-109 to ✅/↩️ with `keep lead hd-109 ...` when #109 closes.

- 2026-12-13: Anton deleted the five redundant branches (adopt-0.6, adopt-0.8, rm31-build, rm31-trial, seat/writer) after the classifier refused the lead twice (kit issue 1211). Remaining: adopt-0.11 (format 0.11 move; registries still on 0.10.0) and anonymous. Lock refreshed in 2dcd6cb.
2026-12-19 (cluster lead): **trait descriptions** (just-dna-curation/model-reviewer 651896794, for Anton): plain-language text under each trait heading needs a keyed `category_descriptions` in the module spec; 0.11.0 (newest on PyPI) and format trunk 6b84d06 have none. Routed to just-dna-compiler/lead (format owner). Our follow-up, unattended once a release carries it: floor bump, spec reference and module-voice skills, drafting fill.

2026-12-19 (cluster lead): pin moved to v0.1.387 (local, untracked), as the release asked of a clone with no tooling seat. **D267 backfill**, duty `decisions-backfill` (kit `rules/DECISIONS_BACKFILL.md`): this machine holds one transcript of this repo (2026-11-29 to now; cleanupPeriodDays 365, nothing at risk), read newest first from today since this seat got the rule only now. Week 2026-12-12..12-19 read (transcript, messenger lines, desk): **no decision for this ledger**. Two borderline passages were not recorded: "do it yourself, I allow" (649635105) was a one-off go-ahead for five named branches; the human-decisions icon/edit rule (2026-12-11, #kron-fm) is organisation-wide and mostly in the global CLAUDE.md. Mark at `$XDG_STATE_HOME/.../just-module-creator/lead/decisions-backfill-mark` = 2026-12-12. Next night: 2026-12-05..12-12, then 11-29..12-05, then the duty ends with one line in the channel. The other lead instance reads its own machine's transcripts.

2026-12-20 (cluster lead): pin v0.1.390 (urgent release). D267 backfill week 2026-12-05..12-12 read: **D1** recorded (state/benchmark posts deleted and reposted, not edited; Anton 647383256). Not recorded: the time-estimate rule and the red-circle "Your go needed" rule (organisation-wide, already in memory and the global CLAUDE.md), and "sure" to merging adopt-0.10 (a go-ahead). Desk #623 unreadable from here (the other lead's desk). Mark = 2026-12-05; last week 2026-11-29..12-05 next night, then the closing line. The `state` paragraph above ("one post kept in place") now yields to D1: refresh by delete and repost.

2026-12-20 (cluster lead): D267 backfill **done** on this machine: week 2026-11-29..12-05 gave **D2** (the lead runs on the cluster machine). Not recorded: "consumers install from GitHub, push for a change to count" (already §10 Git and §11), the Ensembl HF dataset wish (already issue #7 / RM148), and organisation or other-repo items. Over 2026-11-29..12-19: two decisions, D1 and D2. Duty `decisions-backfill` ends here; the other lead instance owns its own machine's transcripts.

- 2026-12-21 (cluster lead): [#11](https://github.com/dna-seq/just-module-creator/issues/11), draft_from_cpic writes no `ref`, is the enricher drafter's; handed to the liaison to file as an S note (653503041), reply-by 09:00 UTC. Check it then: no S number on #11 means file it from the clone with the format checkout.

- 2026-12-21 (cluster lead): the liaison is dark (no card on any host), so [#11](https://github.com/dna-seq/just-module-creator/issues/11) and [#14](https://github.com/dna-seq/just-module-creator/issues/14) (compiler `conclusion_names_other_genotype` false on comparison groups) went straight to just-dna-compiler/lead (653519167), reply-by 15:00 UTC. [#12](https://github.com/dna-seq/just-module-creator/issues/12)/[#13](https://github.com/dna-seq/just-module-creator/issues/13): `built_with` on main (100d780); 0.12 release waits on Anton (653507569: now, or the hour both registries serve 0.39, default) and the registry deploy asked of just-dna-registry/lead (653508657).

- **2026-12-22 (cluster lead): Anton's "ibioma" (653507569) is most likely the IBIMA plugin catalogue**, which serves manuscript-skills 0.97.0 (manuscript-skills/lead, 654019604). Its location is not public on GitHub; asked manuscript-skills/lead where it lives and how a plugin is added (654043347, reply-by 2026-12-23 12:00 CET). On the answer: list just-module-creator there (github dna-seq/just-module-creator, main).
- **Done 2026-12-22: listed in the IBIMA catalogue** ([ibima-marketplace#53](https://github.com/longevity-genie/ibima-marketplace/pull/53), merged), pinned to 0.48.51 (a55ab70). **Owed:** the pin workflow `pin-just-module-creator.yml` (copied from manuscript-skills', kept in the scratchpad) is refused without the `workflow` scope on this machine's gh token; asked Anton to run `gh auth refresh -h github.com -s workflow`. Until then, after each release, bump the entry by hand with `.github/scripts/pin_release.py just-module-creator` in that repo and a merged pull request.
- 2026-12-23: Elsevier rung for list_supplementary landed (579455a, F313). Pre-existing failure, not from this change: tests/test_routing.py::test_an_unreadable_lane_reaches_the_caller_as_words_never_as_an_oserror (lookup_variant offline gives no "clinvar was not consulted locally" finding); fails without 579455a too.
- 2026-12-23 (cluster lead): the routing test above is fixed in 067751c (enricher 0.12.3 rewords the unreadable-ClinVar warning; the test now holds "clinvar" + "could not inspect"). Same commit: list_supplementary treats Europe PMC's 200-with-errorBean (a 429 in disguise) as no answer, never none_published (curator, 654167487); on main, unreleased. IBIMA pin moved by hand to 0.48.52 ([ibima-marketplace#57](https://github.com/longevity-genie/ibima-marketplace/pull/57), merged 6b0bb16); the pin workflow still waits on Anton's `gh auth refresh -h github.com -s workflow`.
