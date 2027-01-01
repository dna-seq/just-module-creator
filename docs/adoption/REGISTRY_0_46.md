# Integration ledger: just-dna-registry 0.46

Read at: `94cb78c`

Source: `git -C /sources/just-dna-registry show 94cb78c:docs/INTEGRATION_0_46.md`, the complete note, on their branch
`format-0.16-adoption`, read whole with the client's diff from `v0.45.3` on 2027-01-01. Checked with
`scripts/integration_ledger.py 0.46 --upstream registry`. **0.46 is not out**: it follows format 0.16.0 on PyPI, and
**`Read at:` moves to the tag our lock installs before any release says "adopted"**. The liaison's reading is the
0.46 paragraph in `docs/UPSTREAM_REGISTRY.md`.

States: **carried** (code, test or skill named), **not ours** (why, or whose), **owed** (what is missing; each names
RM188). "Pass-through" means a tool hands the registry's answer on whole, so a new field needs no code of ours.
Everything here sits on `build/adopt-0.16`.

| item (doc heading or bullet, quoted short) | concerns us? | evidence in our tree | note |
|---|---|---|---|
| Title: "Integrating registry 0.46 — what changes against 0.45"; for upstream's 0.16.0 | yes | this ledger; INTEGRATION_0_16.md | carried |
| "1. What you must change" | yes | rows below | item by item |
| `allow_test_data=true` to create a `test-` organisation, organisation namespace or account on production, else `422 test_data_on_prod` | yes | targets.py `prod_refusal` (an `org` arm); tools/registry.py `registry_create_org`, `registry_create_org_namespace`; auth.py `_registration_failure`; skills/module-publish/SKILL.md; tests/test_localstore.py | carried: the flag is not offered, as on the publish and the personal claim. The two organisation calls refuse before a request. A registration is sent, because a known install-id gets its key back whatever the name, and the server's refusal is explained |
| Move to format 0.16 first, a server and its clients together; four new warning codes | yes | pyproject.toml floors; SYMPTOMS.md | carried on the branch; the codes are INTEGRATION_0_16.md's rows |
| Eight more authored file names for your own list | yes | tools/proxy.py imports the registry's `RECOGNIZED_SPEC_FILES` | carried: no list of our own; all eight are in the installed one |
| A file of your own under one of those names is refused (RM776) | yes | SYMPTOMS.md ("A file of your own named ...") | carried |
| Joining `sv_extents.parquet` to `haplotypes.parquet` (RM784) | no | n/a | not ours: a consumer's join |
| Do not assume a module says something about a person's variants (an ancestry panel) | yes | models.py `RegistryModule.facts`; ancestry_markers.md | carried: the card says `ancestry_panel` beside a `variant_count` of 0 |
| Do not send a 0.16 `resolution.csv` to a server on 0.45 (RM747) | yes | INTEGRATION_0_16.md (the release waits for 0.46 on both instances) | carried: an order for our release, not a check in code. Our client's format minor is refused there first (`409`) |
| A spec enriched with a preview build: re-derive | no | n/a | not ours: nothing of ours enriched with one is published |
| Two rows sharing an rsID and a respelled coordinate (RM747, RM783, RM808) | yes | SYMPTOMS.md ("A strict compile refuses the second of two `variants.csv` rows at one rsID and coordinate") | carried |
| A `literature.csv` that says a quote was not found: ask again | yes | skills/module-tables/references/literature.md (`refresh_sidecar(sidecar="literature")`) | carried |
| An animal `resolution.csv` row whose only position is contradicted (RM745) | yes | skills/module-enrich/GUIDE.md; dryrun.py `_causes` (the remedy names the row) | carried |
| Score people with `just-prs>=0.12.9` (RM757) | no | n/a | not ours: just-dna-lite's; model_terms.md names the floor for an author |
| `multi` in `score_references.csv` (RM732); skip `statistic=auc` rows (RM653) | yes | score_references.md | carried for the author; placing a person is a consumer's |
| "2. New in answers you already read" | yes | rows below | item by item |
| `warnings` on the three creating routes | yes | tools/registry.py (`data` of both organisation tools is the payload) | carried: pass-through, and empty here, since no call of ours sends the flag |
| An older server ignores the flag | yes | the first row | carried: our refusal comes before either server |
| `enrichment.literature.quotes_not_found` on `/check`; `fulltext_misses` is the open case | yes | dryrun.py (the literature reader); tests/test_dryrun.py | carried: the settled misses are the ones to look at first. `fulltext_misses` with no unread file named used to be said as settled, and is now unchecked |
| `logo_magic_mismatch` a warning on publish, a refusal on a logo replaced (`invalid_logo`); `logo_unreadable` refuses | yes | logo.md; SYMPTOMS.md; `registry_amend_version` refuses a mismatch before the call (F340) | carried |
| A `species` contradicting its `genome_build` is refused by `/drafts` too, `422 draft_failed` | yes | tools/proxy.py `remote_draft` (the registry's text is the answer) | carried: pass-through |
| `/check?literature=true` reads more (RM774); `unread_supplements` may name new reasons and `ARCHIVE/MEMBER`; RM800's limit | yes | dryrun.py lists reasons as sent; literature.md | carried |
| A module with no variant and no gene table carries tier counts of 0, not `{}` | yes | INTEGRATION_0_16.md, the `manifest.stats` row | carried there |
| A structural duplication matches from 0.6 | yes | sv_extents.md | carried |
| `enrichment.withheld_rsids`, `partially_withheld_rsids` on `/check` and in `check.json` | yes | dryrun.py `_causes`, `_species_withheld`; models.py `DerivedTreeReport`; tests/test_dryrun.py, tests/test_routing.py | carried: `ref_unreadable` and `unanchored` go to `rerun`, every other reason is an answer |
| `facts` gains `heritability`, `condition_facts`, `ancestry_panel` | yes | models.py `RegistryModule.facts`; tests/test_registry_claims.py | carried: the whole block by its own keys; a missing key is not said, never false |
| "3. New to call" | yes | rows below | item by item |
| `registry-client claim-namespace` and `register` take `--allow-test-data` | no | n/a | not ours: the registry's own command line |
| `definitions` on a CPIC draft | yes | tools/proxy.py `remote_draft(definitions=)`; tests/test_routing.py | carried: unset is not sent |
| `has_heritability`, `has_condition_facts`, `has_ancestry_panel` on the listing | yes | tools/research.py `registry_search`; tests/test_registry_claims.py | carried: an instance before 0.46 is refused, since it would answer unfiltered |
| "4. Known limits": `ancestry_people.csv` is published with a public module | yes | ancestry_markers.md | carried: the dossier calls them published individuals |
| Known limit: a panel counts towards a spec's size limits; no route reads one by population | no | n/a | not ours: the registry's limits, and its refusal passes through |
| Known limit: the module page shows none of the two trait tables' figures | no | n/a | not ours: the registry's page |
