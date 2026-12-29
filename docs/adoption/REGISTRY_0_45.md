# Integration ledger: just-dna-registry 0.45

Read at: `v0.45.2`, the version our lock installs. First read at `v0.45.0` (2026-12-27); reread 2026-12-30, when
`integration_ledger.py --claim` began comparing this line with `uv.lock` and found the note had gained four items.

Source: `git -C /sources/just-dna-registry show v0.45.2:docs/INTEGRATION_0_45.md`. Checked with
`scripts/integration_ledger.py 0.45 --upstream registry`. The liaison's reading is the 0.45 paragraph in
`docs/UPSTREAM_REGISTRY.md`.

**Where it runs, as of 2026-12-27 22:00 CET:** both instances serve registry 0.45 / format 0.15 — production
moved at 21:08 CET, ahead of the 2027-01-05 ceiling the first reading gave — so contract-checked calls work on
both and the 409 caveat of 0.48.66 is history. Both serve the republished `cpic` snapshot.

States: **carried** (code, test or skill named), **not ours** (why, or whose), **owed** (what is missing; each names
RM187). "Pass-through" means a tool hands the registry's answer to the caller whole, so a new field reaches it with
no code of ours.

| item (doc heading or bullet, quoted short) | concerns us? | evidence in our tree | note |
|---|---|---|---|
| Title: "Integrating registry 0.45 — what changes against 0.44" | yes | this ledger | carried |
| "1. What you must change" | yes | rows below | item by item |
| Move to format 0.15 first, a server and its clients together | yes | pyproject.toml (trio `>=0.15.0,<0.16`, registry `>=0.45.0`) | carried in `0cbee744`, released as 0.48.66 |
| State `species` for an animal build: `422 species_unstated` on publish, `/check`, `/derived`, `/drafts` (body `genome_build`, `species_to_state`) | yes | targets.py `species_note` / `_unstated_note`, read by `registry_publish`, `registry_check`, `remote_derive` and `remote_draft`; skills/module-101/references/SYMPTOMS.md (`species_unstated`); tests/test_species_mismatch.py::test_an_unstated_species_asks_for_the_line_on_derive_check_and_draft, ::test_a_publish_refused_for_an_unstated_species_names_the_line (bodies from the registry's own species gate; red on 0.48.66's code) | carried: one reader names the build and the line to add, never a pass to drop |
| `/validate` answers 200 with `would_publish_module_level: false` and the reason in `warnings` | yes | tools/registry.py `_preflight` (not clear module-level with no error: the warning goes into `blocking`); tests/test_species_mismatch.py::test_validate_says_its_species_warning_is_what_blocks | carried: `blocking` was empty beside "not clear yet" |
| Add `sv_extents.csv` to your own list of authored file names | yes | tools/proxy.py imports the registry's `RECOGNIZED_SPEC_FILES` | carried: we keep no list of our own |
| `/derived`'s `check.json`: `gwas-summary-stats` answers `unavailable` or `retired` where it was `failed` | yes | tools/proxy.py `_PASS_STATUSES` and the remedies in `remote_derive`'s `next_step`; tests/test_routing.py::test_every_pass_status_the_registry_writes_is_one_remote_derive_knows, ::test_remote_derive_tells_an_unavailable_pass_from_a_retired_one | carried: re-run for `unavailable`, a re-run gets the same for `retired` |
| If you wrote CPIC as a source that forbids a sale, change that (§ 2) | yes | skills/module-tables/references/licensing.md | carried in `0cbee744` |
| Your own `resolution.csv` written by enricher 0.14.4 with a structural variant: `enrich --rederive` once (upstream RM747) | yes | see INTEGRATION_0_15.md, RM747 row | carried there |
| "2. New in answers you already read" | yes | rows below | item by item |
| An older format may go on reading what is published (just-dna-lite's #68); `RegistryClient(url, check_version=False)` | no | n/a | not ours: our lock is at the polygon's minor, and production's catalog reads answer our 0.15 client while it runs 0.44.1 (probed 2026-12-27: `registry_search` and `registry_get_module` against prod both answered); a guarded call there is refused until production moves, which no client switch changes |
| `publish_notes` on publish and import answers; `RegistryClient` leaves it out on dump; `null` means not known | yes | tools/registry.py `registry_publish` (`data["publish_notes"]`, a sentence when there are some); tests/test_registry_targets.py::test_publish_notes_reach_the_result_and_stay_out_of_the_receipt | carried: read off the client's public field (excluded on dump), kept out of `published.json` and `logs/`; `None` stays not known. We wrap no import |
| CPIC's curation CC0 (RM721): `/check?pgx=true` asks CPIC under `unstated`; `commercial` refused where a no-sale source is asked | yes | tools/registry.py `registry_check` docstring (send `unstated` to have CPIC alone) | carried |
| `/drafts?source=cpic`: `haplotypes.csv` and `haplotype_open_positions.csv` only under `declared_use=non_commercial`; absence is not "no definitions" | yes | tools/proxy.py `remote_draft` docstring; the report's `warnings` pass through to `next_step` | carried |
| A folder with a licence table is read by it (recorded use applies; a no-sale CPIC row refuses `commercial`: `422 draft_failed` / `422 license_refused`) | yes | tools/proxy.py `remote_draft` docstring; tools/registry.py `registry_check` docstring | carried |
| A second licence row `cpic_definitions`; `drafted_from` names both; the stricter decides | yes | skills/module-tables/references/licensing.md | carried in `0cbee744` |
| A module drafted before 0.45 keeps its old row; draft into a fresh folder to separate | yes | skills/module-tables/references/licensing.md ("never edit the row by hand") | carried |
| `terms` on a keyed lane answer is the table's own; `table_terms` on `/caches` and `/lanes/{lane}` | yes | tools/proxy.py (`remote_table_terms`, `table_terms` read in `registry_caches`) | carried in `0cbee744` |
| `enrichment.subjects` on `/check` and `check.json`; `null` not counted | yes | dryrun.py `ALWAYS_RUN_READ` ("subjects") | carried in `0cbee744`; tests/test_dryrun.py |
| `partial_reason` on `/caches` | yes | tools/proxy.py (`partial_reason` read into the lane row) | carried in `0cbee744` |
| `efo_traits` is a key of `POST /lanes/gwas_catalog/associations`; `compares.gene_id` on `gtex_eqtl` worded by upstream | yes | `registry_lane_lookup` passes keys and `compares` through | carried: pass-through |
| `gwas-summary-stats` ends with your request and runs after every other pass; a study with no time says so in `detail` | yes | `remote_derive` passes `detail` through | carried: pass-through |
| `/check?variant_impact=true`: `no_credential` or `unreachable` where both read `no_client` | yes | tools/registry.py `registry_check` (pass-through) | carried: pass-through; the local check records the same members (INTEGRATION_0_15.md) |
| `errors_summary` can say `not_utf8` or `csv_malformed` (upstream RM693) | yes | see INTEGRATION_0_15.md, RM693 row | carried there |
| Three checks 0.44's note asked by hand: `include_flank` empty `gene` (RM704), RM703 warned, RM695 no mirrored indel row | yes | see INTEGRATION_0_15.md, RM704, RM703 and RM695 rows | carried there |
| A compiler version nobody can read takes `species` from `genome_build` (upstream RM696) | no | n/a | not ours: our specs state the species |
| `compilation.diplotype_ambiguities` lists only claim disagreements (RM708, RM717); a module keeps its list until recompiled | yes | see INTEGRATION_0_15.md, RM708 row | carried there |
| 0.45.2's rewording: a `phase` or `identical` group is listed too when one pair is silent about a context the other states | yes | skills/module-tables/references/haplotype_open_positions.md | carried |
| 23 more MITOMAP variants carry a rating: `[VUS*]` reads `uncertain_significance` (upstream RM285) | yes | skills/module-draft/GUIDE.md (the `draft_from_mitomap` bullet); `registry_lane_lookup` passes the value through | carried |
| "3. New to call" | yes | rows below | item by item |
| `GET /hint/eqtl`, `RegistryClient.hint_eqtl`: `state` `significant` / `tested_null` / `untested`; `slope` against `effect_allele`; `gene_id` an Ensembl id; `503 snapshot_unavailable` | yes | tools/research.py `lookup_eqtl` / `_registry_eqtl` (routed: `routing.LANES_FOR["lookup_eqtl"] = ("gtex_eqtl",)`, `hint_eqtl` in `PROXY_METHODS`); tests/test_lookup_eqtl.py::test_with_no_lane_here_the_registrys_copy_answers_and_says_so, ::test_a_registry_that_cannot_answer_is_a_refusal_never_untested, ::test_offline_never_routes_out | carried: `lookup_eqtl` routes, not a second tool: no lane here (or `JMC_SNAPSHOT_ROUTE=registry`) asks the registry's copy and `route` says so; the three states pass through; a 503, a 404 (an instance before 0.45, production tonight) or no answer is a refusal naming itself, never `untested`; no live leg to fall through to |
| `sv_extents.csv`: match through upstream's `sv_call_verdict`; `/variants` does not read it | yes | skills/module-tables/references/sv_extents.md | carried: authoring side; matching is a consumer's |
| `breed` in `studies.csv` (RM687): kept and served | yes | see INTEGRATION_0_15.md, RM687 row | carried there |
| "4. What changed since the preview" | yes | rows below | item by item |
| The floor is upstream's 0.15.0 from PyPI | yes | pyproject.toml | carried |
| `/check?variant_impact=true` says it on the allele (RM727) | yes | pass-through | carried |
| A symbolic deletion's verdict is bound to its allele (RM747) | yes | see the § 1 row | carried there |
| `gwas-summary-stats` tells a timed-out study from a withdrawn one | yes | pass-through | carried |
| CPIC's phenytoin defect (RM754) | yes | the enricher floor `>=0.15.1`; authored_checks.py `other_gene_advice_findings` | carried: fixed upstream in enricher 0.15.1, which our lock installs, and the registry serves the republished `cpic` snapshot; our hand guard is removed |
| `GET /admin/runs/{id}` `seconds`, `drift_to_read` | no | n/a | not ours: site admins only |
| "5. Known limits" | yes | rows below | item by item |
| Draft no phenytoin or fosphenytoin row from CPIC until 0.45.1 (RM754) | yes | the enricher floor `>=0.15.1` | superseded: the registry republished the `cpic` snapshot on 2026-12-27 (`cpic_snapshot_1e49c41a9993`), so `remote_draft` writes no such row either |
| A live CPIC lookup fails for 73 of 109 drugs (RM753); ask with `offline=true` | yes | the enricher floor `>=0.15.1` | superseded by enricher 0.15.1, measured live on this lock |
| A strict publish accepts a deletion stating its rsID and a symbolic allele of its table's length (RM730) | no | n/a | not ours: upstream's acceptance; nothing of ours refuses it |
| Stating a module's species does not remove human facts already in it: delete the derived files those passes wrote, saving your own `resolution.csv` rows first; deleting `verification.json` drops the checks and the closure | yes | skills/module-enrich/GUIDE.md and skills/module-101/references/SYMPTOMS.md (human rows written before `species` was stated) | carried |
| The warning on a `phase` or `identical` group overstates a silent pair (upstream RM750, its 0.16) | yes | skills/module-tables/references/haplotype_open_positions.md | carried: read the two rows |
| After a species pass, a disagreeing reference base is told only in the server's log (RM700, RM731 for 0.16) | yes | skills/module-enrich/GUIDE.md (the RM700 sentence names RM731) | carried |
| After the sweep a module may have moved one PATCH: RM707's off-primary placements gone, or RM643's `resolution.csv` re-read; `content_signature` does not move | yes | `compare_to_published` reads `content_signature` beside `artifact_digest` | carried: the comparison already tells a sweep from an author's change |
