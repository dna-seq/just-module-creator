# Codex: a first install cut short stays broken, and every push to `main` replaces the install

A reference example from the tester seat, 2026-12-15 19:37-20:25Z, plugin 0.48.39 installed from GitHub as the README
says, Codex 0.177.4, uv 0.12.23, Python 3.14, NTFS (`/data`), load average 85-145 throughout (so no duration here is
a normal one). A throwaway `CODEX_HOME`, `data/interim/codex-probe-home`, signed in by the person (desk #720). Found
**F265** and **F266** (`docs/dogfooding.md`). Run logs: `data/interim/codex-probe-runs/`, not committed.

How the two sides were read: a `uv` shim first on `PATH` relayed the server's stdio and logged each JSON-RPC line; a
0.3 s poll logged the server's processes and its `.venv`; a walk of every `RECORD` in the venv checked each installed
file's presence and sha256.

## Sessions

| run | state before | what the session did | result |
|---|---|---|---|
| rehearsal, then the person's hook approval (TUI) | new install | opened, quit within a minute, twice | venv left without `_duckdb…so` and the polars engine |
| `a_warm`, `b_warm2` | that venv | asked for `describe_table` at once | "unavailable" (the server still starting or failing: not recorded which) |
| `c_wait` | that venv | the same, with 200 s of waiting | "unavailable": the server exits 1 after about 2.5 s, twice; by hand, `No module named '_duckdb'` |
| `d_short` | removed and re-added, no venv | "Reply with the single word ok", 13 s | `polars_runtime_32` marked installed, its two files missing |
| `e_second` | that venv | waited 120 s | `uv` installed the rest and left polars as it was |
| by hand | that venv | `initialize`, three tools | starts in 4.5 s; `describe_table` and `validate_module` answer; **`compile_module`: `name 'PyDataFrame' is not defined`** |
| `f_cold` | removed and re-added, no venv | stayed open | complete venv (5,437 files); server ready 87 s after the start; the tool appeared mid-session and answered |
| `g_warm` | that venv | asked at once | answered in 8 s |
| `h_edits` | that venv, `main` pushed since | two edits | Codex replaced the plugin copy at 20:10:23Z; the venv was gone while the server ran; no ledger |
| `i_edits` | no push since | two edits | venv kept; **no ledger**; `/hooks`: "Modified since last trusted - review required" |
| `k_skills` | | "I have two papers about caffeine and a gene …" | read `create-module/SKILL.md` first |

In every broken venv `uv sync --check` says "Would make no changes": uv reads the `dist-info` folder, which was
written before the large file beside it was copied.

## What voids the hook approval

Codex's `plugin_content_hash` (`hooks/src/engine/plugin_fingerprint.rs`, `rust-v0.177.4`) covers every file of the
installed copy but `.venv`, `__pycache__`, `*.pyc` and `*.egg-info`: docs, assets, `.git` and
`.codex-marketplace-install.json`, which holds the revision. Reimplemented and run on the installed copy:

| change | fingerprint |
|---|---|
| `codex plugin remove` and `add`, same commit | same |
| marketplace refresh, no new commit | same |
| first refresh after `marketplace add`, same tag or commit | **moves**, and the venv goes |
| `main` from c46db79 to 1231830 | the approval recorded before it no longer matches; `hooks/` and `tracehook.py` are identical in both |

A marketplace added with `--ref v0.48.39` stays still after its first refresh.

## The three host changes the liaison asked about (648926235)

1. **0.172, lazy start.** On a new install the server starts with the session, not at the first call. The cold build
   fits the 300 s budget when the session stays open (87 s here). Not seen: a lazy start from a cached tool list.
2. **0.173, the discovery watchdog.** After 10 s without an answer to `server/discover`, Codex sends `initialize` on
   the same connection. Our server then answers the discover first and refuses the handshake (-32022, "connection is
   serving the 2026-07-28 protocol"); Codex starts a second server, which lands on the 2026-07-28 wire. It works, for
   one extra start.
3. **0.175, patch hooks on shell patches.** Not measured yet: the hooks never ran (F266).

Skills shown by name only since 0.176: the plain request above still reached `create-module`. One run, in a folder whose
path contains the plugin's name.

## To recheck

F265: remove and add the plugin, run `codex exec "Reply with the single word ok."` in a home signed in, then
`compile_module` in the next session: it should compile, or the start should say the install is incomplete and repair it.
F266: approve the hooks, push any commit, start a session, edit a module table: `logs/trace/` should have a line.

## Claude Code (2026-12-15 23:36Z to 2026-12-16 00:37Z, tester)

The same plugin release, 0.48.39, exported with `git archive` to `data/interim/claude-probe/plug` and loaded with
`claude -p --plugin-dir` from an empty folder outside every repository, user settings off (`--setting-sources project`),
Claude Code 2.1.348. A private `UV_CACHE_DIR`, primed once by a complete sync of a second copy, so the shared `/data/uv`
was never touched by a killed `uv`. Load average 90-145. Each run kept `--debug-file`; a 0.5 s poll logged the server's
processes and the venv's `dist-info` count; a walk of every `RECORD` checked each file's presence and sha256.

| run | state before | what the session did | result |
|---|---|---|---|
| `a_cold_short` | no venv | "Reply with the single word ok.", 5 s | `uv` gone with the session: 12 packages marked installed, 3 damaged (`fastmcp`, `typing_extensions` with no `RECORD`; `pyyaml` without its files) |
| `b_second` | that venv | stayed open 108 s | *"connection timed out after 30000ms"* at 30 s; `uv` gone by 41 s; 17 packages, the same 3 damaged |
| `d_samefolder`, `e_re1`-`e_re9` | that venv, within 15 min | opened | no start at all: *"Skipping connection (recent failure cached retries automatically in 15 min, or edit the plugin config to retry now)"*, in any folder |
| `e_re10` | 15 min later | opened | timed out at 30 s again: 31 packages, **4 damaged** (the polars engine joined) |
| `f_prime` | the complete copy, another path, cache entry live | opened | started, then timed out at 30 s under load. The cache entry carries an `id` that differs between the two paths (07ce3896… vs e4db8fc8…), so it is per configuration, not per name |
| README warm-up | the damaged venv | `uv sync --project …` | exit 0 after 11.5 min, 110 packages, `--check` "Would make no changes", **the same 13 files missing**; the server dies at import: `No module named 'typing_extensions'` |

`import yaml` and `import _polars_runtime_32` both succeed on the damaged venv: a folder without `__init__.py` imports
as an empty namespace package. A completeness check has to read `RECORD`, not try an import.

Not tried: `MCP_TIMEOUT=120000` (the README's third remedy; it can only help a first start not yet cut short), and the
lead's launcher (c6becb7, not wired).

### To recheck on Claude Code

On the release that wires the launcher: export it the same way, run `a_cold_short`, then open sessions until one
connects; `compile_module` on `assets/fto_bmi` must succeed, and the walk must find nothing missing. Delete
`plugin:just-module-creator:just-module-creator` from the failure cache between runs only if the 15-minute wait is
not what is being measured (`~/.claude/mcp-needs-auth-cache.json` holds it; editing it is the person's file).
