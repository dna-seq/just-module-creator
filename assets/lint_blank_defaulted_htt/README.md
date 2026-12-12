# `lint_rows` passes blank defaulted cells that `validate_module` refuses (F218)

A tester probe of 2026-12-12 05:30-05:45Z, plugin 0.48.31 (just-dna-compiler 0.10.0), host MCP, run unattended.
`table_requirements` had one mention in the notes and no probe; its description makes a claim this example tests:

> `defaulted` columns are the trap: not required, and yet an empty cell arrives as None rather than as the field's
> default and fails on type. Write the default out explicitly.

`table_requirements("repeat_alleles.csv")` answers `defaulted: {measure_kind: "repeat_count", unresolved: "false"}`.

## The files

- `repeat_alleles.as_authored.csv`: `assets/htt_cag_repeats/repeat_alleles.csv` as committed, both cells written out.
- `repeat_alleles.blank_defaulted.csv`: the same five rows with `measure_kind` empty on every row and `unresolved`
  empty where it was `false`. The `unresolved=true` sentinel row keeps its `true`, so the lint's sentinel check is
  not what moves.

The spec around them is `assets/htt_cag_repeats` (its `module_spec.yaml`); the probe ran on copies under
`data/interim/r37_htt_lit` (as authored) and `data/interim/r42_htt_defaulted` (blanked).

## What each tool answered

| | `lint_rows` (text of the file) | `validate_module(strict=true)` (the copy) |
|---|---|---|
| as authored | 0 errors | `valid: true` |
| blank defaulted | **0 errors**, 1 warning (`unresolved` sentinel, on a one-row paste) | **`valid: false`**, 9 errors: `[measure_kind]: Input should be a valid string` on lines 2-6, `[unresolved]: Input should be a valid boolean` on lines 2-5 |
| `unresolved=maybe` (one row) | 1 error, `Input should be a valid boolean` | not run |

So the lint does type-check the column (`maybe` is refused) and passes only the empty cell, which the compile then
refuses.

## What it broke on

- **F218** (upstream). `lint_rows` promises *"`error` blocks a compile"* and is to be used *"before writing anything
  to disk"*; on blank defaulted cells it reports no error, and the compile's pre-flight refuses every such row.
  `table_requirements` is right about the trap; the lint is the tool that misses it. The cause is in the compiler's
  `hints._validate_row`: `payload = {k: v for k, v in cells.items() if v != ""}`, so an empty cell is dropped and the
  model's default fills it, where the compile's loader (`_load_csv_rows`, per `just_dna_format.base`'s own
  docstring) turns an empty cell into `None` and keeps the key.

The rest held: `table_requirements` on `variants.csv`, `sources.csv` and `licensing.csv` (one answer for the two
spellings), its refusal of `resolution.csv` pointing at `describe_machine_table`, and its refusal of an unknown kind
listing the authorable ones.
