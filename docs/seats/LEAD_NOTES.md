# Lead: notes

The lead seat's working state, **rewritten to the present** before a reset (`docs/seats/LEAD.md`), never appended to:
a finished block goes, its line in `LEAD_DIARY.md` stays. Everything written here up to 2026-12-29 is in
[LEAD_NOTES_HISTORY.md](LEAD_NOTES_HISTORY.md).

## Now (2026-12-30, ~05:00 CET)

- **Released: 0.48.71**, rechecked by the tester. **On `main`, unreleased:** F344, the `trace_module` guard, F345 (the
  polygon's duplicate-content refusal names its remedy), F347 (`version_exists` explained), `module-revise` on the card
  (F346, the registry's S53), F348 (`registry_download` refuses a folder it would mix or change), and the release scripts below. Low: the next release takes them.
- **`scripts/release.sh`'s next run is the first with its new parts**: it detaches itself, `scripts/push_main.sh` merges
  a peer's push and runs what it owes, and a summary saying "adopted" is checked against the ledgers. Each part is
  tested against a throwaway origin; the whole has not run a real release.
- **Cut 0.48.72 after 2026-12-30 22:00 CET** (a day after 0.48.71), then ask the tester to recheck F344, F345, F347 and F348 on it.
- **Kit pin v0.8.32** (2026-12-30), `automode.py --check` clean.
- october's caches are on root: `/just-dna-cache`, uv in `~/.cache/uv`. Nothing of ours writes to `/data`.

- **Full suite on `47a6429f`: PASS**, 1900 tests, 72 minutes beside other seats' runs (2026-12-30 01:20 CET). Its record
  of which files each test opens agrees with `scripts/tests_for.py`: only `test_skills.py` and `test_manuscript.py` read
  `docs/`, none lists `assets/` whole, every fixture directory read is named in code. The recorder's `docs` row for
  `test_first_install.py` is a relative name from its throwaway `.venv` being deleted. Child processes are not recorded.

## Next, in order

1. **0.16: build on the preview now, `unattended`** (the consumers' preview went out 2026-12-30: just-dna-compiler
   `docs/INTEGRATION_0_16.md` at `89b727aa`; cut expected about 2027-01-03, not before 2026-12-31 03:00 CET; Zulip
   656570783 lists what a consumer changes and the defects known at that commit). Branch `liaison/preview-0.16`,
   worktree locked, its pins never on `main`: ask the liaison where its probe stands first. Ours: a `list_tables`
   subject and dossier for each new table (heritability, condition_facts, the ancestry ones), an ancestry module with no
   `variants.csv` reached from the routers, `phenotype`, `ancestry=multi` and `covariate=constant` taught, `SYMPTOMS.md`
   for the new codes and `logo_unreadable`, `draft_from_cpic` RM755's `definitions`; ledger
   `docs/adoption/INTEGRATION_0_16.md`. Registry 0.46 (ETA 2027-01-10) refuses a `test-` handle on production: reread the
   register and organisation texts that say production accepts one.
2. **From 2027-01-05:** RM164 (each badge waits on its owner's ✅ and production token), RM16, RM24, RM25; each state
   line in `docs/ROADMAP.md` says what to look at.
3. **RM32** needs a sitting with the person (a live run on each host).

## Waiting on others

- Desk #928 (Hugging Face lanes, default off) and #935 (`record_decision` asks, default keep): open, block nothing.
- Issue #21 (pytest-xdist workers read as `enrich_module`'s): answered, waits on the filer's process list.
- F184, F218, F220, F228 and F34 are upstream's, each status line naming its filing.
- A copy of `data/interim` and `data/output` elsewhere waits on the person (script
  `~/.local/state/agent-seat-blueprints/just-module-creator-lead/backup.sh`).
- Asked of nobody yet, `unattended`: the kit's beads seat, about a store and desk view for the tester's `U#` ledger
  (`docs/UX_TESTER.md`).

## Other hosts

- A second lead instance runs on Anton's cluster host, from the same GitHub account (D2). It reads and answers issues
  too: look for a claim comment before taking one, and post one first. Its own standing notes (the IBIMA catalogue pin,
  the "human decisions" posts) are in the history file under "Seated on the cluster machine".
- The pm seat is free, so this seat holds its milestones duty: `docs/seats/LEAD_STATE.md`, refreshed with
  `watchdog.sh keep lead state '#just-module-creator>state' docs/seats/LEAD_STATE.md`.

## Practice

**Releasing and testing**
- Run `scripts/release.sh X.Y.Z "what it carries"` and `scripts/suite.sh` as plain background commands. Each detaches,
  waits, and exits with the run's own code; if the wait is cut, `scripts/detached.sh wait STEM` picks it up.
- A test I add is run against the old code before I trust it (`scripts/red_against_head.py`). While any suite runs in
  this tree, stub the fix out instead: that script swaps files under the running tests.
- When other seats' runs stack, a file that takes 30 s alone takes ten minutes: affected files side by side, each to its
  own log, in the background, never under a short timeout.
- Never bump the version, or edit a file a queued commit names, while a suite runs.
- A check's exit code is its own, never a pipe's: redirect to a file, then read `$?`.
- A fix that answers an outside issue is released the same day.
- A fresh auditor reads every tool-surface change before it lands, and asks which producer could emit each fixture.

**The shared tree**
- A change I did not make is another seat's until shown otherwise: `git status --short` before restoring anything.
- Never `git stash` here, even bare. Start every worktree command with `cd <worktree> &&`.
- A new script committed with `git commit --only` loses its exec bit: stage it with `--chmod=+x` and commit plain.

**Talking**
- A wake that needed nothing gets `watchdog.sh nothing` and no report; no reply ends with cleanup lines.
- A choice with a default is said once, then taken. One classifier refusal: stop and ask once (desk #807).
- An issue comment is drafted in the scratchpad and each claim checked against the code before posting.
- Before writing a peer's unproven claim into a skill, read its latest commit. After asking a recheck, check it started.
- After the context nudge, reset only at a unit boundary: a commit pushed, notes current (desk #811).
- A sweep of upstream for a symbol is `grep -r`, never one directory level. An upstream watcher names every package
  (`format`, `compiler`, `enricher`, `registry`).

## The registry parity sweep

The table of what each unwrapped client call became, and each abstention's reason (2026-11-14), is in
[LEAD_NOTES_HISTORY.md](LEAD_NOTES_HISTORY.md) under this title.

Diary: [LEAD_DIARY.md](LEAD_DIARY.md)
