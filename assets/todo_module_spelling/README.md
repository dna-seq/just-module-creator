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
