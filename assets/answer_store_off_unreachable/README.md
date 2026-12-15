# The answer store's off state: described, and reachable from no route we document

A reference example from the tester seat, 2026-12-14, plugin 0.48.33 (enricher 0.11.0), installed copy, read only:
the probe was meant to see the `Live lookups (answer store off)` line that 0.48.33's changelog documents, and stopped
at finding no way to turn the store off from this surface.

## What the surface says

`models.ANSWER_USAGE`, the description of every `answer_usage` field: *"With the store off the line reads `Live
lookups (answer store off) <source> live=M`: every answer was asked live."* The 0.48.33 changelog: *"`answer_usage`
documents the `Live lookups (answer store off)` line that replaces the store's when it is off."*

## How the store is turned off, upstream

- CLI: `just-dna-enricher enrich --no-answer-store` (listed in our `skills/module-101/references/CLI.md`, `enrich` row).
- Library: `LookupClients(answer_store=False)`, or `JUST_DNA_ANSWER_STORE` exported empty
  (`just_dna_enricher.locations.answer_store_path`: *"the setting (empty disables)"*).

## What our surface offers (searched in the installed 0.48.33 copy)

- No tool argument: `enrich_module`, `lookup_variant`, `refresh_sidecar` and the rest take no store switch; our
  `LookupClients` is built with upstream's default (`answer_store=None`, so the env var or the cache base decides).
- `remember_setting`: `userconfig.SAVABLE` holds `user_email`, `cache_prewarm`, `cache_full`, `s2_api_key` and the
  cache lanes' variables, not `JUST_DNA_ANSWER_STORE`.
- `.env.template`, `README.md`, every skill and guide: no mention of `JUST_DNA_ANSWER_STORE` or of turning the store off.
- `docs/just-dna-format-pending-fixes.md`: no written reason for leaving `--no-answer-store` unwrapped.

So the off line can appear only when whoever starts the server happens to export the variable empty, which nothing we
ship tells them. Not checked: whether a `JUST_DNA_ANSWER_STORE=` line in the project's `.env` (read by
`userconfig.load_env`) reaches the enricher; that needs a server restart, and I did not run one.

## What it found (F222, in `docs/dogfooding.md`)

The surface names a state it cannot reach (CLAUDE.md §5: *"the surface names a thing it cannot do"*), and
the CLI flag that reaches it is unwrapped with no reason written. Whether to wrap it (a per-call argument, a savable
setting) or to write the reason down is the lead's call.

## Recheck on main e322bd1 (2026-12-14 ~23:15Z, in-process driver, not the host wire)

`enrich_module(spec_dir=<copy of r44_hfe_check>, answer_store=false)`: `answer_usage` reads *"Live lookups (answer
store off) https://eutils.ncbi.nlm.nih.gov/entrez/eutils?db=snp live=11"* and the same for seqrepo. The control, the
same call on a second copy with the default, reads *"Answer store ... release=... stored=0 live=11"*. Holds fixed on
main; recheck from the installed copy at the release that carries 1bb0b95.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

Two copies of `data/interim/r40_hfe_rev` (`r54_store_off`, `r54_store_on`). `enrich_module(answer_store=false)`:
`answer_usage` reads *"Live lookups (answer store off) https://eutils.ncbi.nlm.nih.gov/entrez/eutils?db=snp live=11"*
and the same for the seqrepo. The control with the default reads *"Answer store ... stored=11 live=0"*. Both runs
resolved 12 and checked 12 refs. The description of `enrich_module` names the argument and the line it produces.
**F222 holds fixed** over the host wire, the half the e322bd1 recheck could not reach.
