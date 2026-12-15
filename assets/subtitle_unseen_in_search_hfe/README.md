# `registry_search` drops the subtitle `registry_set_subtitle` sets, so a read-back shows the change as not taken

A reference example from the tester seat, 2026-12-14 ~22:13-22:25Z, plugin 0.48.33 (registry 0.38.0),
installed copy, host MCP, unattended. The three no-bump edit tools (`registry_set_subtitle`, `registry_amend_version`
without a logo, `registry_amend_readme`) had one or two mentions each in the tester's notes and were never probed from this seat (the lead set and cleared a subtitle live when it shipped, 0.48.11).
Read-backs are the registry's raw record by curl unless the call column names a tool of ours. Done on the polygon only (`target="test"`), on the tester's own rehearsal, and every field restored in the same
sitting.

## Subject

`test-sheep/test_hfe_hemochromatosis@0.1.0`, one version (artifact digest cded37e8, content signature 44ad4449), the
0.48.33 release recheck. Before: `short_description: null`, changelog `"Tester rehearsal of plugin 0.48.33 on format
0.11 (HFE copy)."`, readme sha256 a764e715 at 7,880 bytes (the bytes of the spec directory it was published from),
`logo: null`, `updated_at` 2026-12-13T23:55:33Z.

## Each claim, one call each, in order

| claim (docstring or message) | call | result |
|---|---|---|
| set_subtitle: "overrides what the card renders" | set, then `registry_search(test, namespace=test-sheep, query=hfe)` | **the card shows `description` only; no subtitle**. The registry's own listing (curl `GET /api/v1/modules?namespace=test-sheep&q=hfe`) carries `short_description` with the new text. Second run: set again, `registry_search(test, group=test, gene=HFE)`, same. Third run: `registry_get_module` shows `short_description` beside `description` |
| "`module.description` ... stays as authored" | raw record | `description` unchanged beside `short_description` |
| "refuses one past its length limit rather than cutting it" | 345, then 258 characters | HTTP 422 `short_description_too_long`, limit 240 named; nothing stored (raw record by curl read `null` after the 258) |
| "One line" | a two-line subtitle | HTTP 422 `short_description_not_one_line`; nothing stored |
| argument edges | neither; `subtitle` and `clear=true` both | both refused before sending, the same message |
| `clear=true` | clear, read back | `short_description: null`, not `""` |
| amend_version append | `append=true` | the old changelog, `\n`, the new line; digest unchanged |
| amend_version refusals | no changelog and no logo; a missing logo file; a `.md` as logo | refused locally; refused locally; HTTP 422 `invalid_logo` (jpeg/jpg/png); nothing stored |
| amend_version replace | the saved string | equal to the baseline |
| amend_readme: "give it one of two things" | neither; both; a `spec_dir` with no `README.md` | three local refusals, each naming the fix |
| "outside `artifact.digest`", "no version bump" | `readme_text` of 93 bytes | digest, content signature and versions list unchanged; **the manifest's `readme.sha256` and `size` follow** (9a623658, 93), and the served text hashes to the same |
| download still verifies after an amend | `registry_download`, `verify_artifact` | the downloaded `README.md` and `manifest.json` agree (9a623658); `verified: true`, digest cded37e8 |
| restore | `registry_amend_readme(spec_dir=data/interim/r44_hfe_check)` | served and manifest readme back to a764e715 at 7,880 bytes |

Not reachable here, so not claimed to hold: "Needs the owner's token" (the polygon has one saved account, the
owner's), and "a publish carrying no readme leaves the existing one alone" (the duplicate-content block stops a
second publish of this content). Not tried: uploading a logo, since this surface has no way to clear one again.

## What it found (F226, in `docs/dogfooding.md`)

`research._module_card` projects a listing card onto `RegistryModule` with `description=pick("description")` and no
subtitle field, so `short_description` is dropped. An author who rewords a card with `registry_set_subtitle` and reads
it back with `registry_search` sees the authored description and no sign of the override; so does anyone using it to look at a
listing, which is how `module-publish` checks the catalog for a gap. The skill's taught read-back of a write,
`registry_get_module`, passes the record through and does show it, so an author following the skill is not misled.

## Seen, not filed

- No amend moved the module's `updated_at` (2026-12-13T23:55:33Z throughout).
- `registry_amend_readme` echoes the whole readme back in its answer (7,880 bytes on the restore).

State after the probe: every field above equal to the baseline.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

`registry_set_subtitle(..., "Tester recheck of F226 on 0.48.34")`, then `registry_search(test, namespace=test-sheep,
query=hfe)`: the card carries `short_description: "Tester recheck of F226 on 0.48.34"`. Cleared with `clear=true`
(answer: `short_description: null`), the baseline in `data/interim/r47_amend/baseline.md`. **F226 holds fixed.**
