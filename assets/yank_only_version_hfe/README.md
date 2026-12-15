# `registry_yank` on a module's only version promises a previous version that does not exist

A reference example from the tester seat, 2026-12-14, committed 22:07Z (e322bd1), plugin 0.48.33 (registry 0.38.0), installed copy,
host MCP, unattended. `registry_yank` and `registry_unyank` had never been probed. Done on the polygon only
(`target="test"`), on the tester's own rehearsal, and reversed in the same sitting.

## Subject

`test-sheep/test_hfe_hemochromatosis`, one version, `0.1.0` (content signature 44ad4449), published 2026-12-13 as
the 0.48.33 release recheck. Before: `latest_version: "0.1.0"`, `yanked: false`, downloads 8.

## Each claim, one call each, in order

| claim (yank docstring or message) | call | result |
|---|---|---|
| "out of default listings" | `registry_search(test, namespace=test-sheep)` | 21 modules, HFE not among them; `query="hfe"` → `total: 0` (after unyank the same call → 1) |
| "out of `latest`" | `registry_get_module` | `latest_version: null`, `versions[0].yanked: true`, module stats zeroed |
| "still fetchable for anyone pinned to it" | `registry_download(version="0.1.0")` | downloaded and verified (`data/interim/r46_yanked_download`) |
| **"until you do, new installs land on the previous good version"** | `registry_download(version="latest")` | **`HTTP 404: test-sheep/test_hfe_hemochromatosis has no published version`** |
| "The content claim is NOT released" | `registry_is_published(spec_dir=r46_close_enrich)` (same signature) | `free_to_publish: false`, `published_as` names 0.1.0 `yanked: true` |
| unyank: "listed again and eligible for `latest`" | `registry_download(version="latest")`, search | 0.1.0 downloaded; search finds it again |

## What it found (F225, in `docs/dogfooding.md`)

The yank message's fallback sentence is written unconditionally (`tools/registry.py`, the success branch of
`registry_yank`). Yanking the only version leaves no version to land on; the registry says so (`no published
version`) and our message says the opposite. On the catalog, the author who yanks a first and only release reads that
consumers are still served, when a new install of the module fails.

State after the probe: unyanked, as before.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

`registry_yank(test-sheep/test_hfe_hemochromatosis@0.1.0, target=test)`, still the module's only version: the
message now reads *"Until you do, new installs get the newest version not yanked; if this was the module's only one,
there is none, and `latest` answers that it has no published version."* `registry_unyank` at once. Afterwards
`registry_search(test, namespace=test-sheep, query=hfe)` lists it again. **F225 holds fixed.**

## Several versions (2026-12-15 18:47-18:49Z, 0.48.38, polygon, host MCP, unattended): holds

The case this example lacked. `test-sheep/test_mt3243_heteroplasmy`, published in this order: 0.1.0, 0.2.0, then 0.1.1
as a fix to the older line, each with one reworded conclusion (`data/interim/r71_yank_a`, `_b`, `_c`).

| step | `latest` by `registry_download` | `registry_search` shows |
|---|---|---|
| all three up | 0.2.0 (the highest number, not the last published) | 0.2.0 |
| 0.2.0 yanked | 0.1.1 | 0.1.1 |
| 0.2.0 unyanked | not downloaded again | 0.2.0 |

While yanked, `registry_is_published` on the 0.2.0 rows still answers `free_to_publish: false`, naming 0.2.0
`yanked: true`. A second yank of the same version and an unyank of one never yanked both answer `success`, in the
words of a first one. Version `0.3.0` and the word `latest` are refused with `HTTP 404: version_not_found`. All three
versions are left up, unyanked, `test_`-prefixed for the purge. `registry_delete_version` was not called.
