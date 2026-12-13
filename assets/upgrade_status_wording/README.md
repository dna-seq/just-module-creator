# `registry_upgrade_status` on the polygon (`test-sheep`)

A tester probe of 2026-12-12 ~04:51Z, plugin 0.48.31 (just-dna-registry client 0.36.0, polygon on compiler 0.10.0),
host MCP, run unattended. The tool had never been probed. Read only, no token.

## The call

`registry_upgrade_status(target="test", namespace="test-sheep")`

## What it answered

- `message`: *"21 current version(s) match on the polygon (https://module-polygon.just-dna.life), 21 not current.
  `held` names a sweep verdict to read; `behind` may be a hold from before sweeps were recorded. Republishing is the
  author's call, and never needed for a version that reads `current`."*
- `counts` (whole catalog): `held 0, would_upgrade 47, behind 0, unknown 0, current 1`; `swept 47`,
  `sweeps_on_record 3`, `compiler 0.10.0`.
- All 21 `test-sheep` items: `state: would_upgrade`, `gap: contract`, `compiled_under` 0.8.0 or 0.8.6,
  `last_sweep.status: "would upgrade"`, `applied: false`, `code: next_patch` (sweep of 2026-12-06T23:43:35Z).

Upstream's definition (`just_dna_registry.models.api.UpgradeStatusItem.state`, installed 0.36.0): *"`would_upgrade`:
the newest recorded sweep was a dry run that would re-publish it"*, and `version` is *"The module's current
(non-yanked) latest version"*.

## What it broke on

- **F209.** "current" carries two meanings in one sentence (latest version, and the state `current`), and the
  message explains the two states that occur zero times while saying nothing of `would_upgrade`, the only state
  in the answer.

The rest held: the narrowing by namespace matches the items, `counts` covers the whole catalog as the docstring
says, and `swept`/`sweeps_on_record` are present.

## Recheck on 0.48.32 (2026-12-12 ~20:55-21:10Z, installed copy, host MCP, unattended)

The same call now answers *"21 module(s) match on the polygon ..., each read at its latest version: 21 current.
`current`: nothing found to bring up to date."*: every item now reads `current`, `compiled_under` 0.10.0, `gap` none
(`counts`: 48 current); each has `last_sweep: null`, so what brought them there the answer does not say. The tally by state and the explanation of only the states present hold; the
`would_upgrade` sentence could not be exercised live (no such module tonight), so that half rests on its test.
**F209 holds fixed as far as the polygon can show.**
