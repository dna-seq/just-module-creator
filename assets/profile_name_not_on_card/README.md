# The display name `registry_profile` sets never reaches a module card

A reference example from the tester seat, 2026-12-16 00:43-01:05Z, plugin 0.48.39 (registry client 0.38.3, polygon
0.38.4), host MCP, unattended. `registry_profile` was the one no-bump edit tool never probed from this seat (the
2026-12-14 pass, `assets/subtitle_unseen_in_search_hfe`, left it out). Polygon only (`target="test"`), the tester's own
account `sheep`, every field restored and read back by `registry_whoami` in the same sitting.

## Baseline

`registry_whoami(test)`: `display_name`, `avatar_url`, `funding_url`, `email` all `null`; `orgs: []`.

## Each claim, one call each, in order

| claim (docstring or skill) | call | result |
|---|---|---|
| (no arguments) | `registry_profile(test)` | refused locally, naming the four fields |
| "Only the fields you pass are sent" | `funding_url` alone | only `funding_url` set; the other three stay `null` |
| `funding_url` "is the link a module card shows beside its author" | `registry_get_module(test, test-sheep/test_mt3243_heteroplasmy)` | `author_funding_url` carries it; the live UI renders it as "♥ support the author" (holds) |
| `""` clears one | `funding_url=""` with `display_name` set | `funding_url: null` (not `""`), message says `cleared: funding_url` |
| (URL guard) | `avatar_url="not a url"`; `funding_url="javascript:alert(1)"` | HTTP 422 `must be an http(s) URL`, both; nothing stored |
| `org` is "an organisation you own" | `org="test-sheep"` (a namespace); `org="sheep"` (the account) | HTTP 404 `org_not_found`, both. An org owned by someone else: none found on the polygon, so not reached |
| (blank name) | `display_name="   "` | **stored as three spaces**; the registry's own profile form trims and sends `null` for the same input (`app.js`: `.value.trim() \|\| null`) |
| (length) | a 310-character `display_name` | stored whole; nothing of ours claims a limit |
| module-publish: "the name and funding link a card shows for you" | `display_name="Sheep Probe"`, then the card | **the name is on no card.** The record (`GET /api/v1/modules/test-sheep/test_mt3243_heteroplasmy`, the endpoint `registry_get_module` reads) carries `owner: "sheep"` and no display name; the live UI (`/ui/static/app.js`, fetched from the polygon, line 1564) renders `"owner " + m.owner`, the handle. `display_name` appears only in the signed-in account's own panel (line 337, `me.display_name ?? me.account`) |
| restore | `display_name=""` | `registry_whoami`: all four `null`, as the baseline |

## What it broke on

`skills/module-publish/SKILL.md`'s table row: *"the name and funding link a card shows for you | `registry_profile`"*.
The funding link half holds; the name half does not, so an author asked to set the name a card shows gets a
success and an unchanged card. Filed as F269. The blank name is the smaller half of it: a name of spaces is
accepted and stored, where the registry's own form would have cleared it.
