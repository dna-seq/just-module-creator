# The organisation surface, end to end on the polygon

A probe of the five tools an author touches when a namespace belongs to a team rather than to a
person: `registry_create_org`, `registry_create_org_namespace`, `registry_members`,
`registry_profile`, and the `registry_whoami` / `registry_accounts` pair that is supposed to be
unable to answer what they created. Run 2026-12-28, 19:00–19:35 UTC, plugin **0.48.68** (the
installed consumer copy, `~/.claude/plugins/cache/just-dna/just-module-creator/0.48.68`), own stdio
server per call, registry client 0.45.1, both instances on registry 0.45.1. **Polygon only.**

Every raw answer is in `answers_0_48_68.json`, in call order.

## Subject

The cluster had never been exercised: the 2026-12-14 pass left it for an attended sitting because
these calls write account and organisation records. All of it is additive and `test-`prefixed, which
is what makes it safe — the registry's `purge-test-data` collects prefixed accounts, "users *and*
orgs" (`services/purge.py`), so the organisation and its namespace are swept with the rest of the
rehearsal data.

## What was claimed, and what answered

| claim, and where it is made | call | answer |
|---|---|---|
| `registry_create_org`: *"you become its owner"* | `registry_create_org("test-sheepfold")`, then `registry_members(org=…, action="list")` | created; the member list is `[{"account": "sheep", "role": "owner"}]`. **Holds.** |
| `registry_create_org`: *"The registry offers no call that lists the organisations you belong to, so keep the name"*; `module-publish`: *"The registry lists no one's organisations"* | `registry_whoami` before and after | before `orgs: []`; after `orgs: [{"org": "test-sheepfold", "role": "owner"}]`. **Broken — F338.** |
| `module-publish`: *"Until it lists org namespaces on an account, this machine forgets one at the next server start, and publishing to it then needs the key passed to `authenticate`"* | `registry_create_org_namespace`, then a fresh server's `registry_whoami`, `registry_accounts`, `registry_check` | `member_of: [{"namespace": "test-sheepfold-pgx", "role": "owner", "via": "org:test-sheepfold"}]`; the saved account carries the namespace and the start-up check keeps it; the dry run passes with no `authenticate` anywhere. **Broken — F338.** |
| `registry_create_org_namespace`: *"Its members publish to it by their role in the organisation, with no grant per person"* | `registry_check` on `test-sheepfold-pgx` vs on a namespace the account does not own | `valid: true` against the org's; `HTTP 403: insufficient_capability` against the other. The gate was consulted and the org route carried it. **Holds.** |
| `registry_create_org`: *"Its name follows the account-name rule: lowercase letters and digits with single hyphens"* | `registry_create_org("test_sheepfold")` | sent anyway: `HTTP 422: invalid_org_name`, no rule in the message, where both namespace twins refuse locally with the rule. **Broken — F339.** |
| `registry_publish`: a published version's *"authored data is claimed by a content hash"* | two publishes to the org namespace | both refused `409 duplicate_content`, naming `test-sheep/test_clawbio_pgx_cyp2c9@0.1.7` and `test-sheep/test_hfe_hemochromatosis@0.1.0`. A renamed module with an extra README section is the same data. **Holds.** |
| `module_signature`'s `covers` / `outside` | `module_signature` on the probe copy and on the published original | identical `content_signature`, and `outside` names `README.md`, `module_spec.yaml`, `licensing.csv`, `resolution.csv`. The local call predicted the registry's refusal before it was asked. **Holds.** |
| `registry_profile`: *"`funding_url` is the link a module card shows beside its author"* | set on the account, card read back, cleared, card read again | `author_funding_url` moved `null` → `https://example.org/fund-the-sheep` → `null`. **Holds.** |
| `module-publish`: *"Cards show the account handle, never `display_name`"* | the same two reads | `owner` stayed `sheep` while `display_name` was set. **Holds.** |
| `registry_profile`: *"`""` clears one"* | `display_name=""`, `funding_url=""` | *"(cleared: display_name, funding_url)"*, and the returned identity has both `null`. **Holds.** |
| `registry_members`: *"`role` on a namespace first checks they are a member, since the registry would add a stranger"* | `action="role"` for `nobody-at-all` on `test-sheep`, then on the organisation | the namespace call refuses locally, *"nothing was sent"*; the organisation call reaches the registry, which answers `404 not_a_member` itself. The guard is in the right place, and the asymmetry it compensates for is real. **Holds.** |

## What it found

- **F338** — the org surface tells the author to keep the name in their head; `registry_whoami` has
  listed organisations and org namespaces since registry 0.32, and our own code comment says so
  while the description and the skill still say the opposite.
- **F339** — `registry_create_org` states the account-name rule and does not apply it, where both
  namespace twins check before spending the credential; `prod_refusal` is not applied to an org name
  either, and nothing on this surface unmakes an organisation.

## What it broke on the old behaviour

Nothing: both findings are text that outlived the behaviour it described, so this example is a
regression guard for the *answers*, not for a refusal. If a later release makes `registry_whoami`
stop carrying `orgs` / `member_of`, or makes the saved account drop an org namespace at a server
start, the two sentences F338 removes become true again and this file is the record of when they
were not.

## Seen, not filed

- **Nothing reads an organisation's profile back.** `registry_whoami` answers for the calling
  account only; an org's `display_name` / `funding_url` can be written by `registry_profile(org=…)`
  and read only out of that call's own answer.
- **`org_funding_url` on a card could not be exercised** — *reached on 2026-12-29, 0.48.71: see
  `assets/duplicate_content_polygon_remedy`, which freed a content claim with `registry_delete_version` and
  published under the org's namespace.* What this run found: The card carries it beside
  `author_funding_url`, but nothing is published under the org namespace: every spec this seat holds
  is already claimed on the polygon by its own earlier rehearsals (`duplicate_content`, above), and
  inventing rows to get past that would have been authoring fiction, not a probe.
- **The rehearsal state left standing**, for `purge-test-data`: the organisation `test-sheepfold`,
  its namespace `test-sheepfold-pgx` (no modules), and the org profile naming it a tester rehearsal.
  The tester account's own profile was restored to `null` / `null` in the same sitting.
- `views` on `test-sheep/test_clawbio_pgx_cyp2c9` moved 14 → 19 over the probe's card reads: a
  `registry_get_module` counts as a view.

## Rechecked on 0.48.70 — both findings closed, and a third text found

2026-12-29, 05:20–05:35Z, plugin **0.48.70** (installed consumer copy), registry **0.45.2** on both
servers. Answers: `recheck_0_48_70.json`.

- **F338 closed.** `registry_create_org`'s description now reads *"`registry_whoami` lists your
  organisations (`orgs`) and the namespaces you reach through them (`member_of`)"*, and
  `module-publish`'s row says the same and adds that the saved account keeps such a namespace and that no
  call deletes an organisation. The sentences that told the author to keep the name are gone from both.
- **F339 closed, and its ordering claim holds where it matters.** `registry_create_org("test_sheepfold")`
  answers *"'test_sheepfold' is not a legal organisation name: lowercase letters and digits with single
  hyphens between them … An underscore is refused, not normalised. Nothing was sent."* The same call with
  `target="prod"`, where this seat holds **no credential**, answers the same sentence rather than asking
  for a token — so the name check really does run before the credential, which is the half a token-holding
  account cannot observe.
- **F341 opened** from the same reading: the skill's production cell for that row still says a `test-`
  name is refused, while the new `registry_create_org` note says production takes a `test-` organisation
  handle and marks it. One of the two texts is wrong; the production half is not measurable from this
  seat.
