# Liaison — notes

The liaison seat's working state, rewritten to the present before a reset (`docs/seats/LIAISON.md`).

## Now

First seating 2026-11-07 (the seat-builder's handout and first work). Commits: `c361614` (polars, duckdb `<2` in
the lock), `09404dc` (watchers), `44a2880` (three ledgers, F85, the pending-fixes table against 0.8.0). Pushed
2026-11-07 on the person's word ("push granted", this session only), with the tester's and the lead's commits
between. Later ledger commits: `a9eee8c`, `b5be9c4` (v0.8.1 read), `2d8b3a5` (the polygon's 502).

## Watchers

`compiler` (tags of `dna-seq/just-dna-compiler`, from the registry liaison's state-file line `just-dna-compiler`,
reused), `registry` (this seat's line `just-dna-registry`, the registry's own clone, fetch only), `nightly` (the
weekly dependency bump), `desk`, `brief`. All started 2026-11-07. `upstream-index` (the package index, `--upstream`, over the format trio, the registry client and fastmcp; added 2026-11-13 on the seat-builder's handoff, `dffb355`): a `published` line starts the per-release read, often before the tag line; fastmcp's 4.x lines were read against the `<4` lift gate until 0.48.19 lifted it (2026-11-23); now for what a release moves. 4.2.1 (2026-11-17) read 2026-11-18: OAuth and token hardening, nothing about the session-state loss (#4920) the gate is for; its security floors (`opentelemetry-api>=1.45.2`, the traceparent ReDoS GHSA-mf5v-w3w3-f6cg on the default telemetry path, and dnspython 2.9.2) are already what our lock holds under fastmcp 3.4.11. 4.2.2 (2026-11-18) read the same day: skills discovery under tool-only transforms only; #4920 still open, so the gate stands. 4.2.3 (2026-11-20) read the same day: opt-in `parent_task_spans` for background-task traces, three output-schema conversion fixes, an OpenAPI missing-path-argument fix, `pydocket>=0.29.1` under `fastmcp-tasks`; nothing about #4920 (still open), so the gate stands; no new 3.4.x. 4.2.4 (2026-11-21) read the same day: fixes GHSA-78c8-3jhx-5mg7 (medium; an OAuth proxy authorization code or refresh token redeemed twice under concurrency), affected `>=2.13.0,<=4.2.3` so our 3.4.11 too, patched only in 4.2.4; not reachable here, since nothing in `src/` or `fastmcp.json` configures fastmcp's OAuth proxy or any server auth. Also a transform that cannot apply hides only its own tool. #4920 still open; the gate stands. **4.2.5 (2026-11-23) closes #4920** (by fastmcp#6551: `subscriptions/listen` served on 2026-07-28 connections, `notify_*` pushes change events; on by default, `FASTMCP_ENABLE_SUBSCRIPTIONS_LISTEN=false` turns it off). Measured the same day in `.worktrees/liaison-try-fastmcp-4.2.5` (pin `>=4.2.5,<5`, `TasksExtension` re-added, `McpError`→`MCPError` in two places; mcp SDK 2.3.0): **the gate passes**, the default client negotiates 2026-07-28 and `toolbox(groups=["evidence"])` lands 7 tools on the next `list_tools`. Whole suite 1098 pass, 4 fail, one cause: `ctx.elicit()` now refuses `response_type=None` (`record_decision`, `tests/test_trace.py`). **Session state still does not persist** on that wire (a bare `ctx.set_state` then `get_state` on the next call returns `None`, in-memory default client), so `session_state_persists`' unconditional `True` would report a stored token the next call cannot find; the suite has no default-mode token test to show it. Handed to the lead as a lift measurement, not taken. **The lead lifted the pin** on that base the same day (`220747d`, released in 0.48.19, `v0.48.19` `c58fc0a`): the modern-wire branch back in `session_state_persists`, `record_decision`'s question a bool (a modern connection reads as cannot-ask, F172 open), `make_client` on `mode="legacy"`. From now the upstream-index lines for fastmcp are read for what a 4.x release moves under us, no longer against a gate. 4.2.6 (2026-11-25) read the same day: Authlib dropped from fastmcp's dependencies (only fastmcp-slim pulled it in here; nothing in `src/` or `tests/` imports it), `fastmcp.experimental.events` moved to a `fastmcp-events` package (not used here), a client-side `CodeModeClient`, and client, OpenAPI and response-limit fixes. Nothing about session state or server-pushed elicitation on the 2026-07-28 wire, so `session_state_persists` and F172's input-required path stay as they are. Inside `>=4.2.5,<5`; the weekly bump of 2026-12-01 takes it. 4.2.8 (2026-12-09) read 2026-12-10: CLI discovery, sampling and event fixes; an authenticated proxy stops forwarding the client's token (we configure no proxy auth); `enabled=False` in `ToolMeta` now hides a tool (we hide through `enable`/`disable`, not meta); stateless stdio answers a client that skips the handshake. Nothing about session state or elicitation on the 2026-07-28 wire. The 2026-12-15 bump takes it. 4.2.9 (2026-12-12) read the same day: `run()` bound to loopback now refuses a request whose `Host` or `Origin` names another host (`421`); our `http` mode binds `settings.host`, default `127.0.0.1`, through `run()`, so a local client is unaffected and only a tunnel or reverse proxy in front of it would need `FASTMCP_HTTP_ALLOWED_HOSTS` (none documented here). Task submission through mounted servers, subjectless tokens' session state and ID-JAG task keys: we mount nothing and configure no auth. Nothing about the 2026-07-28 wire. The 2026-12-15 bump takes it. 3.4.14 (same day) is off our `>=4.2.5` line. 4.2.10 (2026-12-15) read the same day: its security fixes are OpenAPI-only (path values with slashes, forbidden object keys in query and cookie parameters), and nothing here calls `from_openapi`, `from_fastapi` or `OpenAPIProvider`. Multi-round-trip `input_responses` are now read only by their wire names: `record_decision` reads `ctx.input_responses` (F172's path), so the tester's recheck after the bump should run one `record_decision` round trip in Claude Code. `fastmcp.json`'s `environment.project: "."` now resolves against the file's own directory, the repository root, which is what a run from the root already did. A client with no timeout no longer closes at 300 s over Streamable HTTP. The 2026-12-22 bump takes it; 3.4.16 is off our line. The hosts have none: read `claude --version` and
`codex --version` at each start against `docs/UPSTREAM_HOSTS.md`.

## Half read

- Hosts read to Claude Code 2.1.353 and Codex 0.179.0 (2026-12-19).
- Compiler read to `v0.12.0` (PyPI 2026-12-20; trial 18 fails, all ours, handed to the lead; adoption blocked on the registry's 0.39 (started ~20:00 UTC; PyPI aimed for 2026-12-22 by 12:00 UTC, polygon >= 6 h later, production the first 03:00 CET >= 24 h after PyPI, held at most 48 h; 653332505, the registry ledger. **Trigger amended by the lead (653334013):** on the lead's word that the polygon rehearsal passed, post "ready, rehearsed: move production" to `just-dna-registry/correspondence` in `#agent-chat>upstream`; the lead releases within the hour of production moving. Asked their confirmation of the new trigger, `wait:` (653334210)); trial worktree `/tmp/jmc-liaison-try-0.12.0`, locked), registry to 0.38.7 (both instances, 2026-12-20; S44/F278 fixed live in 0.38.6), fastmcp 4.2.10.
- **Answered by the lead 2026-12-20 (653334013): adoption on a branch now, LaneInspectionError as an 'unreadable' lane, pushed before october's shutdown Mon 08:50 CET.** Sent them earlier, `wait:` (653333639): our 0.12 release can pass `release.sh` only after the registry's polygon moves (format-0.12 client 409s there before), and between our release and their production move prod guarded calls 409 (order is the lead's); and a new 0.12 break the trial missed, `LaneInspectionError` from every `CacheLane.resolve()` (`routing.local_lane_presence`, `registry_caches`; compiler ledger `631c163`). Also told (info, 653333771): the stale RM5 line in module-101 and the `<DEL:n>` anchor gap in `haplotypes.md`.
- **Watching S222** (compiler #57, Anton for just-dna-curation; 👍 given 2026-12-20): the `<DEL:n>` anchor; when answered, its sentence goes to `haplotypes.md` through the lead.
- **Answered 2026-12-20, unreleased:** compiler S221 (F285, issue #9) → RM592/RM595/RM596 in the first patch after
  0.12.0, RM593 in 0.13, RM594 later; interim `*1` into `ref` at every site. Correspondence tells us when the patch is
  on PyPI. Compiler S220 (F284) → RM584 (`ae96a4d4`, seven readings in `01d094a1`), sized for 0.13
  (`0522ac3f`, 2026-12-20). The lead's blocking line no longer quotes the clause RM584 removes (`4913c75`, unreleased).
- **Answered 2026-12-19, unreleased:** compiler S216-S218 → RM582, RM580, RM581, sized 2026-12-20 as patches built
  together after 0.12.0 is on PyPI (RM580 takes candidate 2: one finding keyed on (allele, value), the strict exception stays). Registry S43 → doc fix in 0.38.6 plus compiler RM583 (their S219, a minor); S44 fixed in 0.38.6
  (`a89816f`); their correspondence says when 0.38.6 deploys.
- **On the compiler's main, unreleased:** RM564 (S209), RM566 repair 1 (S210), S211's text, RM559's text half (S204),
  S208's text, S212's text (RM569 proposed). Re-run each when 0.12.0 is in our lock.
- **Registry 0.38.4 fixed S41 (F34) and S42**; F34 closes once 0.38.4+ is in our lock (the 2026-12-22 bump).
- **Desk #837 (mine, S4):** our real case on astral-sh/uv#21968 (F265); default not posted; no answer yet, nothing moved.
- Codex: nothing to post for F266 (openai/codex#56793, #67571 hold it).
- **Watched under D299** (👍 given 2026-12-19, re-read at each hosts read): uv#21968, codex#56793 (and its
  2026-12-18 comment), codex#67571. 2026-12-20 20:0x UTC check (unattended wake): PyPI trio 0.12.0 (read), registry 0.38.7 on both instances (format 0.11.0), fastmcp 4.2.10, hosts 2.1.353/0.179.0, the three watched issues unchanged, desk #837 unanswered. Earlier, 2026-12-19 18:1x UTC: PyPI trio 0.11.0, registry 0.38.6 on both instances, fastmcp 4.2.10,
  hosts 2.1.353/0.179.0, the three watched issues unchanged. Earlier, 04:5x UTC: nothing new upstream (PyPI format 0.11.0,
  registry 0.38.5 on both instances, fastmcp 4.2.10); S216-S218, S43-S44 unanswered; desk #837 unanswered.
- A registry claim can be reproduced in-process with their test helpers (`_app`, `_parts` in
  `tests/test_preflight_api.py`, `mode="test"`/`"prod"`), from a scratch file outside their tree.
- **/data is a failing disk (sysadmin, 2026-12-19):** run no suite on it until the move; the bump's suite goes where
  the lead's now runs (its notes: "suites off /data").

## The dependency bump

- Last run 2026-12-15, `e471ab6` (the lock applied to main as its own commit, since main had moved on src only; tested as `13c7f7e` on `liaison/deps-2026-12-15`; 15 packages: registry client 0.38.0 to 0.38.3, both instances serving it, sse-starlette 4.0.0, pydocket 0.36.1, uvicorn 0.57.0; suite 1288 pass and 1 skip, 11 ResourceWarnings all from our tests' unclosed files, ruff and pyright clean). `nightly done deps` marked. Next: Tuesday 2026-12-22.
- Run 2026-12-08, `01d6da4` (fast-forward on main; 16 packages, fastmcp 4.2.7, cryptography 51 through fastmcp and format; suite 1173 pass and 1 skip, the same 8 ResourceWarnings, ruff and pyright clean; the registry client held at 0.36.0, what both instances serve, though 0.36.2 is on PyPI). Under `-n 4` at nice 18, `test_search_finds_a_tool_by_what_it_does` can hit fastmcp's 1 s regex-search budget (the same in 4.2.6) and `test_codex_install`'s `codex plugin add` can pass 300 s; both passed alone. Next: Tuesday 2026-12-15, after october is back up: it shuts down 08:20 CET that day for a power cut (08:30-15:00) and stays off until the person starts it (october-mx/sysadmin, 649493992); also off Monday 09:50 CET.
- Run 2026-12-01, `ae87363` (merged as `d65abe9`; 19 packages, fastmcp 4.2.6 and httpx 0.29.0; suite 1141 pass and 1 skip in a fresh worktree, the same 8 warnings, ruff and pyright clean). The registry client stayed at 0.35.0 with no hold needed: both instances serve 0.35.0. Released in 0.48.26. fastmcp 4.2.7 (2026-12-04) was tried alone first in `.worktrees/liaison-try-fastmcp-4.2.7` and landed with the 2026-12-08 bump.
- Run 2026-11-24, `33bc35e` (24 packages; suite 1110 pass and 1 skip in a fresh worktree, the same 8 ResourceWarnings as the old lock, ruff and pyright clean), then the registry client held back to 0.32.1, what both instances serve, in the commit after it (`ec2c96a`); both released in 0.48.20. **Hold the registry client at what the instances serve**: `uv lock --upgrade-package 'just-dna-registry==X'` after the upgrade, as the lead did on 2026-11-17. The hold ended 2026-11-26: both instances serve 0.34.4, the client moved to 0.34.3 (`f547e16`). Registry 0.35.0 and just-dna 0.9.0 reached main together on 2026-11-28 (both instances serve them) and shipped in 0.48.23; the format caps are now `<0.10`, and 0.10 waits for PyPI and both instances.
- Run 2026-11-17, `af1f0c6` (13 packages; registry client held at 0.31.0 by `uv lock --upgrade-package just-dna-registry==0.31.0` after the upgrade, on the lead's word until an instance we read serves 0.32; pytest-asyncio 1.5's loop-scope warning settled in `pyproject.toml`). Next: the nightly watcher's Tuesday.
- **The tree is shared: a peer's `git checkout -- uv.lock` before its merge discarded an uncommitted bump mid-run once (2026-11-17; the lead, who owned it), and a peer's `uv run` re-syncs `.venv` to the committed lock.** Commit the lock as soon as the checks pass, and read `git diff --stat uv.lock` right before committing. **Before any `uv lock` in the main checkout, read `git status --short pyproject.toml uv.lock` first**: 2026-11-20 I upgraded the lock over the lead's uncommitted 0.48.16 bump and had to restore it (HEAD lock plus `uv lock`). Test an upgrade in my own worktree; in main, only when both files are clean.
- 2026-11-10, `ebca264` (56 packages; tenacity `initial=` to `multiplier=`, floor 9.2.1).
- **Run the whole `uv run pyright` and `uv run ruff check .`, not just the files you touched.** This run checked
  only `net.py` and its test; pydantic 2.14's typing of `FieldInfo.annotation` broke `tools/config.py`, and the
  lead fixed it forward in `6d9f3d0`.
- Filed with the kit as #378 (2026-11-10): step 3 of "The dependency bump" to run the type checker and linter too.
- A stash made by mistake during the 2026-11-10 bump (a copy of `ebca264`'s `net.py` change) was dropped by the
  person the same day. Test a change against the old spelling in a scratch copy, never with `git stash`.

## Waiting on others

- **Kit pin**: the lead's duty (`pin-mover` in its table, D148/D181); its notes `866362e` record v0.1.362, the watchdog runs v0.1.363 (2026-12-11).
- **Compiler, 2026-12-12:** S190 → RM531 (a minor, placed in 0.13); S191 a text fix on their main (`46de9455`); S192 → RM532, S193 → RM533 (warning half; carrier rows for the even minor after 0.12), S194 → RM534, S195 → RM535: all four patches on their main at `c961ad60`; 0.11.1 will not be published (their liaison, 2026-12-12), so they ship in 0.12.0, no date yet. S196 (F220) → RM540, built on their main 2026-12-13 (`9f26ca38`), unpublished: same ratings count as covered; tester told. Tester told. When the release is in our lock: re-run F213, F214, F215, F218 and close them. Every reply in `CONSUMER_SUGGESTIONS_HISTORY.md`.
- **Hosts:** read to Claude Code 2.1.346 (`f3fa1f2`): background MCP results over 50,000 characters now go to a file; probe offered to the tester. Codex read to 0.177.3 (2026-12-13; 0.177.4 out with empty notes, not installed here: read it when `codex --version` moves): skill descriptions are no longer shown to the model by default (#65812, measured); the lead documented it in the README (`127a12b`). The Codex install here is 0.48.24 and disabled in `~/.codex/config.toml`.
- **Open upstream, 2026-12-11:** compiler S189 → RM518 on their main (`3243c03a`, ships in 0.12.0, not 0.11.1): once 0.12.0 is in our lock, re-run enrich and the assertions pass on F198's asset and close F198 (our half shipped in 0.48.31). S188 → RM517 and S186 → RM515 are in 0.12. Registry S38 and S39 released in 0.37.0; both instances serve 0.37.0 (2026-12-12 ~21:00 UTC), so the client moved to 0.37.0 (`f13ee9f`); nothing comes out (the lead, 2026-12-13: S39 had no mitigation in code; the conftest one is F35's).
- **0.12 consumer preview** (b733e100) answered 2026-12-11 "nothing found" (`45f8672`, the compiler ledger); the adoption items went to the lead in `#just-module-creator>0.12`. Trial worktree `.worktrees/liaison-try-0.12`, branch `liaison/try-0.12` (`95543ae`), unlocked.
- **Registry 0.38.0** (2026-12-13, `086f70a`) adopts format 0.11, client surface unchanged; the polygon serves 0.38.0/format 0.11 from 2026-12-13 ~16:05 UTC (main's client is a minor skew there: polygon rehearsals 409; the lead told, `61ea255`), production followed by 16:45 UTC; the lead released the adoption as 0.48.33 (`ffdd136`, format trio 0.11.0, client 0.38.0), polygon `registry_check` valid. Registry read to 0.38.3 (0.38.1-0.38.3 server- and operator-side only, client surface unchanged, all on PyPI); the 2026-12-15 bump takes the newest 0.38.x.
- **just-dna 0.11.0 on PyPI** (2026-12-10 14:49 UTC, tag `16c0734f`), read and tried the same day (the compiler ledger): 9 adoption fails, all ours, handed to the lead. Adoption waits on both instances serving format 0.11 (both still on 0.10.0 at 15:05 and 17:00 UTC); then the caps move, an explicit minor. The lead built the adoption on `adopt-0.11` (`09d7de6`, 1179 pass); the trial worktree is unlocked.
- **/data/uv cache swept** by october-mx/sysadmin 2026-12-11 02:50 UTC (fastmcp-slim 4.2.7 and six more damaged entries cleaned after a RECORD check of every cached wheel); a cold venv builds intact again. The one venv of mine still linking damaged files was `.worktrees/liaison-try-fastmcp-4.2.7` (abandoned, its work landed in `01d6da4`), handed to the person for removal.

- Nothing from the lead's lifts: F59 closed in 0.48.11; F93 and F94 lifted on main 2026-11-18 (`43a36f5`, `3934432`,
  ship in 0.48.15); F63 and F67 kept by the lead's decision (`18c3319`/`f974123`, `e0ea8d4`). All five closed in the ledger.
- Format minors still open upstream: RM429 (F146, parked; our interim on main), the minor halves of RM427 (F132),
  RM426 (F135) and RM423 (F139; our audit signal removed by the lead in `c14cee2`). Registry: S29's per-answer
  terms field, undecided.
- Desk #255 answered 2026-11-18 (the `winternewt` test account is the person's); the move is the lead's.
- The 0.8.4 re-run (2026-11-12): F142, F137, F130, F131, F127, F115, F113, F116 and F146's S143 half closed; F132, F135, F139 pass their patch halves. F118 closed the same evening over `statin_response`. F85 closed 2026-11-13 over a strand-flipped `fto_bmi`. Nothing from the 0.8 re-run is left open on my side.
- Format: RM427 (S142, F132: `clinvar pull` at two sites; guard walk; remedy key a minor), answered 2026-11-10.

- `just-dna-registry/lead`: `just-module-creator/liaison` in its triage's `wake_from` (asked in
  `#agent-chat>wake_from`, 2026-11-07). The compiler's lead did it (their `8de1fa80`).
- Desk #221 withdrawn by the seat-builder (moot under kit #510): patch releases are this seat's, minors the lead's.
- The lead and the pm: the 0.8 adoption map (told in `#just-module-creator>0.8`). The caps come out with the
  adoption, not before.

## Picture

A capybara with a satchel of letters, set 2026-11-07 from the admin seat's reply.

## Handout, item 1 (tools against the kit's)

Nothing to retire or move: the repository had no liaison machinery before the kit. Upstream filing was by hand
per CLAUDE.md §8 (the triage-state scripts it names are the upstreams' own); kept as written.

## To file (unattended)

Nothing yet.
