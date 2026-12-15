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
