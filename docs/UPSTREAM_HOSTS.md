# Upstream ledger: the two hosts

The plugin runs inside two clients and is primary in neither (CLAUDE.md, the top section): **Claude Code** and
**Codex**. Kept by the liaison seat (`docs/seats/LIAISON.md`). A post upstream in either (an issue, a comment) is
drafted for the person and posted only on their word on that text.

No clone is watched for either. Claude Code's source is not public; its release notes are. Codex
(`openai/codex`) is public, but a watcher on its busy trunk would wake the seat for nothing we use. So each
host's read mark is the version running here, read at each start with `claude --version` and `codex --version`,
and a version past the mark is read from the host's release notes against the list below.

## Read mark

- **Codex 0.180.0** (published 2026-12-23, read 2026-12-28 from its release notes and six pull requests; this machine
  still runs 0.179.0, and Claude Code is still 2.1.358).
  - *Touches us, not measured:* Codex now follows a tool call that returns a task (#68372) and shows its progress
    (#68972) "when task support is negotiated". Our passes are `task=True`, so on 0.180 they may run as background tasks
    there as they do in Claude Code: the answer then comes from `tasks/get`, within the call's deadline, and questions
    go through `tasks/update`. Worth one pass by the tester once 0.180 is installed.
  - *Watch:* `features.mcp_direct_call_mixed_output` (#68392, off by default) sends a tool's structured JSON and then its
    content blocks. Eligible `workspace-write` sessions default to automatic approval review (#68884), which may change
    how our writing tools are approved there.
  - *Nothing for us:* the skill catalog's path changes (#68702, #68943) are for pathless, cloud and executor skills; new
    `codex exec` flags; TUI, Cloud, Windows and sandbox fixes.
- **Claude Code 2.1.358** (read 2026-12-26 ~19:3x UTC from the local `changelog.md` cache).
  - *Nothing for us:* one Windows auto-mode `rm` check under Git Bash. Codex still 0.179.0.
- **Claude Code 2.1.357** (read 2026-12-23 ~14:5x UTC from the local `changelog.md` cache).
  - *Nothing for us:* "Bug fixes and reliability improvements" only. Codex still 0.179.0.
- **Claude Code 2.1.356** (read 2026-12-23 ~00:0x UTC from the local `changelog.md` cache, 2.1.355 and 2.1.356).
  - *Nothing for us:* both say only "Bug fixes and reliability improvements".
- **Claude Code 2.1.354** (read 2026-12-21 from the public `CHANGELOG.md`; the local cache still ended at 2.1.353).
  - *Nothing for us:* Opus 5.6 and Sonnet 5.6 become the default models, and skills' `model:` frontmatter fixes (our
    skills set no `model:`, and nothing in `src/`, `skills/`, `scripts/` or the manifests names a model id); connector
    file transfer; `mcp_tool` hooks retrying (ours are command hooks); MCP sign-in fixes (ours is stdio, no auth);
    subagent, Remote Control, VS Code and provider fixes.
- **Claude Code 2.1.353** (read 2026-12-19 from the public `CHANGELOG.md`, 2.1.348 to 2.1.353; 2.1.350 and 2.1.351 say
  only "bug fixes").
  - *Touches how consumers get the plugin (2.1.349):* interactive sessions stop loading an uninstalled plugin from a
    project's `enabledPlugins` when its `extraKnownMarketplaces` are set up, and startup stops downloading one that only
    the project's marketplace declares: "Install them, or run `/reload-plugins`". Our tracked `.claude/settings.json`
    declares `just-dna` that way (CLAUDE.md §11), so a fresh clone no longer gets the plugin by opening a session; it
    needs `claude plugin install just-module-creator@just-dna`. Told to the lead for the README's install lines.
  - *Helps us:* `/reload-plugins` now restarts a plugin's local MCP server that failed to start (2.1.352), the path after
    a first start that overran the 30 s (F265); tool-list changes no longer missed while a call runs, and late lists no
    longer drop new tools (2.1.353), the `toolbox` reveal; an MCP server no longer loses every tool to one malformed one
    on the newest protocol (2.1.349); stderr of stdio servers reaches the debug log (2.1.353).
  - *Nothing for us:* skills from MCP servers made generally available (we ship skills as files), MCP event
    subscriptions (opt-in beta), managed `pluginRedirects`, per-parameter deny rules on MCP tools, HTTP-server and
    sign-in fixes (ours is stdio), MCP forms over HTTP, `mcp_tool` hooks' `onFailure` (our hooks are commands), skill
    `!` lines in piped runs (our skills have none).
- **Codex `codex-cli` 0.179.0** (read 2026-12-19 from the 0.178.0 and 0.179.0 release notes; no stable patch between).
  - *Touches F265's design, checked safe:* 0.178 #66779 waits for a stdio server's **process group** at shutdown and
    after a failed start, escalating to `SIGKILL`. `launch.py` starts its sync with `start_new_session=True`, a group of
    its own, so the group kill does not reach it: the fix's premise (a host that gives up does not stop the sync) holds.
    Worth one measurement by the tester: a first install cut short in Codex 0.179, then the next start.
    *Measured 2026-12-19 by the tester* (`19afe9f`, plugin 0.48.42): SIGKILL to the server's whole process group 0.3 s
    into a cold install; the detached sync finished alone 56 s later (206 packages, `pyvenv.cfg`, nothing short) and
    the next start answered `initialize` in 3.0 s. The signal was sent by hand to the group Codex resolved, in a home
    without credentials; Codex itself pulled no trigger. Enough for the premise; not chased further.
  - *Helps us:* MCP tools restored on later turns after a temporary HTTP start failure (#67948, HTTP only); oversized and
    malformed MCP responses handled (`rmcp` 3.14, #68335; our F217-sized draft answers); skill discovery lighter
    (#66743, #66972); `codex exec --json` reports hook prompts and tool calls (#66906), which a test could read.
  - *Watch:* skill description length and deferral become per-model settings (#68032, #67076), after 0.176 hid
    descriptions by default: the README's `omit_skill_descriptions` line may need a second look when a model's default
    changes. "Additional context" now precedes `AGENTS.md` (#67353): nothing we write is additional context.
  - *Nothing for us:* `/mcp login` completion, OAuth, hosted MCP cards, Apps catalog, remote plugin bundles, Cloud,
    sandbox, TUI.
- **Claude Code 2.1.347** (read 2026-12-15 from the public `CHANGELOG.md`; 2.1.348 runs here, and the changelog has no
  entry for it yet: read it when one appears).
  - *Touches us:* MCP tasks now run in forks and in subagents (VS Code, Claude Desktop) too; our `task=True` tools
    reach those callers as background tasks, so F217's 50,000-character file cut applies there as well. A first
    `tools/list` cut off, or changed while loading, no longer leaves a session with a stale list (our reveal on
    `toolbox`). `$N` in skills and commands is now one digit, and `$N` after capitals stays as written: none of our
    skills or manifests use `$N` or `$ARGUMENTS` (grep, 2026-12-15).
  - *For the person, not the plugin:* `/logout` and `claude auth logout` now ask MCP servers to revoke recent logins,
    some signing out other computers too. A destructive step under the person's own rule; nothing of ours calls it.
  - *Nothing for us:* skills from MCP servers on the clouds, the marketplace-removal warning (we declare no saved
    options), `SessionStart`/`CLAUDE_ENV_FILE` and hook fixes (the kit's, not ours), worktree, teammate, screen
    reader, VS Code, web and self-hosted runner items.
- **Codex 0.177.4** (read 2026-12-15): its release page has an empty body (published 2026-12-12, commit `50c90d2`,
  compare `rust-v0.177.3...rust-v0.177.4`); nothing to read against our manifest.
  - *Measured on 0.177.4 by the tester, 2026-12-15* (`c723d0d`, `assets/codex_first_install`), the three left open below:
    **0.172**, on a new install the server starts with the session, not at the first call, and the cold build fits the
    300 s budget if the session stays open (87 s under heavy load); a lazy start from a cached tool list was not seen.
    **0.173**, after 10 s without an answer to `server/discover` Codex sends `initialize` on the same connection, ours
    refuses it (-32022), and a second start lands on the 2026-07-28 wire: it works, for one extra start. **0.175**,
    whether a shell patch is recorded twice: still unmeasured, the hooks never ran (F266).
  - *Breaks us (F266, the lead's):* hook approval is bound to every file of the installed copy
    (`plugin_content_hash`, the same on their `main`, 2026-12-15), on purpose since #54619, so a push to `main` that moves
    only docs voids it. Nothing to post upstream: `.git` in the hash is openai/codex#56793 (open; #63133 closed as its
    duplicate), the missing review action is #67571, running sessions losing hooks #66711. Excluding `.git` would not
    save us while the install follows `main`; a ref that moves only at a release would.
    *Watching* (D299, 2026-12-19): #56793 (👍 on the issue, and on mocenigo's comment of 2026-12-18, a second user
    reprompted for approval at every prompt under a git-installed plugin), #67571 (👍, no comments yet). Both open. 2026-12-23 ~00:0x UTC: #56793 gained max-sixty's measurement of 2026-12-22 (Codex 0.179.0 hashes the whole installed copy before every hook: 1,402 ms with a 235 MB `.git` on macOS, 233 ms on 4-core Linux, against 8 ms for a four-file plugin); 👍 given. No maintainer comment; #67571 unchanged; uv#21968 unchanged.
  - *Breaks us (F265), and the cause is uv's, not Codex's:* a package whose `.dist-info` arrived before its files reads as
    installed for good. Reproduced here on uv 0.13.15 with SIGINT, SIGTERM and SIGKILL; `uv sync` and `--check` then exit
    0, `--reinstall-package` repairs it. astral-sh/uv#21968 is the open issue; a comment with our real case waits on the
    person at desk #837 (default: not posted).
    *Watching* (D299, 2026-12-19): #21968 (👍 on the issue; open, last comment 2026-12-03, a member, woodruffw: "Please
    don't send us synthetic reproducers unless they mirror something you've actually hit in real usage", to a
    fault-injection repro). Ours is real usage, which is the case the desk #837 draft carries.
- **Claude Code 2.1.346** (read 2026-12-12 from the public `CHANGELOG.md` of `anthropics/claude-code`).
  - *Breaks us, measured 2026-12-12 (the tester's F217, `c48fe77`):* "results of background MCP tools over 50,000 characters" are now saved to a
    file, unless a tool raises the cap with `anthropic/maxResultSizeChars` (none of ours declares it). Our `task=True`
    tools (the drafters, the enrich passes, `refresh_sidecar`, `remote_draft`, `remote_derive`) run in the background
    on the 2026-07-28 wire; no result of theirs is measured against the cap, so one that crosses it reaches the model
    as a file to read. `fetch_fulltext` and `read_supplementary` are not task tools: a whole article still comes inline.
    Measured: `draft_from_clinvar(BRCA1, BRCA2)` answered 560,646 characters, almost all per-row upstream warnings;
    the host inlined about 50,000 and saved the rest as one JSON line `Read` cannot page. F217 is ours (the lead's).
  - *Touches our recipe:* `claude plugin uninstall` now warns when a plugin's saved options or secrets may be left
    behind. Our manifest declares no saved options, so §10's reinstall recipe should see no warning; a warning there
    is a finding.
  - *Nothing for us:* tool-list changes now seen from a server that does not declare `tools.listChanged` (fastmcp
    advertises it on the 2026-07-28 wire Claude Code negotiates, `subscriptions/listen` being on by default); the `AGENTS.md` load after `/cd`; the
    MCP form's cursor; `claude mcp get` redacting secret headers; the sandbox, OpenTelemetry, Remote Control,
    self-hosted runner, VS Code, Windows and macOS items. Nothing names the 2026-07-28 wire, input-required,
    `${CLAUDE_PLUGIN_ROOT}` or tool annotations. The 2.1.341 read's *Breaks us, watch* items still stand.

- **Codex `codex-cli` 0.177.3** (read 2026-12-13 from the release notes, `rust-v0.176.0` to `rust-v0.177.3` with
  0.176.1 and 0.177.1, both empty; PR bodies read where they could change a verdict). 0.177.4 (2026-12-12, notes
  empty) is out but not installed here.
  - *Breaks us, measured 2026-12-13:* 0.176 #65812 makes `omit_skill_descriptions` stable and **on by default**: the
    model-facing skills catalog keeps each skill's name and file path and drops its description. Measured on 0.177.3
    with two `codex exec` runs in a scratch folder, the same prompt, the rollouts read: by default every plugin skill
    is listed as `- seats:kit-tools: (file: r2/kit-tools/SKILL.md)`; with `-c features.omit_skill_descriptions=false`
    the description comes back (`- seats:kit-tools: Find and use the installed kit's ... (file: ...)`). `codex features
    list` on this machine says `omit_skill_descriptions stable true`. Our own skills were not in either catalog: the
    plugin is installed here at 0.48.24 and `enabled = false` in `~/.codex/config.toml`, so the measurement is on the
    kit's skills, and ours follow the same renderer. What it moves for us: in Codex, a command's trigger phrases ("I
    have some papers", "is this PMID real", "HGVS") no longer reach the model, so routing to our seven commands rests
    on their names and on the server instructions' "Load `create-module` to route". Guides are loaded by path and are
    unaffected. The lever is the author's `features.omit_skill_descriptions = false`, a setting in their own Codex
    config, not one a plugin can ship. Handed to the lead, who answered the same day (`127a12b`): the README's Codex
    section names the change and gives the `config.toml` lines that bring descriptions back; the seven names (the
    person's pinned menu) and the server instructions stay.
  - *Nothing for us:* 0.176 #65734 and its three siblings (a legacy stdio server that answers the `server/discover`
    probe with an error result now falls back to `initialize`; fastmcp 4 answers discovery); #65775 (an explicit
    `enabled` override for a plugin's MCP server; ours ships enabled); #65791 and #66369 (opt-in skill path
    compression, off here); #66550 (no MCP lookup for skills without MCP dependencies; ours declare none); #65814
    (`UserPromptSubmit` hook messages; our Codex hooks are `PreToolUse` and `PostToolUse` only); 0.177 #66517
    (hook-controlled shell and patch arguments kept out of model metadata); #66604 (project instructions get five
    minutes to load instead of ten seconds); approvals going to the person by default (#66480); the Cloud, TUI,
    Vim, Dot, OpenTelemetry, Windows and model-catalog items. Nothing names `${PLUGIN_ROOT}`, the plugin's `cwd`,
    `startup_timeout_sec`, `tool_timeout_sec`, elicitation on the 2026-07-28 wire or tool annotations. The 0.175.0
    read's *Breaks us, watch* items still stand.

- **Codex `codex-cli` 0.175.0** (read 2026-12-10 from the release notes, `rust-v0.168.0` to `rust-v0.175.0` with
  0.169.1 and the 0.167.x patches; PR bodies read where they could change a verdict).
  - *Breaks us, watch (unmeasured):* 0.172 #62366, "Optional stdio MCP servers with cached tool lists now start on
    their first tool call by default": after a reinstall the cold `.venv` build moves from session start onto the first
    tool call, under a timeout the notes do not name (`startup_timeout_sec` or `tool_timeout_sec`). 0.173 #62552, a
    discovery watchdog that may relaunch a server silent on `server/discover`; ours is silent through `uv sync`, so
    which wire it lands on may depend on start speed. 0.175 #65077, patch hooks now run on patches submitted through
    the shell: our trace hook may record such an edit twice (`Bash` and the patch).
  - *The host now does a piece of ours:* 0.173 #62552, MCP connections shared across chats by default, only on the
    2026-07-28 wire, where `session_state_persists` already refuses to store a token. 0.169 #60038, a server's
    startup error reaches the model instead of a generic unavailable-tool error.
  - *Levers:* 0.169 #60638, `readOnlyHint` now decides automatic approval (checked 2026-12-10: the 48 tools marked
    read-only include none that writes; `record_decision` writes nothing itself, its hook records it). 0.171 #61286,
    `marketplaces.<name>.auto_update` (default false) would let consumer installs take a push without remove/add.
    0.174 #64023, numeric elicitation fields (handshake wire only; nothing on input-required). 0.174 #63613, a measured
    `durationMs` for a server's start.
  - *Fixed what we worked around:* 0.173 #62552, handshake initialization uses the configured startup timeout and a
    restart gets a fresh one (`test_a_killed_first_start_does_not_poison_the_next`'s case). 0.171 #62105, a release
    advertised for the plugin keeps live MCP sessions while the local bundle is unchanged.
  - No change to `${PLUGIN_ROOT}` substitution for `mcpServers`, our `"cwd": "."` (0.171 #61444 overrides it only
    when a host names the plugin), symlinks in installs, plugin skill discovery, or the MCP protocol versions.
    *Nothing for us:* TUI and workspace, cloud and remote exec, sandbox and permission profiles, providers and OAuth,
    HTTP-only MCP fixes, the `-c` deprecation, hook `onFailure: block`, Claude home-skill migration.

Earlier marks:

- **Claude Code 2.1.345** (read 2026-12-11 from the public `CHANGELOG.md` of `anthropics/claude-code`, the local
  cache stopping at 2.1.341; no 2.1.342 to 2.1.344 sections).
  - *Fixed what hit us:* a conversation stuck on "Prompt is too long" when the MCP tools are too large for one
    request (claude-code#102389); long calls to a local
    MCP server timing out after the computer wakes from sleep (our corpus-sized tools); an MCP server skipped for up
    to 15 minutes after its settings are corrected; a plugin uninstalled after a rename when its marketplace cannot
    be read, or no longer loading after a marketplace update brought a bad `marketplace.json`.
  - *Outside the plugin:* subagents' worktrees no longer stay locked after their background work ends
    (the person's global rule on unlocking worktrees was written against that behaviour).
  - Nothing in the range names the 2026-07-28 wire, input-required, `${CLAUDE_PLUGIN_ROOT}`, tool annotations, MCP
    elicitation beyond screen-reader wording, skills served by a server, or `engines`. *Nothing for us:* workflows,
    fullscreen and screen reader, providers and sign-in, managed settings and sandbox, auto mode, hooks' new fields,
    OpenTelemetry, Remote Control and the web, the self-hosted runner, VS Code, Windows-only fixes.
  - The 2.1.341 read's *Breaks us, watch* items still stand (under Earlier marks).

- **Claude Code 2.1.341** (read 2026-12-10 from `~/.claude/cache/changelog.md`, 2.1.321 to 2.1.341; no 2.1.324 or
  2.1.338 sections). Read by a subagent against the list below, each claim it made that bears on us checked here.
  - *Breaks us, watch:* 2.1.340, "most edits to a plugin's marketplace listing now reach you only with a new version
    or a reinstall" (we bump on every release; a listing-only edit no longer travels). 2.1.330, a session moved to the
    background cannot follow an MCP task "if its server uses stdio" (our task tools). 2.1.335, a plugin fetched during a
    headless first start (`-p`, SDK) "may not load until a later start" (benchmark and fresh-clone `-p` runs).
    2.1.325, plugin loading skips "unsafe paths and links": `claude plugin validate .` on 2.1.341 passes, the
    `AGENTS.md` symlink not flagged (one warning: no icon). 2.1.334, a plugin past an unstated size limit is refused.
  - *The host now does a piece of ours:* 2.1.339 and 2.1.337, open sessions load a newly installed plugin themselves,
    so CLAUDE.md §10's "tell the user to start a new session" after a reinstall is no longer needed (a code change
    after `uv sync` still wants `/reload-plugins`). 2.1.337, `/plugin` counts a plugin's skills' context cost (we
    measured ours by hand). 2.1.333, a `/plugin` warning names two skill folders sharing a name.
  - *Levers:* 2.1.323, `engines["claude-code"]` in `plugin.json` (a host floor for the wire we rely on). 2.1.332,
    skills served by an MCP server (beta, `server:skill`): the server could serve the guides. 2.1.323,
    `MCP_SDK_GENERATION=v1` runs the v2 client with the earlier handshake; whether that brings back a session id or a
    pushed question is unmeasured.
  - *Fixed what hit us:* 2.1.326, tool search "loading another MCP server's tool when asked for a tool by its exact
    name" (our `validate_module` beside -lite's); 2.1.326, parallel MCP calls reading another call's result; 2.1.333,
    two sessions adding or updating a marketplace at once (seats starting together); 2.1.331, an interrupted plugin
    update leaving a partial folder; 2.1.333, a CRLF skill header with an unquoted colon ignored (NTFS clones).
  - Nothing in the range names the 2026-07-28 wire, input-required, `${CLAUDE_PLUGIN_ROOT}`, tool annotations, an
    MCP output cap or an MCP startup timeout. *Nothing for us:* HTTP, remote and OAuth MCP, mods, Code Mode, managed
    settings, Remote Control and cloud, IDE and Desktop UI, auto mode and sandbox, providers and models, compaction,
    terminal UI, Windows-only fixes, artifacts, workflows, telemetry.
- **Claude Code 2.1.319** (2026-11-07, the version running this seat). No release before it is read: the mark
  starts here, fast-forwarded (the kit's base, "A mark may be fast-forwarded").
- **Codex `codex-cli` 0.167.0** (read 2026-11-07 from its release notes, `rust-v0.167.0`, 2026-11-06; the mark started
  at 0.166.0 the same day). Nothing for us. Lines read against the list below: tool names and annotation hints now
  reach MCP approval metadata (#58161; our `ToolAnnotations` are camelCase, so they arrive); per-chat leases on
  shared MCP connections (#57978), which is the session lifetime `auth.session_state_persists` relies on, so the
  first symptom to look for is a reveal or a stored token that a second chat cannot find; plugin configuration
  gains app settings (#58428), unused here. No change to `${PLUGIN_ROOT}` substitution, `cwd`, skill discovery
  or the MCP protocol versions.

## What the plugin uses

### Claude Code

- `.claude-plugin/plugin.json`: `skills: "./skills"` (every `SKILL.md` a `/`-command, every `GUIDE.md` loaded
  by path); `mcpServers` launching `uv run --no-dev --project ${CLAUDE_PLUGIN_ROOT} …` over stdio.
- `.claude-plugin/marketplace.json`; the tracked `.claude/settings.json` declares the `just-dna` marketplace as a
  `github` source (`dna-seq/just-module-creator`, what consumer clones install from; a `directory` source until
  2026-11-29) and enables the plugin per repository (CLAUDE.md §11). A project-declared marketplace registers at
  session start, and marketplace names are machine-wide. Install is a copy under `~/.claude/plugins/cache/`; `claude plugin
  uninstall / marketplace update / install` is the reinstall (CLAUDE.md §10).
- Hooks: `hooks/hooks.json` (auto-discovered), the RM31 trace ledger on `PreToolUse`, `PostToolUse` and
  `SessionEnd`. No `commands/` directory (a command file would shadow a skill of the same name; a test refuses it).
- MCP: tool listing size (descriptions are paid context), `ToolAnnotations` in snake_case (SDK 2.x field names;
  `test_every_tool_hint_reaches_the_wire` reads them off the wire), the session lifetime the token store relies on
  (`auth.session_state_persists`).

### Codex

- `.codex-plugin/plugin.json`: `skills: "./skills/"`; `mcpServers` with `"cwd": "."`, because Codex substitutes
  `${PLUGIN_ROOT}` only in hook commands. It carries the second hand-bumped version.
- Hooks: `"hooks": "./hooks/codex-hooks.json"`, the same trace ledger on `PreToolUse` and `PostToolUse`.
- Installs from git into `~/.codex/plugins/cache/<marketplace>/just-module-creator/<version>/`, dropping symlinks
  (`AGENTS.md` arrives missing); the first start builds that copy's `.venv` cold. `tests/test_codex_install.py`
  drives the reinstall (CLAUDE.md §11).

### Both

- The MCP wire: fastmcp is `>=4.2.5,<5` (the `<4` pin lifted 2026-11-23, 0.48.19). Claude Code negotiates the
  sessionless 2026-07-28 protocol; there `set_state` lasts one call without a transport session id, so
  `auth.session_state_persists` refuses to store a token, and the server cannot push a question, so a tool that
  asks returns an `InputRequiredResult` and reads `ctx.input_responses` on the host's next call (`record_decision`,
  F172). A host release that gives that wire a session id, or drops input-required, moves us there first; one that
  drops the handshake protocol versions moves Codex's path. Read each host release for its MCP protocol line.
- **Which wire a Claude Code session is on: read its log, never the shape of a call** (2026-12-29, 2.1.358; F342 inferred it
  and was wrong). `~/.cache/claude-cli-nodejs/<cwd>/mcp-logs-plugin-just-module-creator-just-module-creator/<start>.jsonl`
  holds `"protocolEra"` and `"negotiatedProtocolVersion"` in its `Connection established` line. The question of an
  `InputRequiredResult` is logged as **one** `Calling MCP tool` line with a `Received elicitation request` under it, the
  host's second request unlogged, so it looks like a pushed question. A slow start logs `negotiation probe timed out`
  and still lands on 2026-07-28 (all four sessions opened here on 2026-12-29). So the F172 branch is measured on this
  host: `record_decision` asked, a person accepted after 78 s, `approved: true`. Nothing bounds the wait.

## What to read in a host release

Plugin manifest fields and their substitution variables; skill discovery and how `SKILL.md` / non-`SKILL.md`
files are listed; MCP protocol versions, session handling and tool-listing limits; install and cache layout.
Everything else is *nothing for us*, listed in one line.
