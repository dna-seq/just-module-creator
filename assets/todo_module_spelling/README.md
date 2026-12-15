# `todo(list, module=…)` matches the spelling, not the module (F219)

A tester probe of 2026-12-12 05:19-05:21Z, plugin 0.48.31, host MCP, run unattended. `todo` had one mention in the
notes and no probe. The store is the person's own (`~/.config/just-module-creator/state.json`), so this example
keeps the calls and answers, not the file. Record ids are that store's.

## What it answered

The store held twelve records, among them `longevity_sirt6` as a bare name (records 4, 5) and
`/data/sources/just-module-creator/data/interim/repro-bench-4/run-sirt6-b/longevity_sirt6` (6-8).

| `list(module=…)` | records returned |
|---|---|
| `longevity_sirt6` | 4, 5 |
| `…/run-sirt6-b/longevity_sirt6` | 6, 7, 8 |
| `…/run-sirt6-b/longevity_sirt6/` (trailing slash) | **none**, `open_count: 0` |
| `assets/htt_cag_repeats` (relative; records 2, 3 hold the absolute path), `include_done=true` | **none** |

Then `add(text=…, module="assets/lint_blank_defaulted_htt/")` stored the string as given (record 13), and
`list(module="/data/sources/just-module-creator/assets/lint_blank_defaulted_htt")` answered **none**,
`open_count: 0`.

## What it broke on

- **F219** (ours). The description says `module` is *"`namespace/name` or a spec directory"* and asks the agent to
  *"read the list for a module before resuming it"*. A spec directory is compared as a raw string
  (`tools/memory.py`, `r.module == wanted`), never resolved, so the same directory written with a trailing slash or
  relative to the project misses every record, and the answer is an empty list with `open_count: 0`: the shape of
  "nothing pending". The bare name `longevity_sirt6` (records 4, 5), which is neither form, was accepted by an earlier `add`.

The rest held: `include_done` shows closed records, `state_file` names the file.

## Recheck on 0.48.32 (2026-12-12 ~20:55-21:10Z, installed copy, host MCP, unattended)

`todo(list)` with the absolute path, `assets/lint_blank_defaulted_htt/` and `./assets/lint_blank_defaulted_htt`
each list record 13 (stored under the old trailing-slash spelling); `assets/htt_cag_repeats` lists nothing.
**F219 holds fixed** for listing one stored record by three spellings. Not probed: the `namespace/name` form of
`module`, and an `add` under one spelling listed under another.

## Recheck on 0.48.33 (2026-12-14 22:42-22:44Z, installed copy, host MCP, unattended)

The two cases the 0.48.32 recheck left untried. Records 14 and 15 are this probe's, both closed at once; nothing in
the store is deleted, so they stay.

| call | answer |
|---|---|
| `add(module="test-sheep/test_hfe_hemochromatosis")` (the polygon rehearsal of `data/interim/r44_hfe_check`) | record 14, stored as written |
| `list(module="test-sheep/test_hfe_hemochromatosis", include_done=true)` | 14 (the control) |
| `list(module="/data/sources/just-module-creator/data/interim/r44_hfe_check", include_done=true)` | **none**, `open_count: 0` |
| `list(module="test_hfe_hemochromatosis", include_done=true)` | **none**, `open_count: 0` |
| `add(module="data/interim/r44_hfe_check/")` | record 15, stored as the resolved absolute path |
| `list(module=<that absolute path>, include_done=true)` | 15 |
| `list(module="/data/sources/just-module-creator/data/interim/repro-bench-4/run-sirt6-a/longevity_sirt6", include_done=true)` | **none**, `open_count: 0`, while records 4 and 5 are open |

Records 4 and 5 were added on 2026-11-18 (plugin 0.48.15, before F219's fix) by a benchmark session whose cwd was
`repro-bench-4/run-sirt6-a`, as `longevity_sirt6`, which is also the name of a spec directory under that cwd; stored
as written. This probe's server ran with its cwd at the repo root, and a stored value is resolved against the
reader's cwd, so the miss above is that cwd's. Read from that session's `tool_use` blocks (transcript `5c763a6a`).

**F219 holds fixed** for a directory added under one spelling and listed under another. **F229** (new): a
`namespace/name` and the spec directory of the same module are two separate lists, while the description and
`module-status` offer either as the key for "this module", and a miss reads as nothing pending.

### The reader's cwd (2026-12-14 ~22:55Z, in-process driver, read-only)

`todo(list, module=".../repro-bench-4/run-sirt6-b/longevity_sirt6", include_done=true)` through
`fastmcp.client.Client(build_server())` on the installed 0.48.33 copy, so not the host wire: started with its cwd in
`repro-bench-4/run-sirt6-b` it lists **4, 5**, 6, 7, 8 (`open_count: 5`); started at the repo root, 6, 7, 8. Records 4
and 5 belong to run-sirt6-a; stored as `longevity_sirt6`, they resolve against whichever directory the reader stands
in. Part of F229.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

`list(module=".../repro-bench-4/run-sirt6-b/longevity_sirt6")`: records 6-8, `open_count: 3`. Records 4 and 5
(`longevity_sirt6`, bare), 9 and 10 (other runs' directories) are in `same_name_elsewhere` and not in the count. A
stored name is no longer read against the reader's cwd. Then `add(module="test-sheep/test_hfe_hemochromatosis")`
made record 16, and `list(module="data/interim/r44_hfe_check/")` (`module.name: test_hfe_hemochromatosis`) returned
no records with `open_count: 0`, `same_name_elsewhere` holding 16 and the message *"Nothing is filed under this key,
but 1 open record(s) are filed under another key of the same module name ... read them before taking this as nothing
pending."* Record 16 was closed at once. **F229 holds fixed.**
