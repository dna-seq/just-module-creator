# The polygon's duplicate-content claim, freed — and `org_funding_url` on a card

Two claims this seat had never measured, in one chain, because the first unblocks the second.
Run 2026-12-29, 22:34–22:40 UTC, plugin **0.48.71** (the installed consumer copy,
`~/.claude/plugins/cache/just-dna/just-module-creator/0.48.71`), through the host's MCP wire,
against the **polygon** at registry **0.45.2** (server format 0.15.2, client 0.15.3).
Raw answers, trimmed where a card is quoted: `answers_0_48_71.json`.

The subject is this seat's own reference example `assets/mt3243_heteroplasmy`, already published
on the polygon as `test-sheep/test_mt3243_heteroplasmy@0.1.0`, and the organisation
`test-sheepfold` with its namespace `test-sheepfold-pgx`, both left standing by
`assets/org_surface_polygon` on 2026-12-28.

## What was claimed, and what answered

| claim, and where it is made | call | answer |
|---|---|---|
| `registry_is_published`: *"Rehearse on the polygon, where `registry_delete_version` frees it"*; `registry_delete_version`: *"Frees its content claim … so the same authored data can be published again — which `yank` does not do"* | publish the same bytes under a second namespace → refused; delete the version holding the claim; publish again | refused `409 duplicate_content` naming `test-sheep/test_mt3243_heteroplasmy@0.1.0`; after the delete `published_as: []`, `free_to_publish: true`; the identical call then published `test-sheepfold-pgx/test_mt3243_heteroplasmy@0.1.0` with the same `content_signature` the refusal had named. **Holds, end to end.** |
| `registry_profile`: *"`funding_url` is the link a module card shows beside its author"*, with `org` *"the profile of an organisation you own"* | the card of a module published under the org's namespace, before and after changing the org's `funding_url` | `org_funding_url` carried the organisation's link, `author_funding_url` stayed `null`, and changing the org's link moved the card's within the minute. **Holds**, and the second read is what makes it a measurement rather than a coincidence. |
| `registry_is_published`: *"pass `namespace` and `name` to ask whether **this** module may publish them"* | the same call with and without the asking module named, while a hit sat under another module | `free_to_publish: null` both times. On the polygon the two arguments cannot change the verdict: `free = None` whenever a hit sits elsewhere there. **A reading, not a finding** — the behaviour is deliberate (F257: the polygon scopes its own gate to the publishing account, which a lookup cannot tell apart) and the docstring does say *"null where this call cannot say"*. What is missing is the reason, which lives in a code comment. |
| `registry_publish`: *"On the polygon, `registry_delete_version` frees both and you go again"* | the refusal itself | the message is the registry's raw Python dict, no remedy, no tool named, `errors_summary: null`. **Broken — F345.** |
| `registry_delete_version`: *"`published.json` still records the rehearsal — that is the history, not a live claim"* | — | **Read in the shipped code, not measured**: the delete arm touches no local file, and in this run no receipt existed at that moment — the spec's `published.json` was written by the publish that followed. |

## What it found

- **F345** — on the polygon, where one call is the whole repair, the `409 duplicate_content` refusal
  names none of it, while the production arm of the very same tool refuses **locally, in prose**,
  saying what the claim is and that a yank does not release it. `module-publish`'s symptoms list
  gives this code a cause and no action — a gap rather than a broken promise, since the *"cause and action"*
  sentence above it is about `SYMPTOMS.md` and not about the rows that follow it.

## What it broke on the old behaviour

Nothing is a refusal here, so this example guards the *answers*. If a later release makes a delete
stop freeing the claim, step 6's `published_as: []` becomes a non-empty list and step 7's publish
goes back to `409`; if the card stops reading the organisation live, step 10's `org_funding_url`
stops following step 9's write.

## Seen, not filed

- **Reading two fields costs the whole record.** `org_funding_url` and `author_funding_url` are in
  `CARD_FIELDS_LEFT_OUT`, so `registry_search`'s projection drops them by design; the only tool that
  shows them is `registry_get_module`, which answers the card, the README, every version and the whole
  manifest — about 11 KB of JSON for two strings. Each such read also counts as a view (0 → 1 here).
- **`owner` is the account, not the organisation**, on a module published under an org-owned namespace:
  `sheep`. The card tells the two apart only by `org_funding_url` being populated while
  `author_funding_url` is null.
- **The publish wrote `published.json` into a committed reference example's directory** — expected
  (*"Identity recorded in published.json; commit it with the spec"*), and worth knowing before a probe
  publishes from `assets/`.

## The rehearsal state this left standing

On the polygon, for `purge-test-data`: `test-sheepfold-pgx/test_mt3243_heteroplasmy@0.1.0`, added by
this probe, prefixed on both halves. `test-sheep/test_mt3243_heteroplasmy@0.1.0` is **gone** — deleted
here on purpose; its later versions (through 0.2.4) are untouched. The organisation's `funding_url` was
put back to the value `assets/org_surface_polygon` recorded.
