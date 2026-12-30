# Previously resolved findings

Dogfooding findings (`F#`) resolved **here**, each with its resolution and a code
pointer. Findings move into this file from [dogfooding.md](dogfooding.md); they
are not copied.

**Check here before re-investigating a finding that looks fixed.**

## F348 — `registry_download` into a folder already in use mixes two versions, or wipes an author's edits, and answers "verified"

**Found:** 2026-12-30, tester, plugin 0.48.71, both instances at registry 0.45.2, host MCP, unattended · **Severity:**
medium · **Status:** fixed here, on `main` after 0.48.71 (lead, 2026-12-30): the download is staged, compared with `dest`, and refused with both lists when it would change or sit beside anything there; else only missing files are added. Run on production's `bodybuilding` 2.0.3 then 2.0.10: refused, `pgs.csv` named. Upstream's client still writes as it finds; the liaison's to judge. · Asset `assets/logo_served_bytes`, section 2.

Production's `just-dna-seq/bodybuilding` withdrew `pgs.csv` after 2.0.3. Download 2.0.3 and then 2.0.10 into one
folder: both answer *"Downloaded and verified"*, `verify_artifact` says `verified: true` for 2.0.10, and
`compile_module` then ships the nine withdrawn scores, with another `content_signature` than 2.0.10's. The control, an
empty folder, compiles to the published signature. A logo swapped from PNG to JPEG leaves both files the same way.

The other half: a line added by hand to a downloaded README is gone after the same download again, with no word and no
copy kept. The authored CSVs are written by the same loop (read, not run).

`module-revise` and `module-status` both teach `dest="./work"` for any version, so the taught call is the one that
does this on a second module or a second version. `verify_artifact`'s claim is accurate as documented (it checks what the
manifest records); it is the download's "verified" that a reader takes for the folder.

**Why it matters which repair:** deleting what is there would destroy an author's work, and refusing every non-empty
folder would refuse a harmless repeat. What the answer lacks is the list: files present that this version does not have,
and files whose bytes are about to change.

**Rechecked on the shipped 0.48.72** (2026-12-30 21:22Z, polygon, installed copy, own stdio server): holds. Another
version and a hand edit are refused with the files named and the folder byte-identical; an unedited repeat passes, and a
deleted file is put back. Production's `bodybuilding` was not rerun. Asset, section 3.

## F347 — a publish to a number already taken is refused as the bare code `version_exists`

**Found:** 2026-12-30, tester, plugin 0.48.71, polygon at registry 0.45.2, host MCP, unattended · **Severity:** low ·
**Status:** fixed here, on `main` after 0.48.71 (lead, 2026-12-30): `targets.version_exists_note` says the number is taken, how to tell an earlier try that landed, and the way out per instance; `module-publish`'s symptoms list has the row. · Asset `assets/older_line_rewrites_card`, section 1.

`registry_publish` answers *"refused the publish: HTTP 409: version_exists"*, `errors_summary: null`, and stops. The
code appears nowhere in `src/` or `skills/`, `module-publish`'s symptoms list included. The way out differs by
instance: another number on either, or on the polygon `registry_delete_version`, which does free it (measured, same
asset). The registry's client also says a retry of a publish that landed after a dropped connection gets this same
answer, so it can mean "your first try worked". Read on main: F345's fix covers `duplicate_content` only.

**Rechecked on the shipped 0.48.72** (2026-12-30 21:22Z, polygon): holds. The `compare_to_published` it names tells a
publish that landed from other rows under the same number. `assets/logo_served_bytes`, section 3.

## F345 — the polygon's `409 duplicate_content` names no remedy, where production's refusal is prose and the remedy here is one call

**Found:** 2026-12-29, tester, plugin 0.48.71, host MCP, polygon at registry 0.45.2, unattended ·
**Severity:** medium · **Status:** fixed here, on `main` after 0.48.71 (lead, 2026-12-30): `targets.duplicate_content_note` names `registry_delete_version` on the polygon and says on production that a yank frees nothing; `module-publish`'s symptoms row has the action. · Asset `assets/duplicate_content_polygon_remedy`.

`registry_publish`'s own description says *"On the polygon, `registry_delete_version` frees both and you
go again"*, and `registry_is_published`'s says *"Rehearse on the polygon, where `registry_delete_version`
frees it"*. Publishing `assets/mt3243_heteroplasmy` under a second namespace was refused with the whole
of what the author gets: *"the polygon … refused the publish: HTTP 409: {'error': 'duplicate_content',
'errors': ['identical module data already published as: test-sheep/test_mt3243_heteroplasmy@0.1.0'],
'warnings': [], 'info': []}"* — the registry's raw Python dict, `errors_summary: null`, no remedy, and no
mention of the one call that fixes it. The same tool's **production** arm refuses *locally, in prose*,
naming the claiming version, that the registry refuses one set of rows under a second name, that a yank
does not release the claim, and that a new version of the owning module is allowed. So the instance where
nothing can be done explains itself, and the instance where one call is the whole repair does not.
`module-publish`'s symptoms list gives this code a cause and no action (*"already published under another
name. Check `weighting:` before assuming it is the rows"*). That list is a gap rather than a broken promise:
the *"message text to cause and action"* sentence above it describes `SYMPTOMS.md`, not the rows that
follow — but it is where an author who met the `409` goes looking, and the remedy is one call away.

The remedy was then measured on the same spec: `registry_delete_version` on the version holding the claim
left `published_as: []` and `free_to_publish: true`, and the identical publish call went through with the
same `content_signature` the refusal had named. Nothing is wrong with the behaviour — only with what the
author is told at the moment it happens.

**Rechecked on the shipped 0.48.72** (2026-12-30 21:22Z, live polygon refusal): holds, the holder and
`registry_delete_version` are both named. `assets/logo_served_bytes`, section 3.

## F344 — F343's new sentence calls an organisation "this account, with its keys", and tells a rehearsal org to drop the prefix that gets it swept

**Found:** 2026-12-29, tester, plugin 0.48.71, polygon 0.45.2, installed copy, unattended · **Severity:** low ·
**Status:** fixed here, on `main` after 0.48.71 (lead, 2026-12-29): `targets.org_purge_note` speaks for the organisation and takes `target`, so a rehearsal one on the polygon is told being swept suits it; the account's sentence is unchanged. `module-publish` said the same wrong thing and is corrected. Found while rechecking
F343's fix on the two call sites my first recheck missed. Asset `assets/rename_dry_runs_polygon`.

`registry_create_org(name="test-sheepfold-f343", target="test")` on 0.48.71 answers:

> Created the organisation test-sheepfold-f343 on the polygon; you own it. `'test-sheepfold-f343'` is
> spelled as test data, so the operator's `purge-test-data` sweep would delete **this account itself, with
> its keys and memberships**. The `'test-'` prefix is for namespaces and module names; **an account to
> keep needs a name without it**.

The substance is right — `services.purge` sweeps *"Accounts (users **and** orgs) whose handle is
prefixed"* — but the author has just made an **organisation** and is told about an account. An
organisation holds no keys of its own; keys belong to the accounts in it. `account_purge_note`'s own
docstring says it covers *"an account (or organisation)"*, so the helper knows it serves two objects and
speaks of one.

**The second half is the part that matters.** For an *account*, dropping the prefix is right: losing your
identity and token to a routine sweep is the hazard F343 was filed about. For a **rehearsal organisation
on the polygon it is backwards** — being collected is what the prefix is for, and it is what
`module-publish` tells the author to arrange for every other rehearsal object. An author who follows the
sentence creates an unprefixed org on the polygon, which the sweep then leaves behind: exactly the
leftover-data problem the namespace half of the same fix warns about in its other direction (*"the sweep
no longer collects what is in it: delete rehearsals there yourself"*).

So the one sentence needs to know three things it currently does not: whether the object is an account or
an organisation, whether this is the polygon or production, and whether being swept is the author's
intent or their accident. The namespace twin, `namespace_rename_purge_note`, already takes `target` and
says which direction the author moved; the account one takes only the handle.

**Not a contradiction with F341**, which is about production: there a `test-` organisation is taken and
marked, and this sentence is also true there, because a purge run against production removes it. The
misnaming stands on both instances; the backwards advice is the polygon's.

**Left on the polygon by this probe**: the organisation `test-sheepfold-f343`, prefixed so
`purge-test-data` collects it — which is the behaviour the sentence just advised against.

**Rechecked on the shipped 0.48.72** (2026-12-30 21:22Z, polygon): holds. `assets/logo_served_bytes`, section 3.

## F342 — the host's call log shows the F172 round trip as one call with an elicitation request, and I read that as the other branch

**Found:** 2026-12-29, tester, plugin 0.48.70, Claude Code 2.1.358, host MCP, unattended ·
**Severity:** low · **Status:** withdrawn in its first claim and closed 2026-12-29: §11 was right, Claude Code 2.1.358 is on the 2026-07-28 wire (`negotiatedProtocolVersion` in the session's own MCP log). What the id keeps is the log-reading trap, written into §11 by the lead in `44d5435c`, and the measured half: the F172 round trip passes on the shipping host and waits with no timeout. ·
Asset `assets/record_decision_no_elicitation`.

**What was measured, and stands.** `record_decision(basis="author")` on Claude Code 2.1.358 put the
question to the person and came back **`approved: true`, `waited_s: 78.385`**. The round trip works on the
shipping host, and the call **waits with no timeout** — the host printed "still running" at 30 s and 60 s
and held. So the docstring's *"with nobody at the session, do not state an `author` decision"* is live
advice here, not a hypothetical, and **F172's `InputRequiredResult` branch is measured end to end** on the
host it was written for.

**What I claimed, and why it was wrong.** I read the host's MCP log — one `Calling MCP tool:
record_decision`, a `Received elicitation request` 79 ms into it, "still running", a response, one
completion after 1m18s — as proof that the `ctx.elicit` branch ran, and therefore that
`_shared.on_modern_wire(ctx)` was `False` and Claude Code had left the 2026-07-28 wire. The same log file
carries the direct answer two lines up from where I stopped looking: at 17:39:35,
`"protocolEra":"modern","negotiatedProtocolVersion":"2026-07-28"`. The liaison read it there and the lead
confirmed it across all four of the day's sessions. **Claude Code logs the question and its own second
request as one `Calling MCP tool` line**, and logs the `InputRequiredResult`'s embedded `ElicitRequest` as
`Received elicitation request`; `waited_s` is computed on that branch too, from `request_state`. §11 was
right, and stays.

The derived consequence goes with it: `auth.session_state_persists` still refuses on this wire, so
`authenticate` does **not** store a token here. Nothing in the product was wrong at any point.

**What is worth keeping, and is why this id stays.** A host's log vocabulary is the host's, not the wire's:
a line naming a server-to-client message is not evidence the server sent one on that call. The reading that
settles which wire a session is on is `negotiatedProtocolVersion`, and §11 now says so in place
(`44d5435c`). My own standing question — *could this check have failed?* — I had asked of the probe's arms
and not of the discriminator, which is exactly where a measurement decides what it means.

## F343 — `registry_rename_account` takes a `test-` handle on the polygon without a word; `purge-test-data` deletes accounts whose current handle starts `test-`

**Found:** 2026-12-29, tester, plugin 0.48.70, polygon 0.45.2, host MCP, unattended · **Severity:** high ·
**Status:** fixed here in 0.48.71 (lead, 2026-12-29): the four calls that name an account or move a namespace say what the sweep deletes, and `module-publish` says the prefix is never for the account. Two details below read differently in the registry's code: `versions_unattributed` is part of `versions` and is amended too, and a purged account's modules in an unprefixed namespace are listed and skipped unless the operator asks. The registry documents the
hazard and gates it **on production only**; whether it should warn on a test instance too is upstream's, for the
liaison. Asset `assets/rename_dry_runs_polygon`.

`registry_rename_account(new_name="test-sheepdog", dry_run=true, target="test")` returns a report identical
to the one for a plain `sheepdog` apart from the name, with `warnings: []`. The registry's own reference
says what neither our docstring nor our answer passes on: *"`registry purge-test-data` deletes accounts
whose **current** handle starts `test-`, so an account renamed into one is an account a routine purge
removes."* The purge sweeps *"Accounts (users and orgs) whose handle is prefixed"* and takes *"keys,
memberships, org links, retired handles"* with it. **Corrected 2026-12-29** (the lead, from the registry's
code, and read there myself): modules in a namespace of that account **without** the prefix are listed and
kept by default, not deleted — upstream's own sentence is *"modules in a namespace of its own without the
prefix are listed, and kept by default"*. My first wording said the purge takes the modules of every
namespace the account owns, which overstates it in the direction that makes the finding sound worse.

**The hazard is made by our own teaching.** `module-publish` and `server.INSTRUCTIONS` tell every author to
prefix the namespace *and* the module `test-` on a first rehearsal, so that `purge-test-data` collects
them. An author who has taken that rule to heart and sees their account handle sitting unprefixed among a
dozen `test-` things has every reason to tidy it up; one call with `dry_run=false` then points the routine
cleanup at their own account. Upstream gates this on production (`allow_test_data`, and the response
carries a warning); on the polygon there is no gate, no warning, and our text is silent.

**The namespace tool carries the same hazard in reverse.** `registry_rename_namespace` out of a `test-`
name makes rehearsal data uncollectable, which is how a polygon fills with data no sweep reaches. Neither
direction is named in either docstring.

**Two smaller gaps in the same texts**, both found by reading the registry's reference beside our own:
`max_handle_aliases` (default 3, then `409 alias_limit_reached`) is the ceiling on *"the old handle stays
reserved to you"*, and `versions_unattributed` — 160 of this account's 190 — is a list our surface returns
and never explains. **It is a subset of `versions`, and every one of them is amended**: upstream builds it
as `[v for v in mine if v["published_by"] is None]` over the same list, and the amend set is *"every
manifest naming any of this account's handles"*. My asset first read the two lists as disjoint and said
only 30 versions would be amended; that was arithmetic on an assumption, not a reading, and the lead
caught it. The field means "nobody recorded who published this", not "this one is left behind".

**Measured, and what was not.** Both dry runs change nothing (`registry_whoami` identical either side), the
`aliases` reservation is visible before committing, and an org-owned namespace renames through the personal
token. No live arm was run: `sheep` is this seat's only registry identity and the lead's `release.sh`
rehearses on the polygon under it, so an applied rename is a change to a peer's working surface, not a
probe — leaving *"each version keeps its digest"* and *"the old name becomes a permanent alias"*
unmeasured (**U22**).

**Rechecked on the shipped 0.48.71** (2026-12-29 20:45Z–20:52Z, installed consumer copy, own stdio server,
polygon 0.45.2). The fix holds on the arm an author meets first, the dry run:

| arm | answer on 0.48.71 |
|---|---|
| account → `test-sheepdog` | the message now ends *"'test-sheepdog' is spelled as test data, so the operator's `purge-test-data` sweep would **delete this account itself, with its keys and memberships**. The `'test-'` prefix is for namespaces and module names; an account to keep needs a name without it."* — and it says only what the purge does, without my overstatement |
| account → `sheepdog` (control) | no purge sentence; same report, 190 versions, `aliases: ['sheep']` |
| namespace `test-sheepfold-pgx` → `sheepfold-pgx` | *"'sheepfold-pgx' is not spelled as test data, so the operator's `purge-test-data` sweep no longer collects what is in it: delete rehearsals there yourself."* — the reverse direction, which the finding asked for |

The registry's `warnings` stayed `[]` in all three: the sentence is ours, computed locally, which is why it
arrives on a **dry run** rather than after the change. Read, not run: the note is concatenated outside the
dry-run ternary in both tools, so it reaches the applied message too — the applied arm stays U22.

**Not reached:** a namespace rename *into* the prefix. It needs an unprefixed namespace on the polygon,
and claiming one to produce the arm would leave exactly the uncollectable rehearsal data this finding is
about. **Seen, not filed:** our note fires on `test-a` → `test-b` as well, where nothing changes; what it
says is still true, just not news.

**Upstream has it too.** The liaison filed the polygon half as registry **S52** the same evening, and their
tree already carries `testdata.purge_reaches`, whose docstring names S52 and says *"through 0.45.2 the
sentence about the purge went silent"* on the instance where the purge is the routine.

## F341 — `module-publish`'s table says a `test-` organisation is refused on production; `registry_create_org` says it is created and marked

**Found:** 2026-12-29, tester, plugin **0.48.70**, installed copy, unattended · **Severity:** low ·
**Status:** fixed in 0.48.71 (2026-12-29): the row now separates the two. Read in registry 0.45.2's
`api/routers/orgs.py`: neither `create_org` nor `create_org_namespace` applies the test-data rule the personal claim
does, so the namespace refusal there is this plugin's own (handed to the liaison). The production half is **not measured here**:
this seat holds no production credential (U20), so what follows is a contradiction between two shipped
texts, not a claim about what production does.

F339's fix (0.48.70) gave `registry_create_org` a production note, and its comment states the behaviour
it was written for:

> Said, not refused: production takes a `test-` handle for an organisation as it does for an account …
> *"It is marked as test data, and production refuses a `test-` namespace, so its namespaces need names
> without that prefix."*

The skill's table still answers for both tools of that row at once:

> | a namespace a team shares | `registry_create_org`, then `registry_create_org_namespace`: … | **the same; a `test-` name is refused** |

Both cannot be right for the org half. The row covers two calls that now differ on production — the
namespace claim is refused there (`422 test_data_on_prod`, as the table's own second row says), the
organisation handle is taken and marked — and the cell flattens them into the sentence that is true of
only one. An author rehearsing a shared namespace reads the skill, not the docstring.

Shape, for whoever repairs it: this is the third text in the same cluster to say a thing the surface
stopped doing (F338 was two), and all three were true when written. A row that answers for two tools is
where it happens.

## F340 — `registry_amend_version` computes "rename it to match" for a mislabelled logo and drops it when the registry refuses

**Found:** 2026-12-28, tester, plugin 0.48.69, installed copy, polygon · **Severity:** low · **Status:** fixed
2026-12-28, released in 0.48.70: a mismatch is a refusal before any request (tests/test_registry_amend.py).
Asset [`assets/logo_amend_any_bytes`](../assets/logo_amend_any_bytes), its 0.48.69 recheck.

A real PNG named `.jpg` was sent with the warning; the same PNG named `.txt` came back `HTTP 422 invalid_logo`
without it, since the warnings were attached on success only. JPEG bytes under any wrong extension but `.png`
drew no warning at all. Registry 0.45.2, deployed the same evening, refuses the mismatch (the tester measured
the `.jpg` arm there: `422 invalid_logo`), so the call the warning described no longer succeeds.

## F339 — `registry_create_org` states the account-name rule and does not apply it, where both namespace twins check first

**Found:** 2026-12-28, tester, plugin 0.48.68 (registry 0.45.1), installed copy, own stdio server,
unattended · **Severity:** low · **Status:** fixed 2026-12-28, released in 0.48.70: the name is checked first with the server's own `is_valid_namespace`, and a `test-` organisation on production is said rather than refused, since production accepts the handle (as `registry_register` does).
Asset [`assets/org_surface_polygon`](../assets/org_surface_polygon).

`registry_create_org`'s description carries the rule — *"Its name follows the account-name rule: lowercase
letters and digits with single hyphens"* — and the body sends the name as given. `registry_create_org("test_sheepfold")`
answers:

```
the polygon refused the organisation: HTTP 422: invalid_org_name
```

The round trip is spent, the token is spent, and the message names no rule: an author who did not read the
description learns only that the name was invalid. Both namespace calls do the opposite, deliberately —
`registry_claim_namespace` carries the comment *"Name checks before credentials, for the reason given in
registry_publish"*, and `registry_create_org_namespace` calls `validate_namespace` before anything else, so
each refuses locally with the rule in the message.

Two smaller asymmetries ride with it, from the same missing pre-flight:

- `prod_refusal` is not applied to an org name. A `test-`prefixed **namespace** is refused locally on
  production; a `test-`prefixed **org** is not, though the registry's `purge-test-data` collects prefixed
  accounts, "users *and* orgs" (`services/purge.py`), which is what makes the prefix the rehearsal
  convention in the first place.
- Nothing on this surface unmakes an organisation: no tool deletes one, and `registry_delete_module` /
  `registry_delete_version` do not reach it. An org created by a typo on production stays.

## F338 — the org surface tells the author to keep the name in their head; `registry_whoami` has listed orgs and org namespaces since registry 0.32

**Found:** 2026-12-28, tester, plugin 0.48.68 (registry client 0.45.1, both instances on registry 0.45.1),
installed copy, own stdio server, unattended · **Severity:** low · **Status:** fixed 2026-12-28, released in 0.48.70: both texts name `registry_whoami`.
Asset [`assets/org_surface_polygon`](../assets/org_surface_polygon).

Two sentences on the shipped surface say the registry cannot answer a question it answers:

- `registry_create_org`: *"The registry offers no call that lists the organisations you belong to, so keep
  the name."*
- `module-publish`: *"The registry lists no one's organisations, so keep the name. Until it lists org
  namespaces on an account, this machine forgets one at the next server start, and publishing to it then
  needs the key passed to `authenticate`."*

Both halves are false on 0.48.68 against the polygon. From fresh servers, no `authenticate` call anywhere:

| asked | answered |
|---|---|
| `registry_whoami` before | `orgs: []`, `member_of: []` |
| after `registry_create_org("test-sheepfold")` | `orgs: [{"org": "test-sheepfold", "role": "owner"}]` |
| after `registry_create_org_namespace(org, "test-sheepfold-pgx")` | `member_of: [{"namespace": "test-sheepfold-pgx", "role": "owner", "via": "org:test-sheepfold"}]` |
| `registry_accounts(action="list")` | the saved account carries `test-sheepfold-pgx`, re-checked at the next start (`namespaces_checked_at` moved) |
| `registry_check` on the org namespace | passes, `valid: true` |
| `registry_check` on a namespace the account does not own | `HTTP 403: insufficient_capability` |

So an org namespace is **not** forgotten at the next server start, and publishing to it does **not** need
the key passed to `authenticate` again: the token resolved by namespace in a fresh process, and the
registry answered on content, never on capability.

The code already knows. The comment above `registry_create_org_namespace` says it in full: *"Since registry
0.32 `whoami` lists it under `member_of`, and the account check keeps it (`accountcheck.publishable`);
before, the next refresh dropped it (S31)."* The description and the skill were not moved with it, so the
one surface an author reads tells them to rely on memory. The repair is two sentences, and
`registry_whoami` is the call to name.

## F337 — `registry_amend_version(logo_path=…)` puts any file on a published card; the only check that reads a logo's bytes is `place_logo`'s

**Found:** 2026-12-28, tester, plugin 0.48.68 (registry client 0.45.1), installed copy, own stdio server, unattended ·
**Severity:** low · **Status:** fixed 2026-12-28, released in 0.48.69: `registry_amend_version` reads the bytes with `logo.describe` before any request (tests/test_registry_amend.py). The
registry's half — its logo check is the file's extension and nothing else — is filed there as S50 (liaison).
Asset `assets/logo_amend_any_bytes`.

`place_logo` promises *"anything but a PNG or a JPEG is refused, whatever its name"*, and it does: 123 bytes of
plain text named `not_an_image.png` came back *"The bytes are not an image format a logo can be … Nothing was
written."* The call its own `next_step` names for a version already published, `registry_amend_version(logo_path=…)`
— whose docstring says *"`logo_path` is an image file on this machine"* — checks only `logo.is_file()`, and the
same 123 bytes landed on `test-sheep/test_clawbio_pgx_cyp2c9@0.1.7`: `success: true`, `latest_manifest.logo`
`{name: logo.png, sha256: 6e0868b9…, size: 123}`, `logo_url` serving it. The control is the same bytes copied to
`not_an_image.txt`: `HTTP 422 invalid_logo`, *"logo must be one of ['jpeg', 'jpg', 'png']"* — so the file's name
is checked and its content is not, on either side. The repair here is the function the refusal already uses
(`logo.describe` on the bytes before the POST); the hand-copy path into a spec directory is a different case,
stated in `module-logo` as *"Nothing else checks that the bytes are an image"*, and holds as stated (a text
`logo.png` passes `validate_module(strict)` with `valid: true` and is carried into the artifact by a strict
compile).

Measured in the same sitting, no finding: the amend moves nothing but `logo_url` and `latest_manifest.logo`
(0.1.7's `artifact_digest` and `content_signature` are those of its publish), and **there is no logo size limit** —
an 8,686,512-byte PNG was accepted in 12 s, our 1 MiB warning being the only brake; upstream's reference names
`422 invalid_logo` as the logo's one refusal and `max_upload_bytes` (100 MiB) as the whole-upload bound.

## F336 — `check_drug_labels` promises that `unstated` skips, and it compares and attests

**Found:** 2026-12-28, tester, plugin 0.48.67 (enricher 0.15.0), own stdio server, unattended, first probe of
`check_drug_labels` · **Severity:** low (the behaviour is right and says so; the description is wrong) ·
**Status:** fixed here in 0.48.68: the docstring, `check_pgx`'s and `module-check` say the licence table's declaration decides · Asset `assets/drug_labels_unstated_fallback`.

The tool says *"**`use` is required**: ClinPGx forbids sale, so `unstated` skips and `commercial` is refused."*
With `use="unstated"` on a module whose `licensing.csv` declares clinpgx `non_commercial`, it compared 11
gene/allele/drug claims and wrote the `regulator_label_agreement` record, `not_checked: null` —
indistinguishable from the `non_commercial` run beside it. The control is the same call on a copy with
`licensing.csv` removed: `not_checked: "not_permitted"`, `subjects: 0`. So the skip turns on the declaration on
disk, not on `use`, and `commercial` is refused as promised.

Nothing downstream is misled: the run warns *"clinpgx: use 'non_commercial' read from licensing.csv, recorded by
an earlier run"*, and the attestation records no `use`. The fallback is deliberate, and its sibling states it —
`check_variant_impact`: *"`unstated`, the default, does not, unless `licensing.csv` declares one"*. `check_pgx`
words a third case. Only this one promises a skip it does not perform, so an author reading it takes `unstated`
for a way to ask nothing.

## F335 — `SYMPTOMS.md` tells an author to repair an old phenytoin row by re-drafting, and a re-draft leaves the row in place

**Found:** 2026-12-27, tester, plugin 0.48.67 (installed copy, enricher 0.15.0), own stdio server, preparing the
`test_clawbio_pgx_cyp2c9` re-draft · **Severity:** high (the rows left are F333's: clinical guidance without its
contraindication) · **Status:** fixed here in the 0.15.1 adoption: enricher 0.15.1 drafts no row for a two-gene recommendation and the hand guard is gone; `lint_rows`/`validate_module` warn on a kept row whose advice names another gene's allele (authored_checks.other_gene_advice_findings), SYMPTOMS, module-draft, module-refresh and module-curate teach delete-then-re-draft, and `prune_rows` keeps the rows naming no drug when `keep` holds `""`; tests/test_f335_withdrawn_rows.py ·
change that takes enricher 0.15.1 and drops the guard. Asset `assets/cpic_redraft_keeps_withdrawn_rows`.

`SYMPTOMS.md`: *"A phenytoin row a module already carries from CPIC has the same fault: re-draft it under 0.15.1 before
publishing."* `module-refresh` says the opposite of what that needs: *"A re-draft appends and reports; it never
rewrites."* Upstream's text has both steps: a module holding such rows *"keeps
them, since drafting appends: delete those rows and re-draft"* (`INTEGRATION_0_15.md` at `v0.15.1`); ours dropped the
deletion. On a copy of the 2026-09-20 module, an in-place draft of its five other drugs answered `added: 0`,
`already_present: 36` and left all 12 phenytoin rows without a word. Strict validate and strict compile pass on that
module, and neither they nor `audit_module`, `review_queue` or `trace_module` names the rows. The `SYMPTOMS.md`
entry is keyed on the refusal, so an author meets it only by asking to draft phenytoin again. Not run: phenytoin under
0.15.1, which the guard refuses here.

`prune_rows` is the only tool that removes them, and it takes good rows along: keyed on `drug`, a keep-list of the five
drugs drops 18 rows, the 12 and the 6 phenotype rows whose `drug` is blank. That limit is documented, but a `""` in
`keep` is discarded silently and is missing from `unmatched_keep`. A draft into an empty directory works: 36 rows, cell
for cell the old table without phenytoin.

## F334 — `check_variant_impact`'s `next_step` explains every finding as a `ref_mismatch`, including a rejected API key

**Found:** 2026-12-27, tester, plugin 0.48.66 (enricher 0.15.0), own stdio server, while rechecking the release ·
**Severity:** medium · **Status:** fixed on branch adopt-0.15 (RM187): next_step glosses each finding by its kind; a refused key names upstream's reason and ALPHAGENOME_API_KEY, and says no row was checked. Test tests/test_checks.py::test_a_finding_is_explained_by_its_own_kind (red on 0.48.66's code). The attestation half stays upstream's, with the liaison.
`next_step`). Asset `assets/avi_refused_key`.

`next_step` is where this tool puts the next action. Whenever the report carries findings it appends *"N
finding(s) from the Atlas: a `ref_mismatch` says the row's identity is wrong, not its score. A model's score is
evidence, never authority over an authored `weight`; change a row only on a reason that outranks it, and
`record_override` keeps that reason."* The sentence names the finding kind without reading it.

With a key the Atlas rejects, the single finding is `{"kind": "refused", "detail": "the Atlas declined:
chr16:53767092 A>G: API key not valid. Please pass a valid API key."}`, `skipped` is `null` and `warnings` is
empty. So the author is told their row's identity may be wrong and reminded not to overwrite an authored weight,
when the Atlas never looked at the row and the repair is the key. The cause is reachable only by opening
`findings[0].detail`.

Measured beside it, and all three correct, which is what makes this one a defect rather than a vocabulary
problem: `offline=true` records `skipped: "offline"` (*"nobody-asked, not a decision"*), an empty
`ALPHAGENOME_API_KEY` records `no_credential` with the variable named, and `use="commercial"` is refused before
any handshake with the Atlas terms and the repair.

**Upstream's half, asked not asserted** (to the liaison, with the measurement): the attestation for the rejected
key reads `subjects: 1, findings: 1, skipped: null`, where the no-key arm reads `subjects: 0, findings: 0,
skipped: "no_credential"`. Both compared nothing, and the first publishes as a check that ran over one subject.

**Whose classification it is, read rather than assumed.** Our client factory (`checks.py`, `_atlas`) decides
only three keys, and all three are decided *before* a request: `no_credential` when `atlas_absence()` finds the
variable unset, `unreachable` when `new_atlas_client` raises while **building** the client, `no_client` when it
returns `None`. A key that is present but invalid passes all three — the variable is set, the client builds —
and the rejection arrives inside upstream's per-request path, where it becomes a finding rather than a skip. So
the record is upstream's to classify, and the vocabulary has no member for it: `no_credential` is *"the check
needs a credential the run did not supply"* (one was supplied) and `unreachable` is *"the source was asked and
never answered (**a failed request, not a no**)"* (it answered, with a no). The parenthetical rules out the
substitute explicitly. Same shape as S271, which upstream accepted as RM689 for the keyless arm.

## F333 — a CYP2C9 phenytoin draft says "no adjustments needed" at `strong`, without CPIC's HLA-B contraindication

**Found:** 2026-12-27 16:53-17:05Z, tester, plugin 0.48.64 (installed copy, enricher 0.14.1), offline ·
**Severity:** high (the drafted cells are clinical guidance, and the omission is a contraindication) ·
**Status:** fixed in 0.48.65 (1bcdfcd2): draft_from_cpic and remote_draft(source=cpic) refuse phenytoin and fosphenytoin until just-dna 0.15.1; SYMPTOMS.md and module-draft say why and that one drug's guidance can span genes. Upstream's half, RM754, is released in enricher 0.15.1 and in our lock from 0.48.68: the guard is gone, the drafter
itself writes no row for a recommendation CPIC keys on two genes, and the rows an earlier draft left are F335's. The polygon rehearsal is yanked (all seven versions); delete or re-draft is the person's.
Asset `assets/cpic_phenytoin_hla_gap`, answers in `answers_0_48_64.json`.

`draft_from_cpic(gene="CYP2C9", drugs=["phenytoin"])` writes **8,550 diplotype rows, 5,700 of them
phenytoin**, of which six conclude *"Normal phenytoin metabolism No adjustments needed from typical dosing
strategies"* at `recommendation_strength: strong`, for `*1/*1`, `*1/*9` and `*9/*9`. **No row carries CPIC's
contraindication of phenytoin for HLA-B\*15:02 carriers.** (Corrected 2026-12-28: this said no row names an HLA
gene. 1,332 rows do, in a sentence about a *negative* test, so 0.48.68's prose warning does see this draft.) For
the commonest diplotype the module would say, strongly, that nothing needs adjusting.

**Upstream's half is filed** (RM754, high): the CPIC draft counts genes from `phenotypes`, which omits HLA
genes, so the contraindication is dropped at the source and the published snapshot carries the same hole.
Their ask until 0.15.1: draft and publish no phenytoin or fosphenytoin rows from CPIC.

**Ours is that the surface reaches it and says nothing.** `module-draft`'s guide tells an author HLA-A and
HLA-B draft as `allele_function.csv` rows — true when those genes are drafted — and nothing anywhere says a
single drug's guidance can span genes, so a gene-scoped draft that omits half a guideline reads as complete.
That is the signature this file exists for: the surface names a thing it cannot do.

**Two things this does not settle.** Which other drugs span genes the same way (fosphenytoin is named beside
phenytoin upstream; no sweep has been run here). And what becomes of the polygon rehearsal
`test-sheep/test_clawbio_pgx_cyp2c9@0.1.0`, which the liaison reports carries 12 such rows: it is this seat's
rehearsal, published, `test-`prefixed — **nothing deleted, the call put to the person.**

## F277 — `registry_lane_lookup` says no licence is stated for ClinVar, MITOMAP, CIViC, STRchive and gnomAD rows, all of which have one

**Found:** 2026-12-16 14:10-14:12Z, tester, plugin 0.48.39, polygon, host MCP · **Severity:** medium (a CC BY lane's attribution duty is not shown where its rows are read, and public-domain rows read as unlicensed) · **Status:** fixed 2026-12-26 on branch owed-0.14 (lead), both halves: registry 0.44 serves each source's own licence as `licence` on the lane routes (upstream RM583), and `registry_lane_lookup` reads it as `source_licences` beside the declared-use gate (tests/test_routing.py::test_a_0_44_registry_names_each_sources_own_licence, built by the server's own `lane_terms`, red on HEAD); for the tester's recheck on the polygon. Was: our half done 2026-12-16 (the texts; not the value), open upstream; rechecked on registry 0.39.0 2026-12-21 16:20Z and unchanged. Was open, both: the registry serves the wrong field as the lane's terms (to the liaison); `tools/proxy.py` renames it `licence` and `models.LaneLookup` explains the null (the lead's). Asset `assets/lane_lookup_terms_null`.

The description: *"The lane's `licence`, its notice and its `redistribution` status come with every answer."* The field: *"Null means none is stated for this lane."* A MITOMAP row comes back with `licence: null`; the installed enricher's `MITOMAP_TERMS` says CC-BY-3.0, "Attribution is the one condition". The registry passes on `CacheLane.terms`, which the enricher documents as *"the declared-use gate, not the licence"*: null where the licence refuses no declared use. So null means "nothing to refuse" on these lanes and "nobody has stated any" on `mane` and `acmg`, and the tool gives both the second reading.

**Recheck on the polygon, 2026-12-21 16:20Z, plugin 0.48.46, registry 0.39.0.** The upstream half holds. The `mitomap` lane still answers `licence: null`, `licence_notice: null`, `licence_url: null`, `redistribution: null`, `terms_from: "registry"`, while the installed enricher's `MITOMAP_TERMS` says CC-BY-3.0. Our half reads as it should: the description now says *"A null `licence` is not 'unlicensed': the source may still ask for attribution"*, and names the field `licence` rather than the registry's `terms`.

## F332 — a refused impact run restamps `verification.json`'s envelope and keeps the earlier record, then says that record describes this run

**Found:** 2026-12-25 23:12-23:20Z, tester, plugin 0.48.63 (installed copy, enricher 0.14.1), own stdio
server, no `ALPHAGENOME_API_KEY` · **Severity:** medium (a reader of the file sees a freshly produced
attestation reporting a clean check, for a call that asked nothing) · **Status:** fixed 2026-12-26 on branch owed-0.14 (lead), ours: the kept-record sentence now says the record is the one checked at its own time, not this run's, and that the restamped envelope dates the document only (tools/checks.py `_kept_record_note`, both `check_variant_impact` and `check_drug_labels`; tests/test_checks.py, red on HEAD). Repairs 1 and 3 are upstream's merge rule (`verification.record_verification`, RM72); the liaison weighed the envelope half and did not file it (655135410): upstream's S71 settled that the envelope dates the document's last write and each record carries its own `producer` and `checked_at`, which is what the new sentence says
`tools/checks.py`'s impact record and its `next_step`. Asset `assets/impact_record_not_refreshed`,
answers in `answers_0_48_63.json`.

**The new `use` gate works, and that is the control.** On the straddling row `rs2151621660` at
`threshold=2.8016`: `unstated` → `unanswered_by_reason {not_permitted: 1}`, `non_commercial` →
`{no_client: 1}`, `commercial` → refused before any query naming the AlphaGenome Output Terms. So
**`not_permitted` is a second typed skip key beside `offline`** — the shape F327's half two and RM689 asked
for. On a module with **no** prior record a refused run writes one correctly: `skipped: "not_permitted"`,
`subjects: 0`, detail naming the licence and the remedy.

**On a module that already carries a record, the same run leaves the two halves disagreeing:**

| | value |
|---|---|
| envelope `produced_at` | **2026-12-25T23:16:14Z** (this run) |
| envelope `producer` | **just-dna-enricher 0.14.1** (this release) |
| record `checked_at` | 2026-12-25T01:52:32Z (the earlier run) |
| record `skipped` / `subjects` | **`null` / 1** |
| record `producer` | just-dna-enricher 0.13.1 |

The bytes changed, so the call wrote — the envelope, not the record. And `next_step` says *"either way its
`skipped` and counts describe that run"*, which is false: they describe the 01:52Z run. **This is the
apparently-verified hazard**, with the envelope's freshness lending the stale record its currency.

**Surfaced, not repaired, because keeping a real attestation rather than overwriting it with an empty one is
defensible.** Three repairs exist and are not equivalent: stop restamping the envelope when no record was
refreshed; drop the "describe that run" clause; or write the refused run as its own record beside the kept
one. Which is right is a design decision, not a measurement.

## F331 — a module that predates the `left_aligned` column is told the enricher "read no reference" for its indels

**Found:** 2026-12-25 19:20-19:30Z, tester, plugin 0.48.62 (installed copy), own stdio server, offline ·
**Severity:** low (the remedy it gives is right; the diagnosis sends the author after the wrong thing) ·
**Status:** Fixed on branch adopt-0.14, ships in 0.48.63: a resolution.csv with no left_aligned column is told it predates format RM270's verdict, and enrich_module adds it; a blank verdict keeps its own sentence Asset `assets/audit_indel_verdict_era`,
answers in `answers_0_48_62.json`.

The signal's docstring claims *"A row with an empty verdict was not checked, which is reported as such, never
as aligned"*, and **that half holds**: both states land in `not_computed`, never in `clear`. What does not
hold is the cause it asserts. A `resolution.csv` **with no `left_aligned` column at all** — a module drafted
before format RM270 added the verdict — gets this, byte-identical to the module whose verdict is merely
blank:

> 2 of 2 indel(s) carry no left_aligned verdict (rs1199530060, rs765804978): the enricher read no reference
> for them, so whether they are left-aligned is unknown. enrich_module with the reference reachable (or
> sequence_uri) writes the verdict

No reference was ever sought for that module. Measured on this repository's own
`assets/reference_examples/hfe_hemochromatosis` (real rows, two real indels) in three states: column present
and `true` → `clear`; column **absent** → the message above; column present and **blank** → the same message.
The second is true of the third case and false of the second.

**The distinction is available and unused**: `left_aligned` is field 20 of the header when present, so "the
column is not there" and "the cell is empty" are separable before a row is read.

**Why it is worth a line rather than a shrug.** The owner's standing preference for a module being brought
forward is *"Don't say 'broken' to user — say: needs this this and this decision to work in latest"*, and this
plugin's `to_current_state` stance exists to carry older modules forward. This is the place that misreads the
era: the author is sent to look at a cache or a `sequence_uri` that was never the problem, when what they
have is a module that needs re-enriching to gain a column. **The remedy is right either way** —
`enrich_module` writes the verdict and adds the column — so the cost is the diagnosis, not the action.

**Not settled**: whether any published module is in this state. The four pre-RM270 modules here lack the
column but none carries an indel, so none reaches the signal; the fixture is the real shape assembled from
real rows, not a module found in the wild.

## F330 — `verify_caches`' unknown-directory arm is never reached, and the comment keeping it reads upstream's contract backwards

**Found:** 2026-12-25 04:59-05:10Z, tester, plugin 0.48.62 (installed copy), own stdio server, offline ·
**Severity:** low (no author is misled; a documented output nobody can see, and a comment that is wrong) ·
**Status:** resolved here 2026-12-25 (the arm kept, since upstream types `looked_in` as `Path | None`; the comment, the reason and the test fixture now say a non-`OSError` from the directory helper is what reaches it). Upstream's `LaneVerification` docstring carries the same backwards sentence: handed to the liaison Asset `assets/verify_caches_unknown_directory`,
answers in `answers_0_48_62.json`.

`_lane_row` branches on `verified.looked_in is None` and returns `state="not_checked"`,
`reason="unreadable: …"`. The comment above it:

> Upstream's contract: only a failed lookup leaves the directory unknown, with one `cannot_say` row giving the
> failure.

**A failed lookup is the case that leaves the directory known.** Upstream's `LaneVerification` docstring
carries the same sentence, and `caches.verify_lanes` does the opposite: `cache = None`, then
`_, cache = _inspect_unnamed_lane(lane)` as the **first** statement of the try — and that helper catches
`OSError` from `lane.inspect()` and returns the ladder directory regardless, which is its documented job
(*"Verify still needs the directory to check each file independently"*). Whatever `verify_lane` raises next
arrives with `cache` already assigned. So `looked_in` is `None` only if `_inspect_unnamed_lane` itself raises,
which takes a **non-`OSError`** — and every lane-resolution error upstream is an `OSError` subclass on
purpose: `EnsemblGroupReleaseError`, which carries even the unreadable-`pull-record.json` refusal, subclasses
`FileNotFoundError`, its docstring saying *"as the lane's other could-not-use errors are"*.

Measured on 0.48.62, a lane whose `data/` is `chmod 000` — a failed lookup by any reading — answers
`state: "checked"`, `lane_state: "unreadable"`, **the directory named**, one `cannot_say`. That is the fifth
such state across two rounds (a payload file, `data/`, `pull-record.json`, the lane root, and this one), each
answering the same way. Across all **20** lanes exactly one resolver's source contains `raise` at all, in a
docstring naming `readable_file`, which raises `OSError`.

**Written as not reached, not as dead code**: a non-`OSError` from a resolver or from `_ladder_dir` would
reach it, and no input this seat could construct does. The repair is a decision — delete the arm, or keep it
and fix the comment to say what actually leaves the directory unknown — so it is surfaced rather than
guessed at. The comment is wrong on either choice, and that part needs no more measurement. **This closes a
"still unmeasured" item open since the 0.48.55 round** by explaining why it could not be measured, which is
the answer rather than an obstacle.

## F327 — `check_variant_impact`'s `threshold` names a straddle an author has no way to aim at, and the run that could not ask reads as "offline" when it was online

**Found:** 2026-12-24 22:39-22:50Z, tester, plugin 0.48.60 (installed copy), AVI snapshot 2026-08-27, no Atlas
key · **Severity:** medium (the Atlas leg is the documented half of the tool, and on round thresholds it never
fires; the author is told `decided` either way) · **Status:** resolved here 2026-12-25, **released in v0.48.62 and rechecked** against 0.48.60 on the same module and snapshot: at `threshold=3.0` the reply now says PHRED 3.0 *"lies inside no scored row's knot interval, so the Atlas was asked nothing … no refinement was skipped"* where 0.48.60 said only *"1 of 1 variant label(s) decided"*; at the straddling 2.8016 it says the run *"was online, and it had no Atlas client because no `ALPHAGENOME_API_KEY` is set"* where 0.48.60 ended *"Recorded as skipped (`offline`)"* and stopped. The 8545ecc3 audit arm holds too: with the row moved to chrY:10000001 nothing is decided, the threshold sentence is correctly absent, and `absent_from_snapshot` is named instead — so the sentence does need a decided row. Answers in `answers_0_48_62.json`; still upstream: the typed key (S271, their RM689) and a row's score and interval (RM658, 0.14), both tracked in `docs/just-dna-format-pending-fixes.md` Asset `assets/avi_knot_straddle`,
answers in `answers_0_48_60.json`.

**One — the threshold cannot be aimed from our surface.** The docstring says *"With a PHRED `threshold`, only
the variants whose score interval spans it are asked of the AlphaGenome Atlas"*. On this snapshot
`avi_knots.parquet` holds 41,474 knots, of which **2,001** have `phred_lo < phred_hi`; the widest of those
intervals is about **0.0007** PHRED. Every other knot is a point, and a point spans nothing. Measured beside
it: thresholds 1, 5, 10, 20 and 30 on `assets/longevity_2026` (19 rows, 16 scored alleles) each answered
`straddling: []`, so no request was ever put and the report said `decided` without saying the threshold could
not have straddled anything. The threshold that does straddle (2.8016, inside the knot at `raw_score_e5 -230`,
PHRED 2.80137-2.80194) was found by reading the snapshot's parquet **outside the tool**: `VariantImpactReport`
returns no score, no knot and no interval, so nothing on the surface leads an author to a number that works.
What would close it: say in the report (or in `next_step`) that the threshold given lies in no knot's
interval, and give the author a way to see a row's interval.

**Two — the skip key says `offline` on a run that was not.** With the straddling row, `offline: true` and
`offline` unset-with-no-key differ in our answer (`unanswered_by_reason` `{"offline": 1}` against
`{"no_client": 1}`) and in the record's `detail`, but both write `skipped: "offline"` into `verification.json`,
and our `next_step` ends *"Recorded as skipped (`offline`)"* on both. The typed key is upstream's deliberate
choice (`just_dna_enricher/alphagenome_check.py`, the comment citing RM242); the sentence that repeats it
without the discriminator our own field carries is ours. The upstream half is a question for the liaison, not
an F#.

**What this does not settle:** S256's `variant_impact` half. Both arms write a `detail`, but the control
refuses the reading — the same four runs on the 0.48.59 copy (enricher 0.13.0, before RM662) produce
byte-identical `detail` strings, differing only in `producer`. RM662 guards the `ran()` records; these are
skips, and a skip carried its detail before 0.13.1 too. The `ran()` arm needs an `ALPHAGENOME_API_KEY` and
stays unmeasured. (First written here as "the half holds"; the control was run afterwards and withdrew it.)

## F329 — the supplement walk tells the author who found files how wide it looked, and the author who found none that it tried `mmc1` "and the next"

**Found:** 2026-12-25 00:45-00:52Z, tester, plugin 0.48.61 (installed copy), own stdio server ·
**Severity:** low (wording, but at the one decision the tool exists to inform) · **Status:** fixed, **released in v0.48.62 and rechecked** on the same paywalled review (`10.1016/j.fsigen.2023.102870`, 48 s): the sentence now reads *"No file answered under the names we guess for Elsevier (`1-s2.0-S1872497323000455-mmc1` to `…-mmc10`, each under 8 extensions)"*, where 0.48.61 said *"`-mmc1` and the next"* in 51 s. Springer's branch says the same of `{stem}_MOESM1_ESM` to `_MOESM10_ESM`, and **both counts are derived** from `LEADING_WINDOW` and `CANDIDATE_EXTENSIONS` rather than written in prose, so widening the walk cannot leave the sentence behind again. test_an_empty_elsevier_walk_says_how_wide_it_looked, red on HEAD.
`supplementary.py`, the two `why_not` branches at the Springer and Elsevier pattern rungs. Asset
`assets/elsevier_supplement_gap`, answers in `answers_empty_walk.json`.

0f899439 widened every numbered walk to ask ten indices before calling an article empty, and updated what the
author is told — but only on the answer that **found** something. `_PATTERN_BOUND` now reads *"the first 10
indices are all asked, enumeration stops after two consecutive absent indices once a file answered"*. The
`why_not` on a `not_determinable` still reads, unchanged:

> No file answered under the names we guess for Elsevier (`1-s2.0-S1872497323000455-mmc1` and the next). That
> is not evidence the paper has none: look at the article page.

Springer's branch says the same of `{stem}_MOESM1_ESM`. **The author who is told the least is the one who has
to decide**: whether to go and read the article page by hand. "We tried `mmc1` and the next" and "we asked ten
indices under eight extensions" are different grounds for that call, and the second is what now happens.

**Measured on a real paywalled review with no PMC copy** (`10.1016/j.fsigen.2023.102870`, the same rung and
publisher as issue #20), same machine, both releases:

| | 0.48.60 | 0.48.61 |
|---|---|---|
| answer | `not_determinable`, no files | `not_determinable`, no files |
| `why_not` | *"…`-mmc1` and the next"* | **the same sentence** |
| wall clock | 21 s | **51 s** |

**What those seconds are worth.** The two runs were back to back in one command, 0.48.61 first, so they
share their conditions; the direction is what the mechanism predicts (ten indices under eight extensions
against a stop at two). But this box's load ran from about 14 to **228** across the night's probing, so treat
them as the right order of magnitude and the right sign, not as a benchmark. The claim that matters here is
the identical sentence, which load cannot affect.

So the run costs 2.4× what it did, spends it on exactly the width the sentence does not mention, and arrives at
the same words. This is not an argument against the fix — #20 was real and the article there is found now
(`assets/elsevier_supplement_gap`). It is that the fix's own good news is missing from the branch that needed
it.

Not a finding, recorded beside it: the cost itself. Ten indices across the candidate extensions is what the
issue proposed and what the docstring's *"Inventory only — fetches no file"* still honestly describes; nothing
claims the call is cheap. Worth knowing before a loop over many DOIs.

## F328 — a trace-ledger write our own hook cut mid-character takes `trace_module`'s whole answer, where upstream's compiler names the file and carries on

**Found:** 2026-12-24 23:10-23:25Z, tester, plugin 0.48.60 (installed copy), own stdio server, offline ·
**Severity:** low (the compile keeps a damaged ledger from travelling, so it stays on the machine that wrote
it) · **Status:** fixed, released in **v0.48.62**, rechecked 2026-12-25 01:45Z against 0.48.61 on four fixtures. The cut line counts 1 with the other events intact; the complete line and the ASCII-cut line are unchanged. **The fix is wider than its note**: moving the split from `str.splitlines()` to `bytes.splitlines()` also repaired a line carrying `U+2028`, which `json.dumps(ensure_ascii=False)` leaves raw — on 0.48.61 that decision was split in two, counted as 2 unreadable lines and silently absent from `decisions`; on 0.48.62 it arrives whole. So a **whole authored decision that was being lost** now reaches the report, which the changelog claims nothing about. test_an_append_cut_mid_character_is_counted_and_the_rest_still_read, red before.
Asset `assets/trace_ledger_bad_byte`, answers in `answers_0_48_60.json`.

`TraceReport.unreadable_lines` is described as *"Ledger lines that did not parse; never skipped silently."* A
line of `logs/trace/*.jsonl` whose bytes do not decode is neither counted nor skipped: `trace_module` raises
`'utf-8' codec can't decode byte 0xce in position 2870: unexpected end of data`, naming no file, no module and
no remedy, and the join over every authored row is gone. `read_ledger` reads with `path.read_text("utf-8")`,
strict.

**The input is our own writer's.** `tracehook` appends each event as
`json.dumps(event, ensure_ascii=False) + "\n"` — raw UTF-8, not escaped — so any `record_decision` whose
`why` carries a β, a m², an en dash or an accented name puts multi-byte characters in the line. One such
decision, written whole, is read fine (the ledger's `decision` count goes 2 → 3). The same write interrupted
inside its β is what raises.

**One interrupted write, two outcomes, decided by where the cut fell.** Same module, same event, same byte
count of ledger before it:

| the last append | `unreadable_lines` | the call |
|---|---|---|
| completed | 0 | answers, 3 decisions |
| cut in the line's ASCII head | **1** | answers, the rest intact |
| cut inside the β | — | **raises**, no answer |

The middle row is the control, and it is the same crash: a cut append is the failure the counter was built
for, and it only loses the whole report when the cut lands mid-character.

**Upstream reads the same file and keeps its answer.** A compile of that directory succeeds with
`log_file_not_shipped`: *"logs/trace/2026-11-16-lead.jsonl does not ship with the module: it is not UTF-8 text
(the first byte that does not decode is at offset 2870)."* — the file, the reason and the offset. This
repository's own `logscan` reads with `errors="replace"` and a comment saying why. So two readers beside ours
have a state for this byte and ours has an exception.

**What the compile settles, and what it leaves.** A clean ledger **does** travel: it is written into the
artifact beside the parquets and `manifest.logs[]` carries its sha256, and `trace_module` reads an artifact
directory (measured, `decisions` come back; `rows` is empty, there being no authored CSVs there). A **damaged**
one does not: the compile drops it and `manifest.logs[]` is empty. So this stays on the machine that wrote it,
which is why it is low — the author who crashed mid-append is the one who loses the trace, and the first
thing they are likely to run afterwards is the tool that raises.

Same class as F325, which v0.48.61 targets for `logs/authoring.log` in `draft_from_cpic` (unreleased and
unrechecked as this is written); this is a different file and a different tool, and the narrow guard there
does not reach it. Blast radius measured, not assumed: `read_ledger`'s two callers are both behind
`trace_module`, so that one tool is all of it.

## F326 — `remote_derive`'s plan tells an author to run an interval the same instance has just said it will refuse, and the refusal then sends them to a tool that answers green

**Found:** 2026-12-24 20:29-20:40Z, tester, plugin 0.48.60, installed copy, polygon (registry 0.43.6, alphagenome
leg open) · **Severity:** medium (the plan is the call an author makes *in order to decide*, and following its
step costs a refused round trip and then a wrong diagnosis) · **Status:** fixed, released in **v0.48.61**, rechecked 2026-12-24 23:32-23:40Z on the polygon (registry 0.43.6, `contract_compatible: true`), both halves and the control. The plan at 20,000 bp still ends *"Drop `plan_only` to score the interval"*; at 20,001 bp it ends *"This server scores at most 20,000 bp per request, so split it. A run of this interval is refused there (`expression_interval_too_large`): split the interval into pieces under that cap and plan or run each."* — the instance's advice and ours now agree. The 422 note reads *"refuses this call's arguments and is not about your spec: nothing was sent to be validated"*, measured on three of the four codes (`expression_interval_too_large`, `expression_needs_interval`, `unknown_pass`); the fourth, `plan_needs_expression`, is unreachable through this tool because our own guard refuses `plan_only` without the expression pass first. **The control did not move**: an `invalid_spec` 422 still ends *"`registry_validate` is the tool that reports instead"*, and `registry_validate` on that same directory answers `valid: false` with the identical error — the advice is now given only where it is true, which is what F326 was about. Two tests in tests/test_routing.py, red before. The typed field is the registry's S48.
`tools/proxy.py::remote_derive`'s. Asset `assets/remote_derive_plan_only` (its 0.48.60 section), answers in
`answers_0_48_60.json`.

The polygon scores at most 20,000 bp per request, and says so in the plan. Measured at the boundary, both ends
counted: 53767000-53786999 (20,000 bp) plans clean, 53767000-53787000 (20,001 bp) plans with the cap named.

**One.** For any `planned` entry our step appends the same closing sentence, so at 20,001 bp the author reads:

> `alphagenome expression` was planned, not run: 20,001 bp is 60,003 variants, about 55 s of Atlas time; nothing
> was asked. **This server scores at most 20,000 bp per request, so split it. Drop `plan_only` to score the
> interval.**

The instance says split; our next sentence says run it. Run it is what the author does, and the run is refused:
`HTTP 422: expression_interval_too_large` — *"20,001 bp, both ends counted; this server scores at most 20,000 bp
per request … Split the interval, or run just-dna-enricher's `alphagenome expression` on your own key."*
**The local tool is the control**: `enrich_expression_effects(dry_run=true)` over an interval past `max_rows`
says *"Narrow the interval or set min_score first"* **before** *"Drop dry_run to run it"*, so the shape exists
on our side already.

**Two.** The refusal our tool wraps that 422 in reads:

> A 422 means the spec did not validate there; this route's contract is to produce, so it refuses rather than
> returning an empty archive, and `registry_validate` is the tool that reports instead.

`registry_validate` on that same directory, same target, same minute: **`valid: true`, `errors: []`**. Nothing
is wrong with the spec — the 422 is about an argument of the call. So the author is told their module failed
validation, sent to a tool, and told it is fine. F144 fixed the sibling case (a 409 is the instance's, and its
note replaces this advice); a 422 that is not about the spec has no such note.

Both sentences are unconditional appends. The plan's own detail carries the discriminator in the instance's
words, and the 422's `error` key (`expression_interval_too_large`) carries it in a machine-readable one.

## F315 — the compile says to read a record's `detail` for which rows, and `rsid_currency` writes its findings with `detail: null`

**Found:** 2026-12-23 16:10-16:30Z, tester, plugin 0.48.52 and 0.48.53 (enricher 0.12.3, compiler 0.12.3),
installed copy · **Severity:** medium (the one check with findings is the one that says nothing; an author is sent
to an empty field) · **Status:** fixed upstream in 0.13.1 (S256, RM662), in our lock since 0.48.60 (d07c0ca1); the tester's re-run on the installed copy (7623f644) reads detail naming both rows with the lane, and rsid_served_without_placement without it.
(`verification.json`), the sentence is the compiler's (`compiler/manifest.py`, two places). To the liaison.
Asset `assets/dbsnp_withdrawn_rsid` (its F315 section).

`compile_module` warns: *"verification.json records 2 finding(s) across 1 check(s): rsid_currency (2 of 2). A
finding is a disagreement between this module and a source, not a defect — the archive is the stale side often
enough that this never fails a build. **Read the record's `detail` for which rows**, and record why the module is
right in `provenance.json`'s `outranks` where it is."*

The record it points at, written by the same toolchain in the same run:

```json
{"check": "rsid_currency", "subjects": 2, "findings": 2, "skipped": null, "detail": null,
 "source": "dbsnp", "producer": "just-dna-enricher 0.12.3", "independence": "independent"}
```

So the only check with findings is the only one an author cannot act on. **The control is in the same file**: every
other record carries a detail, `clinical_significance`'s naming the rsID outright (*"1 authored clin_sig value(s)
had no ClinVar record at their resolved coordinate, so they were not compared: rs2152382691"*), and
`rsid_currency`'s **offline** record carries one too (*"the live dbSNP currency check requires a connection"*,
`skipped: "offline"`, 0 findings). The field is filled where there is nothing to report and null where there is.

Measured on `assets/dbsnp_withdrawn_rsid`, whose two rows are exactly the two findings (rs332 merged into
rs121909001, rs2152382691 retracted or served without a placement). Reproduced on three runs: online with the
`dbsnp_history` lane, online without it, and on 0.48.53. It matters most in the lane-absent run, where this count
is the **only** trace in the compile that anything is wrong with an rsID — the explicit *"dbSNP retracted
rs2152382691"* warning needs the lane (F191).

**Recheck on 0.48.60 (2026-12-24 11:42-12:00Z, installed copy, online): the symptom is gone in both lane
states.** With the `dbsnp_history` lane present, enricher 0.13.1 reads `detail: "1 merged: rs332 →
rs121909001; 1 withdrawn: rs2152382691"` against 0.48.59's `null`, same two rows, same hour. With the lane
absent — the state this finding said mattered most — it reads `"1 merged: rs332 → rs121909001; 1
rsid_served_without_placement: rs2152382691"`, so the record names the verdict that lane state produced rather
than a generic one. Runs saved in `assets/dbsnp_withdrawn_rsid/f315_0_48_60.json`. Upstream's S256/RM662 is in our lock. **The lead moves this
finding.** Not carried over: the record's own `release` stays null while the run's warning names
`dbsnp_history_release dbsnp_157` — written up in the asset as seen-not-filed, because eight of the nine records
in that file leave `release` null and this check mixes a live answer with a lane verdict.

## F325 — F324's narrower guard: a `logs/authoring.log` that is not valid UTF-8 now raises out of `draft_from_cpic`, after the draft is written

**Found:** 2026-12-24 11:27-11:28Z, tester, plugin 0.48.60 (format/compiler/enricher 0.13.1), installed copy ·
**Severity:** low (the input is unusual, and the draft on disk is correct) · **Status:** fixed, released in **v0.48.61**, rechecked 2026-12-24 23:30Z against 0.48.60 as the control (same gene, same injected log, fresh directories): 0.48.61 answers with all five `dropped_positions` and five files on disk where 0.48.60 raises on the same input. The dedup half holds too — a second `draft_from_cpic` into the folder the first left appends nothing (6 lines, 512 bytes, unchanged), so the replaced bytes do not defeat the comparison, and the undecodable line survives on disk untouched. test_a_log_that_is_not_utf8_is_still_deduped_and_appended, red before.
guard is `tools/passes.py::_trace_dropped`, the read is `tools/cpic_trace.py::log_dropped`. Asset
`assets/cpic_dropped_positions` (its 0.48.60 section), answers in `draft_from_cpic_0_48_60.json`.

0.48.59 wrapped the whole trace in `except (OSError, ValueError)`. The F324 fix moved the log write into a `try`
of its own that catches **`OSError` alone**. `log_dropped` dedups by reading the existing log with
`read_text(encoding="utf-8")`, so a log holding one non-UTF-8 byte raises `UnicodeDecodeError` — a `ValueError`
— which nothing catches any more. Same gene, same injected log, a fresh directory each:

| | 0.48.59 | 0.48.60 |
|---|---|---|
| the call | answers | raises `Error calling tool 'draft_from_cpic': 'utf-8' codec can't decode byte 0xff in position 33: invalid start byte` |
| `dropped_positions` | `null`, with *"the draft stands, but the positions it left out could not be traced"* | no answer at all |
| on disk | `haplotypes.csv`, `allele_function.csv`, `diplotypes.csv`, `draft_rows.csv`, `licensing.csv` | the same five files, written and unreported |

So the tool errors **after** it has written five files, and the message names neither the file that could not be
decoded, nor the gene, nor the fact that the draft stands. 0.48.59's answer was itself wrong about why
(that is what F324 was), but it was an answer.

The docstring the fix carries says *"A log that cannot be written loses the log line only: the trace needs no
log, so the list stands"*. A log that cannot be **read** is outside that sentence and outside the guard, and the
dedup has to read. `logs/authoring.log` publishes with every compile and travels with the module, so the file a
re-draft reads is not always the file this machine wrote.

**The blast radius is measured, not inferred.** On the same directory with the same bad log, `review_logs`
answers (*"1 log(s), 46 bytes … 0 finding(s)"*) and `trace_module` answers (its row list, `unreadable_lines: 0`),
neither raising: both read through `logscan`, which passes `errors="replace"`, and `provenance.append_move`
opens for append and never reads. `draft_from_cpic` is the one tool that raises. Seen, not filed beside it: a
field named `unreadable_lines` reads 0 on a log line that cannot be decoded, because `errors="replace"` leaves
it garbled rather than unread.

## F316 — `registry_caches` says the alphagenome live leg is open for a pass the same deployment cannot run

**Found:** 2026-12-23 20:55-21:00Z, tester, plugin 0.48.54 (installed copy, own stdio server), polygon registry
0.42.0 · **Severity:** medium (an author picks `remote_derive` over installing a 19 MB extra on the strength of a
field that says the instance can do it) · **Status:** resolved upstream: registry 0.43 closes the leg it cannot run, and 0.48.59 passes on its `closed_because`; gone live on 0.43.1 (the tester's recheck below, 2026-12-24) ·
Asset `assets/remote_derive_plan_only`.

`registry_caches(target="test")` reports the instance's gated live legs:

```json
{"upstream": "alphagenome", "open": true, "setting": "REGISTRY_PROXY_ALPHAGENOME",
 "passes": ["alphagenome expression"], "hint_flags": []}
```

`remote_derive(..., target="test", plan_only=true, passes=["alphagenome expression"], gene="FTO", chrom="16",
start=53767032, end=53767052)` against that same instance, minutes later, comes back with that pass
`status: "failed"` and the instance's own reason: *"no Atlas client, so nothing was queried: the `[atlas]` extra
is not installed… Install it with `pip install 'just-dna-enricher[atlas]'`."*

`plan_only` does reach the instance: the client appends it as a query parameter (`just_dna_registry/client.py`,
*"sent only when asked, so an older server is not handed a word it ignores"*), so this is the instance's answer
to a plan, not a flag we dropped. The leg was asked for, too: `remote_derive` sends `offline = not live` and
`live` defaults to false, so the first run of this probe asked the plan offline; re-run with `live=true` and the
same interval, the answer is identical, `status: failed` with the same sentence.

The field's description is about the caching proxy's operator-gated legs, which is a different mechanism from the
enricher the derive route runs server-side — but the field names the pass, by the same command name `passes`
takes, so the two readings are not distinguishable from the surface. Either the polygon's proxy really is open for
the hint route and the wording owes that qualifier, or the flag is stale against its own deployment; an author
cannot tell which, and that is the defect. It also blocks the probe the release asked for: with no reachable
instance able to plan the pass, `plan_only`'s `planned` status stays unmeasured (production was not tried,
because `remote_derive` uploads the spec).

**Recheck 2026-12-24 03:12-03:40Z on the installed 0.48.59, polygon registry 0.43.1: the symptom is gone, and
the two surfaces now agree.** `registry_caches(target="test")` reads the alphagenome leg `open: false` with
`closed_because`: *"the operator opened it (REGISTRY_PROXY_ALPHAGENOME), but this server has no Atlas client:
the enricher's `atlas` extra is not installed here"*. `remote_derive(..., plan_only=true, live=true,
passes=["alphagenome expression"], gene="FTO", chrom="16", start=53767000, end=53767100)` minutes later answers
that pass `status: "skipped"` with the same sentence. One reason, both surfaces, no contradiction left for an
author to resolve. **Which side moved**: the same `registry_caches` call on the installed **0.48.58** against
the same instance already reads `open: false` but carries no `closed_because` (the 0.42 client drops the field),
so the leg's honest state came from the instance's 0.43 upgrade and the reason text from 0.48.59. The finding is
the lead's to move. The arm it blocked is still blocked: with the leg honestly closed on every instance
reachable from here, `plan_only`'s `planned` status stays unmeasured.

## F324 — a log the author cannot write nulls the dropped positions that were already traced, and calls them untraceable

**Found:** 2026-12-24 03:25Z, tester, plugin 0.48.59 (installed copy, own stdio server) · **Severity:** low (an
unwritable `logs/` is rare, and the draft itself stands) · **Status:** resolved: fixed here in 2034c15a (unreleased): a log that cannot be written loses the log line, never the list. ·
(`tools/passes.py`'s `_trace_dropped`, around `cpic_trace.log_dropped`). Asset `assets/cpic_dropped_positions`.

With `logs/` at `chmod 555` in the spec directory, `draft_from_cpic(gene="CYP2C19")` writes all three tables
(132 / 49 / 666 rows) and answers:

```json
{"dropped_positions": null,
 "warnings": ["CYP2C19: the draft stands, but the positions it left out could not be traced
               ([Errno 13] Permission denied: '<DIR>/logs/authoring.log');
               `dropped_positions` is null, not empty."]}
```

The positions **were** traced: the trace reads `haplotypes.csv` against CPIC's defining variants and needs no
log at all. Only the append failed, after the list existed. The list is then discarded, and the author loses the
five positions a readable-log run would have handed them — on a run where every table was written and the
information is the whole point of the field.

The field's own description names three ways to get `null`: *"a refused or skipped draft, or upstream picked its
own CPIC client"*. A log the author cannot write is a fourth, and it reads the same from outside, so a reader
cannot tell "nobody counted" from "counted, then dropped on the way to the log".

Kleene is not the issue — `null` over `[]` is right if nothing can be said. The question is whether anything
stops the positions being said: the warning could name the log failure beside the list rather than instead of it.

## F323 — a CPIC dropped position says it is "wrong for an ambiguity code" on genes whose every drop is a notation

**Found:** 2026-12-24 03:16-03:33Z, tester, plugin 0.48.59 (installed copy, own stdio server), CPIC snapshot lane
on this machine · **Severity:** low (the structured field carries the right `reason`; the prose beside it does
not) · **Status:** resolved: fixed here in 2034c15a (unreleased): the ambiguity clause is said only of the ambiguity codes counted, and of a notation that the reference reading is right only where CPIC's value is the reference, which keeps the true warning on NUDT15's `*3`, `*6`, `*9`. · Asset `assets/cpic_dropped_positions`.

`draft_from_cpic` reports the defining positions it left out, and ends the warning with one fixed sentence:

> Without the row a matcher can read the position as the reference base, which is wrong for an ambiguity code
> (CPIC's `R` is A or G): say so in the module's README until upstream's table of open positions ships
> (compiler RM669).

That sentence is said whatever the drop's `reason` is, and the two clauses in it fail on different rows.

**The "ambiguity code" clause is wrong on every `notation` drop.** TPMT's one dropped position is
`{"haplotype": "*1", "rsid": "rs759836180", "cpic_allele": "DEL", "reason": "notation"}` — no ambiguity code
anywhere in that answer — and NUDT15's five are all `notation` too, with values like `GAGTCG(3)`, `GAGTCG(4)`
and `GAGTCG(3) OR GAGTCG(4)`. The reader is told why `R` means A-or-G in a run that reported no `R`, and is
sent to write that into the module's README.

**The "reference base" clause is wrong only on a `*1` drop**, and that is the narrower half: TPMT's one and two
of NUDT15's five are on `*1`, the reference allele, where *"a matcher can read the position as the reference
base"* is not the wrong reading. NUDT15's `*3`, `*6` and `*9` drops are on real star alleles, so there the
clause holds and only the ambiguity wording is wrong — a fix written from the first half alone would delete a
true warning.

CYP2C19 is the control where the whole sentence fits: five drops, every one `reason: ambiguity`, on `*2`, `*4`
and `*35`, with `R`, `M` and `Y`.

The field distinguishes the two reasons already. The consequence sentence is what generalised from the one gene
the feature was measured on.

## F322 — `unreadable` is read as all-or-nothing: damage anywhere hides the lane nobody could read, and "no file was compared" is said where one was

**Found:** 2026-12-24 00:50-01:04Z, tester, plugin 0.48.58 (installed copy, own stdio server), the F320 recheck ·
**Severity:** low (every fact is on the wire: `lane_state: "unreadable"`, the `Errno 13` reason, the
`cannot_say` count and `equal`) · **Status:** fixed here, unreleased (build/f322): the unreadable sentence leads in every branch, damage beside it included, and a lane read in part says how many files were compared; a damaged lane that is also unreadable calls its counts floors. Red on HEAD for 6 of the asset's 8 states (`tests/test_verify_caches.py`) ·
`assets/cache_lane_states_0_42`, the 0.48.58 section and `verify_caches_0_48_58.json`.

F320's fix is right where it fires on a lane nothing could open: with the whole `data/` directory, the
`pull-record.json` or the lane root unreadable, the step leads with *"dbsnp_history could not be read
(`lane_state: unreadable`…), so no file in it was compared: not damage, not absent, unknown. Fix the access on
the host and run `verify_caches` again; a re-pull does not change it."* It does not over-fire on the recordless
`acmg` lane. One root is left, with two symptoms:

**1. The sentence overstates when part of the lane was read.** `chmod 000` on the damaged file alone leaves the
other file compared: `cannot_say: 1, **equal: 1**`, `lane_state: "unreadable"` — and the step still says *no
file in it was compared*. One was, and `equal: 1` is in the same answer. `lane_state` is upstream's word for
the lane; our sentence reads it as a statement about every file in it.

**2. Damage anywhere in the call deletes the sentence.** It is built in `_report`'s `else` arm, so any
`differs`/`missing` row sends the whole report down the `damaged` branch. Measured twice:

- **In one lane:** the undamaged file unreadable, the flipped one readable → `cannot_say: 1, differs: 1`,
  `lane_state: "unreadable"`, and a step that says only *"Files differ … the host's step:
  `… just-dna-enricher cache verify --repair --only dbsnp_history`"*. That repair runs over a lane one of whose
  files it cannot open, and `differs: 1` is a floor nothing calls a floor.
- **Across lanes:** a `cp -a` copy of `acmg_sf` made unreadable while `dbsnp_history` is merely damaged →
  `acmg` reads `lane_state: "unreadable"`, `cannot_say: 1`, and the step names `dbsnp_history`'s repair and
  nothing else. The word `unreadable` does not appear in it. A reader who acts on that step fixes the damaged
  lane and never learns the second one was not read.

`intact: false` is right in both and is not the finding: Kleene says one damaged file decides `false` whatever
else is unknown. It is the prose that reads the answer at half width.

## F321 — the fields the F318 fix did not take: a failed GWAS pass still reports 0 associations without an effect allele, and no units

**Found:** 2026-12-23 22:44-22:46Z, tester, plugin 0.48.57 (installed copy, own stdio server), the failing arm
provoked with `HTTPS_PROXY=http://127.0.0.1:9` so the Catalog is never reached ·
**Severity:** low (two fields, beside seven that now read null, on a report whose `success: false` is in the
same answer) · **Status:** resolved: fixed here, released in 0.48.58: associations_without_effect_allele and effect_units are null on a failed pass and on the offline no-op.
fields' types in `models.py`). Asset `assets/gwas_failed_pass_lists`, the 0.48.57 recheck.

F318 holds fixed: on a run that asked the Catalog nothing — the failure arm and the offline no-op alike —
`rows`, `covered`, `missing`, `unanswered`, `requests_made`, `requests_saved`, `p_value_underflows`,
`unparsed_effects` and `unusable` all read `null`. Two fields of the same report do not:

| field | failed run | offline no-op | completing run, same module |
|---|---|---|---|
| `associations_without_effect_allele` | `0` | `0` | `38` |
| `effect_units` | `[]` | `[]` | `['%', 'L', 'mmol/L', 'unit', 'z score', 'z-score']` |

Both are declared without `| None` (`int`, `list[str]`), so the failure arm's omission yields the default
rather than a silence — the same mechanism as F318's three lists. What they then say is an answer about
associations that were never fetched: *no association lacked an effect allele* and *no units were seen*, on a
run where none was read. The completing run (`study_facts=false`, two requests) is the control that makes them
readable, and it is on the same module.

The arm's own comment already states the rule it misses here: *"`0` would be a real answer… A counter that
nothing counted is not a counter that counted nothing."*

## F320 — the step written for a lane nobody could read names two causes, and neither of them is permissions

**Found:** 2026-12-23 22:10-22:20Z, tester, plugin 0.48.55 (installed copy, own stdio server), a `cp -a` copy of
the `dbsnp_history` lane with its own variable pointed at it ·
**Severity:** low (the answer carries every fact the step leaves out: `lane_state`, and the per-file reason
naming `Errno 13`) · **Status:** resolved: fixed here, released in 0.48.58: verify_caches opens its step with an unreadable lane and the host's repair; registry_caches counts a lane it could not read apart from those it holds.
half is `tools/proxy.py`'s `registry_caches` note). Asset `assets/cache_lane_states_0_42`, the 2026-12-23
section and `verify_caches_arms.json`.

With the copy's whole `data/` directory `chmod 000`, `verify_caches(lanes=["dbsnp_history"])` answers
`intact: null` — right — with `lane_state: "unreadable"`, `cannot_say: 2` and each file's reason naming
`[Errno 13] Permission denied`. The cause is on the wire. What is written for a reader is not:

- **The `next_step` for that state enumerates two readings and closes "Neither is damage."** Both are about a
  record that cannot be compared (the Hub publishes another release; a lane built here has no record), and the
  repair it offers is a re-pull, `provision_caches(dry_run=false, ...)`. A `cannot_say` that is a permission
  error has a third reading and the host's own repair: fix the mode, verify again. The step does open by
  routing the reader to `state`, `reason` and `cannot_say`, so nothing is hidden; it spends its sentences on
  the two readings that do not apply and tells the reader neither is damage, in the one state where the files
  were never looked at.
- **`registry_caches`' summary sentence has the same gap.** The row is exact — `local: null`, never false,
  with the `Errno 13` reason, and `local_count` 19 -> 18 against the readable control. The `note` beside it
  still reads *"This machine holds 18 of 20 lanes"* with no word that one of the two it does not hold is
  unknown rather than absent, and `unreachable` (held by neither) does not cover it.

Not the finding: `state: "checked"` where no file was compared. It reads that way for a recordless lane too
(`acmg`, one `cannot_say`, `equal: 0`), so the word means *upstream looked*, not *files were compared*, and
`intact: null` carries the verdict in both. Worth one sentence in the field's description, not a repair.

The control is in the same asset: with the directory readable and one byte flipped, the same call answers
`differs: 1` with *"The file digest differs."* and `intact: false`. So the permission state is not the tool
failing to see damage; it is the tool seeing nothing, saying so in fields the step does not read.

Not filed upstream: `lane_state`, the per-file reasons and the `cannot_say` counting are upstream's
`caches.verify_lanes` and `cache status`, and all three are right. The step and the note are ours.

## F317 — a `plan_only` run whose only pass failed is told to re-run it for real

**Found:** 2026-12-23 20:55-21:00Z, tester, plugin 0.48.54 (installed copy, own stdio server), polygon registry
0.42.0 · **Severity:** low (the outcome is in the report, one field away) · **Status:** resolved: fixed here, released in 0.48.57: a plan_only call whose expression pass is not planned says the plan was not made, with the instance's status and detail; test in test_routing.py.
(`tools/proxy.py`'s `remote_derive`). Asset `assets/remote_derive_plan_only`.

`plan_only=true` plans one pass and nothing else, and refuses when that pass is not asked for. When the plan comes
back `failed`, `next_step` is still the generic dry-run sentence: *"Nothing was written. Read `decisions`… Re-run
with `dry_run=false` when you have decided"* — a write run that on this instance fails the same way. The plan's
own outcome, the whole point of the call, is in `passes_report` and in no line of the step; the 14 names in
`not_produced` get a sentence, the one pass the caller asked about gets none.

The code says the same: `tools/proxy.py` appends a sentence to `next_step` for a `planned` pass (*"was planned,
not run… Drop `plan_only` to score the interval"*) and another for a status the client does not know (*"read it
as did not run"*). There is no arm for `failed`, so the one status this deployment can produce is the one the
step does not mention. `planned` itself was never observed here.

## F318 — a failed GWAS pass reports `covered`, `missing` and `unanswered` as empty lists, beside integers that correctly read null

**Found:** 2026-12-23 20:53-21:25Z, tester, plugin 0.48.54 (installed copy, own stdio server), live GWAS Catalog ·
**Severity:** medium (`unanswered` is the field this release added so an unchecked rsID is never read as an
absent one, and on the one run where nothing could be checked it says none went unchecked) · **Status:** resolved: fixed here, released in 0.48.57: the three lists are null on a failed pass and on the offline no-op, as the counters are; tests in test_passes.py.
ours (`tools/passes.py`'s `enrich_gwas_effects` failure arm, and the three list fields' types in `models.py`).
Asset `assets/gwas_failed_pass_lists`.

Two runs on the same two-rsID module (rs1421085, and rs2152382691 which the Catalog holds nothing for), differing
only in whether a study-facts call met the Catalog's rate limit:

| | run 1, 429 on a study's ancestries page | run 2, completed |
|---|---|---|
| `success` | `false` | `true` |
| `rows`, `requests_made`, `unparsed_effects` | `null`, `null`, `null` | `224`, `219`, `0` |
| `covered` / `missing` / `unanswered` | `[]` / `[]` / `[]` | `["rs1421085"]` / `["rs2152382691"]` / `[]` |

The integers are deliberate, and right: the failure arm omits them, under a comment saying *"`0` would be a real
answer… A counter that nothing counted is not a counter that counted nothing."* The same arm omits `covered`,
`missing` and `unanswered` too — but those are `list[str]`, not `list[str] | None`, so omitting them yields `[]`,
which is an answer rather than a silence. Run 2 is the control: the lists do fill on the same module when the
pass completes, so their emptiness in run 1 is not a fact about the module.

Two things this finding does **not** rest on. Whether a failed pass leaves a `gwas_effects.csv` behind is **not
measured**: a file did appear under run 1's directory, and its rows are stamped a minute before run 1 began, so
an earlier timed-out driver's orphaned server wrote it, not run 1. And run 1's 429 was probably self-inflicted —
two passes of mine were reading the Catalog at once.

Not the same as the timeout branch, which stays unmeasured: a 429 is not a page-read timeout, and nothing in our
surface sets the Catalog's timeout, so provoking one means hammering EBI.

## F191 — `lookup_variant` says `rsid_state: live` for an rsID dbSNP classifies unsupported, which 0.11's `enrich_module` writes as withdrawn

**Re-probed 2026-12-19 on 0.48.43: still reproduces** — `lookup_variant(rsid="rs2152382691")` answers `rsid_state: "live"` from a live dbSNP call, and the offline route says `null` instead, which is the honest shape.

**Found:** 2026-12-10, tester, plugin 0.48.29 (enricher 0.10.0) and `adopt-0.11` (6f939a5, enricher 0.11.0),
stdio · **Severity:** medium · **Status:** resolved: fixed here in 27744e29, released in 0.48.54 (2026-12-23). With the dbsnp_history lane absent, upstream writes live as RM515 decided and warns in rsid_warnings; enrich_module now carries those warnings into its answer online, where only the dry run read them. The lane-held case was gone already on 0.48.52 (just-dna 0.12.3).
Upstream's (enricher), filed as format S186
(2026-12-10), answered the same day as compiler RM515, which 0.12.3 carries.

**Rechecked on the installed 0.48.54, 2026-12-23 20:35-20:45Z, tester, own stdio server on the installed copy —
fixed, measured in the state that showed the old behaviour.** The lane-absent state is the one that failed on
0.48.52 this morning, so it is the one this recheck was run in: `JUST_DNA_DBSNP_HISTORY_CACHE` pointed at an empty
directory, `registry_caches(target="test")` confirming `dbsnp_history local: false` in the same server process (18
of 20 lanes held). `enrich_module(offline=false)` on a fresh copy of `assets/dbsnp_withdrawn_rsid` now answers with
the warning, in upstream's words and with upstream's repair line:

> 1 rsID(s) drew a currency warning that does not refuse (`rsid_warnings`; verification.json's rsid_currency record
> holds the same): rs2152382691 (live): dbSNP serves the rsID without a placement. It may be current but placed on
> no GRCh38 contig or unsupported. There is no readable dbsnp_history lane. Install it with
> `cache pull --only dbsnp_history`.

On 0.48.52, in that same state, the whole answer was silent: `stale_rsids` named only rs332 and no warning
mentioned rs2152382691 at all. `lookup_variant` is unchanged (`rsid_state: live`,
`rsid_warning_code: rsid_served_without_placement`), so the two surfaces now agree on the same evidence rather than
one of them saying nothing. The registry's dry run says it too, from the lane the instance holds: `registry_check`
on the polygon (0.42) put *"1 rsID(s) drew a currency warning that does not refuse: rs2152382691 (withdrawn): dbSNP
retracted rs2152382691 (fetched_at 2026-12-23, dbsnp_history_release dbsnp_157)"* in `non_blocking`. F315 is
untouched by this and stays open: the record's `detail` is still null here (its upstream fix is enricher 0.13.1,
not in our lock).

The description promises *"its loci, alleles, ClinVar calls and rsID currency"*. For rs2152382691 it answers
`rsid_state: "live"`, `rsid_current: null`, from a live dbSNP eutils call (`answer_usage`: Build250306, `live=1`).
dbSNP's own record (`variation/v0/refsnp/2152382691`, read the same day) holds it as `unsupported_snapshot_data`,
build 157. On 0.11 the same server's `enrich_module` writes it `rsid_status=withdrawn`, `authority=dbsnp`, and
validate and compile refuse the row (F190). So one install answers "live" to the lookup an agent uses to decide a
row and "withdrawn" at enrich; an agent that checked first is told the rsID is fine.

`rsid_state` is the enricher's `RsidStatus.state` from its currency leg, passed through by `routing.variant_fields`;
the 0.11 `dbsnp_history` lane that knows the classification is not consulted by `lookup.lookup_variant`. Ours to
carry nothing: a merge of the two answers here would be a second producer of upstream's value.

**Wider than the lookup: one row, online kept and compiled, offline refused** (upstream's S186 answer, reproduced
here 2026-12-10 on `adopt-0.11` 6f939a5, stdio). `enrich_module(offline=false)` on a copy of
`assets/dbsnp_withdrawn_rsid` answers `success: true` with no warning and writes rs2152382691 at `6:56464724 C>A`
with `authority=ensembl`, `rsid_status=live`, `source_release=ensembl_116`; `compile_module(strict=false)` then
stops only on the probe's missing `studies.csv`. Offline, the same row is written `withdrawn` and refused in both
modes (F190). So whether a module carrying this row compiles depends on the author's network flag, and the online
path is the default. Upstream's cause: eutils returns the id with empty `chrpos`/`spdi`, and `classify_rsid` reads
neither; RM515 proposes reading the empty placement.

**Reproduce:** `assets/lookup_route_divergence/` (`local_0.10.json`, `local_0.11.json`); the enrich half from
`assets/dbsnp_withdrawn_rsid` (its README, "Online").

**Recheck on 0.48.52, 2026-12-23 16:10-16:30Z: fixed where the `dbsnp_history` lane is held, alive without it.**
With the lane (this machine, host MCP), both halves close: `lookup_variant(rsid="rs2152382691")` answers
`rsid_state: "withdrawn"`, `rsid_warning_code: "rsid_retracted_but_placed"`, `rsid_source_release: "dbsnp_157"`,
`checked` naming `dbsnp_history`; `enrich_module` writes `rsid_status=withdrawn` online (`authority=ensembl`) and
offline (`authority=dbsnp`), both at `6:56464724 C>A`; and `compile_module` warns the same way in **both** modes,
the only error on each being the probe's missing `studies.csv`. So nothing there turns on the author's network
flag any more.

**Without the lane it survives, and the pass is now the quiet one.** A server of my own from the same installed
copy with `JUST_DNA_DBSNP_HISTORY_CACHE` at an empty directory — `registry_caches` confirms `dbsnp_history`
`local: false`, 18 lanes — on a third copy of `assets/dbsnp_withdrawn_rsid`:

- `lookup_variant` answers **`rsid_state: "live"`**, the value this finding is about, but no longer silently: it
  warns *"dbSNP serves the rsID without a placement. It may be current but placed on no GRCh38 contig or
  unsupported. There is no readable dbsnp_history lane. Install it with `cache pull --only dbsnp_history`"*,
  `rsid_warning_code: "rsid_served_without_placement"`. The state is still `live` where the tool has just said it
  cannot tell, and `null` is the shape that reading has on the registry route.
- `enrich_module(offline=false)` writes **`rsid_status=live`** into `resolution.csv` and says nothing at all: no
  warning about the rsID, no mention of the missing lane, `stale_rsids` naming only the rs332 control.
- `compile_module(strict=false)` then ships the row with no `rsid_retracted_but_placed` and no mention of it.

A machine that holds every lane is not the state an author starts in, so what a fresh install meets is the old
behaviour with one warning added at the lookup and none at the pass. **Recorded, not filed separately:** with the
lane, 0.11's refusal of such a row is now a warning in both compile modes, so a module carrying a retracted rsID
compiles today where it did not in December.

**The liaison's question answered, 2026-12-23 18:30Z** (654405458: does the run's `verification.json` carry the
`rsid_currency` record, and does `compile_module` surface it?). **Both yes, and neither helps.** The lane-absent
run's record reads `subjects: 2, findings: 2, source: "dbsnp"` — and **`detail: null`**, so it names no rsID and no
reason. The record is identical, field for field, to the lane-*held* run's, so nothing in it tells the two states
apart. `compile_module` does surface it, as *"verification.json records 2 finding(s) across 1 check(s):
rsid_currency (2 of 2) … Read the record's `detail` for which rows"* — the same line in both runs, pointing at the
empty field, which is **F315**. So in the lane-absent run that count is the whole of what a compile says about a
retracted rsID, where the lane-held run also says *"dbSNP retracted rs2152382691"* by name. The one state-bearing
trace either way is `resolution.csv`'s `rsid_status`.

Nothing here contradicts the compiler's S254 answer: upstream warns three ways, and the two that carry the identity
(the log line, `EnrichmentResult.rsid_warnings`) do not reach the author through `enrich_module`, which is ours.

## F215 — a second `enrich_facts` run declares ClinGen again, at a second licence layer

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** moved 2026-12-23 by the lead, fixed upstream (just-dna 0.12, in our lock as 0.12.3; liaison cbd16a51): rechecked by the tester on 0.48.52 (just-dna 0.12.3), 2026-12-23 16:13-16:18Z. Was open; upstream's (`just_dna_enricher.gene_metrics`, `record_table_sources(table_datasets(out, …),
"gene_metrics", …)`, to the liaison). Asset `assets/enrich_facts_rerun_hfe`.

On a copy of the HFE reference, the first `enrich_facts` wrote one ClinGen licence row, layer `annotation` (the dosage
pass's own). A second run with nothing changed left both sidecars byte-identical and added a second, layer
`gene_metrics`, same dataset. The gnomAD gene_metrics pass records a row for every source in the rows it rewrites,
and on the second run those include the ClinGen rows the dosage pass merged in. `clingen.py` guards this exact case
for itself (*"`covered` rather than `out` is the predicate because `out` carries the rows a previous run merged
in"*); the sibling pass does not. The published `licensing.csv` then depends on how many times the tool ran.

**Recheck on 0.48.52, 2026-12-23 16:13-16:18Z, installed copy, host MCP: fixed.** A fresh copy of the HFE
reference (`data/interim/r89_f215`), two `enrich_facts` runs on the defaults with nothing changed between them.
`sources.csv` ends with **one** ClinGen row, layer `annotation` — the second at layer `gene_metrics` is not
written, though the second run still reports ClinGen among `sources.gene_metrics`. `gnomad,gene_metrics` is written too, but it was
there after the first run, so it discriminates nothing. **The control that does** (`data/interim/r89_f215b`): a
fresh copy, `enrich_facts(passes=["dosage"])` first, then `passes=["gene_metrics"]` alone, so the pass rewrites a
table already carrying ClinGen's rows. It wrote `gnomad,gene_metrics` in that run and no `clingen,gene_metrics`,
though it still reported `sources.gene_metrics: ["clingen", "gnomad"]`. F220 is untouched by this: both runs read
`clingen_dosage_23 Dec,2026`, so the date line never moved.

## F258 — a typo in one `variants.csv` cell makes the validator tell you to delete that variant's `resolution.csv` row

**Found:** 2026-12-15 18:33-18:36Z, tester, plugin 0.48.38 (compiler 0.11.0), unattended · **Severity:** low (the real error is reported first, by line) · **Status:** moved 2026-12-23 by the lead, fixed upstream (just-dna 0.12, in our lock as 0.12.3; liaison cbd16a51): rechecked by the tester on 0.48.52 (just-dna 0.12.3), 2026-12-23 16:12-16:16Z. Was open; upstream's (`compiler/fact_checks.py`, the `derived_row_orphan` arm over `resolution.csv`), filed as S209 by the liaison, 2026-12-15. Asset `assets/publish_review_pass_refused`, spec `r69_rv_invalid`.

With `state` set to `harmful` on rs776994377's only row, `validate_module` reports the bad cell, drops the row, and then warns *"resolution.csv places 1 identity(ies) no table in this module names: ['rs776994377']. Delete those rows"*. The variant is in `variants.csv`; its row only failed to load. Three more warnings follow from the same dropped row (`clinical_assertions.csv`, `gwas_effects.csv`, `studies.csv`), but this is the one that instructs a deletion, and a `source=manual` placement deleted on its word is not re-derived. The check already withholds itself when a locus table *"loaded no row"*, for this reason; a table that loaded some of its rows is not covered.

**Recheck on 0.48.52, 2026-12-23 16:12-16:16Z, installed copy, host MCP: fixed.** The same
`data/interim/r69_rv_invalid`, byte-identical since 2026-12-15 (both mtimes unchanged) and still placing
rs776994377 in `resolution.csv`, now gets the bad cell and nothing else from `validate_module(strict=false)`: no
orphan warning, and `warnings_summary` carries no `derived_row_orphan`. Two controls say the check is alive rather
than gone — with the row *removed* instead of invalid, the `clinical_assertions.csv` and `gwas_effects.csv` arms
fire, and with the identity stripped from every table but `resolution.csv` its own arm fires, once. Its remedy
moved too: *"The next `enrich` that writes the table keeps a `source=manual` row and drops the others, naming
both. Delete a `manual` one yourself if its variant is gone for good"*, in place of "Delete those rows".

## F314 — a dismissal always reads "a headless host does so at once", including the 35-minute one F310 was filed about

**Found:** 2026-12-23 05:28-05:32Z, tester, plugin 0.48.52, installed copy, headless host · **Severity:** low (`waited_s` is in the same answer and contradicts it) · **Status:** fixed 2026-12-23 by the lead: the sentence names both causes and the measured wait, never one cause (red on HEAD in test_how_long_the_question_stood_is_said) Asset `assets/record_decision_cancel_wording`.

Found while measuring F310's fix. `record_decision(basis="author")` under `claude -p`, which
answers at once with nobody there (F166), returned

```json
{"approved":null,"waited_s":0.144,
 "note":"... The question was dismissed (a headless host does so at once), so it is kept as
         stated, `approved: null` ..."}
```

**`waited_s: 0.144` is the good news and closes F310's open half**: the stamp came back, so Claude
Code does echo `request_state`, and the fix works on the real host rather than only in the suite,
which echoes the stamp itself.

The parenthetical is the defect. In `tools/authoring.py` the cancel arm appends a **fixed string**
and reads no `waited_s`:

```python
elif action == "cancel":
    note += (" The question was dismissed (a headless host does so at once), so it is kept as "
             "stated, `approved: null`: record only wording they approved in the chat.")
```

The arm is chosen by `action == "cancel"` alone. The dismissal that took **35m 23s** in an attended
pane on 2026-12-22 (F310, `assets/record_decision_approval_blocks`) reached this same arm, so under
0.48.52 it would be reported as something a headless host did at once. The comment directly above
says *"`waited_s` tells the two apart"* — the pair does tell them apart; the prose picks one and
states it.

The wording this replaced covered both and was not false: *"The question was dismissed, or nobody
was there to answer it."*

Not filed as a repair because the shape of the fix is a choice: branch the sentence on `waited_s`
(and pick the boundary), go back to naming both causes, or drop the parenthetical and let the field
speak. Severity stays low either way, because the number that contradicts the sentence is beside it.

**Recheck on 0.48.53, 2026-12-23 16:49Z, installed copy, `claude -p`: holds fixed.** The same call on the real
headless host:

```json
{"approved":null,"waited_s":0.452,
 "note":"... The question was dismissed after 0.452 s: a person closing it and a host with nobody there both
         answer so. It is kept as stated, `approved: null` ..."}
```

Both causes named, the measured wait stated, no boundary drawn between them. `waited_s` is non-null a second time,
on a second release, so the host echo F310 turned on is not a one-off.

## F313 — `list_supplementary` called every Elsevier paper `not_determinable`, and Elsevier's files were two requests away

**Found:** 2026-12-23, just-dna-curation's curator (a direct message to the lead), on real authoring · **Severity:** medium (Elsevier, Cell Press and The Lancet carry much of the GWAS literature; the tables read as unreachable) · **Status:** fixed here, unreleased: `supplementary._elsevier_inventory` and `_probe_elsevier`, the PII from `research._elsevier_pii`.

The tool answered a `10.1016` DOI with *"No ESM URL pattern is known for DOI prefix 10.1016"*. The curator's route: Crossref's `message.alternative-id` names the PII (`S2666379122003317`), and the files sit at `https://ars.els-cdn.com/content/image/1-s2.0-<PII>-mmc<N>.<ext>`, 404 with a short XML body for an absent key. It served Nethander 2022's hip fracture supplement, which the article page, the literature tools, a headless browser and Europe PMC had all failed on, and Wendt 2023's sex-stratified neuroticism tables, which a corpus note had recorded as unreachable. Re-checked by the lead on 2026-12-23 through the fixed tool: it lists `mmc1.pdf` (976 kB), `mmc2.xlsx` and `mmc3.pdf`.

Two more notes in the same message, not ours to act on: Europe PMC's `supplementaryFiles` route serves archives slowly, and a 90-second client timeout truncated one into a file that still looked valid (that was the curator's own fetch; no tool of ours uses the route). Springer's `static-content.springer.com` host was already our Springer rung.

## F298 — `compile_module` now names the whole toolchain to its caller, and still writes an artifact that says nobody compiled it

**Found:** 2026-12-21 16:00-16:01Z, tester, plugin 0.48.46, installed copy, host MCP · **Severity:** low (the author is told; the consumer who downloads the artifact is not) · **Status:** fixed here, unreleased until 0.48.52: `compile_pinned` passes `compiled_by="just-module-creator <release>"`, which can never equal `marketplace-server`, is outside `artifact.digest` and outside the release records' comparison. · Asset `assets/compile_built_with`.

The new field does what it says to the caller. A strict compile of `data/interim/r82_quote` (a copy of `assets/fto_bmi` carrying the written `provenance_quote`) at 16:00:10Z answers

```
"built_with": {"just-module-creator": "0.48.46", "just-dna-format": "0.12.1",
               "just-dna-compiler": "0.12.0", "just-dna-enricher": "0.12.0"}
```

and its description reads *"The plugin and just-dna releases (format, compiler, enricher) this server compiled with … `toolchain` names only polars and python; this names the rest."*

The artifact it wrote in the same call does not carry any of it. `manifest.json`'s `compilation` block has `compiler_version: "just-dna-compiler 0.12.0"`, `toolchain: {"polars": "1.44.2", "python": "3.14.8"}` — and **`compiled_by: null`**. The string `built_with` appears nowhere in the manifest.

That is the half of [#12](https://github.com/dna-seq/just-module-creator/issues/12) a consumer meets: its own complaint was that *"a consumer whose own environment had moved to a newer just-dna saw nothing saying its artifact was written by the plugin's older one, nor which cached plugin copy served the session"*, and a consumer reads the manifest, not this session's tool result.

Upstream already has the slot and we pass nothing into it: `just_dna_compiler.compile_module(..., compiled_by=…)` is *"Provenance tag for the manifest (e.g. marketplace-server)"*, and `_shared.compile_pinned` calls upstream with `resolve_with_ensembl`, `ensembl_cache` and `strict` only. Nothing in the plugin reads or writes `compiled_by`.

What to write there is a decision, not an obvious fill, which is why this is reported rather than patched: the compiler's own verify can *"Demand compile_success and compiled_by=marketplace-server"* for a server-built artifact (`just_dna_compiler/cli.py:260`), so a local tag has to be one that cannot be mistaken for the registry's.

## F290 — `write_provenance_quote` says the quote could only be checked against the abstract, in the same answer that checked it against the fulltext

**Found:** 2026-12-21 00:04-00:06Z, tester, plugin 0.48.45, installed copy, host MCP · **Severity:** low (the write is correct; the reader is told the check was weaker than it was) · **Status:** our half fixed here, unreleased until 0.48.52: when the check read more than the abstract, upstream's open-access note is replaced by one line of ours naming the text checked; an abstract-only check keeps it. The upstream half (the sentence states the caller's options as a finding) is the liaison's to file. · Asset `assets/quote_write_checked`.

Writing a located passage into `assets/fto_bmi`'s one row (PMID 26287746, rs1421085) returns `text_source: "pmc_bioc"`, `verbatim: true` and `rows_written: 1`, and beside it this finding, carried from upstream's citation lookup: *"not open access: a quote can only be checked against the abstract, where a miss is not a verdict"*. The passage was checked against the whole article.

Europe PMC marks the paper not open access and has no fulltext for it; our fetch falls through to PMC's BioC copy, which is why `text_source` is `pmc_bioc`. Upstream emits the sentence whenever `open_access is False` and an abstract exists (`just_dna_enricher/lookup.py`), with no knowledge of what the caller then retrieved — true where it is written, false where we carry it.

Both halves are small. Ours: the note belongs with the retrieval that justified it, so an answer whose `text_source` is not `abstract` either drops it or says what it really means (Europe PMC does not list this paper as open access; the check used PMC's copy). Upstream's: the sentence states the caller's options rather than its own finding.

The refusals themselves hold, and the write is clean: a paraphrase one word off is refused, the article's own title is refused although verbatim, a key the module does not carry is refused before any request, `quote=null` clears offline and keeps `curator`, and the published log line carries a hash and a length, no path and no paste.

## F297 — `rsid_live_asked: true` on an answer whose own usage line says the dbSNP batch was replayed, not asked

**Found:** 2026-12-21 15:54-15:58Z, tester, plugin 0.48.46, installed copy, host MCP · **Severity:** low (the truth is in `answer_usage`, in the same answer) · **Status:** our half fixed here, unreleased until 0.48.52: the description says true does not mean a request went out and points at `answer_usage` (`live=0`). The upstream half (a store replay is not a live ask) is the liaison's to file. · Asset `assets/region_rows_and_rsid_currency`.

The field, new in 0.48.46: *"Whether `rsid_state` came from a live dbSNP batch: true a completed one, false the batch failed and the dbSNP history lane answered instead (an outage), null no live batch was asked (an offline lookup). The same state from opposite histories."*

Two `lookup_variant` calls four minutes apart, both `rsid_live_asked: true`:

| rsID | `rsid_live_asked` | that answer's own `answer_usage` |
|---|---|---|
| rs1800562 (HFE C282Y) | true | `Answer store … db=snp release=Build250306-1408.1 stored=1 live=0` |
| rs1061170 (CFH Y402H) | true | `Answer store … db=snp release=Build250306-1408.1 stored=0 live=1` |

The first spent no request: the answer store replayed a stored `esummary` under a pinned release, so nothing was asked of dbSNP, and the flag that exists to say whether it was reads the same as for the call that did ask. Upstream sets it from `batch.failure is None` (`just_dna_enricher/identifiers.py:882`) and its own docstring names one such case — *"A completed batch sets `live_asked=True` even when history supplies the verdict"* — while the store's replay is a third case neither text names.

The value's job is attribution, which this layer's rule puts above convenience: a routed answer may not hide who answered it. Ours: say what `true` means (a batch that completed, which the answer store may have served without egress) and point at `answer_usage` for whether anything was spent. Upstream's: a replay is not a live ask, and the two deserve different values.

## F296 — `lookup_variant` documents an `rsid_state` value it never returns

**Found:** 2026-12-21 15:54-15:58Z, tester, plugin 0.48.46, installed copy, host MCP · **Severity:** low (an author switching on the documented word matches nothing) · **Status:** fixed here in 29ab256 (RM174; unreleased until 0.48.52): the description uses upstream's own words (live, merged, withdrawn, absent), and `test_rsid_state_names_the_states_upstream_declares_and_live_asked_points_at_the_ledger` holds it to the comment on upstream's `RsidStatus.state`. The value's own defect (F191) is upstream's. · Asset `assets/region_rows_and_rsid_currency`.

The field: *"current | merged | withdrawn | absent — or null if unchecked."* Both real calls answered `rsid_state: "live"`, for rs1800562 and rs1061170.

`live` is upstream's word (`just_dna_enricher/identifiers.py:174`, `state: str  # live | merged | absent | withdrawn`), passed through untouched (`routing.py:468`, `getattr(status, "state", None)`), and the registry client switches on it too (`just_dna_registry/client_cli.py:1314`, `report.rsid_state != "live"`). Nothing anywhere maps `live` to `current`, so the one state an author meets on a healthy rsID is the one the description does not list, and the word it does list is returned by nothing.

The line dates from the server's first commit (`a6dd6d9`, 2026-08-11), so it has never matched. It is also a vocabulary written into a description by hand, which is what §2 asks us to generate or guard rather than keep. `F191` is the other defect on this field and is upstream's: the value `live` itself is wrong for an rsID dbSNP classifies unsupported. Naming the word correctly does not settle that, and settling that does not name the word.

## F311 — `provision_lanes` and `provision_mb` are described as what it would cost *here*, and come from an answer that cannot know

**Found:** 2026-12-22 05:15-05:30Z, tester, plugin 0.48.51, installed copy, stdio · **Severity:** medium (an author sizing a laptop seat reads `0` for a 15 GB pull) · **Status:** fixed here (lead, unreleased): both descriptions now say the figures are the instance's own cost and point at `provision_caches` for this machine. Not upstream's: the registry's model says "on this box" (its own), and `services/enrich.py` computes it from the instance's lanes. Rejected: filling them locally (two producers under one name) and renaming them. Asset `assets/registry_caches_provision_cost`.

`CacheLaneRow.provision_lanes` is documented as *"The lanes provisioning this one would pull here,
itself included"* and `provision_mb` as *"What provisioning it would cost here, in MB … Null when
not stated, which is not free."* Both are filled straight from the registry's per-lane answer
(`tools/proxy.py`: `getattr(far, "provision_lanes", None) or []`, `getattr(far, "provision_mb",
None)`), and `registry_caches` costs one **anonymous** request — the instance is never told what
this machine holds.

Measured on two machine states, the same installed 0.48.51, one call each:

| lane | this machine (19 of 20 lanes) | `JUST_DNA_PIPELINES_CACHE_DIR` at an empty dir (0 of 20) |
|---|---|---|
| `ensembl` | `local: true`, `approx_mb: 15000`, `provision_lanes: []`, `provision_mb: 0` | `local: false`, `approx_mb: 15000`, `provision_lanes: []`, **`provision_mb: 0`** |
| `ensembl_rsid_index` | `local: false`, `provision_lanes: ["ensembl_rsid_index"]`, `provision_mb: 6100` | `local: false`, `provision_lanes: ["ensembl_rsid_index"]`, `provision_mb: 6100` |

**The pair does not move with what this machine holds** — which is the whole of what "here" would
mean. On the emptied machine `local_count` falls to 0 and `unreachable` correctly grows to
`["ensembl_rsid_index", "ipd_imgt_hla"]`, so the rest of the row *is* local-aware; these two fields
are not.

The cost lands on the author the tool is for. A laptop seat with no lanes reads `provision_mb: 0`
for `ensembl` beside `approx_mb: 15000`, and `0` is not the documented "not stated" — the model
says that case is `null`, *"which is not free"*. So a number that cannot be about this machine is
read as a free pull of 15 GB.

Our half is the description: it promises a local reading of a field we pass through. The upstream
half is whether the registry means something else by it (a lane it will not serve, so provisioning
is the author's only route) — in which case the name and our wording are both wrong rather than the
value.

## F310 — an input-required question has no bound: `record_decision` held the session 35m 23s, across its own server being killed, and reported it as "dismissed, or nobody was there"

**Found:** 2026-12-22 04:26:46-05:02:09Z, tester, plugin 0.48.49, installed copy, Claude Code 2.1.354, host MCP, unattended seat · **Severity:** high for an unattended caller (the session stops until a human reaches the pane) · **Status:** fixed here (lead, unreleased): the description, the `approved` field and module-check's guide say the question holds the call with no server-side bound; `waited_s` says how long it stood. **The filed root cause is withdrawn**: the liaison measured `on_modern_wire` reading true under Claude Code 2.1.354 on the slow-start path (7f63e75), so the 35 min was F172's input-required path with the HOST holding the question, and consequence 2 (`session_state_persists`) rested on that cause and does not hold. Not deliverable here: a bound (the host holds it). Not asking when nobody is there is RM32 decision 4's, the person's. Asset `assets/record_decision_approval_blocks`.

One `record_decision(basis="author")` call, made to run the round trip the liaison asked for
(653705590), returned `approved: null` through the `action == "cancel"` arm. The host's own MCP log
— `~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`,
which logs every call, its duration, the elicitation, and the wire each connection negotiated — is
the only witness to what it cost:

```
04:26:46.091Z  Calling MCP tool: record_decision
04:26:46.145Z  Received elicitation request: mode=form fields=["value"]
               ... "still running (Ns elapsed)" every 30 s ...
04:50:05.052Z  Sending SIGINT to MCP server process      <- the 0.48.50 reload
04:50:05.152Z  SIGINT failed, sending SIGTERM
04:50:05.553Z  SIGTERM failed, sending SIGKILL
04:50:11.802Z  Successfully connected (transport: stdio) in 6748ms
05:02:09.445Z  Elicitation response: action=cancel mode=form fields=[]
05:02:09.710Z  Tool 'record_decision' completed successfully in 35m 23s
```

It ended because the lead found the pane and pressed Esc (653770355).

**The designed path ran; nothing in the server was blocked.** `on_modern_wire(ctx)` read **true**,
the tool returned an `InputRequiredResult` promptly, and the host held the question open. Three
things show it, and the third is the plain one:

1. The liaison reproduced this log's own negotiation line with a slow-starting stdio server and
   measured `request_context.protocol_version == "2026-07-28"` and fastmcp's `_is_modern_protocol()`
   **true** inside a tool on that path — so the field is populated, not left unset.
2. Claude Code logs an input-required round trip as **one** call: `Calling` → elicitation → one
   `completed`, with no second `Calling` line. An absent second line proves nothing.
3. **The server process was SIGKILLed at 04:50:05 and the call still completed successfully at
   05:02:09.** A tool blocked inside `ctx.elicit` dies with its process. The wait was the host's,
   and the answer reached a different process than the one that asked — harmless only because
   `record_decision` writes nothing and its own comment says *"Safe to run twice: this tool writes
   nothing."*

So the defect is neither the wire nor a missing fallback: `on_modern_wire` is right, and
`auth.session_state_persists`' token refusal does fire on these connections. What is ours:

1. **Nothing bounds an input-required question, and nothing in the server can.** Once the tool
   returns the request the wait belongs to the host and runs until a human acts. An unattended seat
   stops there. The seats base forbids a seat the client's question dialog for this exact reason —
   `AskUserQuestion` is hooked off for a seat, and an input-required result from our own server
   reaches the same pane by another road.
2. **The description does not warn.** *"An `author` decision is shown to the person to approve first
   ... a host that cannot ask leaves `approved: null`"* reads as a fast fallback. A tool whose
   answer may be a human's, half an hour later, should say so where the agent chooses it.
3. **F166's `cancel` arm covers two opposite cases under one wording.** Its comment names `claude -p`
   answering *"in about a millisecond, with nobody there"*; a 35-minute dismissal lands in the same
   `approved: null`. The server cannot tell them apart — it was not even running for part of the
   wait — so a caller deciding whether to retry has nothing to go on.

Not filed as a repair because the choice is a decision: refuse to ask when the caller cannot wait
(the agent knows whether it is attended; the server does not), or keep asking and say in the
description that the answer may be a human's and may take as long as one. The `accept` half (a reply
carrying `content.value is True`) stays untested — it needs the person at the pane, and re-firing
unattended would stop the session again.

**Two earlier readings were published and are withdrawn**: that the call blocked inside `ctx.elicit`,
and that `on_modern_wire` read false on a modern connection because a rejected `initialize` left
`protocol_version` unset. Both rested on "one call, one completion, no second call", which is not
what that log line means. The liaison's reproduction (653776338) refuted them; point 3 above is the
check from this session's own log.

## F309 — a dry run that would write nothing still ends "Re-run with dry_run=false to apply"

**Found:** 2026-12-22 04:05-04:25Z, tester, plugin 0.48.49, installed copy, host MCP · **Severity:** low (the counts in the same answer contradict it) · **Status:** resolved 2026-12-22 (lead): the empty answer precedes the preview one in `draft_from_supplement` and in the shared draft answer, and says applying writes nothing Asset `assets/supplement_two_level_header`.

`draft_from_supplement(dry_run=true)` on the Zulu/AADM T2D supplement (asset: Chen J et al. 2019,
PMID 31049640, ESM Table 3 saved from row 3) read 40 rows — 37 loci and three footnote lines — and
found none of them addable:

```
40 rows read; 0 terms would be added
forward 0 (including 0 no_witness), flipped 0, stubbed 0, refused 40, zero dropped 0
next_step: "Preview only, nothing written. Re-run with dry_run=false to apply."
```

The preview invites the apply that its own counts say will write nothing. The honest sentence is
already written, one arm down:

```python
elif dry_run:
    next_step = ("Preview only, nothing written" + (f"; {stubbed} term(s) would be stubs to decide" if stubbed else "") + ". Re-run with dry_run=false to apply.")
elif not result.added:
    next_step = ("Nothing was drafted. `source_findings` says how many rows were read and why "
                 "none was written; `withheld` counts them by reason.")
```

`elif dry_run` precedes `elif not result.added`, so the second arm is reachable only on an applied
run — after the author has spent the call the preview existed to save. Unchanged in 0.48.50; the
build-mismatch case is not affected, because `_build_mismatch_next_step` branches above both and
0.48.49 already gave it a dry-run wording of its own (RM169).

This is a wording order, not a behaviour: nothing was written, and `withheld` and `source_findings`
both say why.

## F308 — a two-level header has no row to save from, and nothing can name the columns the save left blank

**Found:** 2026-12-22 04:05-04:25Z, tester, plugin 0.48.49, installed copy, host MCP · **Severity:** medium (the shape is ordinary in GWAS supplements, and the only route out is an edit outside the tool) · **Status:** resolved 2026-12-22 (lead): `read_supplementary(save_header_rows=)` names each column by its header cells top to bottom, and `saved_blank_headers` lists any column saved unnamed; run live on Chen 2019's ESM Table 3, the drafter's preview went from 0 of 40 to 36 of 37 terms. The `--column` wording is upstream's RM627 Asset `assets/supplement_two_level_header`.

Deliberately measured on a second paper: RM167 and `save_estimate_column` were built against Bell
2021, so measuring there again would measure the tool against the case it was shaped on. Chen J et
al. 2019, *Genome-wide association study of type 2 diabetes in Africa*, Diabetologia, PMID
31049640, doi:10.1007/s00125-019-4880-7 (identity read back from `lookup_citation`). Its ESM Table
3 reports the same three statistics once per cohort, so its header is two rows deep and neither
row names the whole table:

```
save_from_row=2 → SNP,Chr.,"Position (bp, build 37)",Alleles^a,,Locus/nearest gene(s),Zulu GWAS,,,AADM GWAS,,,Meta-analysis,,,,
save_from_row=3 → ,,,Risk,Other,,Risk allele frequency,p-value,OR (95% CI),Risk allele frequency #2,p-value #2,OR (95% CI) #2,…
```

Row 2 names the keys and blanks every statistic; row 3 names the statistics and blanks SNP, Chr.
and Position. `read_supplementary` saves one row as the header, so one half is always unnamed.

**The save reports every rename and no blank.** On the row-3 save, `saved_renamed_headers` lists
all five numbered duplicates (`p-value #2`, `OR (95% CI) #3`, …) and `saved_estimates_split: 37`
says the interval split worked; nothing in the answer says that five of the 20 written fields
(columns 0, 1, 2, 5 and 16 — SNP, Chr., Position, Locus/nearest gene(s) and one padding column)
carry no name at all. `supplementary._distinct_headers` knows it — its docstring reads *"Blank
names are left blank; nothing binds them"* — and keeps it to itself.

**Neither argument reaches the gap.** `columns` binds `FIELD=HEADER`, and a blank header has no
name for the right-hand side: `columns=["rsid="]` is refused, *"expected one --column FIELD=HEADER
per field, got 'rsid='"* (re-confirmed on 0.48.49; that is upstream's CLI flag name reaching an MCP
caller, and the same empty-binding shape upstream sized as RM627 for F303). `ignore_columns` drops
a column and never renames one.

What the author gets is a full-table refusal:

```
40 rows read; 0 terms would be added … refused 40
missing locus: 37 (line 2 '', line 3 '', line 4 '', line 5 '', line 6 '' and 32 more)
empty effect_allele: 3 (line 39, line 40, line 41)
columns dropped: 13 (, Risk allele frequency, p-value, OR (95% CI), …)
```

The 37 are every locus the table has; the 3 are its footnote lines, refused by name rather than
invented into terms (the Cho 2024 nit, repaired with `save_to_row`). So no real row survives, and
the drafter is right per row — with no rsID column bound there is no locus. The gap is one level
up: the only way to a readable table is a hand edit outside the tool, which is the shape F303's
`ignore_columns` repair removed for the single-level case. Unchanged in 0.48.50
(`supplementary.py` does not differ between 0.48.49 and 0.48.50).

Not filed as a repair because what the repair should be is a decision: a second header row to
merge down (`save_header_rows=[2, 3]`, joining `Zulu GWAS` + `p-value`), a `save_rename_columns`
by position, or binding by position in `columns`. Each changes a different surface.

## F303 — `columns` can rebind a header to a field but cannot stop a field being read

**Found:** 2026-12-21 21:10Z, tester, plugin 0.48.47, installed copy, host MCP · **Severity:** low (the escape is editing the file) · **Status:** resolved here 2026-12-21 (lead): `draft_from_supplement(ignore_columns=)` reads a copy without the named headers; Cho 2024 by rsID alone drafts 179 forward with no hand edit. Upstream's half (a way to unbind a field in `--column`) goes to the liaison. Asset `assets/supplement_strand_and_build`.

`draft_from_supplement`'s `columns` is documented as *"`columns` binds the rest as `FIELD=HEADER`"*, and that is all it does. A header matching a field's alias list is selected whether or not the author wants that field read: upstream's `prs_supplement_draft._columns` loops the seven fields and takes `aliases` for any the author did not name, and the override parser refuses an empty value (`expected one --column FIELD=HEADER per field`). There is no `start=` that means *do not read a start*.

In the F302 probe that is what forced an edit outside the tool: the sheet's `Position` column matches the `start` alias (`chr_position`, `pos`, `position`, `bp`) on its own, so the rsID-only route — the one `lookup_old_assembly` recommends, and the one that produced a usable draft — needed the saved CSV cut down to four columns by hand before the drafter would take it.

The author-side fix would land upstream (the parser is the enricher's); ours is that the description says what `columns` binds and not that an auto-matched header cannot be dropped.

## F302 — `draft_from_supplement` reports one build mismatch as 267 separate decisions

**Found:** 2026-12-21 21:00-21:25Z, tester, plugin 0.48.47, installed copy, host MCP · **Severity:** medium (the author is handed 267 decisions where one fact settles all of them) · **Status:** resolved 2026-12-21 (lead): a mostly-mismatched table is named once as a likely build in `source_findings` and `next_step`, with `lookup_old_assembly` and both repairs; run live on Cho 2024 (267 of 270 named in one sentence). Asset `assets/supplement_strand_and_build`.

The probe is the first real supplement to reach the drafter since F295 was fixed: Cho 2024, *Large-scale cross-ancestry genome-wide meta-analysis of serum urate* (PMID 38658550, PMC11043400), Supplementary Data 3 — 270 European lead loci with `SNP`, `Chromosome`, `Position`, `Effect allele`, `Reference allele`, `Effect` — saved to CSV by `read_supplementary(path=…, sheet="ST3", save_from_row=1)`.

Drafted with every column bound, the answer is

```
270 rows read; 269 terms would be added
forward 2 (including 0 no_witness), flipped 0, stubbed 267, refused 1, zero dropped 0
prs_supplement_locus_mismatch: 267 (rs56863140, rs2480712, rs10754894, rs36086195, rs113565903 and 262 more) (stub)
```

with `next_step: "Preview only, nothing written; 267 term(s) would be stubs to decide."`

The 267 are one fact, not 267: **the supplement is on GRCh37 and the module declares GRCh38.** Our own surface says so in one call —

```
lookup_old_assembly(chrom="22", start=44324730, ref="C", alts="T")
→ outcome "recovered", rsids ["rs738408"],
  "GRCh37 22:44324730 is rs738408 — author that rs-number instead of the coordinate"
```

— which is the supplement's own row for rs738408 (Ensembl places it at 22:43928850 on GRCh38). The two rows that did *not* mismatch, rs62107261 at 2:422144 and rs553653 at 9:4114353, sit where the two builds agree.

Nothing in the drafter's answer raises the possibility or names the tool. The stub reason is upstream's and correct per row; what is ours is the sentence that reads 267 of 270 rows mismatching as a table-level signal rather than a pile of per-row decisions. An author who takes `next_step` at its word opens 267 stubs by hand.

Either repair is the author's choice, and neither is offered:

- strip the coordinates and let the rsID place each row — the same table by rsID alone drafts 179 forward, 1 flipped, 31 palindromic stubs, 58 strand-ambiguous stubs, nothing refused;
- declare the module GRCh37, which upstream turns into *every* term a `prs_supplement_strand_not_asked` stub: `prs_supplement_draft.py:479` asks Ensembl for sites only when `spec_genome_build(spec_dir) == "GRCh38"`.

What held in the same probe, and had never been exercised: the strand check writes the complement as the counted allele and keeps the coefficient (rs10910845, published `A`/`C`, Ensembl `T`/`G` at 1:145711946, written `effect_allele=T`, `coefficient=0.0552`); a stub is `effect_allele=<<REPLACE>>` with its coefficient kept, so nothing is guessed; the 31 palindromic stubs are exactly the 31 A/T or C/G pairs in the input; the 58 `strand_ambiguous` are sites whose Ensembl alleles carry both the pair and its complement. `withheld` summed to upstream's refused plus dropped in both runs (1 = 1 + 0, 0 = 0 + 0), so the guard at `tools/passes.py:2730` stayed quiet; the zero-coefficient half of that sum is still unexercised, because no real supplement has published one.

## F295 — `draft_from_supplement` names `fetch_supplementary` as what saves its input, and cannot read what `fetch_supplementary` saves

**Found:** 2026-12-21 15:43-15:52Z, tester, plugin 0.48.46, installed copy, host MCP · **Severity:** medium (the eighth drafter cannot be reached from the retrieval ladder that is supposed to feed it, for a paper that publishes its table as a workbook) · **Status:** resolved 2026-12-21 (lead): `draft_from_supplement` refuses a workbook by its bytes and names the step; `read_supplementary(save_from_row=)` writes a sheet range as the CSV it reads; run live on Bell 2021's Supplementary Data 2 (86 rows read). Upstream's half stays S233/RM622; the packed-estimate gap the live run met is RM167. Asset `assets/supplement_draft_workbook`.

The description: *"`file` is the supplement on this machine (TSV or CSV, gzipped or not; `fetch_supplementary` saves one)."* Handed the workbook `fetch_supplementary` saved for Bell 2021 (PMID 33536631, `/just-dna-cache/supplementary/42003_2020_1575_MOESM4_ESM.xlsx`, whose Supplementary Data 2 carries 62 variants with their effects), the tool fails with

> could not read supplement /just-dna-cache/supplementary/42003_2020_1575_MOESM4_ESM.xlsx: 'utf-8' codec can't decode byte 0xa6 in position 14: invalid start byte

Upstream opens the file as utf-8 text and sniffs `,` or `\t` (`just_dna_enricher/prs_supplement_draft.py`, the `DraftError` at line 476); the suffix is never read, so the refusal is the decoder's, not the reader's.

**Nothing on this surface carries a sheet across to it.** `read_supplementary` returns a sheet's rows in its answer and writes no file, and says so in the same breath it names its own limit: *"Legacy `.xls`, PDF and CSV are not read here, and that is reported as this reader's limit — never as a file with no rows."* The two ends of the ladder read disjoint formats, and the only way across is a converter the author writes by hand — which is what `F68` recorded of four outside drivers ("**4 of 4** … every one hand-wrote a zip+XML parser") and what `read_supplementary` was built to end. No skill names the accepted formats: `module-draft` and the `model_terms` dossier say only "a supplement on this machine", and `module-start` routes a paper that publishes a model straight here.

**How often the ladder yields text, counted today, not guessed:** three real papers listed by `list_supplementary` gave 12 files and no text table — Bell 2021 four PDFs and one xlsx, Mavaddat 2019's 313-SNP breast cancer PRS two PDFs and three xlsx (its Table S7, the weights, is `mmc3.xlsx` with no reachable URL at all), Barnes 2025's ovarian PGS one PDF and one xlsx. Both supplements this machine has cached are workbooks. The claim holds for a paper that publishes a text table; none of these does, and a GWAS or PRS paper publishing its weights as a workbook is the ordinary case.

Two halves. Ours: read the suffix before the file and refuse a workbook by name, saying what to do with it (today an author meets a codec error from a layer they never called); and the ladder owes a step from a named sheet to a text table, since the whole retrieval ladder ends in workbooks. Upstream's: `prs_supplement_draft` states no accepted format and lets the decoder answer for it.

Not probed, and why: the drafter's substance — the per-term strand check, the stubs it writes for a term it cannot settle, and `withheld` summing to upstream's refused plus dropped — needs a text table from a real paper, and no paper read today published one.

## F299 — `enrich_module` still says it drops a hand-placed `resolution.csv` row, which upstream now keeps

**Found:** 2026-12-21 16:05-16:13Z, tester, plugin 0.48.46 (enricher 0.12.0), host MCP, one offline run · **Severity:** medium (it tells an author a hand placement is gone when it is kept, and says nothing about what really loses it) · **Status:** fixed in 9d5000a: the note, the drop warning, resolution_rows_dropped, cli_map's --rederive line and module-enrich say a source=manual row is kept (enricher RM569) and that deleting the file loses it; test_the_installed_enricher_keeps_a_manual_row_and_the_answer_says_so runs the installed enricher, red on HEAD Asset `assets/resolution_leftover_rows_longevitymap`, copy `data/interim/r85_dropped`.

F268's own fix now reads backwards. Three sentences in one answer:

- the `note`: *"a row for a variant no table names is dropped, source=manual included, and `resolution_rows_dropped` names each"*
- the drop warning: *"a recorded row for a variant no table names is dropped by an ordinary enrich, and nothing else reports it"*
- the placement_agreement warning: *"a row for a variant no table names it drops, and `resolution_rows_dropped` names it"*

Measured on `data/interim/r85_dropped` (a `longevitymap` copy carrying three rows for variants no table names): after one offline `enrich_module`, `rs4988235` with `source=manual` is **still there**, while `rs1421085` (`cache`) and `rs479744` (`ensembl`) are gone and are the two `resolution_rows_dropped` names.

That is upstream's RM569, released in enricher 0.12.0 and installed here: *"A `source=manual` row is the exception: a run keeps it, even for a variant no table names any more (RM569), and deleting the file loses it"* (`just_dna_enricher/enrich/resolution_csv.py`). Upstream's validator says the same thing in the same session, precisely: *"The next `enrich` that writes the table keeps a `source=manual` row and drops the others, naming both. Delete a `manual` one yourself if its variant is gone for good"*.

So the counter works and the warning about it is correct about what was dropped; what is wrong is the rule all three sentences state. The cost is the wrong direction of caution: an author who reads them believes a placement they made by hand is already lost, and hears nothing of the one move that now loses it, which upstream names — deleting the file.

`cli_map`'s `--rederive` sentence and `module-enrich` were corrected with the rest of F268's half on 2026-12-19 and want the same reading.

## F268 — `enrich_module` deletes `resolution.csv` rows for variants the module no longer names, hand-placed ones included, and says it keeps every row

**Found:** 2026-12-15 20:29-20:31Z, tester, plugin 0.48.39 (enricher and compiler 0.11.0), host MCP, offline runs · **Severity:** medium (a manual placement is lost unsaid) · **Status:** resolved 2026-12-21: our half (`resolution_rows_dropped`, the manual row printed whole, the corrected texts) shipped in 0.48.42 and is verified on 0.48.46 — one offline run over `data/interim/r85_dropped` named exactly the two rows it removed; upstream's half shipped as RM569 in enricher 0.12.0, which keeps a `source=manual` row and whose validator now says so. Our sentences still state the old rule, filed as F299 · Asset `assets/resolution_leftover_rows_longevitymap`.

Three texts promise the opposite of what runs. The validator: *"Delete those rows: `enrich` keeps a row it is not asked about, so no run removes them"*. The enrich warning: *"A plain `enrich_module` re-run keeps every recorded row"*. Our `note`: *"An existing sidecar is authoritative and merged, never clobbered … you must DELETE it first, or stale rows persist silently"*. On three copies of longevitymap one offline run removed every row whose variant is in no table: one `not_found`, one `resolved` from the cache, one `resolved` with `source=manual`. Nothing in the result counts or names them.

Dropping a leftover may well be right. Doing it unsaid is not: an author who sets a variant aside, enriches, and brings it back has lost the placement they made by hand, and the tools told them it was kept.

## F278 — the registry lists `start` as a key of two MITOMAP tables and refuses every way of using it

**Found:** 2026-12-16 14:12Z, tester, plugin 0.48.39, polygon · **Severity:** low (`gene` is the way round) · **Status:** resolved upstream in registry 0.39.0, served by both instances since 2026-12-21 ~14:05Z: the lane lookup no longer lists `start` as a key of mitomap-mmutation or mitomap-rtmutation (rechecked on the polygon 2026-12-21 16:20Z, plugin 0.48.46: both answer by `gene`, `allele` and nothing else) · Asset `assets/lane_lookup_terms_null`.

`registry_lane_lookup`: *"it returns the lane's tables and the key columns each answers by."* For `mitomap-mmutation` and `mitomap-rtmutation` that list is `gene`, `allele`, `start`. `start: [3243]` answers 422, "a position key is chrom and start together", and adding `chrom` answers 422, "has no column chrom".

**Recheck on the polygon, 2026-12-21 16:20Z, plugin 0.48.46, registry 0.39.0.** Fixed. `registry_lane_lookup(lane="mitomap", target="test")` lists four tables: `mitomap-citations` and `mitomap-references` by `pmid`, `mitomap-mmutation` and `mitomap-rtmutation` by `gene` and `allele`. No `start`, so the surface no longer names a key no call can use. The answer also carries 0.33's `release` (`mitomap_2026-11-09+2026-11-03`) and `release_unreadable: false`.

## F286 — `audit_module` says it asks five questions; it runs nine, and does not name the one that shipped with it

**Found:** 2026-12-20, before 13:34Z, tester, plugin 0.48.45, installed copy, host MCP · **Severity:** low (every signal still appears by name in the answer; the gap is in what an agent reads before calling it) · **Status:** resolved 2026-12-20 by the lead: audit_module's description names each of the nine signals by name and no longer counts them; tests/test_audit.py::test_the_description_names_every_signal_the_audit_runs compares it with audit.SIGNALS (red on 0.48.45). The haplotype dossier names haplotype_sites_without_ref; module-check and module-status name the tool, not its signals, on purpose; verified on the released 0.48.46 2026-12-21 16:08Z Asset `assets/audit_haplotype_sites_without_ref`.

The description: *"What it asks today: whether `weighting:` says what the `weight` column means … whether rows asserting a clinical significance have any paper behind them"*, five questions, closing on *"it is evidence that five specific questions computable without a network came back quiet"*. `audit.SIGNALS` holds eight, and `run` computes `derivations_changed_since` beside them: nine. Unnamed are `sidecar_rows_nothing_authors`, `directional_claims_without_studies` and `haplotype_sites_without_ref`, the last shipped in this same release (RM155). No skill names the new signal either: `module-check` and `module-status` name the tool and its three states, and two table dossiers name `directional_claims_without_studies`.

This is the prose shape `CLAUDE.md` warns about in its own words — a counted claim rots like a hand-kept list. The list has now fallen three behind in one direction that matters: an agent deciding whether a haplotype module needs an audit reads five questions, none about haplotypes.

Read in the installed `0.48.45/src/just_module_creator/tools/authoring.py`, not from a cached tool schema.

**Recheck on the released 0.48.46, 2026-12-21 16:08Z.** Fixed. The installed description now reads *"What it asks, each answer carrying its name"* and names `weight_scale`, `checks_that_never_ran`, `findings_without_detail`, `effect_size_is_its_own_z`, `clinical_claims_without_studies`, `directional_claims_without_studies`, `sidecar_rows_nothing_authors`, `haplotype_sites_without_ref` and `derivations_changed_since`, closing on *"the questions named above"* with no count. A run over `data/interim/clawbio_pgx/modules/cyp2c9` answers with all nine present (two `decisions`, three `clear`, four `not_computed`) and the same counts as the 2026-12-19 run (87 of 88 sites with no `ref`, `*2` and `*3` of 3 unplaceable, 5 of 6 pairs). RM155's new fill is live in the answer too: *"author ref at EVERY site of the gene, not only these, from the reference allele's own row in the defining source (CPIC's `*1`)"*.

The tool description this session's host handed back was still 0.48.45's five-question text after the reload; the installed source is the one to read, as the line above already says.


## F284 — `registry_check` gives two opposite remedies for the same unresolved rsIDs, and the misleading one is in `errors`

**Found:** 2026-12-19 05:33-05:40Z, 0.48.43, polygon, host MCP (`data/interim/r81_unresolved`) ·
**Severity:** medium · **Status:** fixed here (our half), rechecked on the installed 0.48.44 2026-12-19 16:02-16:06Z: `registry_check` puts a `blocking` line right under the strict refusal naming the rows whose cause the registry gave, and saying the cache and no-strict remedies do not cure them; the sentence itself is the compiler's (`unplaced_refusal`), handed to the liaison to narrow (upstream S220, open) ·
**Asset:** `assets/registry_check_two_remedies/`

RM154 works. Five rsID-only rows, two of whose genotypes cannot sit where the source puts them, come
back with `unresolved_causes` mapping `allele_mismatch_other_strand` to rs429358 and `allele_mismatch`
to rs2152382691, and with an `unresolved:` line each carrying the registry's own remedy. Under
`strict=false` the same lines move to `non_blocking` with the warning that the registry compiles with
strict, exactly as the release says.

The defect is the line above them. The same strict answer carries, in `errors`:

> "strict compile: 2 variant(s) have unresolved genomic positions after resolution: rs2152382691,
> rs429358. A partial artifact would not be byte-reproducible; inject a complete Ensembl reference
> (ensembl_cache=) or compile without strict."

Two remedies, same two rsIDs, opposite directions. **Neither offered remedy can work here**: no
Ensembl cache makes `A/G` sit on a `T>C` site, and dropping strict only hides it — measured on the
same module, where `strict=false` returns `verdict: true` with `errors` empty. So the field an author
reads first prescribes a re-run and a loosened gate for a spec error the next two lines diagnose
correctly.

The sentence is the compiler's (`resolution_step.py`), carried field-for-field, which is the right
carriage; the accurate lines are ours (`dryrun.py`). Our half is that nothing says which of the two
applies to these rsIDs — `unresolved_causes` already knows, since a cause of `allele_mismatch` is
never cured by a cache. Upstream's half is a message that names one remedy for every cause of an
unresolved position. Seen beside it and not filed: the registry answers for rs2152382691 as a live
rsID offering `C>A`, where dbSNP holds it `unsupported_snapshot_data` (F191's subject, upstream's).

**Recheck on the installed 0.48.44, 2026-12-19 16:02-16:06Z, same probe** (`data/interim/r81_unresolved`,
rsID-only, polygon, host MCP). Under `strict=true` the `blocking` list opens with the count of strict
errors and then carries the new line: it quotes the remedy the errors offer, says neither half applies
to two of those rows, names rs2152382691 and rs429358 and no others, and sends the reader to the
`unresolved:` lines. Those two lines follow with the registry's own causes unchanged (other strand for
rs429358, alleles the source does not offer for rs2152382691). Under `strict=false` the same module
still returns `verdict: true` with `errors` empty, so the new line is not reached there; what stands in
its place is the `non_blocking` line saying the registry compiles with strict and a real publish will
block. The compiler's sentence itself is unchanged, as expected while S220 is open.

## F45 — no tool writes an authored cell, so no authoring move can go through the log that policy requires

**Found:** 2026-08-20, editing 69 `provenance_quote` cells · **Severity:** high · **Status:** fixed 2026-12-19 on main, unreleased: `write_provenance_quote` (RM149) checks a located passage against the paper it fetches (verbatim, not the title), writes the cell and `curator` on the one row, and logs the move; `find-evidence` teaches it instead of a hand edit

`CLAUDE.md` §2's counterstance has three parts, and the second is *"every authoring move goes
through the log… there's a whole `logs/` surface for this and I would want to have every authoring
move going through any tool logged"*, with the corollary *"a move the agent makes by hand is harder
to capture, so make it go through a skill that logs"*.

**There is no such tool and no such skill.** The write surface is `scaffold_module`, the drafters,
the enrich passes, `compile_module` and `close_module`. Not one of them writes a cell an author
chose. So the central authoring act — deciding what goes in a cell and putting it there — happens
entirely outside the product, and therefore outside anything that could log it.

**Measured by doing it.** Replacing the quotes meant `uv run python` with a `csv.DictWriter`, driven
by hand. Per §7 that is the exercise stopping: I stepped outside the product, and I am recording it
rather than presenting the script as a method. The log entry the policy asks for
(`logs/quote-remediation.log`) I then *typed*, which is exactly the "harder to capture" case the
corollary predicts — nothing verified it against what actually changed, and nothing would have
noticed if I had written a different number.

**What a fix looks like, and the ordering matters.** The smallest honest thing is not a general cell
writer. It is a tool per *decided* authoring move, each of which appends its own log line: for this
case, something like `write_provenance_quote(spec_dir, rsid, pmid, quote|null, located_by, reason)`
that verifies the quote is verbatim in the retrieved text before writing, refuses a string equal to
the article's title, and appends to `logs/`. That is small, it is auditable, and the log becomes a
record of what happened rather than a note about it.

**Why the general version is wrong.** A `write_cell(table, row, column, value)` tool would put the
same tooling behind a `weight`, a `clin_sig` and a `conclusion` — the values §10 says an agent must
put in the decision list rather than write. The write surface should widen one *decision* at a
time, not one *column* at a time.

**Status (2026-09-25): partly addressed.** `record_override` (RM16) logs a hand edit to `logs/authoring.log`, and `prune_rows` (`F104`, 0.39.0) is the first write tool shaped around a decision: it applies an author's keep-list and logs it. No tool writes a `provenance_quote` or checks it against the fetched text before writing, which is the tool this entry proposed.

**Decided (lead, 2026-12-15):** the proposed tool is built as RM149 (`docs/ROADMAP.md`), `unattended`; this entry moves when it lands.

## F283 — the first-install repair reads a cut `RECORD` as a complete one, and says the environment is complete right after saying it is not

**Found:** 2026-12-16 21:31-21:52Z, 0.48.40, clean export of the tag, load ~50 (`data/interim/r79_first_install`) ·
**Severity:** low · **Status:** fixed 2026-12-16, released in 0.48.41 and **rechecked 2026-12-19 04:45Z against the shipped copy**: an empty, mid-row or self-less `RECORD` counts as short, and the all-clear is said only when nothing is short. A `RECORD` cut exactly between two rows after its own still passes — put to it on the probe venv (cut after the RECORD's own line, a file listed only beyond the cut deleted: the package is not named), so the documented limit is real and not theoretical

Both of F265's claims hold on recheck (see that entry). Two states still pass `launch.py`'s walk:

1. **A cut `RECORD` is read as a complete one.** `incomplete_packages` catches a *missing* `RECORD`
   through `OSError`, and its comment claims it also catches *"half a `RECORD`"*. It does not: a row
   cut mid-line fails `len(row) == 3` and is dropped without error, and `any(...)` over the rows that
   survive — none, for an emptied file — is `False`. Put to `certifi` three ways, each time with a
   file the full `RECORD` lists deleted from disk: cut at a row boundary, cut mid-row, emptied. All
   three answer *complete*, and the missing file is never seen. The state matters because it is the
   neighbour of one a real kill did produce on 2026-12-15 (*"`typing_extensions` and `fastmcp` with
   no `RECORD`"*): a kill during the write of a `RECORD`, rather than before it, lands here, and this
   is the one damaged shape the walk was built to catch and does not.

2. **"Still incomplete" and "the environment is complete", one line apart.** When the reinstall does
   not repair a package, `prepare` says *"still incomplete after a reinstall: X. Tools that use them
   may fail"* and then returns 0, so `main` prints *"the environment is complete"* over it and the
   server starts. Starting anyway is a decision the code states and argues ("a `RECORD` that is
   itself wrong must not take a working install down"); the all-clear sentence is what contradicts
   it, and it is the last thing a reader sees.

**How far this was put.** The second state was reached by damaging uv's cache entry, which a host
kill cannot do (see the asset's last section — uv hardlinks, so an in-place truncation shortens the
cache copy and every venv sharing it). Whether a real start reaches it is open: it needs uv's own
cache entry to be short. The first state needs no such help — a cut `RECORD` is a plain file write
interrupted, and all three cuts were read as complete.

## F282 — `check_pgx` reports an allele neither panel grades as a disagreement with PharmVar, and counts it as checked

**Found:** 2026-12-16 19:24Z, 0.48.39, host MCP, `data/interim/r78_pgx_3a4` and `r78_pgx_4f2` ·
**Severity:** medium · **Status:** our half resolved here 2026-12-16 (`PgxCheckReport.unassigned`; upstream's half, the value that should be an absence, still counts in `compared` and `verification.json`), **rechecked on 0.48.41 2026-12-19 04:40Z and holding**: CYP3A4 `*22` and CYP4F2 `*3` come back in `unassigned` with `conflicts` empty, and `next_step` says in its own words that `compared` and the record still count them. The attestation is unchanged — `subjects 1, findings 1` for an allele PharmVar grades not at all — so the upstream half is exactly what is left · **Asset:** `assets/pgx_unassigned_is_a_conflict/`

The docstring promises silence where either side is unknown: *"A difference is reported and never
applied"*, with `compared` as the denominator, and upstream's `_compare` says *"Silence where either is
unknown"*. PharmVar does not grade CYP3A4 or CYP4F2 at all — every allele of both reads `function not
assigned` in the built snapshot. A one-row module authoring `CYP3A4 *22 decreased_function` gets:

> `conflicts: [{gene: CYP3A4, allele: *22, authored: decreased_function, reported: function_not_assigned, source: pharmvar}]`, `compared: 1`

and `verification.json` records `subjects 1, findings 1`. Same for `CYP4F2 *3`. The absence is read as
an opinion: `_read_pharmvar` only maps an *empty* string to `None`, so PharmVar's own words for "no
assignment" arrive as the value `function_not_assigned` and reach `_compare` as a statement. That string
is not in `VALID_FUNCTION_STATUS`, so **no authored cell can ever equal it** — every allele PharmVar has
not been given a function for is a guaranteed conflict, and counted in the denominator as a comparison
that was put. CPIC's own absence on the same allele is `None` and is correctly silent.

The reader's cost: a module over a gene with no CPIC guideline (CYP1A2, CYP2A6, CYP2A13, CYP2C8, CYP3A4, CYP4F2
in this snapshot — 6 of PharmVar's 15 genes state no function for any allele) reports one finding per
row and no agreement, with nothing saying the panel never spoke.

## F281 — `check_pgx` presents PharmVar and CPIC as two authorities; PharmVar publishes CPIC's own answer

**Found:** 2026-12-16 19:24Z, 0.48.39, `data/interim/r78_pgx_2c19*` · **Severity:** medium ·
**Status:** our half resolved here 2026-12-16 (`check_pgx`'s description, `PgxCheckReport`, `module-check` and `allele_function.md` say the legs are one opinion; upstream's half, `pgx.py`'s claim and its tautology design, is open with the liaison), **rechecked on 0.48.41 2026-12-19 04:40Z and holding**: the edited `*17` still returns the identical `reported` from both legs, and `next_step` now counts it as one difference rather than two · **Asset:** `assets/pgx_two_legs_one_answer/`

Our docstring: *"the two authorities disagree with each other"*. Upstream's `pgx.py`: *"PharmVar and CPIC
genuinely disagree about some alleles — they are different expert panels applying different evidence
criteria, and CPIC assigns a clinical function while PharmVar assigns a molecular one"*, and the per-leg
tautology skip rests on *"PharmVar's leg is an independent authority"*.

PharmVar says otherwise, in its own GeneFocus (PMID 32602114, `PharmVar GeneFocus: CYP2C19`, Botton MR,
*Clin Pharmacol Ther* 2021, confirmed by `lookup_citation`):

> "PharmVar displays CPIC allele clinical function, using respective CPIC terms (increased, normal,
> decreased or no function or uncertain or unknown function. Alleles that have not been assigned
> function by CPIC are shown 'not available'."

Measured on this host's two built snapshots, which are three months apart (`cpic_snapshot_b0ffd4c6f010`,
built 2026-09-02; `pharmvar_snapshot_9885ab99972d`, built 2026-12-14): of the alleles both name, **528
join across nine genes and 0 differ**. Seen through the product: editing `CYP2C19 *17` to
`normal_function` returns two conflicts carrying the identical `reported: increased_function`, one per
leg — one answer delivered twice, which `next_step` renders as *"2 allele function(s) differ from cpic,
pharmvar"*.

So the PharmVar leg is not a second opinion on a CPIC-drafted module; it is the same opinion, and can
differ only by release lag. What survives: PharmVar is the naming authority, and the two legs really do
catch a spelling that has moved. What does not: the sentence telling an author the check puts two
panels to the row, and the tautology design built on that independence (upstream's half). F282 is the
other end of the same reading — PharmVar's "not available" is CPIC's absence, not a molecular verdict.

## F280 — `draft_from_cpic` writes DPYD allele names that `check_pgx` cannot match back, and the summary says none differs

**Found:** 2026-12-16 19:24Z, 0.48.39, `data/interim/r78_pgx_dpyd*` · **Severity:** medium ·
**Status:** our half resolved here 2026-12-16 (the shortfall is in `next_step` (`checks._pgx_next_step`); upstream's half, the drafter's spelling against its checker's, is open with the liaison), **rechecked on 0.48.41 2026-12-19 04:40Z and holding**: the DPYD run now reads "2 more authored function(s) were not checked: no source read states a function for an allele spelled that way" and names CPIC's space itself · **Asset:** `assets/pgx_cpic_name_round_trip/`

CPIC publishes the DPYD allele as `c.1905+1G>A (*2A)`, with a space. The drafter strips every space
(`pgx_draft.py`, `re.sub(r"\s+", "", …)`) and writes `c.1905+1G>A(*2A)`. `_read_cpic` keys on CPIC's own
spelling, so the drafter's own row no longer matches the release it was copied from. Drafting
`--alleles` of four and editing one cell to make the leg run:

> `compared: 2`, `conflicts: []`, `next_step: "2 authored function(s) compared against cpic, pharmvar and none differs."`

Two of the four rows — both the ones whose names carry a parenthetical star — fell out of the comparison
with no mention in the tool's answer. Only `verification.json` says it: *"2 authored claim(s) name an
allele no consulted authority states a function for, so they were not checked"*. On the unedited draft
the same shortfall is honest (`compared 0`, *"Nothing was compared"*), so the misleading shape appears
exactly when someone has started curating.

**The cell edited to make the leg run was one of the two unmatched rows.** `c.1905+1G>A(*2A)` was
set to `normal_function`, against CPIC's `no_function`, and the answer was *"none differs"*: the
deliberately wrong value was never put to the source it came from. The edit still breaks the drafter's
digest, so the leg leaves its tautology skip and reports on the rows that do match — a module can
therefore show a CPIC comparison that structurally cannot see the row somebody changed.

This is F124's cousin, in the other field: that one named a leg that answered with a copy, this one
drops the shortfall sentence upstream already wrote. The repair is ours — carry `detail`'s unchecked
count into `next_step` — and the name mismatch is upstream's drafter against upstream's checker.
Fourteen of DPYD's 84 CPIC alleles carry a space in their name and all fourteen are graded; the other
seventy spell the same in both, so the gene round-trips in part — which is what makes the shortfall
easy to miss.

## F279 — `draft_from_cpic` without `drugs` drafts no recommendation and no clinical context, while saying every one is drafted

**Found:** 2026-12-16 14:16-14:18Z, tester, plugin 0.48.39, local CPIC snapshot, host MCP, dry runs · **Severity:** medium (a drug-response module drafted as taught has no drug in it, and the run says nothing) · **Status:** resolved here 2026-12-16 (`draft_from_cpic`, `module-draft`), verified on the released 0.48.46 2026-12-21 16:30Z. The gene's drugs are not listed: upstream's client has no public call for them. Asset `assets/cpic_no_drug_no_context`.

The description: *"Every clinical context is drafted … Leave it unset to get them all."* CYP2C19 with `alleles=["*2"]` drafts 3 diplotype rows, phenotypes only; with `drugs=["clopidogrel"]` it drafts 12, three contexts each. Neither the description nor a skill says what `drugs` does, and the run without it names none of the 14 drugs the gene has recommendations for.

*"An unrecognised value is an error"* is not so either. `population="paediatric"` is ignored without a word when no drug is named, and with one it is a warning on a run that succeeds. Held: `alleles` over all three tables, the reference allele kept (DPYD's `Reference` too), an unpublished allele refused with the list.

**Recheck on the released 0.48.46, 2026-12-21 16:30Z, local CPIC snapshot, host MCP, dry run.** Fixed, and the run says it, not only the description. `draft_from_cpic(gene="NUDT15", use="non_commercial", dry_run=true)` with no `drugs` drafts 40 haplotypes, 23 allele functions and 276 diplotypes, and warns: *"No drug was named, so no recommendation for NUDT15 was drafted: the rows give each diplotype's phenotype and nothing about any drug. Run again with `drugs` to add them, one set of rows per clinical context."* The description now opens that paragraph with *"`drugs` names the drugs whose recommendations are drafted, and without it none are"*. Three more warnings on the same run are the honest kind: `*3=GAGTCG(3) OR GAGTCG(4)` is an alternative CPIC recorded and is not spelled, `*1=DEL` names no bases, and all 276 diplotypes carry no activity score because CPIC records them as not scored.

## F276 — `describe_supplementary` returns no title for a workbook whose ten sheets each open with "ESM Table n: …"

**Found:** 2026-12-16 11:32Z, tester, plugin 0.48.39, host MCP · **Severity:** low (the sheet names still come back; the subject of each does not) · **Status:** resolved here 2026-12-16, verified on the installed 0.48.44 2026-12-19 16:09Z (`supplementary._TITLE`, and a note when nothing matched): the same workbook returns all ten titles, the colon and the full-stop forms both (`ESM Table 2. Direct and local detection of established loci.`). Asset `assets/supplementary_superscripts_chen2019`.

The description: *"The sheets in a downloaded workbook, and what they call themselves."* On Chen 2019's workbook (Diabetologia, PMID 31049640) `table_titles` is `[]` and `note` is null, while cell A1 of every sheet is a title ("ESM Table 3: T2D susceptibility loci with combined Zulu and AADM meta-analysis …"). "ESM" is not a label the pattern knows: F233 again, on another label. An empty list with no note reads as an untitled workbook.

## F275 — `read_supplementary` joins a superscript footnote mark to the cell's text, so the gene INS comes back as `INSb`

**Found:** 2026-12-16 11:31-11:34Z, tester, plugin 0.48.39, host MCP · **Severity:** medium (a wrong gene symbol that looks like one, in the column an agent copies) · **Status:** resolved here 2026-12-16, verified on the installed 0.48.44 2026-12-19 16:09Z (`supplementary._rich_text`; text stored inline still joins): ESM Table 3 now reads `INS^b`, `Alleles^a` and `1.8×10^-7`, as the docstring says. Asset `assets/supplementary_superscripts_chen2019`.

The description: *"Rows come back as the sheet has them."* In the same workbook the sheet shows INS, KCNQ1 (twice) and HMGA2 each with a superscript b; the tool returns `INSb`, `KCNQ1b`, `HMGA2b`. The footnote says "Nearest genes are MIR4686 and ASCL2", so the mark qualifies the gene. Exponents flatten too: `1.8×10-7`. The file keeps the formatting and openpyxl reads it with `rich_text=True`. Keep the mark apart (`INS^b`) or list the cells; dropping it would lose the footnote. Of ten cached workbooks scanned, this is the one with marks on gene cells. Downstream, at 11:46Z (the copy's file times): `lint_rows` passes a `gene` cell `INSb` with no finding, strict `validate_module` passes a spec whose one gene cell reads `HFEb` (`genes: ["HFE", "HFEb"]`), and `check_identifiers` flags it `gene HFEb: unknown` (copy `data/interim/r76_gene_mark`). So the network check catches a mark on a gene cell; nothing offline does, and a mark on any other cell is not checked.

## F273 — `registry_stats` says "Totals over namespace X" when the server also filtered by `group`

**Found:** 2026-12-16 01:17-01:20Z, tester, plugin 0.48.39, polygon, host MCP, unattended · **Severity:** low (a namespace's totals read as zero when a group filter emptied them, unsaid in the sentence; `data.group` echoes it) · **Status:** resolved here 2026-12-16 (`registry_stats`). Asset `assets/registry_stats_scope_drops_group`.

The description: *"Totals over the modules a listing shows … for one `namespace` or listing `group`."* Both are accepted and sent together, and the server applies both: `registry_stats(namespace="test-sheep")` gives 23 modules, `registry_stats(namespace="test-sheep", group="curated")` gives 0, and its message is *"Totals over namespace test-sheep … what that listing shows, never more."* The `scope` conditional takes the namespace and never names the group. Name both, or refuse the pair as the "or" suggests.

Held in the same run: `registry_star` (star, a repeat star, unstar, a repeat unstar, all idempotent; a missing module 404s by name; the namespace's `stars` total follows) and `registry_reviews` (empty list; a missing version and a missing module 404 by name).

## F272 — `compare_modules` files a `genome_build` edit under "no hash will tell you", in the report where it moved `content_signature`

**Found:** 2026-12-16 01:09-01:11Z, tester, plugin 0.48.39, host MCP, offline, unattended · **Severity:** low (the one spec edit that changes what every coordinate means is told to the reader as unhashed metadata; `frame` and `content` still say it moved) · **Status:** resolved here 2026-12-16 (`tools/comparison.py`). Asset `assets/compare_modules_build_in_hash_hfe`.

`MetadataDelta.in_hash`: *"False throughout: the field exists to say **this moved and no hash will tell you**."* The report's `note`: *"`metadata[]` carries what moved that no identity records."* On copies of the HFE revision spec differing from the base in one edit each: a `module.title` edit and a `module.name` edit give `content: same`, `content_signature` equal, and a `metadata[]` line with `in_hash: false`, truly. A `genome_build: GRCh38` → `GRCh37` edit gives `content: moved`, `content_signature` `44ad4449…` → `5b46e7b1…`, and the same `metadata[]` line, `module_spec.yaml:genome_build`, `in_hash: false`. The build is hashed; the report says no hash records it.

Held in the same run: `frame` says `moved` and "not comparable" on the build edit; three one-column edits and one two-column edit come back as two groups by column set; a genotype (key) edit is one removed and one added, unpaired; every `fetched_at` moved in two sidecars leaves `content`, every `derived[]` signature and every `checks[]` record `same`; a group cut by `max_groups` is named in `unknown[]`; a check that compared 10 rows on one side and 0 on the other is `moved`. Scope: `compare_modules` only; `compare_to_published` on the same copy against the polygon's 0.1.2 lists no build line in `metadata[]` and says `frame: moved`.

## F271 — `literature_search(pmids=…)` asks PubMed whatever `sources` names

**Found:** 2026-12-16 00:52Z, tester, plugin 0.48.39, host MCP · **Severity:** low (an id read-back answered by a source the caller left out, unsaid) · **Status:** resolved here 2026-12-16 (`literature_search`'s description).

The description: *"`sources` narrows which services are asked, never widening what `JMC_LITERATURE_SOURCES` permits."* `literature_search(pmids=["8696333"], sources=["openalex","semanticscholar"])` asked PubMed alone and answered from it (`found_in: ["pubmed"]`), with no word that the two named sources were skipped. The code means it (`search_literature`: an id read-back is "its own path … only PubMed can answer it"), and that path skips the `JMC_LITERATURE_SOURCES` check as well. One sentence in the description, or a line in the result, would cover it.

## F270 — `paper_citations` gives no total and caps the list unsaid, so it cannot tell one paper from forty, the thing it claims only it can do

**Found:** 2026-12-16 00:50-00:53Z, tester, plugin 0.48.39, live Semantic Scholar and OpenAlex, host MCP, unattended · **Severity:** medium (the replication judgement behind `weight` and `state` is taught to rest on this call, and the number it gives reads as the answer) · **Status:** resolved here 2026-12-16 (`discovery.citation_graph`, `CitationGraph.total` and `truncated`). Asset `assets/paper_citations_no_total_hfe`.

The description: *"This is how you ask whether a finding was replicated … One paper reporting an association and forty papers reporting it are different evidence, and no other call here distinguishes them."* On Feder 1996 (PMID 8696333, the HFE paper) the default call returns 20 papers, all from 2026, and `results: 20`. `limit=1000` returns 1,000 back to 2010 and `results: 1000`. Neither says the list was cut, and `results` is the only number in the result. A paper cited 21 times reads the same as this one. `literature_search` through OpenAlex gives this paper `citation_count: 3972`, so another call does tell them apart, and this one does not.

The cost claim is wrong too: *"Its size is set by the corpus, not by you … a traversal follows whatever is there"*, and `find-evidence`: *"follows a citation graph as large as the paper is cited"*. It is one request, capped by `limit` and by Semantic Scholar's 1,000 a page. The real cost is the size of the answer: 1.5 MB at 1,000 with abstracts, over the host's result ceiling. Smaller: `limit=1001` comes back `results: null`, `HTTP 400`, which reads as an outage. That limit can be refused locally, as the tool already refuses a bad `direction`.

## F269 — `module-publish` says `registry_profile` sets the name a card shows; no card shows it

**Found:** 2026-12-16 00:43-01:05Z, tester, plugin 0.48.39, polygon 0.38.4, host MCP, unattended · **Severity:** low (a success with nothing visible changed) · **Status:** resolved here 2026-12-16 (`module-publish`, `registry_profile`). Asset `assets/profile_name_not_on_card`.

The skill's table: *"the name and funding link a card shows for you | `registry_profile`"*. The funding link holds: `author_funding_url` carries it and the polygon's UI renders "support the author". The name does not. With `display_name="Sheep Probe"` set, the module record carries `owner: "sheep"` and no display name, and the polygon's live `app.js` renders the card's author as `m.owner`, the handle. The display name shows only in the signed-in account's own panel. An author asked to set the name their cards show gets `success: true` and unchanged cards.

Same call, smaller: `display_name="   "` is stored as three spaces, where the registry's own profile form trims the input and sends `null`. Our description says `""` clears a field; a blank one is passed through as a name.

## F267 — `compare_to_published` calls a leftover row "a source that answered differently"

**Found:** 2026-12-15 20:27Z, tester, on the lead's question (650503693), plugin 0.48.39, polygon, host MCP · **Severity:** low (a false cause; the signatures are right) · **Status:** resolved here 2026-12-16 (`compare._RESOLUTION_READING` names the leftover row; `rows_right` stays null). Asset `assets/resolution_leftover_rows_longevitymap`.

`data/interim/longevitymap` against its own published version: `content: same`, `resolution.csv: moved`, and *"Under unchanged authored content that is a source that answered differently, unless the fact's `reading` names what else moves it"*. The `reading` names a source's answer or a hand placement. The cause is neither: one local row for a variant that left the module before it was published, which the registry's copy lacks. Delete the line and it reads `same`.

The clue is in hand and not shown: `rows_left: 528, rows_right: null`, where the published table has 527. `validate_module` names the row on the same directory, so the `reading` could send the author there.

## F266 — in Codex, every push to `main` replaces the installed plugin: the environment is rebuilt, and the approved edit log stops without a word

**Found:** 2026-12-15 20:10-20:17Z, tester, plugin 0.48.39 from GitHub, Codex 0.177.4, a throwaway `CODEX_HOME` (desk #720) · **Severity:** high (the provenance ledger is off for a Codex author who approved it) · **Status:** resolved here 2026-12-16 (the README's Codex section and `hooks/codex-hooks.json` state it; which ref Codex installs from is desk #838). Asset `assets/codex_first_install`.

The hooks file says the ledger *"Runs once the author has reviewed it in /hooks."* It ran for no edit. The person approved both hooks at 19:53Z. At its next refresh Codex found `main` moved from c46db79 to 1231830, both still version 0.48.39, and replaced the installed copy. Three things follow:

1. **The approval is void.** Codex fingerprints the whole plugin folder, so a commit to `docs/` counts as a changed hook; `hooks/` and `tracehook.py` are identical in both commits. `/hooks` says *"Modified since last trusted - review required"*. `codex exec` said nothing, and the TUI opened on its usual input line, so an author learns of it only by opening `/hooks`. Four edits to a module table after the approval left no `logs/trace/`.
2. **The environment goes with the copy**, under the running server (20:10:32Z), so the next session is a first install again, with F265's hazard.
3. **It is as frequent as our pushes**: `main` took 146 commits that day, and the README's `codex plugin marketplace add dna-seq/just-module-creator` follows `main`.

A marketplace added with `--ref v0.48.39` stayed still after its first refresh, which itself replaces the copy once. Pinning then costs the author every update. A branch that moves only at a release would keep the updates; each release would still void the approval, so something has to say so.

## F274 — `list_supplementary` says `none_published` of papers whose supplementary files are on the host it asked

**Found:** 2026-12-16 10:33-10:37Z, tester, plugin 0.48.39, live Europe PMC and Springer, host MCP · **Severity:** high (a false fact about the paper, from the verdict taught as the trustworthy one; it ends the search for the per-variant table) · **Status:** resolved here 2026-12-16 (`supplementary.esm_stem`, `inventory`, `research._supplementary_list`); rerun live on the asset's papers, every one found. Asset `assets/supplementary_none_published_leading_zero`.

The description: *"`none_published` says the paper has no supplementary material."* Two Human Genetics papers not in PMC (PMIDs 32772156, 23354976) come back `none_published`, `notes: []`; Springer serves `439_2020_2213_MOESM1_ESM.xlsx` (235 KB) and `439_2013_1267_MOESM1_ESM.docx`. The tool asked for `00439_…`: `esm_stem` strips the article number's leading zeros and not the journal's, so every Springer journal numbered from `0` misses (Human Genetics, Diabetologia). The stem test's one `10.1007` case is journal `11357`.

The same paper also gets two answers. Chen 2019 (Diabetologia) is `found` with two files by `pmid=31049640` and `none_published` by its DOI; Wojczynski 2013 (BMC Med Genet) is `found` with four by `pmid=23870195` and `none_published` by its DOI. A `doi`-only call never looks up the PMCID, against *"When the article is in Europe PMC its fulltext XML names every file"*, and does not say the rung was skipped. The old BMC form `1471-2350-14-75` then parses by accident, with half the ISSN as the year.

The caveat that this rung guesses is attached to `found` only. Read in the code, not reproduced: an unreachable Springer host is counted as absent indices too, which the PLOS branch avoids. Fixing the stem alone leaves `none_published` resting on a guess.

## F265 — a Codex session that ends during the first install leaves the plugin broken for good, and `compile_module` then fails with `name 'PyDataFrame' is not defined`

**Found:** 2026-12-15 19:53-20:07Z, tester, plugin 0.48.39 from GitHub, Codex 0.177.4, uv 0.12.23 (desk #720) · **Severity:** high (an ordinary first minute does it, nothing names it, and no restart repairs it) · **Status:** resolved here 2026-12-16, **rechecked on 0.48.40 2026-12-16 21:31-21:52Z and holding on Claude Code's mechanism, and on Codex 0.179 with plugin 0.48.42 2026-12-19 04:56Z** — a cold install through `codex plugin add`, the server started with the command Codex resolved, the **whole process group** SIGKILLed 0.3 s in (the end Codex 0.178+ makes, dna-seq#66779): the detached preparation and its `uv sync` both survived, finished alone 56 s later with no incomplete package, and the next start answered `initialize` in 3.0 s of Codex's 300 s. Codex itself sent no signal — a throwaway `CODEX_HOME` has no credentials — so the kill was by hand, same signal, same group: on a clean export with an empty cache of its own, the whole process group was killed 25 s in with 2 of 206 packages unpacked, and the detached preparation finished by itself 466 s later — 206 packages, `pyvenv.cfg`, a clean walk. A deleted file and a short file (damaged without touching uv's cache) are both named by the walk and repaired by the reinstall. Two states still pass it: `F283`. For scale, `prepare` on a clean export takes 188 s with the cache warm, six times a host's 30 s · **Status:** resolved here 2026-12-16 (`src/just_module_creator/launch.py`, started by both manifests and `.mcp.json`; guard `tests/test_first_install.py`); uv's half is upstream's, astral-sh/uv#21968, the liaison's. Asset `assets/codex_first_install`.

The README: *"Dependencies install themselves the first time the plugin starts"*, and on a lost first start: *"Reconnect. The second start is a few seconds."* Install the plugin, ask Codex one short question (13 s), and Codex stops the server while `uv` is still copying. uv writes a package's `dist-info` before its large file has arrived, so every later `uv run` takes the package for installed; `uv sync --check` says *"Would make no changes"*. Seen twice, with two outcomes:

- **`_duckdb` missing:** the server exits at import on each start. Codex shows no tool and no reason; the model answers "unavailable".
- **the polars engine missing:** the server starts, `describe_table` and `validate_module` answer, and `compile_module` fails with *"name 'PyDataFrame' is not defined"*. This one reads as a fault in the author's module.

`codex plugin remove` then `add` repairs it, if the next session stays open until the install ends (87 s here, under heavy load).

`test_a_killed_first_start_does_not_poison_the_next` is the guard for this case and passes: it kills the first start as soon as `.venv/lib` exists, before any package is copied, and afterwards asks only for the tool list.

**Claude Code, 2026-12-15 23:36Z to 2026-12-16 00:37Z, tester, 0.48.39 exported to a folder and loaded with `--plugin-dir`, Claude Code 2.1.348, its own uv cache, load average 90-145.** The same, and none of the README's three remedies repairs it:

- A `claude -p` that answered "ok" in 5 s left 12 packages marked installed, 3 of them incomplete (`typing_extensions` and `fastmcp` with no `RECORD`, `pyyaml` without its files). A session kept open does no better: Claude Code gives up at 30 s (*"connection timed out after 30000ms"*) and `uv` is gone within about 10 s of that.
- **"Reconnect":** each later start meets the same 30 s and stops `uv` again. Fourteen sessions in 18 minutes made three starts (the rest were skipped, next point): the venv reached 31 of 110 packages, the damaged set grew to 4 (the polars engine joined it), and no start reached `initialize`.
- After one timeout Claude Code does not try again for 15 minutes: a new session answers *"Skipping connection (recent failure cached retries automatically in 15 min, or edit the plugin config to retry now)"*. The entry is per configuration, not per name: a complete copy at another path was still tried during it (and timed out under load), whatever folder the session was opened in.
- **"Or warm it yourself"** (`uv sync --project …`): exit 0 after 11.5 min, all 110 packages, `uv sync --check` *"Would make no changes"*, and the same 13 files missing. The server then dies at import: *"No module named 'typing_extensions'"*. `import yaml` succeeds on the damaged copy, as an empty namespace package, so an import probe is no test of completeness.
- **`MCP_TIMEOUT=120000`** was not tried; it helps only a first start that has not yet been cut short.

Runs, debug logs and the RECORD walk: `data/interim/claude-probe/runs/`; section "Claude Code" in `assets/codex_first_install/README.md`.

## F44 — the full network pre-flight cannot tell a module whose every quote is the article's title from one where the quotes are honest

**Found:** 2026-08-20, remediating `aggression_anger`'s quotes on the polygon · **Severity:** high ·
**Status:** resolved here 2026-12-15 · **Upstream:** `S54` and `S56` both **released in 0.6.5**
— the pass reports `titles_as_quotes` (which we surface on `LiteratureReport` as a warning naming the
PMIDs) and warns when a stale quote counter disagrees with `studies.csv`.

**What is still open is this entry's own subject: the pre-flight.** `registry_check` runs the
literature pass on the *server*, and what comes back is a verdict, not the pass's warnings — so the
new signal reaches an author who runs `enrich_literature_pass` locally and not one who runs the most
expensive check on the surface — twice over, since both live instances were still serving
`format: 0.6.1` on 2026-08-21 and the server runs its own pass, not ours. `RM17`'s local check is what covers the second author today, from the
authored file and with no network. The measurement below is the pre-0.6.5 behaviour and is kept as
the record of it.

**The probe.** Two spec directories, identical except for `studies.csv:provenance_quote`:

- `baseline_original` — the module as published: 69 of 69 rows quoted, 3 distinct strings, one per
  PMID, each the article's own title.
- `aggression_anger` — remediated: 1 row carries a passage located in the article's Discussion that
  names that row's variant, 68 are empty on purpose.

Both were put through `registry_check(target="test", literature=true, strict=true)` — the most
expensive check on the surface, the one that runs the literature pass over the network, ~20 s each.

**What came back, both times:**

```
verdict: true      blocking: []      non_blocking: []      unchecked: []
```

Byte-for-byte the same answer. The literature pass ran (the elapsed time says so) and produced no
finding, no counter and no mention of quotes in either direction. `validate_module(strict=true)` and
`compile_module(strict=true)` are equally silent — their warnings on the remediated module were the
deprecated `sources.csv` spelling and the missing closure, and nothing else.

So an author who does the most careful thing the tool offers, and reads the result honestly, learns
nothing about the one column that carries the module's evidence. That is how 3668 title-quotes
reached production through this workflow without anybody being careless.

**`lint_rows` is silent too, and its silence has a shape.** Three rows carrying the *same* title
string, pasted straight in:

```
errors: 0   warnings: 0
findings: 6 × info — chrom, start, ref, doi, p_value_num, provenance_regex
              "left to the author on purpose: … comparing it against a source"
```

`provenance_quote` is absent from that list only because those `info` findings name the
redundancy-bearing columns you left **empty**. Fill it with anything at all — the article's title
included — and the linter stops mentioning it. The one thing it will never say is that the same
string is in every row.

**Why upstream's two notes do not close this one.** `S54` asks the compiler to reject a quote equal
to `CitationHint.title`; `S56` asks it to notice that `literature.csv` disagrees with `studies.csv`.
Both are right and neither is ours. But `registry_check` is *our* projection of the registry's dry
run, it is what the skill tells an author to run before publishing, and its docstring says it
"checks what nothing offline can". A pre-flight that says `verdict: true` and nothing else, on a
module whose entire evidence layer is metadata, is a green light we issued.

**The cheap detector needs no pass at all**, which is the part that makes this ours to build: group
`studies.csv` by `pmid`, count *distinct* non-empty `provenance_quote` values, and report any PMID
with exactly one across many rows. That is offline arithmetic over an authored file. It belongs in
`lint_rows` and in `validate_module`, beside the other authored-table findings, at `warning` — a
repeated quote is a signal, not a malformed module.

**Two candidate repairs that are wrong.**

- *Wait for upstream.* `S54`'s fix lands inside `_study_quote_found`, which — per `S56` — never runs
  on the modules that have the problem. Our check reads the authored file directly and does not
  care whether any pass ran.
- *Refuse the publish.* One quote per PMID is legitimate when a module cites a paper for one row.
  The signal is one quote across *many* rows citing it, and even then a warning is the honest level:
  the author may have chosen a trait-level grain deliberately and said so.

**What was done meanwhile.** Nothing in code — this is the finding, not the fix. The skill half
shipped: `find-evidence` now carries "what may honestly go in `provenance_quote`" with the shape
detector in it, and `studies.md` carries the measurement as its first gotcha.

**Status (2026-09-25): partly addressed.** The "nothing in code" line above is out of date. `authored_checks.repeated_quote_findings` (RM17) reaches `lint_rows` and `validate_module` as a `just-module-creator` finding. Still unverified: whether `registry_check`'s server-side verdict mentions quotes at all. Its result is still the projected verdict and nothing else.

**Decided (lead, 2026-12-15):** the open half is a probe, handed to the tester: run `registry_check(target="test", literature=true, strict=true)` on a title-quote module on today's polygon (format 0.11) and read whether `titles_as_quotes` or the repeated-quote warning reaches the result. If it does, this entry closes; if not, our `registry_check` gains the offline repeated-quote finding beside the verdict.

**Probed (tester, 2026-12-15 18:24Z, plugin 0.48.38, polygon 0.38.3 on format 0.11.0): silent, so the second branch
holds.** `registry_check(namespace="test-sheep", name="test_aggression_anger_baseline", target="test",
literature=true, strict=true)` on `data/interim/r68_f44_baseline` (a copy of `baseline_original`: 69 rows, three
distinct quotes, each its PMID's title; 65 rows share 29500382's "Item-level analyses reveal genetic heterogeneity in
neuroticism."). 93 s; `verdict: true`, `blocking: []`, `non_blocking: []`, `unchecked: []`. No `titles_as_quotes`, no
repeated-quote finding. Three warnings only: `sources.csv` declares unused dbsnp/gnomad, no closure, and
`literature.csv`'s `quotes_authored` disagrees with `studies.csv` for all three PMIDs ("re-run the literature pass
online"), which says the pinned sidecar is stale and nothing about what the quotes are. That warning comes from the validation half;
nothing in the result shows the literature pass itself ran or what it found, though `literature=true` was asked (no
field names it, unlike `verdict_unavailable` for the network tier). The spec's files hash as before. Two earlier tries the same day: HTTP 504
`enrichment_timeout` after >120 s (~18:18Z) and 503 `enrichment_busy` (~18:20Z), each arriving as a task failure with
no `verdict` or `rerun_rather_than_fix`.

**Fixed** (2026-12-15, `RM152`): the silence was ours. The polygon's raw answer to the tester's probe carries `literature.titles_as_quotes` with all three PMIDs and `quotes_unchecked: 69` (`assets/registry_check_title_quotes`); `_preflight` read one of the registry's five optional blocks, `identifiers`, and dropped `literature`, `frequencies`, `acmg` and `pgx`. `dryrun.read_passes` now projects all five, and `passes` says what became of each, so an unasked pass, an unreachable one and a clean one read differently. `registry_check` and `registry_validate` also carry one line of our own about repeated quotes, read from the local `studies.csv`. `tests/test_dryrun.py` runs on the recorded answer and fails on the old projection; its coverage test compares the projected passes with upstream's own model. **So the sentence above that the pre-flight "cannot tell" the two specs apart was true of our result, never of the registry's.**

## F261 — `compare_to_published` says a sidecar was "removed or emptied since" when the directory it was published from never had it

**Found:** 2026-12-15 18:48Z, tester, plugin 0.48.38, polygon, host MCP, unattended · **Severity:** low (a false history, no wrong verdict) · **Status:** resolved here. Asset `assets/compare_published_server_made_sidecars`.

A spec published without a local enrich, compared with its own published version a minute later and unchanged, answers for `licensing.csv` and `resolution.csv`: *"published, and absent from this directory: removed or emptied since, so there is nothing to compare"*. Neither was ever in the directory: the registry enriched the spec while publishing and wrote both. An author reading this looks for a file they lost. The opposite arm already hedges (*"added or filled since, or empty then"*); this one has no word for the third cause, that the registry made it.

In the same result `next_step` says *"9 check record(s) differ … read their counts in `checks`"*. All nine are `right_only`: this side has no record, so nothing differs.

`content: same` and the per-file verdicts are right.

**Fixed** (2026-12-15, with RM150): the published-only arm says the table was removed since or was never here, because the registry enriches while publishing; nothing on disk tells the two apart. `next_step` counts records held by one side apart from those that moved. `tests/test_compare_published.py::test_a_sidecar_the_registry_made_is_not_called_removed`; the old code gives both wrong sentences on that fixture. Run live on the polygon against `r71_yank_b` and 0.2.0: both sentences right.

## F264 — the interval dry run tells you to set `min_score` when you already have

**Found:** 2026-12-15 19:33Z, tester, plugin 0.48.39, host MCP, unattended, rechecking F259 · **Severity:** low · **Status:** resolved here. Asset `assets/atlas_dry_run_queries_hfe`, "Recheck on 0.48.39".

`enrich_expression_effects(gene="HFE", min_score=0.4, dry_run=true)` answers word for word what it answers without `min_score`: *"That is over max_rows (50,000), which is tested only after the query has been paid for: narrow the interval or set min_score first."* An author who follows the advice and prices again is told to do what they just did, and cannot tell whether it was taken. Upstream filters by `min_score` before it tests `max_rows`, so the 3,104,745 compared with the cap is not the number the cap will see; how many rows 0.4 leaves is not knowable without the query, and the plan could say so.

**Fixed** (2026-12-15): the plan is given `min_score` and, with one set, says the cap is tested on the rows it leaves, which only the query can count. `tests/test_passes.py::test_an_interval_dry_run_hears_the_min_score_it_was_given` fails on the old code. Not run live; the plan asks the Atlas nothing.

## F263 — `module-refresh` says every derived sidecar merges, and never names the pair that is rewritten whole

**Found:** 2026-12-15 19:29Z, tester, plugin 0.48.39, installed copy, unattended, rechecking F255 · **Severity:** medium (the guide that owns re-runs; a row typed in the pair is lost) · **Status:** resolved here. Asset `assets/machine_refusal_rewritten_tables`.

The guide opens: *"A re-run does not refresh anything already recorded"* and *"Every derived sidecar is **merge-not-clobber**: an existing row is authoritative and a re-run adds to it rather than replacing it … the rule that makes these tables human-overridable"*. `clin_sig_concordance.csv` and `clin_sig_authority_calls.csv` are rewritten whole by every `enrich_module` (F253's asset, run on 0.48.37; not re-run here). Neither name, nor "concordance", appears anywhere in the guide. The router's row (fixed in F255) and `module-enrich` (*"`module-refresh` owns all of it"*) both name the exception and then send the author here, where it is denied. F255's entry called the stage guides right; that was wrong about this one.

**Fixed** (2026-12-15): the guide's opening lists three exceptions, wider than the finding: read in enricher 0.11.0, `opentargets._replace_answered` replaces every row of an answered variant, and `ld_pairs` drops a pair no study names, so a hand row is lost there too. `tests/test_skills.py::test_the_guide_that_owns_re_runs_names_every_sidecar_that_does_not_merge` fails on the old guide.

## F262 — `describe_table` says ClinVar checks `clin_sig` on a bin table, and in the same answer that nothing does; two dossiers teach the first

**Found:** 2026-12-15 18:52Z, tester, plugin 0.48.38, host MCP, unattended · **Severity:** medium (a green run reads as agreement with ClinVar on a cell nothing compared) · **Status:** resolved here. Asset `assets/describe_table_two_answers_clin_sig`.

`describe_table("heteroplasmy.csv")` answers `clin_sig` twice. The top-level `redundancy_bearing` is scoped: *"… but that checker does not read heteroplasmy.csv: it loads variants.csv only. Nothing cross-examines this column here"*. The column's own entry in `columns[]` is upstream's bare string: *"enricher.clinical.verify_clin_sig (authored call vs ClinVar's)"*. The comment above the scoping calls the bare one *"Right advice, false reason, and a false reason implies a green run was an agreement"*; it is still delivered, beside the column, where an agent filling the row reads it. Thirteen table and column pairs are affected (`clin_sig`, `doi`, `evidence_level`; the asset lists them).

The scoped answer is the true one: `enrich_module` on a module with a `pathogenic` bin at MT:3243 A>G compares 0 calls.

The dossiers split the same way. `heteroplasmy.md` quotes the bare reason as what `describe_table` prints and adds that filling the cell *"from the source that later checks it"* makes the check vacuous; `repeat_alleles.md` says the same in its column table. Neither says that nothing checks it. `activity_phenotype.md`, `copynumbers.md` and `diplotypes.md` do say so, though `activity_phenotype.md`'s column table still carries the bare reason above its own warning.

**Fixed** (2026-12-15): `_scoped_redundancy` in `tools/authoring.py` is the one source of both answers, and each `columns[]` entry is a copy of upstream's carrying the scoped reason. `tests/test_authoring.py::test_a_columns_own_entry_says_when_its_checker_cannot_see_this_table` holds the thirteen pairs, typed from the asset; all thirteen fail on the old code. `authoring_reference` carries no such reason, and `lint_rows` was already scoped. The dossiers of the five tables say that nothing compares the cell. Upstream's `hints.describe_table` still emits the bare reason per column; handed to the liaison.

## F260 — an indel row reads `gene_not_at_locus`, "predictions at that position for other genes only", when the sidecar holds the row's own gene

**Found:** 2026-12-15 18:37-18:41Z, tester, plugin 0.48.38, live Atlas, host MCP, unattended · **Severity:** medium (a false reason, and advice that loops) · **Status:** resolved here (0.48.39). Asset `assets/atlas_dry_run_queries_hfe`.

`enrich_expression_effects(rows=true)` on the HFE reference scores 11 of 13 rows and puts rs765804978 (ACC>A) and rs1199530060 (GGCACTACGTCTTA>G) under `gene_not_at_locus`. `top_expression_effects(module_rows_only=true)` then says *"the sidecar holds predictions at that position for other genes only … the row's own gene, which may never have been asked; enrich_expression_effects with rows=true asks each row's own gene"*. The sidecar's 990 rows are all HFE, three of them at each of those two positions, and `rows=true` is the call that had just run.

What is missing is the allele: every row the Atlas returned is a single-base change, so a deletion matches none. The status is given whenever the position is present and the exact key is not, with no look at which genes are there. An author reads "ask again", and nothing says this pass returned no score for a deletion. F140's fix wrote this wording for the case it does describe.

**Rechecked on 0.48.39 (tester, 2026-12-15 19:31-19:34Z, host MCP, server child from the 0.48.39 install):** holds. `top_expression_effects(module_rows_only=true)` and a live `rows=true` run on `r70_ee` (6 windows, 4.8 s) both answer `scored` 11, `allele_not_scored` 2 (rs765804978, rs1199530060), `gene_not_at_locus` 0, and `next_step` says asking again will not give an indel a prediction.

## F259 — `enrich_expression_effects(dry_run=true)` runs the whole Atlas query in the interval form, up to 47 minutes of it, and stopping the task does not stop it

**Found:** 2026-12-15 18:37-18:41Z, tester, plugin 0.48.38, live Atlas, host MCP, unattended · **Severity:** high (the call made to learn the cost spends it, and the server's memory grows until it is killed) · **Status:** resolved here (0.48.39). Asset `assets/atlas_dry_run_queries_hfe`.

The description: *"`dry_run=true` reports the cost and writes nothing"*, for a pass it prices at about 47 minutes a gene. With `rows=true` that holds. With `gene` it passes `write=not dry_run` to upstream's `enrich_expression`, which skips only the write.

1. **It queries, and reports no cost.** A 21 bp window came back with `candidates: 63`, **`written: 63`**, `rows: null`, and *"Cost only; nothing was written."* No field holds a duration or an SNV count: upstream's estimate goes to the log, which the host does not show.
2. **A whole gene is the expensive case and the natural one to price first.** `gene="HFE", dry_run=true` was still running when I stopped it two minutes in.
3. **A forgotten `end` becomes the whole gene, silently.** `chrom` and `start` without `end` is not refused: upstream uses the interval only when all three are given, and otherwise widens the gene's span by 512 kb each side. Nothing in the answer could say so, since it was still running too.
4. **Stopping the task does not stop the query.** After both were stopped, the server's resident memory went from 5.3 GB to 8.9 GB in about 95 seconds, roughly 35 MB a second and still climbing. It ignored SIGTERM for 6 seconds and needed SIGKILL, which took the plugin's tools out of the session. How far it would have grown is not known.
5. **A failed dry run says it was not one.** With `start` above `end` the Atlas refused the query and the result reads `dry_run: false`, with a warning that a data table may have been left on disk.

What holds: `use="commercial"` is refused before any fetch; the rows form's plan asks nothing; the live rows run took 8 s for 6 windows and accounts for every candidate.

**Rechecked on 0.48.39 (tester, 2026-12-15 19:31-19:34Z, host MCP, server child from the 0.48.39 install):** holds. the 21 bp dry run answers `estimated_snvs: 63` with `candidates`, `written` and `rows` null; `gene=HFE` alone answers 3,104,745 SNVs, 47.4 minutes, over `max_rows`, in one call; `chrom` and `start` without `end` is refused by name. Point 4 (a sent query is not stopped) is documented in the description and stays in [just-dna-format-pending-fixes.md](just-dna-format-pending-fixes.md) as S210. `start` above `end` and `use=commercial` were not re-run. Residual, filed as F264: the plan advises `min_score` to a call that set it.

## F257 — `registry_publish` refuses a new version of the same module when its rows did not change, so the review pass `module-revise` teaches cannot be published

**Found:** 2026-12-15 18:33-18:36Z, tester, plugin 0.48.38, polygon 0.38.3, host MCP, unattended · **Severity:** high (a taught route is closed, on both targets: the guard does not look at `target`) · **Status:** resolved here (0.48.39). Asset `assets/publish_review_pass_refused`.

`module-revise` says the duplicate gate *"exempts a later version of the same module — which is what makes a pure review pass publishable at all"*. On a copy of the spec published as `test-sheep/test_hfe_hemochromatosis@0.1.1`, with one `authorship` entry appended and every CSV byte-identical, `registry_publish(version="0.1.2")` answers *"Not published: … already holds this exact authored data as … version='0.1.1' … Change the rows, or publish a new version of the module that already has them."* Publishing a new version of that module is the call it just refused, and changing a row to get past it would be worse than the refusal.

The server allows it. Its `_reject_duplicate_content`: *"A collision under the *same* module (a later version with unchanged data) is fine and allowed"*. Our pre-flight in `registry_publish` stops on any hit from `client.is_published(spec)`, which knows no module name, so the call never reaches the server. (Read in the registry's checkout and shown by its own `would_publish_module_level: true` on this spec; the publish itself was not seen to succeed, since our guard is in front of it.)

Three more places say the same wrong thing:

- **`registry_validate` and `registry_check` contradict themselves in one result**: `module_level_clear: true` and *"Nothing module-level blocks this"* beside `blocking: ["… a publish would 409 duplicate_content, and on production that claim is permanent"]`. `_project` builds that line from `published_as`, which the server's model calls *"Informational: a hit here does not by itself predict a `409`"*; `published_elsewhere`, the subset that does, is in the installed client and unused here.
- **`registry_is_published`**: `free_to_publish: false`, and `published_as`'s description says *"Non-empty means a publish would 409"*. The tool is not told which module is asking, so it can only say who holds the data.
- The refusal prints the client's raw object (`namespace='test-sheep' name=… yanked=False`) where the other tools print `test-sheep/test_hfe_hemochromatosis@0.1.1`.

What holds: the same rows under another name are blocked, and rightly; a name mismatch is blocked by name; an invalid spec is `valid: false` with the line.

**Rechecked on 0.48.39 (tester, 2026-12-15 19:31-19:34Z, host MCP, server child from the 0.48.39 install):** holds. `r69_rv_review` published live as `test-sheep/test_hfe_hemochromatosis@0.1.2`, same `content_signature` as 0.1.1. `registry_validate` gives `blocking: []` and names 0.1.1 under `non_blocking` as a review pass. The same rows as `test_hfe_renamed_copy` reach the server and get its 409 `duplicate_content`. `registry_is_published` answers `free_to_publish` null unnamed, true for this module, null for the renamed one. The production arm was not tried (no account there). The same receipt reads `owner: sheep`, so **F22** holds too.

## F256 — two dossiers tell you to call `describe_spec_file("overrides.csv")`, which takes no argument; `module_spec.md` says no such tool exists

**Found:** 2026-12-15 18:30-18:33Z, tester, plugin 0.48.38, unattended · **Severity:** medium (a taught call that always fails, and a one-call answer hidden behind a 260k-character one) · **Status:** resolved here (0.48.39).

Probing `authoring_reference`. Its content holds: on the installed copy, every column of every table in `list_tables` matches `describe_table` / `describe_machine_table` with no difference in a shared field. What fails is who points where.

1. **An impossible call, four times.** `overrides.md` (*"confirm with `describe_spec_file("overrides.csv")` before acting on any specific cell"*, *"Ask `describe_spec_file("overrides.csv")` for the operation vocabulary"*, and "How to write one") and `locus_to_gene.md` ("Ask the live schema"). The tool has no parameters, so the call returns *"Unexpected keyword argument"*. `describe_table("overrides.csv")` answers it, `operation`'s options included. `overrides.md`'s key row names the same wrong tool without the argument, and that call succeeds with `module_spec.yaml`, which says nothing of overrides.
2. **`module_spec.md` denies the tool that answers it.** *"No `describe_table` for this file … `authoring_reference()` is the sole route … just a gap"*, and that `describe_table` *"will answer 'Unknown table kind'"*. `describe_spec_file()` returns the whole file in one call, and `describe_table("module_spec.yaml")` redirects to it by name. The dossier never mentions it, nor does `module-start`, the stage that writes the file: it sends the reader to `authoring_reference` for `authorship:`'s roles (`logs.md` does too, twice), which `describe_spec_file` lists with `kind`'s seeds.
3. **What following them costs.** `authoring_reference()` returned 259,613 characters on this host: over the result limit, spilled to a file as one JSON string inside another. `schemas=true` is larger (326,488 characters). `gene_metrics.md` ("Ask the live schema": *"Use these instead"*) and `resolution.md` ("The other live-schema routes") also end on it, while their own headers name `describe_machine_table`, which answers in one ordinary result.

Not a pointer fault, so separate: `verification.json` has no other route. `describe_machine_table("verification.json")` is *"Unknown table"*, so `verification.md` is right to name `authoring_reference`, and its fields and 28 check names can only be had from the spilled file.

**Rechecked on 0.48.39 (tester, 2026-12-15 19:31-19:34Z, host MCP, server child from the 0.48.39 install):** holds. read on the installed copy: no skill gives `describe_spec_file` an argument; `overrides.md` and `locus_to_gene.md` name `describe_table("overrides.csv")`; `module_spec.md`, `module-start` and `logs.md` name `describe_spec_file()`; `gene_metrics.md` and `resolution.md` end on `describe_machine_table`.

## F255 — the `create-module` router still says every sidecar merges, after F253's fix named the exception

**Found:** 2026-12-15 17:45-18:16Z, tester, plugin 0.48.38, installed copy, unattended · **Severity:** low (a routing line; the stage guides it routes to are right) · **Status:** resolved here (0.48.39).

F253's fix says *"`enrich_module`'s note, `refresh_sidecar`'s description, `DOMAIN.md` and the enrich guide stop saying every sidecar merges"*. The router's row for *"re-running something that already ran"* still reads *"every sidecar merges rather than clobbers, so a plain re-run refreshes **nothing** and says so quietly"*. A plain `enrich_module` re-run rewrites `clin_sig_concordance.csv` and `clin_sig_authority_calls.csv` whole (F253's asset), so for those two a re-run refreshes everything, and a row typed there is gone.

**Rechecked on 0.48.39 (tester, 2026-12-15 19:31-19:34Z, host MCP, server child from the 0.48.39 install):** holds. the router's row names the concordance pair as rewritten whole. Residual, filed as F263: the guide that row links to still says every derived sidecar merges.

## F254 — `verify_artifact` names only the first bad file of each part, and `checked` says the whole part was hashed

**Found:** 2026-12-15 17:45-18:16Z, tester, plugin 0.48.38, host MCP, unattended · **Severity:** low (every bad part is named, so `verified: false` is right; which files to repair is not) · **Status:** resolved here (0.48.39). Asset `assets/verify_artifact_unhashed_inputs`, section "Recheck on 0.48.38".

The description: *"Past the artifact, every bad file is named."* On copies of `r66_va_oneinput` (`studies.csv` deleted, otherwise intact): with three derived sidecars tampered (`resolution.csv`, `gwas_effects.csv`, `clin_sig_concordance.csv`, a CRLF appended to each), the message names `studies.csv` missing and `resolution.csv` only, and `checked` lists `"derived (6 of 6 on disk)"`. With `variants.csv` tampered beside the missing `studies.csv`, the message names `variants.csv`, `resolution.csv` and `README.md`, and drops `studies.csv`, which on its own copy fails by name (*"input file missing on disk: studies.csv"*). Upstream's check stops at the first mismatch, and each part is now one call. Copies `data/interim/r68_va_*`.

**Rechecked on 0.48.39 (tester, 2026-12-15 19:31-19:34Z, host MCP, server child from the 0.48.39 install):** holds. `r68_va_multi` names `variants.csv`, the missing `studies.csv`, `resolution.csv` and `README.md`; `r68_va_twoderived` names `studies.csv` and all three tampered sidecars.

## F111 — a published card says 24 quotes were read and missed when none could be checked (upstream `S109`)

**Found:** 2026-09-24, reading back `test-sheep/test_late_onset_alzheimers_kunkle2019@0.1.0` ·
**Severity:** medium · **Status:** resolved here (0.48.38); was format-tree `S109`, accepted 2026-09-24 as
their `RM256`, which shipped; its root on the fetch side is `S110` (`F108`).
**2026-09-27:** format 0.7.1 (installed) shipped only RM264, the descriptions: `quotes_found` and
`quotes_unchecked` now send a reader to `abstract_only_count`. The shape is kept for 0.7.x, so
`skills/module-publish/SKILL.md`'s read-back step now carries the sentence.

`enrich_literature_pass` reported `quotes_unchecked: 24`. The manifest it fed reports
`quotes_found: 0, quotes_unchecked: 0`, because an abstract-only row stores `quotes_found=0` rather
than null, and the compiler counts only nulls as unchecked. Our tool reports the pass's own number,
which is right. The published record doesn't match it, and only `abstract_only_count: 1` beside it
says why. Nothing to change on our side. `module-publish`'s read-back step is where an author would
notice, so if upstream keeps the shape, add one sentence there.

**Fixed (lead, 0.48.38, 5091d05):** upstream's RM256 shipped the denominator (`quotes_checked`, on the pass result
and the manifest), and `enrich_literature_pass` now reports it; `module-publish`'s read-back step and the quoting
guide read `quotes_found` against it instead of inferring from `abstract_only_count`.

## F86 — LitVar2 is the rsID↔CAID bridge we lack, and it is DEFERRED to upstream's 0.7

**Not a defect. A probed capability, parked deliberately on 2026-09-01** so the notes are not
re-measured. Upstream is building it as **`RM167`**; the right move here is to consume theirs rather
than ship a second client. **Do not start this without checking `RM167`'s state first** — and check
the *installed* package, not their tree.

> **Checked 2026-09-03: BUILT in their `0.7` branch, and NOT installable.**
> `enricher/src/just_dna_enricher/litvar.py` exists on branch `0.7` with 31 tests, a recorded fixture
> slice and a `just-dna-enricher litvar coverage` CLI command. **But 0.7.0 is in-tree only** — the
> newest tag is `v0.6.6`, PyPI's newest is `0.6.6`, and `from just_dna_enricher import litvar` raises
> in our venv. This is §8's *fixed in tree ≠ released* state, so nothing can be wrapped yet.
>
> **It covers everything below and more.** `LitvarClient` is the reusable primitive: `node(id)` returns
> the raw record where `clingen_ids` lives (rsID → CAID), `allele_node(caid).rsid` goes the other way,
> `pmids(node_id)` is the literature axis, and `gene_nodes(gene)` wraps the repr route through
> `ast.literal_eval`. Both of our corrections are independently theirs, and their `LITVAR_API_BASE`
> comment records the same wrong-base trap costing them two hours.
>
> **Two things a consumer must not assume.** The field is `clingen_ids` **plural** on `variant/get`
> and `clingen_id` **singular** on `autocomplete`; `LitvarNode.parse` reads only the singular, so
> `position_node(rsid).clingen_id` is `None` and the conversion runs through `node()`'s raw dict —
> which their docstring states outright. And their entry point `check_literature_coverage` is a
> **coverage checker that writes an attestation and no rows**, not a conversion tool: it answers
> *allele-resolved / position-only / absent* per locus. The client is what we would wrap; the pass is
> not.
>
> **No overlap with our 0.30.0 work.** Their `ClingenAlleleClient.resolve()` is CAID → coordinates;
> our `lookup_allele_identity` is HGVS → CAID. Opposite directions, and both are wanted.

**Why it was worth probing at all.** `lookup_allele_identity` (0.30.0) answers *what allele does this
HGVS name*, in CAIDs. `lookup_variant` answers *what is at this rsID*. **Nothing joins the two**, and
LitVar2 does: `variant/get/litvar@rs1801133##` returns `clingen_ids: ["CA170990"]` beside the rsID,
the gene, `hgvs: c.677C>T` and `1:11796321`. That is the conversion the identity work left open, plus
a literature axis — 8,951 PMIDs on that rsID, variants indexed *as mentioned in papers*, which a
keyword search does not reach.

**What the probe established, all against the live service:**

- **The base URL is `https://www.ncbi.nlm.nih.gov/research/litvar2-api`.** The `bionlp/litvar2/api`
  path 404s; `bionlp/litvar/api/v1/` exists, is a *different* Django app, and its `entity/` routes
  502 or time out. Its `health/` answers `{"healthcheck": "OK"}` while `entity/search` is down, so
  **that health endpoint does not cover the routes anyone would call.**
- **A LitVar id has SLOTS**, `litvar@<clingen_id>#<rsid>#<gene_id>`, unfilled ones collapsing to a
  bare `#`. So `litvar@rs1800562##` is the **position** node and `litvar@CA113795#rs1800562##` is the
  **allele** node beside it — two records, not one id with a suffix. Reading the trailing `##` as
  decoration is the misreading upstream's own earlier draft made, and it produced the opposite
  conclusion about whether the source is adoptable.
- **The tiers answer differently and the answerable tier is a property of the locus.** BRAF
  `rs113488022` carries three CAIDs — three ALTs at one position. HFE `rs1800562`'s allele node
  returns `clingen_ids: None` and `data_clinical_significance: None` where its position node returns
  both.
- **`data_clinical_significance` is position-level only.** Populated on position nodes, `None` on
  every allele node measured. It is a verdict channel, and it is **not usable as an allele
  authority** — on a multi-allelic rsID it is not a claim about the author's allele. It would also
  land in `clin_sig`, which `enricher.clinical.verify_clin_sig` checks against ClinVar, so writing it
  from here makes that check compare a convention against itself.
- **`variant/search/gene/<GENE>` returns line-delimited Python `repr()`** — single-quoted keys —
  under `Content-Type: application/json`. `.json()` raises `JSONDecodeError`. MTHFR: 1,526 lines.
  The other endpoints are well-formed JSON. **Pinned before anyone writes a client.**
- **`variant/get/<id>/publications` returns `{pmids, pmcids, pmids_count}`** — bare id lists, 8,951
  and 4,585 for `rs1801133`. Corpus-sized, and a PMID list is not a table kind.

**Terms are NCBI's policy rather than a licence**, so there is no `licensing.csv` row to write from
it and no gating axis to declare — which is itself a thing to state rather than leave blank.

**Status (2026-09-25): partly addressed.** 0.7 is installed now (enricher 0.7.2, `just_dna_enricher/litvar.py` under `.venv/site-packages`), and the coverage pass is wrapped as `check_literature_coverage` (`tools/checks.py`, commit `c8c1076`). The rsID↔CAID join through `LitvarClient.node()` / `allele_node()` is still not on our surface: `lookup_allele_identity` goes from HGVS to CAID only.

**Corroborated 2026-12-15 (tester, 0.48.34, host MCP), with a case where the join is the only way forward.** F231's
three BRCA founder variants have no rsID in the `draft_from_clinvar` rows. `lookup_allele_identity` on
`NM_007294.4:c.68_69del`, `NM_007294.4:c.5266dup` and `NM_000059.4:c.5946del` registers all three (CA003783,
CA003404, CA023403), each with `dbSNP` in `external_records`. The answer names the database and drops its
identifier, and it gives no coordinate either: `alleles.py` keeps only the names of `externalRecords`
(`sorted(str(k) for k in external)`). Going from a name to an rsID still works on our surface by a second route:
the coordinate from the draft row, then `lookup_variant` (17:43124027 ACT>A gives `rsid_candidates: [rs80357914]`).
The allele tool alone, given only a name, stops at the CAID.
The rest of the call held: `185delAG` is `malformed` with "not a negative", `NM_000410.4:c.845A>G` is
`reference_mismatch` naming G, the `delAG` spelling collapses onto the same CAID as `del`, and four distinct
alleles give `collapsed: false` with the judgement note.

**Fixed (lead, 0.48.38, 8ed07af):** the half the tester's corroboration hit. `lookup_allele_identity` now returns
`rsids`, read from the registry's dbSNP record of the allele (CA003783 → `rs80357914`), so a variant known only by
name reaches `lookup_variant(rsid=...)` in one more call; an entry without an integer `rs` is skipped, not parsed from
its URL. Tried live on CA003783. Residual: the other direction, rsID → CAID through upstream's
`LitvarClient.node()`, is still not on our surface; it is RM151.

## F253 — `describe_machine_table` tells you to mark a hand-written row in tables that drop it, or refuse the marker

**Found:** 2026-12-15 17:10-17:15Z, tester, plugin 0.48.37 (format 0.11.0), host MCP, unattended · **Severity:**
medium (followed as written, an author's edit is silently erased on the next `enrich_module`, or the module stops
validating) · **Status:** open; ours (`tools/authoring.py` `_MACHINE_REFUSAL`, one text for every sidecar, and
`refresh_sidecar`'s "Every derived sidecar is merge-not-clobber"; to the lead), with an upstream half (`authority`
offers `manual` on a table rewritten whole; to the liaison). Asset `assets/machine_refusal_rewritten_tables`.

The `refusal` under every sidecar's name: *"the passes MERGE … a value you type survives every later run … MARK IT:
`source` is that marker … a row marked that way is one refresh_sidecar can recognise and protect."* Under
`clin_sig_concordance.csv`, `refresh_sidecar` answers on the same server: *"rewritten whole rather than merged … holds
no curation to lose — the judgement … goes in `overrides.csv`, never here."* Followed literally: a `source` column
there makes strict `validate_module` refuse (*"Extra inputs are not permitted"*); an `authority=manual` row in
`clin_sig_authority_calls.csv` and an `opposed` edit are both gone after an online `enrich_module`, while the
control (`source=manual` in `resolution.csv`) survives. `enrich_module`'s own `note` on that run: *"An existing sidecar is authoritative and merged, never
clobbered."* `refresh_sidecar` refuses 7 of the 14 (all called). The text came in with d0e73ce (RM15) as a fix aimed at
`resolution.csv`. Missed by my own 02:53Z probe of
this tool ("hold, no finding").

**Fixed (lead, 0.48.38, f971230):** the concordance pair gets its own refusal (rewritten whole, no `source` column, the judgement goes in `overrides.csv`), named by `refresh.REWRITTEN_WHOLE`; `enrich_module`'s note, `refresh_sidecar`'s description, `DOMAIN.md` and the enrich guide name the exception. The upstream half (`authority` offering `manual`) is compiler S208, answered on their main, not in what we install.

**Rechecked on 0.48.38 (tester, 2026-12-15 17:45-18:16Z, host MCP, server child from the 0.48.38 install):** both tables' `refusal` reads as above; `resolution.csv` keeps the merge text, and every sidecar still served it has a `source` column (the installed compiler's `DERIVED_TABLE_MODELS`: only the pair lacks one). Residual, filed as F255: the `create-module` router still says *"every sidecar merges rather than clobbers"*.

## F252 — a draft into an empty spec reports 218 rows `already_present`, described as rows "you already had"

**Found:** 2026-12-15 17:03-17:05Z, tester, plugin 0.48.37 (compiler 0.11.0), host MCP, polygon · **Severity:** low
(a counter read as "your spec already had these", which the skills say to ignore) · **Status:** open; ours (the
descriptions and skills; to the lead), with a question for upstream on whether a repeat's cells are compared (to the
liaison). Asset `assets/remote_draft_civic_vhl`, section "Recheck on 0.48.37".

Into header-only `variants.csv` and `studies.csv`, `remote_draft(civic, VHL)` and `draft_from_civic(offline)` both
answer `already_present`: variants 218, studies 11. Upstream's `append_partial_rows` counts a candidate whose key an
earlier candidate of the same draft took, and puts it there without comparing cells. Our words for the field:
*"Rows the spec already carried, left exactly as they were"* (`DraftArchiveReport`), *"Rows the source proposed that
you already had"* (the drafter), *"inert … Ignore it"* (`module-draft`, `module-refresh`), and `remote_draft`'s
"drafting twice … `already_present` and `differs` are how that shows up". Not checked: whether the 218 carry cells
that differ from the row kept.

**Fixed (lead, 0.48.38, f971230):** the drafter's and `remote_draft`'s `already_present` descriptions name both cases (a key the spec held, or an earlier row of the same draft, dropped without comparing cells); `module-draft` says a repeat is not inert and to read the dropped items at the source, and `module-refresh` and `module-revise` point to it. Upstream answered S207 as RM562 (every CIViC repeat differs).

**Rechecked on 0.48.38 (tester, 2026-12-15 17:45-18:16Z, installed copy):** the two field descriptions and the three skills read as above; none of the old phrases (*"you already had"*, *"already carried"*, *"Ignore it"*) is left in `src/` or `skills/`. Descriptions only, so nothing to call. Residuals: none here; RM562 is upstream's.

## F251 — F241's fix: a `<<REPLACE>>` in `module_spec.yaml` still enriches green, and the refusal's row number matches no other tool

**Found:** 2026-12-15 17:02-17:05Z, tester, plugin 0.48.37, host MCP, unattended · **Severity:** low (validate and
compile still refuse) · **Status:** open; ours (`passes.placeholder_cells`, `enrich_module`'s description; to the
lead). Asset `assets/enrich_passes_placeholder_in_studies`, section "Recheck on 0.48.37".

The description still says *"a `<<REPLACE>>` anywhere makes this refuse"*. The scan reads upstream's `DRAFTABLE`
tables only, so the HFE reference with `module.title: '<<REPLACE>>'` (the stub `scaffold_module` writes) answers
`success: true` and rewrites five files; `validate_module` refuses it by name. On a `studies.csv` stub the refusal
says `studies.csv:19:pmid`: line 19 is another row; `validate_module` says line 20, `lint_rows` `row: 1, line: 3`
on two rows (0-based row). The refusal points at `lint_rows` for the cell, which numbers it differently.

**Fixed (lead, 0.48.38, f971230):** the spec is read through upstream's `reject_template_placeholders`, and a cell is numbered as `validate_module` numbers it.

**Rechecked on 0.48.38 (tester, 2026-12-15 17:45-18:16Z, host MCP):** fresh copies of `r66_stub_title` and `r66_stub_s` (`data/interim/r68_stub_*`): `enrich_module(offline=true)` refuses both, *"… in module_spec.yaml: module.title"* and *"studies.csv line 20: pmid"* (line 20 holds the stub, column 5 is `pmid`); each directory's hashes equal its copy before the call, so *"Nothing was written"* holds. Residuals: none.

## F250 — `verify_artifact`'s `checked` lists the README, inputs and sidecars when it stopped at the parquet

**Found:** 2026-12-15 17:04Z, tester, plugin 0.48.37, host MCP, unattended · **Severity:** low (an early failure
names one file; the list beside it says the rest were hashed) · **Status:** open; ours (`_verify_coverage`,
`VerifyResult.checked`; to the lead). Asset `assets/verify_artifact_unhashed_inputs`, section "Recheck on 0.48.37".

`checked`: *"What was re-hashed"*. A copy with `weights.parquet` and `README.md` both tampered answers `verified:
false`, names `weights.parquet`, and lists `inputs (3 of 3 on disk)`, `derived (6 of 6 on disk)` and `readme` in
`checked`. Upstream's `verify_manifest` raises at the first mismatch, the parquet, before any of them; `checked` is
computed from the directory before the call.

**Fixed (lead, 0.48.38, f971230):** on a failure the artifact is checked alone; if it fails, the rest moves to `not_checked` as not reached, and if it holds each part is hashed on its own.

**Rechecked on 0.48.38 (tester, 2026-12-15 17:45-18:16Z, host MCP):** `r66_va_two` (parquet and README tampered) now answers `checked: ["artifact files (7) and artifact.digest"]` with `inputs`, `derived` and `readme` under `not_checked` as *"not reached"*. With the parquet intact, a bad input, a bad sidecar and the README are each named. Residual, filed as F254: within one part only the first bad file is named, while `checked` reports the whole part hashed.

## F107 — a session's MCP server dies mid-run when `uv sync` swaps its venv, and nothing says so until the next call

Same day, on the session that adopted fastmcp 4. The plugin's server process imports lazily, so
after `uv sync` replaced fastmcp 3 with 4 under it, every tool answered *No module named
'fastmcp.server.tasks.routing'* — a message about a package, from a tool the caller asked about a
module. `/reload-plugins` fixes it and the rule is simply *reload after a sync*; the finding is that
the error names nothing the caller can act on. The workaround that let the run continue is worth
keeping: a forty-line script that builds the server in-process and drives tools through
`fastmcp.client.Client(server, mode="legacy")` is the whole product surface without the host, and
it is what the unattended run used for every call above.

**Status 2026-09-24: documented, not fixed.** `SYMPTOMS.md` now maps the message to the cause and to
`/reload-plugins`, so an agent that looks it up has the repair. The message itself is unchanged: a
middleware translating `ModuleNotFoundError` would run inside the same swapped environment and can
fail the same way, so it is not worth building on a guess. The durable fix would be a host-side
notice that the plugin's venv changed — a Claude Code / Codex behaviour, not ours.

**Closed (lead, 2026-12-15):** nothing more is ours. `SYMPTOMS.md` maps the message to `/reload-plugins`, and CLAUDE.md
§11 says to reload after `uv sync`. A translating middleware would run in the same swapped environment, and a notice
that a plugin's venv changed is the host's to give.

## F121 — when the seats restart together, every one of them starts without the plugin, and stays without it

**Found:** 2026-11-07, by the tester seat, twice in one day · **Severity:** medium · **Status:** resolved: the kit's repair shipped (L62).

The plugin runs from this checkout, and every seat session starts its own server with
`uv run --no-dev --project . just-module-creator stdio`. Claude Code gives a server 30 s to answer
`initialize`. When the machine is quiet, the server answers in 7.7 s. Measured at 14:40 UTC: the sync
check takes 0.03 s, `import just_module_creator.server` 2.2 s, and `build_server()` 2.4 s. That is about
4× headroom, and both real restarts used all of it:

- **13:51 UTC**: every repo's sessions and watchdogs restarted at once (the kit's pin moved to v0.1.140).
  The liaison's server timed out (`a85b4db8`). The tester's session started at 13:58 and never tried: it has
  no connect log at all, because the host keys a cached failure to the project.
- **16:22 UTC**, after a reboot (kernel 7.2.12 → 7.2.15): the lead (`a8d51777`), the tester (`4d89cf0e`) and
  the liaison (`a85b4db8`) resumed within two seconds of each other. All three of this server's connects
  timed out at 30 s, on a cold page cache with three imports of the toolchain running at once.

The host message says *"retries automatically in 15 min"*, and no retry was logged in 46 min. A session cannot
type `/mcp`, so until v0.1.141 of the seats kit (`watchdog.sh reload --mcp`) the person was the only way back.
The cost is a whole unattended stretch spent by every seat without the product, which is exactly when the seats
are meant to work. The logs are under
`~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`.
They record the host's side only: no server stderr, so where the 30 s went is not recorded.

Candidate repairs, none applied, each with its cost:
- **Raise `MCP_TIMEOUT`** in the clone's tracked settings. This is one line. It hides a start that has become
  slow, and it is the person's setting, not ours.
- **Answer `initialize` before importing the toolchain** (lazy imports behind the listing). This wins the race
  under any load, but the tool listing is generated from the live models, so the listing itself would still
  wait. It also sits against the "never an inline import" rule (§2), so it needs a decision first.
- **The kit retries a failed server at resume** (`reload --mcp` from the resume hook). This repairs it for every
  repo, so it belongs on the kit's issues if it is wanted.

**Lead, 2026-11-07:** the third is filed as kit #300 (the resume hook queues `reload --mcp` for a seat whose
plugin server failed, or spreads one clone's resumes). The first is the person's setting and the second needs
§2 reopened, so neither is taken while the kit's answer is pending. Until then a seat that finds the server
missing runs `watchdog.sh reload --mcp` itself (kit v0.1.141).

**Measurement (lead, 2026-11-15):** first `initialize` after a long test run took 35 s, then 15.7 s, then 6.0 s
warm. That fits the cold-cache reading above. The cause is not established: the lead first named a dev-group
resync by `uv run`, then withdrew it, because `uv run --no-dev` syncs inexactly, left pytest and ruff installed,
and its stderr showed no install or uninstall.

**A headless session hits it too (tester, 2026-11-18, just after 0.48.14 shipped):** `claude -p --plugin-dir` this
checkout reported the server `CONNECT_TIMEOUT` after 30 s and ran without its tools. A retry 15 s later failed at once:
the host caches a failed connect for about 15 minutes, so one slow first start costs every session on that
configuration a quarter of an hour. Measured right after, by hand, `initialize` answered in 2.5 s and 2.9 s. Same
shape as above: slow once, fast after, cause not established.
A second occurrence, 2026-11-18 evening, on main 069e6a9 with no release in between: the first headless session
since about 12:40 timed out after 30 s, and a by-hand `initialize` straight after answered in 3.8 s. So it is not
tied to a release; the common factor so far is the first start after a long idle gap.
**Lead, 2026-11-24:** the lead's session still reported `CONNECT_TIMEOUT` after each of the day's `/reload-plugins`
(kit pins v0.1.266 to v0.1.273), so a reload brings the cached failure along rather than retrying it. By hand, straight
after: `initialize` in 16.7 s, then 2.4 s. Kit #300 is still unanswered; the session queued `watchdog.sh reload --mcp`, and its `/mcp reconnect all` brought the server back (v0.48.20).

**Fixed (lead, 2026-12-15):** the third repair shipped in the kit as L62 (v0.1.145, kit #300 closed 2026-11-28): a
resumed seat whose plugin server timed out gets `/mcp reconnect` typed for it. The 2026-11-24 entry above is that repair
working. The first two stay declined: `MCP_TIMEOUT` is the person's setting, and answering `initialize` before the
imports would reopen §2's inline-import rule for a race the kit now recovers from. Why a cold first start sometimes takes
over 30 s is still not established.

## F169 — a round's version pin can't see a commit landed between its runs, so "one build" doesn't hold

**Found:** 2026-11-19, benchmark round 4 · **Severity:** medium for the benchmark · **Status:** resolved here (`docs/BENCHMARKING.md` is the runbook)

`docs/BENCHMARKING.md` step 1: *"Pin the version. Every run in a table must be one build … Put the expected version
in the prompt and have the agent stop if the MCP server reports another."* Round 4's runs ran `claude -p` from this
shared checkout, one after another. Each session started a fresh server from the working copy, so each picked up
whatever was on `main` when it started. Run c started at 00:09Z, nine minutes after 59e11d5 (F167's text changes in
`provision_caches` and the `module-start` guide). It read that guide and called that tool. It still reported
"plugin v0.48.15", as a and b did, because the version string only moves at a bump. Run d started from 5a5a031, with
54134ca also in. The pin caught nothing because there was nothing it could catch.

Pitfall 2 covers the opposite case, a fix that doesn't reach a running server. This one is a commit that does reach
the next run while the version string stays the same. In this round the extra commits touch nothing that feeds a
module cell, so the scores stand, but nothing in the procedure would have noticed if they had. A run that starts from
a tree held at the tag (a worktree, or the installed release) would close it.


**Mitigated 2026-11-19, not fixed.** `docs/BENCHMARKING.md` step 1 now records the main checkout's commit at the
round's start, asks the repository's seats to hold plugin commits, and checks after each run what landed under
`src`, `skills`, `hooks` and both manifests, naming the runs it reached. Isolation was measured and is still open:
a session started in a worktree at `v0.48.15` saw main's `provision_caches` text, because the tracked settings load
the plugin from the main checkout; `--plugin-dir <worktree>` with `--setting-sources user`, and from a directory
outside the repository, showed no plugin tools at all (the debug log lists the plugin's hooks but starts no server
for it), cause not found. The tester's `--plugin-dir` sessions this week, all from outside the repository, did get a
server every time; from inside the repository or a worktree the tracked `./` marketplace enables the same plugin
name, which may be what blocked mine. A round's cwd must stay the repository, so that is no fix for the benchmark.
Next: find why my outside-the-repository probe started no server where the tester's did.

**Fixed (lead, 2026-12-15):** closed by the 2026-11-29 switch of this repository's tracked settings to the GitHub
source (CLAUDE.md §11): a session here runs the installed copy under `~/.claude/plugins/cache/`, so a commit on `main`
reaches no run. Checked the same day: this repository's running server is `cache/just-dna/just-module-creator/0.48.38`
while `main` carried unreleased commits. A reinstall still moves the build under an unchanged version, so
`docs/BENCHMARKING.md` step 1 now pins the install's `gitCommitSha` from `installed_plugins.json` at the round's start
and checks it after each run. Why the 2026-11-19 `--plugin-dir` probe from outside the repository started no server
stays unknown; a round no longer needs it.

## F66 — `lint_rows` echoes its whole input back, and that is load-bearing

**Found:** 2026-08-21, run 2 · **Severity:** low · **Status:** resolved here.

`lint_rows` returns the entire input as `normalized_csv`. On a twelve-row slice that is
fine; on a 1,039-row module it doubles a response that is already the largest thing the
tool returns, and the run's ask was to make it opt-in.

**Left as it is, and the reason is the `alterations` list beside it.** The tool reports
what it normalised — `-2.0` written back as `-2` — and a caller applying those needs the
normalized text to apply them *to*. Defaulting the echo off would leave `alterations`
describing edits against bytes the caller no longer has, which trades a size problem for a
correctness one.

The size complaint is still real. The shape that would resolve both is a flag that returns
the normalized rows **only where something was altered**, which is neither the whole file
nor nothing — recorded here rather than built, because it is a behaviour change and this
pass was scoped to surfaces.

**Fixed (lead, 2026-12-15):** built as the shape recorded above, keyed on cells rather than on `alterations`, because
the field's own description named a repair upstream does not report (a short row comes back padded, no alteration
saying so). `normalized_csv` is null when the loader's rows hold exactly the caller's cells, row lengths included, and
the whole text otherwise. Measured on the 106 CSVs under `assets/` with no alteration: 102 echoed byte for byte, 4 by
quoting only, none by a cell, so the common case stops doubling the response. Tests:
`test_lint_withholds_the_echo_when_every_cell_reads_the_same` (red on the old code), and the padded-row and
alteration cases beside it.

## F179 — `lookup_variant` by coordinate says ClinVar was checked and returns no call, for variants ClinVar calls pathogenic

**Found:** 2026-11-30, tester, plugin 0.48.24 (enricher 0.9.0), host wire, while authoring an m.3243A>G
heteroplasmy probe · **Severity:** high · **Status:** resolved: upstream's half fixed as RM490 (format S169), the residuals settled, our descriptions reworded.

`lookup_variant` promises *"Look up one variant: its loci, alleles, ClinVar calls and rsID currency"*, and
says `start` is the number ClinVar shows. Keyed by that coordinate, it returns no ClinVar call and no locus,
while `checked` lists `clinvar`:

| key | `clin_sig` | `loci` | `checked` | `rsid_candidates` |
|---|---|---|---|---|
| `rsid=rs1800562` (HFE C282Y) | pathogenic, 2★ | 6:26092913 G>A,T | `ensembl` | — |
| `chrom=6, start=26092913, ref=G, alts=A` | **none** | **none** | `clinvar`, `ensembl` | rs1800562 |
| `rsid=rs199474657` (m.3243A>G) | pathogenic, 3★ expert panel; likely_pathogenic, 3★ | MT:3243 A>G,T | `ensembl` | — |
| `chrom=MT` (or `chrM`), `start=3243, ref=A, alts=G` | **none** | **none** | `clinvar`, `ensembl` | rs199474657 |

Both answered `route.answered_by: local`. On the coordinate key the only clinical advisories left are
PubMind's: for C282Y, *conflicting (6), benign (2), uncertain_significance (4)*; for m.3243A>G,
*uncertain_significance*. So an author working from a position, which is how mtDNA and a VCF-first author
work, reads "ClinVar checked, nothing" beside an LLM's "benign/conflicting" for a well-known pathogenic
variant. The `rsid_candidates` field names the rsID that would have answered, and nothing says to pivot to it.
A second oddity in the same calls: the rsID key, which did get ClinVar's call, leaves `clinvar` out of `checked`.

**Layer.** Our tool passes the enricher's answer through unchanged on the local route. Reproduced in-process
on the installed `just_dna_enricher.lookup.lookup_variant` 0.9.0, offline and online, with and without
`ref`/`alts`: same four answers. With `rsid` and the coordinate together, the call returns the ClinVar call.

**Reproduce:** `lookup_variant(chrom="6", start=26092913, ref="G", alts="A")` against
`lookup_variant(rsid="rs1800562")`.

**Recheck 2026-12-07, release 0.48.27 (enricher 0.10.0, RM490): the ClinVar call holds.** By coordinate,
`lookup_variant(chrom="6", start=26092913, ref="G", alts="A")` returns `pathogenic`, 2★ (VCV 9), and `chrom="MT",
start=3243, ref="A", alts="G"` returns `pathogenic`, 3★ expert panel (VCV 9589); our interim warning is gone.
Two smaller things stand: on a coordinate key `loci` is still `[]` and `rsid` null (the rsID is only in
`rsid_candidates`), and the rsID key still leaves `clinvar` out of `checked` while returning ClinVar's calls
(`rs137852556`: `checked: ["ensembl"]`, two ClinVar calls).

**Not decided here** (the lead's): whether our side owes anything before upstream answers, such as a pivot on
a single `rsid_candidates` entry or a `next_step`. The tester only records.

**Fixed (lead, 2026-12-15):** the ClinVar call was upstream's, fixed as RM490 (enricher 0.10.0, in our lock since
0.48.27; our interim warning came out then). Both residuals are settled, re-run on enricher 0.11 offline with the same
four answers. `loci: []` and `rsid` null on a position key are RM125, by design: a position answers with rsID
candidates, and one position can carry several, so no pivot here. `checked` per question was declined by their pm
(RM490's residual): `checked` names the lanes that answered the coordinate question, and the clinical leg now says in
`findings` whether it asked (an rsID with no ClinVar record, rs9939609, gets "ClinVar holds no record at
16:53786615 T>A"), so nothing is owed upstream. Ours was the description: `checked` ("tiers consulted"),
`rsid_candidates` ("alternate rsIDs") and the tool's docstring now say what a position key returns.

## F22 — `published.json`, the receipt we tell the author to commit, records `owner: null`

**Found:** 2026-08-11, rehearsing `test-sheep/fto_bmi@1.0.0` · **Severity:** low · **Status:** resolved here (`registry_publish`, `_record_receipt`).

`registry_publish` says *"Identity recorded in published.json; commit it with the spec"*, and the file
it writes carries:

```json
{ "target": "test", "canonical_id": "test-sheep/fto_bmi@1.0.0", "owner": null, … }
```

`owner` is null in both the tool result and the committed receipt. The registry does know it — a
`registry_get_module` on the same module one call later reports `"owner": "sheep"`, and
`registry_claim_namespace` had already returned `{"namespace": "test-sheep", "owner": "sheep"}`. So the
value was available on the claim and is absent from the publish payload we persist.

Low severity because nothing depends on it and `canonical_id` carries the namespace, from which the
owner is recoverable via the registry. Worth fixing because the receipt's whole job is to be the local
record of what was published where, and "who published it" is a field it declares and then leaves
empty — a reader cannot tell an unowned module from a dropped field.

Probably the same root as `F15` (no enumerated client-surface contract for the registry client): the
publish response shape is read defensively and `owner` may simply not be on it. If so the fix is to fill
the receipt from the claim/whoami we already hold rather than from the publish response — but confirm
where the null originates before choosing, because `research.py::_module_card`'s defensive projection is
deliberate and must not be tightened on the strength of undated client docs.

**Related payload inconsistency, same call, not filed separately:** the top-level `resolution` block
reports `sources: ["clinvar"]` with a signature, while `versions[0].resolution` reports `sources: []`
and `signature: null` for the same version. Ours is the read side only; noting it here so the next
reader of that payload does not treat the nested copy as authoritative.

**Status (2026-09-25): still open, cause located.** The null comes from the model. Installed format 0.7.0's `just_dna_format.manifest.Identity` has no `owner` field (`namespace, name, version, version_coerced_from, canonical_id`), so `_record_receipt`'s `getattr(identity, "owner", None)` is always `None`. To fill it, take the owner from `registry_whoami` or the claim, not from the publish manifest.

**Fixed (lead, 2026-12-15):** the null came from reading `identity.owner`; format's `ModuleManifest` (0.11) carries
`owner` at its own level, which the server stamps. `registry_publish` now takes it from there and, only when the
answer names none, reads the module card once (`get_module`'s `owner`); a failed read leaves it null and the message
says so. Not `whoami`: an org namespace's owner is not the publishing account. Test
`test_the_receipt_names_the_owner_the_registry_stamped` (three cases) failed on the old code; the `FakeIdentity`
fixture that carried an `owner` the real model lacks lost it. The nested `versions[0].resolution` note above is
unchanged. Not run live with a publish.

## F185 — the placement witness answers `unplaced` when ClinVar holds only some of a row's alts, the authored one included

**Found:** 2026-12-01, tester, plugin 0.48.25 (enricher 0.9.0), reading `resolution.csv` in the SHOX probe ·
**Severity:** low · **Status:** resolved upstream as scoped (RM493, in our lock since 0.48.27); was upstream's (enricher RM267 witness). Neighbour:
upstream RM448 (the witness reading another alt of a multi-allelic indel site as a disagreement).

`placement_verdict` is documented as *"`unplaced` means the witness holds no placement of this allele, so the
row has one witness only"*. Measured on enricher 0.9.0:

| rsID | row's `alts` | ClinVar holds | verdict |
|---|---|---|---|
| rs137852556 (SHOX) | C>A,G,T | C>T, the authored allele (VCV 9878, 2★), and C>G (no rsID); not C>A | `unplaced` |
| rs137852552 (SHOX) | C>A,T | C>T, the authored allele (VCV 9872, 2★) | `unplaced` |
| rs421016 (GBA1), control | A>C,G | A>C and A>G | `same_event` |
| rs2395029 (HCP5), control | T>G | T>G | `same_event` |

So a multi-allelic row is not the trigger; a row with an alt ClinVar lacks is, even when ClinVar holds the
allele the row authors. Upstream's own `hfe_hemochromatosis/resolution.csv` (their v0.8.3 tag) shows the same
split: rs1800562 at 6:26092913 G>A,T, which ClinVar holds as G>A only, reads `unplaced`. Nothing gates on it
today; upstream's RM449 answer proposes `same_event` as the tie-breaker for an indel genotype two spellings
host, which such a row would then never win.

**Reproduce:** `data/interim/test_shox_par/resolution.csv` and `data/interim/test_witness_ctl/resolution.csv`
(the control, enriched 2026-12-01); ClinVar's rows from `clinvar-*.parquet` by `rsid`.

**Recheck 2026-12-07, release 0.48.27 (enricher 0.10.0, RM493): resolved as upstream scoped it.** On fresh copies
(`data/interim/r27_honest`, `r27_ctl`) the values do not move, by design: both SHOX rows still read `unplaced`, and
rs421016 and rs2395029 read `same_event`. What moved is the wording, read through `describe_machine_table`:
`placement_verdict` is now *"What `placement_witness` answered about every ALT this row lists … `unplaced` when some
ALT has no placement by the witness (it may hold the others) … A multi-allelic row whose witness holds only the
allele a module is about reads `unplaced` (RM493)."* The per-ALT verdict, the finding's option (a), is recorded and
not placed upstream.

**Resolved upstream as scoped (lead, 2026-12-15):** enricher RM493 (0.10.0, in our lock since 0.48.27) documents
`unplaced` as "some ALT has no placement by the witness"; the tester's recheck of 2026-12-07 above read it through
`describe_machine_table`. The per-ALT verdict, the finding's option (a), is recorded upstream and not placed; nothing
here gates on the value.

## F180 — a `heteroplasmy.csv` that names no variant compiles strict, and its warning says it joins by an rsID it does not have

**Found:** 2026-11-30, tester, plugin 0.48.24 (compiler 0.9.0), host wire, m.3243A>G heteroplasmy probe ·
**Severity:** medium · **Status:** resolved upstream (S170, in our lock since 0.48.27); was upstream's (format's `HeteroplasmyRow` and the compiler's warning),
filed by the liaison as format `S170` (2026-11-30). **Our half, weighed by the lead 2026-11-30: no change here, the whole fix is S170.** `on_this_surface` translates upstream's remedy faithfully, so when S170 corrects the warning the translation follows; making it context-aware would special-case a wrong message we filed. A lint of our own for identity-less rows would hold format's policy (whether a variant-less heteroplasmy row may exist, which S170 asks them). `next_step` stays null because no tool here repairs a row that names no variant: authoring its identity is module-curate's. Reopen if S170 is refused. The finding as recorded:  the compile's
`on_this_surface` translates the inapplicable remedy into ours (`just-dna-enricher enrich` is `enrich_module`),
so our surface repeats the wrong advice, and `next_step` stays null with 0 of 3 rows placed.

`table_requirements("heteroplasmy.csv")` has `any_of: []`, where `variants.csv` carries "rsid OR chrom+start".
So three bins with `gene=MT-TL1`, `reference_sequence=NC_012920.1`, `tissue=blood` and no `rsid`, `chrom`,
`start`, `ref` or `alts` lint clean (no warning), and `compile_module(strict=True)` succeeds with
`positional_rows: 3, positional_rows_placed: 0, fully_resolved: true, next_step: null`. The one warning,
`positional_rows_unjoinable`, says:

> heteroplasmy.csv: 3 of 3 row(s) have no chrom+start, so this table joins by rsID only — a VCF whose ID
> column is empty matches none of them. no resolution.csv row places them — run `just-dna-enricher enrich` first.

Neither half fits: there is no rsID to join by, and enrich has nothing to resolve. The artifact holds bins that
no VCF record can select, built under strict. Whether a variant-less heteroplasmy row is meant to exist (a
large deletion has no single position) is format's call; the warning's text is wrong either way.

**Reproduce:** `data/interim/test_mt3243_noid` is the reference example's `heteroplasmy.csv` with the five
identity cells emptied; `compile_module(spec_dir=..., strict=True)`.

**Recheck 2026-12-07, release 0.48.27 (compiler 0.10.0, S170): the warning is fixed.** `data/interim/r27_noid`
still compiles strict (`positional_rows_placed: 0`, `next_step: null`), and the warning now reads *"heteroplasmy.csv:
3 of 3 row(s) have no chrom+start and no rsid either, so they name no variant: no VCF record selects them by either
key and no pass can place them; give each row the variant it is about (rsid, or chrom+start)."* `on_this_surface`
no longer carries a translated `just-dna-enricher enrich`, so the wrong advice is gone from our surface too.

**Fixed upstream (lead, 2026-12-15):** format S170 corrected the warning, released in compiler 0.10.0 and in our lock
since 0.48.27; the tester's recheck of 2026-12-07 above holds it on our surface, `on_this_surface` included. Our half
was weighed on 2026-11-30 as no change. Whether a variant-less heteroplasmy row may exist stays format's policy.

## F25 — nothing reports the resolved contact address or which step supplied it

**Found:** 2026-08-11 · **Severity:** low · **Status:** resolved here (`remember_setting`, 0.46.0).

The polite-pool contact resolves `JMC_USER_EMAIL` → `JUST_DNA_CONTACT_EMAIL` →
`settings.DEFAULT_CONTACT_EMAIL`, and no tool answers which one won — or whether the author is on the
shared project default at all. `build_services` logs the origin at `debug`, which no MCP client sees.

That matters because `skills/create-module/SKILL.md` now instructs an agent to ask the author for an email
**only when nothing is configured**, and the only way to establish that is to read `.env` off disk — a step
outside the tool surface, in a file that also holds tokens. It is the shape `F23` had before 0.5.4
closed it (see [previous_issues.md](previous_issues.md)): a documented procedure whose precondition the
product cannot report. That one was closed by upstream giving us the check; this one has no upstream half
— the address is ours to report.

**Candidate fix:** surface it read-only on an existing result rather than adding a tool — the origin string
`build_services` already computes (`"JMC_USER_EMAIL"` / `"JUST_DNA_CONTACT_EMAIL"` / `"project default"`)
on `literature_search`'s `sources` block or alongside `lookup_open_access`'s findings, where an agent is
already looking when it matters. **Never the address itself** on a tool result: the origin answers the
question, and echoing a configured address writes personal data into a transcript for no gain — the same
argument as the `registry_register` install-id echo already noted in `UX_TESTER.md`.

**Fixed (lead, 2026-12-15; shipped in 0.46.0):** `remember_setting(name)` with no value reports whether each address
is in force and which layer supplied it, never the address itself; `skills/module-start/GUIDE.md` asks the author
only when both `JMC_USER_EMAIL` and `JUST_DNA_CONTACT_EMAIL` read unset, which is the case where the project default
answers.

## F29 — `lookup_identifier` can verify a trait CURIE but nothing can find one, so the honest routes are luck

**Found:** 2026-08-12, authoring `assets/longevity_2026` · **Severity:** medium · **Status:** resolved here (`search_trait_terms`, 0.48.13).

`describe_table` says `trait_efo_id` takes an "EFO/MONDO/OBA/HP trait ontology id", and
`lookup_identifier` exists precisely so the id is checked rather than recalled — its own docstring says
"writing an ontology id from memory is the failure this exists to prevent."

**But it only answers a closed question.** Given an id it returns current / obsolete / absent with a
label. There is no call that goes the other way, from "human longevity" to a CURIE. So an author who
does not already hold the id has three options, and two of them are the thing the tool exists to stop:

1. recall one and check it — the check passes or fails, but the *recall* is the forbidden step, and a
   plausible wrong id that happens to be `current` passes;
2. leave the column blank — legitimate, and it loses the one machine-readable trait key the row has;
3. go outside the surface to OLS4, which is what "a capability the tool lacks" means.

**What actually happened here was luck, and it is worth writing down because it will not repeat.**
Guessing `EFO_0007796` returned `current` with label `parental longevity` — a real, current term for a
*different* trait, which is exactly failure mode 1 rendering as a pass. Guessing `EFO_0004300` returned:

```json
{"state": "obsolete", "current": "OBA_VT0005372", "label": "obsolete_longevity"}
```

The obsolescence pointer named the replacement, `OBA_VT0005372` ("life span determination trait"), and a
second call confirmed it `current`. **The module got a correct CURIE because a guess happened to land on
a deprecated term.** Had `EFO_0004300` been merely absent, the honest outcome was an empty column.

**The `label` field is the thing to lean on, and half a search already lives in it.** It is what turned
`parental longevity` from a pass into a rejection. A `lookup_identifier(kind="trait", label="longevity")`
returning candidate ids with their labels — reporting, never writing, like every other lookup here —
would close this without touching the refusal model: the author still reads the labels and chooses, and
`trait_efo_id` is not redundancy-bearing, so nothing downstream is made vacuous by it.

**Why not just leave it blank.** Blank is honest and we say so everywhere. But `check_identifiers`
reports traits alongside genes, `registry_get_module` surfaces them, and a trait key is how two modules
about the same phenotype are ever going to find each other. A column that is empty because the surface
cannot help you fill it is a different thing from one that is empty because nothing was stated.

**Fixed (lead, 2026-12-15):** `search_trait_terms` (0.48.13) goes from a trait name to candidate CURIEs with their
labels, reporting and never writing; the author reads the labels and chooses. Checked live 2026-12-15: "longevity"
lists `EFO_0004300` with its successor `OBA_VT0005372`. Residual, upstream's: that successor itself reads
`replacement_checked: obsolete`, and following an obsolete term's `consider` list is format S203 → RM558.

## F128 — a session in this checkout runs this checkout's server with the released 0.47.0's skills

**Found:** 2026-11-07, loading `create-module` for the HTT probe · **Severity:** medium (low today, see the
diff) · **Status:** resolved outside the code, 2026-11-19 (the person's settings; see Fixed). The person removed
`just-module-creator@dna-seq` from `~/.claude/settings.json`'s `enabledPlugins`. The three round-4 benchmark runs
(`claude -p` from this checkout) each loaded `Skill` from `/data/sources/just-module-creator/skills/`. Desk #229
withdrawn as done.

CLAUDE.md §11: *"the tracked `.claude/settings.json` enables `just-module-creator@just-dna` from a `directory`
marketplace at `"./"`, so sessions here run this checkout."* That holds for the MCP server: its process is
`uv run --no-dev --project /data/sources/just-module-creator …`, and it announces v0.48.2. It does not hold for
the skills. `Skill("just-module-creator:create-module")` loaded
`~/.claude/plugins/cache/dna-seq/just-module-creator/0.47.0/skills/create-module/SKILL.md`. The cause is that
`~/.claude/settings.json` also enables `just-module-creator@dna-seq` in **user** scope, which
`installed_plugins.json` records as 0.47.0, beside two local/project entries for -lite (0.43.0, 0.48.0). Two
plugins with one name are both on, and the host took the skills from one and the server from the other.

Today the two skill trees differ in one paragraph: `module-publish/SKILL.md`'s line that 0.48.0's server saves
the environment's token at start. So a seat here reads skills one release behind the server it is testing.
After the next skill change, the tester probes a tool against instructions that no longer describe it, and
the lead's edits to `skills/` never reach the sessions in this clone. The two-installs hazard is the one memory
`local-marketplace-copy-is-not-live` records.

Not ours to fix in code, and not the tester's to change: the user-scope enable is the person's setting.
Candidates: disable `@dna-seq` in user scope and enable it per project where the released plugin is wanted
(-lite already does); or say in §11 that the skill half is not pinned. A guard could check
`Skill`'s base directory against the server's version at start, but nothing in the plugin sees which copy the
host loaded skills from, so that is a host gap rather than ours.

**Fixed (lead, 2026-12-15), outside the code:** the person removed the user-scope `just-module-creator@dna-seq`
enable (2026-11-19), and since 2026-11-29 the tracked `.claude/settings.json` declares `just-dna` from GitHub only,
the consumers' source (CLAUDE.md §11). Checked 2026-12-15: no user-scope enable remains, and the one install for this checkout is the
project-scope 0.48.38, so skills and server come from one copy.

## F238 — `remote_draft` and `module-101` say the plugin has three local drafters; it has seven

**Found:** 2026-12-15 02:41Z, tester, plugin 0.48.36, read on main 96ee5e6 · **Severity:** medium (it teaches an
upload where a local call exists) · **Status:** resolved here (`remote_draft`'s docstring,
`skills/module-101/GUIDE.md`). Asset `assets/remote_draft_civic_vhl`.

`remote_draft`'s docstring: *"It is not only a route — it is four drafters this plugin does not have. The local tools
cover ClinVar, CPIC and ClinPGx; `source` here also takes `pubmind`, `civic`, `mitomap-miss` and `strchive`."*
`skills/module-101/GUIDE.md`'s thick/thin table: *"Drafting | `draft_from_clinvar` and two siblings | `remote_draft`,
which serves **seven** sources"*. The session lists `draft_from_civic`, `draft_from_mitomap` (reads the
`mitomap_miss` cache), `draft_from_pubmind` and `draft_from_strchive` beside the three; `skills/module-draft/GUIDE.md`
is headed *"The seven drafters"*. The docstring dates from 0.31.0 (48f8110, 2026-09-11) and the four local tools from
0.34.0 (c2df9b0, the next day); neither sentence moved. A reader who believes it sends the whole spec, `logs/`
included, to a registry for a draft a local call would make without uploading anything.

**Fixed (lead, 2026-12-15):** `remote_draft`'s description names each source's local drafter, which uploads nothing,
and says the route is for a source whose lane this machine lacks; `module-101`'s table says a `draft_from_*` tool per
source, counting nothing. Test `test_every_remote_draft_source_has_a_local_drafter_the_description_names` holds the
description to the registry client's own source list; it failed on the old description.

## F248 — `lookup_old_assembly` says "GRCh37 dbSNP records nothing here" for a contig GRCh37 does not have, `chrM` included

**Found:** 2026-12-15 03:27-03:33Z, tester, plugin 0.48.36 (enricher 0.11.0), host MCP, unattended · **Severity:**
medium (a typo'd contig or hg19's `chrM` reads as a confident absence, and the advice sends the author to the other
strand) · **Status:** ours resolved here (the docstring's "(hg19)" and `_old_assembly_next_step`); upstream's open
(a 400 reported as an empty answer with no mark; format S204). Asset `assets/old_assembly_unknown_contig`.

The docstring: *"Which rs-number GRCh37 (hg19) dbSNP records at an old coordinate ... `unchecked` or
`skipped_offline` means not asked."* At `MT:3243` the tool recovers rs199474657 (m.3243A>G). At `chrM:3243` A>G, hg19's
spelling of that contig, it answers `outcome: "none"`, *"GRCh37 chrM:3243: GRCh37 dbSNP records nothing here"*, and
`next_step` says *"Ask again at 3243 as T>C, the other strand's spelling"*. `M:3243`, `chr99:3243` and
`2:999999999` (past chr2's end) give the same `none` and the same sentence, and so does `1:122000000`, a real empty
position (GRCh37's chr1 centromere gap). The service's own statuses, read once by `curl` on the same overlap URL at
03:31Z: the four are `400` (*"No slice found for location chrM:3243-3243"*, *"Cannot request a slice whose start
(999999999) is greater than 243199373 for 2"*), the centromere `200 []`. Upstream's `Grch37Client.variants_at` counts
that 400 as `[]` on purpose (RM361), so the result keeps nothing that tells the two apart. `chrM` adds a trap the
"(hg19)" invites: UCSC hg19's chrM is NC_001807 (16,571 bp), not GRCh37's MT, the rCRS NC_012920 (16,569 bp); UCSC
added the rCRS to hg19 as `chrMT` in 2020 (hgdownload's `goldenPath/hg19/bigZips/README.txt`). So folding `chrM` to
`MT` would be wrong too. Holds: `chr1` accepted, the
F508del anchor retry, the two-record `ambiguous`, an SNV with no alleles.

**Fixed (lead, 2026-12-15), our half:** every `none` now says an unknown contig or a position past a contig's end
answers the same way, and to check the place before reading it as absence; `chrM`/`M` gets the hg19-versus-rCRS
sentence (NC_001807 is not `MT`; ask at `MT` by the `m.` number) and no strand flip. The docstring drops "(hg19)" and
says hg19's `chrM` is not GRCh37's `MT`. No contig list is kept here. Tests
`test_hg19s_chrm_is_named_as_not_grch37s_mt_and_no_strand_flip_is_offered` and
`test_a_none_says_an_unknown_contig_answers_the_same`, on the service's measured 400; both failed on the old code.
Upstream's half filed as format S204.

## F249 — `search_trait_terms` says an obsolete term's record "names none" when it names a term to consider

**Found:** 2026-12-15 03:36-03:37Z, tester, plugin 0.48.36 (enricher 0.11.0), host MCP, unattended · **Severity:**
medium (a dead end where the ontology's own record points the way out) · **Status:** ours resolved here (`TraitTerm.replaced_by`'s
description, `next_step`); upstream's open (`TraitStatus` reads `term_replaced_by` only; format S203).
Asset `assets/trait_search_consider`.

`TraitTerm.replaced_by`: *"Null with `replacement_checked: obsolete` means the record names none"*. On
`search_trait_terms(query="diabetes", ontologies=["mondo","hp"], limit=30)`, ten obsolete hits come back null; four of
their OLS4 records carry `consider`: MONDO_0001445 "obsolete neurogenic bladder" → HP_0000011 "Neurogenic bladder"
(current), MONDO_0023045 → MONDO_0019287, MONDO_0006748 → HP_0002133, MONDO_0034028 → MONDO_0021001. The answer shows
those four exactly like the six whose records name nothing, and `lookup_identifier(kind="trait")` on MONDO_0034028
says `current: null` too. A `consider` is a candidate, not a successor (OBO allows several), so folding it into
`replaced_by` would overclaim; the honest shape keeps it apart, for the author to choose.

**Fixed (lead, 2026-12-15), our half, with F243:** `replaced_by`'s description says it reads replaced-by only and that an
empty one is not a dead end (the record may list terms to consider, which this answer does not carry); `next_step`
counts such terms and says to read the record on OLS4. Nothing is folded into `replaced_by`. Test as for F243, on
MONDO_0001445. Upstream's half (carry `consider` as its own field) filed as format S203 (see the pending-fixes entry).

## F243 — `search_trait_terms` sets `replacement_checked: "obsolete"` beside a successor the same answer lists as current

**Found:** 2026-12-15 02:57-02:59Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (a field that
reads as the opposite of what it carries; the tester misread it) · **Status:** resolved here (`TermHit`,
`traitsearch.search_terms`). Asset `assets/trait_search_replacement_checked`.

On "hereditary hemochromatosis", EFO_0006513 comes back `replaced_by: MONDO_0021001, replacement_checked: "obsolete"`
while MONDO_0021001 sits in the same answer's `current` (and `lookup_identifier` says `current`); likewise
MONDO_0016363 → MONDO_0006507. The field's description makes the value the obsolete term's own state, the same on
every row, so it says only that the question was put; beside `replaced_by` it reads as "the successor is obsolete",
against `next_step`'s *"`replaced_by` names its current successor"*. Nothing checks the successor's state (`traitsearch.search_terms` calls `successor()` on the obsolete curie only). The
description is accurate: this is naming friction, not a broken promise, save `next_step`'s unchecked "current".

**Fixed (lead, 2026-12-15, with F249):** `replacement_checked`'s description says it is the obsolete term's own state and
nothing of the successor's; `next_step` no longer says "current successor", and names a successor known current only
when the same answer lists it under `current` (no extra request). Test
`test_the_next_step_claims_no_successor_state_and_names_an_empty_replaced_by`, on EFO_0006513 → MONDO_0021001; it
failed on the old code.

## F242 — `toolbox`'s description names nine of its thirteen groups, and a layered size neither listing has

**Found:** 2026-12-15 02:55-02:57Z, tester, plugin 0.48.36, host MCP and this checkout in process, unattended ·
**Severity:** low (wording in a `CORE` description; `toolbox()` itself lists all thirteen) · **Status:** resolved here
(`toolbox.py`'s description). Asset `assets/toolbox_docstring_roster`.

The description: *"The groups are `evidence` … `closing`"*, nine names, and *"`JMC_TOOLBOX=layered` … is measured at
40,800 tokens of context"*. `toolbox()` answers *"80 tools in 13 groups, about 81914 tokens"*: `catalogue_checks`,
`drafting`, `people` and `snapshots` (17 tools) go unnamed. The layered listing, measured the way
`test_layering_saves_what_it_claims` measures (JSON length ÷ 4), is 21 tools and about 27,000 (26,966); the held groups
are about 81,900. No test pins 40,800.

**Fixed (lead, 2026-12-15):** the description lists no groups and no size: the roster call answers both, and the
description names only `publish`, for its token. Test
`test_the_description_names_every_group_or_leaves_the_roster_to_the_call` allows a whole roster or none; it failed on
the old description.

## F240 — `registry_caches` says `remote_reason` is "why the instance lacks it", and five lanes it holds carry one

**Found:** 2026-12-15 02:38-02:45Z, tester, plugin 0.48.36, host MCP, polygon, unattended · **Severity:** low
(wording; a reader cannot tell "held, not pullable" from "not held") · **Status:** resolved here (`LaneStatus`, `proxy._lane_rows`). Asset `assets/remote_draft_civic_vhl`.

`LaneStatus.remote_reason`'s description: *"Why the instance lacks it, in the sentence recorded beside the lane
upstream"*. `registry_caches(target="test")` answers `remote: "present"` beside a `remote_reason` for `pharmvar`
(*"refused: … personal and non-transferable"*), `pubmind` (*"refused: … NoDerivatives forbids sharing"*), `mane` and
`acmg` (*"unestablished: …"*) and `mitomap_miss` (*"derived, not downloaded …"*); `ipd_imgt_hla`, the one lane the
polygon lacks and could pull, has a null reason. `_lane_rows._reason` fills the field from `licence_skip` or else
`route_reason`, and the installed registry client defines `route_reason` as *"Why a stage is missing … (`unpublished`
/ `unbuilt`)"*: why nobody can **pull** the lane, not why the instance lacks it. The lane's `route`
(`pullable`/`buildable`/`none`), which says which of the two the sentence is about, is not carried. The docstring
also says *"fifteen lanes"*; the answer lists 20.

**Fixed (lead, 2026-12-15):** `LaneStatus.remote_route` carries the lane's `route` (`pullable`/`buildable`/`none`), the
subject of `remote_reason`, whose description now says it is about acquiring the lane, not whether it is held. The
docstring counts no lanes ("one row per lane the installed enricher declares"). Test
`test_registry_caches_says_what_a_held_lanes_reason_is_about`, built from upstream's models; it failed on the old code.

## F247 — the registry-stamped-key refusal offers `--strip-identity`, and `on_this_surface` says nothing of it

**Found:** 2026-12-15 03:14-03:18Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (an upstream
remedy that names a flag no tool here takes; the first remedy, omit the key, is the right one) · **Status:** resolved
here (`cli_map.FLAGS`). Asset `assets/module_signature_scope` (its F247 section).

`validate_module` on a spec with `module: {namespace: test-sheep}` (`data/interim/r64_spec_ns`) is refused by name:
*"Omit them from module_spec.yaml, or have the publishing consumer strip them before validation (... threaded as
validate_spec(..., authority_keys=...) or the compiler CLI's --strip-identity)"*. The result's `on_this_surface`
carries one line, for `close`. `cli_map.FLAGS` maps flags upstream messages name (F204's `--use`, F222's
`--no-answer-store`, F223's `--rederive`) and has no entry for `--strip-identity`; no argument of `validate_module` or
`compile_module` strips, and `docs/just-dna-format-pending-fixes.md` gives no reason for not wrapping it. The
dossier `skills/module-tables/references/module_spec.md` documents the refusal and the registry's on-disk rewrite.

**Fixed (lead, 2026-12-15):** `cli_map.FLAGS` maps `--strip-identity`. It is not wrapped, on §5's deployment ground:
stripping is the publishing consumer's step, and an author's remedy is the refusal's first, leaving the keys out. The
line says so and names every key from upstream's `IDENTITY_AUTHORITY_KEYS`. Test
`test_the_stamped_key_refusal_says_the_flag_is_the_registrys_and_to_omit_the_key` runs upstream's own refusal on the
HFE reference example; it failed on the old map.

## F241 — `get_template` and `enrich_module` say a `<<REPLACE>>` anywhere makes enrich refuse; one in `studies.csv` enriches green

**Found:** 2026-12-15 02:54-02:55Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (lint, validate
and compile still refuse; the false claim is that enrich is one of the gates) · **Status:** resolved here (the two
docstrings, `authoring.get_template` and `passes.enrich_module`). Asset
`assets/enrich_passes_placeholder_in_studies`; copies `data/interim/r62_stub_v`, `r62_stub_s`.

`get_template`: *"That placeholder is rejected before type coercion by every loader — including enrich"*;
`enrich_module`: *"a `<<REPLACE>>` anywhere makes this refuse, deliberately"*. On the HFE reference with one cell set
to the placeholder `get_template(stub=true)` marks: in `variants.csv` (`genotype`) `enrich_module(offline=true)`
refuses, naming it; in `studies.csv` (`pmid`) it answers `success: true`, `resolved: 12`, says nothing of the stub,
and writes `resolution.csv`, both ClinVar sidecars, the ClinVar licence row's `dataset` and `verification.json` over
the half-filled spec. `lint_rows`, `validate_module` and `compile_module` (best-effort too) all refuse the same row.
Widened 03:02-03:04Z: an `allele` stub in the CYP2C19 reference's `allele_function.csv` also enriches green
(`resolved: 35`; `r62_stub_af`). Of three placements only `variants.csv` stops enrich. The promise is ours alone (no
upstream document makes it).

**Fixed (lead, 2026-12-15):** `enrich_module` scans every authored table (upstream's `DRAFTABLE` roster) for the
placeholder before anything runs (`passes.placeholder_cells`) and refuses naming each cell as `table:row:column`,
so the two descriptions are true. `tests/test_passes.py::test_a_placeholder_outside_variants_stops_enrich_and_writes_nothing`
(the studies.csv and allele_function.csv cases, both failing on the old code; the directory's bytes unchanged).

**Rechecked on 0.48.37 (tester, 2026-12-15 17:02-17:05Z):** the three table placements refuse and write nothing.
Residuals, filed as F251: a stub in `module_spec.yaml` still enriches green, and the refusal's row number differs from
`validate_module`'s and `lint_rows`'.

## F246 — `module_signature` says it covers "the authored content"; a licence, title or `weighting:` edit leaves it unmoved

**Found:** 2026-12-15 03:13-03:16Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (wording; the
hash is upstream's design and three skills state its scope) · **Status:** resolved here (`authoring.module_signature`'s
docstring and `note`). Asset `assets/module_signature_scope`.

The note: *"Covers the authored content only — not the compiled artifact."* The docstring: *"Use it to tell whether two
specs are the same content."* On one-edit copies of the HFE spec (`data/interim/r64_sig_*`), the clinvar annotation
row's `license` `public-domain` → `CC-BY-4.0`, a new `module.title`, and a changed `weighting.scale` each leave
`content_signature` at the original's `40e7b0cf…`; an `overrides.csv` value and a `studies.csv` pmid move it. The
licence table is authored (`describe_table`: `hand_authored: true`), and upstream's `spec_tables` docstring says it is
outside; `skills/module-diff/GUIDE.md` says *"'authored' and 'in `content_signature`' are different sets"*. The tool's
note says the opposite, and it names no table it read (no earlier finding on the wording; `content_signature` grepped
in this file, `previous_issues.md` and `just-dna-format-pending-fixes.md`). The `reverse` round-trip it names holds
(`r64_rev`, `40e7b0cf…` both sides). The `defaults:` fold it claims holds (a
non-default `curator` under `defaults:` and on every row hash alike; one row's curator moves it).

**Fixed (lead, 2026-12-15):** `SignatureResult` gains `covers` (the keys of upstream's `spec_tables`, the mapping
`content_signature` hashes) and `outside` (recognised spec files present that it does not read); the description and
note name both instead of "the authored content". `tests/test_pipeline.py::test_the_signature_names_the_files_it_leaves_out`
checks a licence edit (outside, unmoved) and a studies edit (covered, moved); it fails on the old code.

## F239 — `remote_draft` says `added: 0` for every draft and drops the report's warnings: 84 unplaced VHL rows go unsaid

**Found:** 2026-12-15 02:41-02:49Z, tester, plugin 0.48.36 (registry 0.38.0 on the polygon and installed), host MCP,
unattended · **Severity:** medium (counters that read "nothing happened", and the one sentence that says why a draft
is short is dropped) · **Status:** our half resolved here; a registry half (the report
carries no `withheld`, and its warning tells a remote caller to "re-run online"), filed as registry S40. Asset
`assets/remote_draft_civic_vhl`; copies `data/interim/r61_vhl_local`, `r61_vhl_offline`, `r61_vhl_remote`.

Three fresh scaffolds (`variants.csv`, `studies.csv`, `rows=0`), `use="commercial"`, VHL, `civic_01-Nov-2026`:

| call | `variants.csv` | `studies.csv` | what the answer says |
|---|---|---|---|
| `draft_from_civic` online | 204 | 392 | `added: 204` |
| `draft_from_civic(offline=true)` | 120 | 309 | `added: 120`; `withheld.caid_unresolved: 138`; *"138 CIViC row(s) could only be placed through the ClinGen Allele Registry and it was not consulted (offline, or the lookup failed). Those variants are unplaced, NOT unplaceable — re-run online and they may draft."* |
| `remote_draft(civic, target="test")`, dry run (*"the documented first move"*) | — | — | `added: 0, already_present: 0, differs: 0, needs_curation: []` |
| the same, `dry_run=false` | 120 | 309 | **`added: 0, already_present: 0, differs: 0`**, `installed` four files, nothing else |

The remote tree is byte-identical to the offline one (sha256 `6df03bbe…` and `9c593113…`). Nothing was lost by the
registry; the server drafts as the offline path does, and the 84 rows the online draft adds are the Allele-Registry
placements it cannot make.

- **The counters are always zero.** `tools/proxy.py` reads `report.get("added") or 0` at the top level of
  `draft-report.json`; the installed registry 0.38.0 (`services/drafting.py`, `_tables`) writes them per table under
  `tables[]`. `or 0` turns "not read" into zero, which CLAUDE.md §2 forbids for a counter.
- **The report's `warnings`, `lanes_read` and `skipped` are dropped.** `DraftArchiveReport` has no field for them;
  `_draft_report`'s docstring promises that an absent report *"the archive did not describe itself — which `notes`
  then says"*, and there is no `notes`. The 0.38.0 report passes the drafter's `warnings` through, so the
  "138 … not consulted" sentence is most likely in the archive and stops at our proxy (not read off the archive: no
  tool of ours keeps it).
- **Registry half:** the report has no `withheld` key at all, and the warning it would carry tells the caller to
  "re-run online", which a `remote_draft` caller cannot do; the remedy here is the local drafter.

Corroborated 02:46Z, `remote_draft(source="pubmind", genes=["HFE"], use="commercial", dry_run=false)` into a fresh
scaffold (`data/interim/r61_param`): 15 `variants.csv` rows and a `CC-BY-NC-ND-4.0` licence row, counters 0, and no
word of the licence. The local `draft_from_pubmind` leads `source_findings` with that warning under the same `use`
(F204's resolution; not re-run locally this time). It also shows the polygon drafts from the `pubmind` lane that
`registry_caches` lists with a "refused:" reason (F240).

**Fixed, our half (lead, 2026-12-15):** `remote_draft` sums its counts from the report's `tables[]` and returns them per
table (`DraftTableCounts`), null when the report carries no tables; `warnings` (the drafter's, then the registry's
normalisation warnings), `lanes_read` and `skipped` pass through, and `next_step` points at the warnings and says a
"re-run online" remedy means the local drafter. The old test fixture put the counts at the top level, a shape the
registry never wrote; it is now built in the producer's shape. `tests/test_routing.py`
(`test_a_registry_draft_reads_its_counts_per_table_and_keeps_its_warnings`, failing on the old code). **The registry
half** (no `withheld` in the report; a "re-run online" remedy a remote caller cannot follow) is filed as registry
S40 by the lead in the liaison's stead.

## F245 — `verify_artifact`'s `signature_checked` is `true` where no signature was checked, and nothing on our surface can make that check pass

**Found:** 2026-12-15 03:08-03:09Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** low (a field that
reads as the opposite of what happened) · **Status:** resolved here (`verify_artifact`, `VerifyResult`).
Asset `assets/verify_artifact_unhashed_inputs`.

The description: *"Without `public_key` the signature is NOT checked — `signature_checked` says so"*. The field is
`public_key is not None`, so it says a key was passed, not that a check ran. With a key, an unsigned polygon download
answers `verified: false, signature_checked: true, "public_key pinned but manifest carries no signature"`, and a copy
with one flipped byte in `weights.parquet` answers `signature_checked: true` beside `artifact hash mismatch for
weights.parquet`: upstream stops at the hash, before the signature step. `public_key=""` is taken as a pinned key
(the same answer), while the success message tests `if public_key`, so the two disagree on what "" means. Every
manifest under `data/interim/` (local compiles and four polygon downloads, `compiled_by: marketplace-server`) carries no
signature, and no skill, docstring or tool here yields a key, so the argument cannot succeed on any artifact this
surface produces or fetches; the description does not say so.

**Fixed (lead, 2026-12-15):** `signature_checked` is true only when a signature was compared with the key: the hashes
are checked first without the key, a manifest with no signature answers `signature_checked: false` and says nothing
was compared, and `public_key=""` means no key. The description says no artifact this plugin compiles or the
registry serves carries a signature today. `tests/test_verify_artifact.py` (the unsigned-key and hash-first cases).

## F244 — `verify_artifact` says it re-hashes every file; tampered inputs, readme, sidecars and logs, or deleted inputs, all verify

**Found:** 2026-12-15 03:08-03:09Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** medium (a
`verified: true` over a module whose authored rows and readme say something else; the tool the compile stage teaches
as its integrity step) · **Status:** resolved here (`verify_artifact` passed only `require_marketplace` and `public_key`
to upstream's `verify_manifest`, whose `check_inputs`, `check_logs`, `check_derived`, `check_readme`, `check_logo` and
`check_provenance` all default off). Asset `assets/verify_artifact_unhashed_inputs`.

The description: *"Re-hash every file in a compiled artifact and recompute the digest."* On copies of the polygon
download of `test-sheep/test_hfe_hemochromatosis@0.1.0` (`data/interim/r63_va_*`, hashes beside each, unchanged after),
each of these answered `verified: true`, `"Digests verified"`:

- `variants.csv` (in `manifest.inputs[]`) with row 1's `state` `risk` → `protective` and its conclusion rewritten;
- `README.md` (in `manifest.readme`, hashed) with *"clinically validated for diagnosis"* appended;
- `resolution.csv` (in `manifest.derived[]`) with a byte changed;
- `logs/run.log` (in `manifest.logs[]`, on a local compile `r48_logs_out`) with a line appended;
- all three inputs deleted (upstream's `check_inputs` raises *"input file missing on disk"*);
- `manifest.json` rewritten to `dna-seq/hfe_official@0.1.0` with a new `curator`, even with
  `require_marketplace=true`: the answer returns the forged `canonical_id` beside `verified: true`.

Control: one flipped byte in `weights.parquet` answers `verified: false` and names the file. So only the parquet set
in `artifact.files[]` is re-hashed. The manifest half is upstream's design (the signature covers `artifact.digest`
alone, and nothing is signed); the switches for the rest exist upstream and are ours to turn on, or the description
to narrow. `skills/module-tables/references/logs.md` already says no tool here turns `check_logs` on; the description
and `module-compile`'s `verify_artifact(module_dir="out")` step say nothing of it.

**Fixed (lead, 2026-12-15):** `verify_artifact` turns on every optional check of `verify_manifest` (`check_inputs` when
any input is on disk, since a local compile's `out/` holds none; `check_readme`, `check_logo`, `check_provenance`,
`check_derived`, `check_logs`), and `VerifyResult` gains `checked` and `not_checked`, the second naming the manifest
identity, which no hash covers (`tools/authoring._verify_coverage`). On the HFE reference compiled and laid out as
a download, a rewritten `variants.csv`, `README.md` or `resolution.csv`, or one deleted input, now fails;
`tests/test_verify_artifact.py`, all failing on the old code. A forged identity still verifies, and says so in
`not_checked`: no signature covers it (upstream's design).

## F237 — a stale local `verification.json` empties `checks[]`, hiding the published version's records too

**Found:** 2026-12-15 ~02:38Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** medium · **Status:**
resolved here. Asset `assets/compare_to_published_hfe_rehearsal`.

F230's fix: *"A new `checks[]` compares this spec's records with the published ones."* On the spec as published
(its `verification.json` inherited from 0.1.0 and stale), `checks` is `[]` and `unknown` says the local records
*"describe other bytes, so none is compared"*. The published version's nine records (`clinical_significance` over 13
subjects, `reference_allele` over 12, …) are not listed either, though they describe the published bytes; the same
version shows all nine as `right_only` once one fresh local record exists. An empty list reads as "the published
version carries no checks".

**Fixed (lead, 2026-12-15):** `compare.one_sided` lists the usable side's records, each `unknown` with its counts, when
the other side's describe other bytes; `published_records` and `compare_checks` both use it, and `CheckComparison.verdict`
names `unknown`. `tests/test_compare_published.py::test_a_stale_local_record_still_lists_the_published_records` (fails
on the old code); `tests/test_compare.py::test_records_over_other_bytes_are_named_and_not_compared`, which pinned the
empty list, now pins the listing.

## F236 — `compare_to_published` says "Nothing to chase" beside moved fact signatures

**Found:** 2026-12-15 ~02:38Z, tester, plugin 0.48.36, host MCP, unattended · **Severity:** medium · **Status:**
resolved here. Asset `assets/compare_to_published_hfe_rehearsal`.

The docstring: *"A moved fact signature under unchanged content is the interesting case, and it is the only way this
format reports that an upstream source revised an answer beneath you."* Against `test-sheep/test_hfe_hemochromatosis@0.1.1`
the answer has `content: same` and `clin_sig_authority_calls`, `licensing` (and, on a copy with one derived cell
edited, `clinical_assertions`) `moved`, and `next_step` reads *"Nothing to chase: every authored row matches what was
published."* The sentence is true of authored rows and is the only instruction in the answer, so a reader who acts on
`next_step` passes over the case the tool exists to surface.

**Fixed (lead, 2026-12-15):** `next_step` is built by `comparison._published_next_step` from `content`, `facts` and
`checks`: it says the authored rows match, then names each moved fact (with "read each `reading`") and each differing
check, and names `registry_download` + `compare_modules` whenever content or a fact moved; "Nothing to chase" only when
nothing moved. `tests/test_compare_published.py::test_a_moved_fact_cell_moves_its_signature_and_a_fetched_at_does_not`
now asserts it, failing on the old code.

## F235 — `prune_rows`' `orphaned_study_keys` stops at 50 with no count and no flag, the shape F232 fixed in `dropped_keys`

**Found:** 2026-12-15 02:31Z (the dry run on `r59_prune_brca`), tester, plugin 0.48.36, host MCP, unattended ·
**Severity:** low · **Status:** resolved here (`tools/provenance.py`). Asset `assets/prune_rows_one_key_column`, section "Recheck on 0.48.36".

F232 said the dry run *"cuts `dropped_keys` at 50 (said only in the schema)"*; 0.48.36 answers that with
`dropped_distinct` and `dropped_keys_truncated`. The field the same fix added beside it, `orphaned_study_keys`, has
neither. Its schema says *"The variants those studies cite, sorted, at most 50"*, and the answer says nothing. On the
BRCA1/BRCA2 draft, keeping the three founder alleles by allele key, `orphaned_studies` is 12,123 (recounted by hand
from `studies.csv`, 12,132 rows) over **4,457** distinct study keys, and `orphaned_study_keys` lists exactly 50 of
them, all on chromosome 13, the head of the sort. Read as the answer it looks like it is, it says the orphans are 50
BRCA2 positions. On the HFE draft (8 to 11 distinct keys) the list is whole and the reading is right, which is why
the small fixture shows nothing.

**Fixed (lead, 2026-12-15):** `PruneResult` carries `orphaned_study_keys_distinct` (null when not counted) and
`orphaned_study_keys_truncated` beside the list, and `next_step` says "cite one of N variant(s)". Tested on the real
HFE studies with the cut lowered to 3 (`tests/test_prune.py::test_the_orphan_list_says_how_many_it_leaves_out`,
failing on the old code); the BRCA draft itself is not committed.

## F234 — `check_literature_coverage` says "10 of 10 loci were answered" on a module with 11, and the published record says the same

**Found:** 2026-12-15 01:47-01:51Z (the records' `checked_at`), tester, plugin 0.48.34, host MCP, unattended ·
**Severity:** medium · **Status:** our half resolved here; the record's missing count is upstream's
(to the liaison). Asset `assets/litcov_coordinate_locus_unasked`.

The docstring says "Report LitVar's literature coverage per locus" and "**Read `answered` as the denominator**:
`total_loci - answered` were never established either way". On a copy of the HFE reference example
(`data/interim/r57_litcov`) the answer is `total_loci: 10`, `answered: 10`, `next_step` "10 of 10 loci were answered",
with `tables_read` naming `resolution.csv`. The module has 11 loci. Ten are authored by rsID. The eleventh is
authored by coordinate (6:26091590 G>A and G>T, two `variants.csv` rows), and `resolution.csv`, which the tool says
it read, names it `rs773443949`, `resolved`. That locus was not asked, and nothing in the answer counts it:
`total_loci`, `degraded` and `tables_not_read` leave it out alike. So `total_loci - answered` is 0 while one locus
was never established either way, the case that field exists to show.

The `literature_coverage` record written to `verification.json` says `subjects: 10, skipped: null`, and every compile
publishes that file. Upstream's `module_loci` skips the row on purpose ("a coordinate-keyed row; this pass is keyed
on rsIDs, so it has nothing to add there"), though this row carries an rsID. Choosing which loci to ask is
upstream's call. What is missing, upstream, is a count of the loci the pass did not ask. What is ours is a sentence
and a docstring that read `len(report.loci)` as the module's loci.

How far it goes: `draft_from_clinvar` writes indel and multi-allelic loci by coordinate on purpose (RM449), so the
gap grows on the taught path. HFE's fresh draft has 5 of 13 rows positional, and BRCA1/2's has 5,349 of 6,579. The
BRCA share is F231's arithmetic, not run here. On HFE nothing real was lost: `literature_search(rsid=rs773443949)`
finds no paper in any source that answered (Semantic Scholar was rate-limited, so its share is unchecked). The
count is what is wrong.

Holds: offline on a fresh copy answers `answered: 0` and writes `skipped: "offline"`. An offline run over a copy
holding the online record leaves that record byte-identical (`checked_at` unchanged). Seen in passing, same shape: on
the unfilled HFE draft (`r57_litcov_draft`), `variants.csv` is in `tables_not_read` (its `<<REPLACE>>` cells), yet
`next_step` says "8 of 8 loci were answered" and the record says `subjects: 8, skipped: null`.

**Fixed, our half (lead, 2026-12-15):** `check_literature_coverage` returns `not_asked`, every coordinate an
rsID-bearing table it read names with no rsID, with the tables naming it and any rsID `resolution.csv` holds there
(`litcov.unasked_loci`, over upstream's own `rsid_bearing_tables` and `load_csv_rows`); a coordinate whose resolved rsID another row names is left out, because upstream asks that rsID (found in review: the first cut listed it). On the HFE reference example
it lists `6:26091590` in `studies.csv` and `variants.csv`, resolved to rs773443949. `total_loci` is described as the
rsIDs asked; `next_step` reads "N of the M rsIDs asked were answered", names the loci not asked, and names a table
present but unreadable (the draft's `<<REPLACE>>` case). `tests/test_checks.py`, four new tests, all failing on the
old code. **Still upstream's (to the liaison):** the `literature_coverage` record's `subjects` counts the asked loci
only, and the report has no count of the ones it did not ask.

## F233 — `describe_supplementary`'s `table_titles` finds only the phrase "Supplementary Table", so a workbook titled "Supplementary Data" returns cross-references as its titles

**Found:** 2026-12-15 ~01:45Z (the workbook's mtime), tester, plugin 0.48.34, host MCP, unattended, the supplementary
chain on one GWAS paper · **Severity:** low · **Status:** resolved here. Asset
`assets/supplementary_titles_bell2021`.

The docstring says "The sheets in a downloaded workbook, and what they call themselves ... both are returned because
neither alone tells you which sheet holds what", and `SUPPLEMENTARY.md` says the same. Bell 2021 (PMID 33536631,
Communications Biology, `42003_2020_1575_MOESM4_ESM.xlsx`, the iron-biomarker GWAS whose HFE rows a module would cite)
titles each of its 18 data sheets in-cell as "SUPPLEMENTARY DATA *n*: …". `table_titles` returns none of them. What it
returns is `["Supplementary Table 1)", "Supplementary Table 2)"]`, the tails of footnotes such as "(see Methods and
Supplementary Table 2)", which point to tables in the PDF, not to any sheet. An agent reading that list is sent
looking for two tables the workbook does not hold.

Where the phrase does match, the list still is not a set of titles. On Kunkle 2019 (`41588_2019_358_MOESM3_ESM.xlsx`)
it holds 53 strings for 31 sheets: titles cut at a rich-text run ("Supplementary Table 14. Significant r"), XML
entities left escaped ("FPKM &gt; 10", "q&lt;0.05"), cross-references listed as titles ("Supplementary Table 8) are also
reported but not included in the prioritization."), and a text sort, so 10 comes before 2. PLOS's `pgen.1006528.s006`
gives "Supplementary Table 1 - ", its title cut at the dash.

Holds on the same paper: `list_supplementary(pmid=33536631)` answers at the Europe PMC rung with five files, real
extensions and sizes, and every URL fetched. `fetch_supplementary` saved the workbook. `read_supplementary` on
"Supplementary Data 2" pads every row to `width` 27 under a two-level header, pages on `last_populated_row` 96 (of
`total_rows` 99), and ends `truncated: false`. The HFE C282Y and H63D rows read cell for cell.

**Fixed (lead, 2026-12-15):** a title is a whole cell string that opens with a supplementary label and its number
(`supplementary._TITLE`: Table, Data, Dataset, File, "Additional file", "Table S1"; a number closed by ")" is a
citation's tail), its rich-text runs joined and entities decoded by an XML parser (`_cell_strings`), sorted by number.
Inline strings in each sheet's top 200 rows are read as well as the shared-strings part: openpyxl, and pandas through it, writes
every cell inline, so a workbook from either returned no titles at all (found writing the tests). On the three
workbooks above: Bell's 18 titles exactly; Kunkle's 31 tables give 51 strings, the contents sheet's short titles and
the sheets' own longer ones, none cut, no cross-reference; PLOS's title whole. `tests/test_supplementary.py`, four new
tests, all failing on the old code.

## F231 — `prune_rows` keys on one column, so it cannot apply a panel to the `variants.csv` that `draft_from_clinvar` writes

**Found:** 2026-12-15, tester, plugin 0.48.34, host MCP, unattended, first real probe of `prune_rows` ·
**Severity:** medium · **Status:** resolved here. Asset `assets/prune_rows_one_key_column`.

`module-curate` says `prune_rows` "applies it to one authored table: it keeps the rows whose `key_column` (default
`rsid`) is in the list". Our own `draft_from_clinvar` writes two key shapes into one `variants.csv`: rows with an rsID
and no position, and rows with a position and no rsID (5 of 13 for HFE; 5,349 of 6,579 for BRCA1/2). Each call can
name only one shape and drops every row of the other as `blank_key_rows`:

- A panel that mixes the shapes (C282Y `rs1800562` plus 6:26091590 G>A) cannot be applied. A trim by `rsid` drops the
  positional rows, and a later trim by `start` would then drop the rsID rows.
- A positional variant can be named only by `start`, which keeps every allele at that position on any chromosome. The
  three Ashkenazi founder variants (BRCA1 c.68_69del, c.5266dup; BRCA2 c.5946del), all rsID-less in the draft, keep
  **10** rows by `start` (six alleles at 17:43124027, one at 17:43057062, three at 13:32340300). Each founder's
  position was checked by its genomic HGVS through `lookup_allele_identity` (CA003783, CA003404, CA023403).

So the drafted-then-trimmed path the guide teaches cannot express the best-known BRCA panel. The drafter drops the
rsID from these rows on purpose: a fresh HFE draft on 0.48.34 (`data/interim/r56_hfe_draft`, the same 13 rows, 5
positional) says multi-allelic and indel rsIDs are "written with their full coordinate, since an rsID row's genotype
names no frame" (RM449). `lookup_variant` by coordinate would name the rsID back (17:43124027 ACT>A gives
`rs80357914`), but writing it in to trim by `rsid` undoes that decision. The key these rows carry is
`chrom:start:ref:alts`, which `validate_module` already prints and `prune_rows` cannot take. `validate_module` already names
these rows as `chrom:start:ref` (`6:26091040:AG`).

**Fixed (lead, 2026-12-15):** `prune_rows` matches a keep value against the row's variant identity by default
(`prune.identities`: the rsID, `chrom:start:ref`, `chrom:start:ref:alts`, the `variant_key` stamped or derived with
upstream's own `derive_variant_key`), so one list mixes rsID and positional rows; `key_column` stays for a table with
no identity. A value reaching several alleles (`17:43124027:A` reaches five) is refused with the alleles listed, never
picked. The three founders by allele key keep one row each where `start` kept ten
(`assets/prune_rows_one_key_column/brca_founder_positions.csv`, `tests/test_prune.py`; the six new tests fail on the
old code).

## F232 — after a trim, nothing says the companion `studies.csv` rows are orphaned, and a dry run under-reports what a real run does

**Found:** 2026-12-15, tester, plugin 0.48.34, host MCP, unattended, same probe as F231 · **Severity:** low ·
**Status:** resolved here. Asset `assets/prune_rows_one_key_column`.

- **Orphans.** Trimming the HFE draft's `variants.csv` from 13 rows to 2 left 30 of `studies.csv`'s 36 rows citing
  variants that are gone. The result, the docstring and `module-curate` say nothing of it. `validate_module` reports
  `study_variant_orphan`, which stays a warning under strict. A second `prune_rows` on `studies.csv` with the same keep
  list clears them in one call, but nothing points there.
- **The dry run the guide asks for.** "Run it with `dry_run=true` first and read `dropped_keys`": on BRCA, 6,569 rows
  dropped and `dropped_keys` lists 50 values. Only the field's schema description says "first 50"; the answer gives
  no count of distinct keys and nothing in it marks the list as cut. A dry
  run with an unmatched keep value answers `refused: null`, and the real run with the same arguments refuses. Only
  `unmatched_keep` hints at that.

Holds: the refusal on an unmatched value leaves every file byte-identical. The capture outside the spec directory is
byte-identical to the original. `logs/authoring.log` and `provenance.json` keep one record per trim, two trims of one
table included, and `review_queue` lists them as `table_scope`.

**Corrected 2026-12-15 (second commit):** the first version put BRCA2 c.5946del at 13:32340629, which is c.6276del
(CA023810); the dry run at the right position also keeps 10 rows, so the count stands. It also said the cut was
unmarked; the schema does say "first 50".

**Fixed (lead, 2026-12-15):** a trim of a locus table counts the `studies.csv` rows it orphans (`orphaned_studies`,
`orphaned_study_keys`, `null` with `orphans_not_counted` where no study can lose a variant), joined as upstream's
`study_variant_orphan` joins; a test checks the keys against `validate_module`'s own warning. `next_step` points to the
second call, which now works with the same list (an allele key matches its position in a table without `alts`; a
study naming no variant is kept). `dropped_distinct` and `dropped_keys_truncated` say what the 50 leave out, and a dry
run answers the refusal the real run gives.

## F230 — `compare_to_published` hashed derived files raw, while a compile hashes them after `overrides.csv`; it read six of the manifest's fifteen fact signatures and no check records

**Found:** 2026-12-15, lead, plugin 0.48.34, while building the remote twin of F224 · **Severity:** high (a false
canary) · **Status:** resolved here.

The tool recomputed each local fact signature over the CSV as it sits on disk. A compile hashes a derived table as
the module asserts it: after `overrides.csv` is laid over it (`apply_overrides`, before the parquet and the manifest
block are built), and for `literature.csv` only the rows something cites (`split_cited_literature`). Reproduced on
0.48.34: `hfe_hemochromatosis` plus one `overrides.csv` row correcting one `effect_size`, compiled, then compared
against its own manifest, read `content: same` with `gwas_effects.csv: moved`, the exact words the tool gives for an
upstream source revising its answer. Every module carrying an author's correction would read that way. Beside it,
`_FACT_BLOCKS` named six of the manifest's fifteen fact signatures (no `expression_effects`, the three Open Targets
tables, `ld_pairs`, either `clin_sig_concordance` hash, `sources`, `compilation.resolution_signature`), compared no
`verification.checks`, and cited a guard test that did not exist, while the docstring said "every fact-signature
block".

**Resolved here 2026-12-15:** `compare.FACT_BLOCKS` pairs every fact signature `ModuleManifest` carries with the
table it hashes, held against the manifest model's own fields and `hints.DERIVED_TABLE_MODELS` both ways by
`tests/test_compare_published.py::test_every_manifest_fact_signature_is_paired_with_a_table`. Each local signature is
recomputed over the compile's view with upstream's public functions and the compile's own arguments; where the view
cannot be rebuilt (literature rows no study cites, an `overrides.csv` that does not load or apply) the fact is
`unknown` with the reason, never `moved`. A header-only table counts as no signature, as a compile publishes none. A
fact whose move is not only a source's carries a `reading` (an authored licence edit; a hand-placed resolution row).
A new `checks[]` compares this spec's records with the published ones, as F224's does locally. Tests compile the
reference example and compare against the manifest that compile wrote: the overlay case read `moved` on the 0.48.34
code (the probe above) and `same` now, for a correction in each of the three overlay paths (`gwas_effects`,
`resolution.csv`, `clin_sig_concordance`). A sweep compiled every spec under `assets/` (29 of 43 compile offline)
and compared each with its own manifest: no fact read `moved`, adding `expression_effects`, `frequencies`,
`gene_metrics` and `literature` to the five hfe carries. Six pairings have run through no compile (`clinical_assertions`,
`gene_validity`, `colocalisations`, `consequences`, `ld_pairs`, `locus_to_gene`); the pairing test holds their names
only. Called live on the polygon against `test-sheep/test_hfe_hemochromatosis@0.1.0` and its local spec: `content: same`, with `clin_sig_authority_calls.csv` and `licensing.csv` `moved`, a real move (the published copy carries ClinVar `clinvar_2026-11-29`, the local `clinvar_2026-06-27`; read from `registry_download`). Upstream offers no call returning a spec directory's fact signatures as a
compile would publish them; handed to the liaison.

## F229 — `todo` takes a module as `namespace/name` or as its spec directory, and a record filed under one is invisible under the other; a stored name is resolved against the reader's cwd

**Found:** 2026-12-14 (records 14 and 15 of the person's store, 22:42-22:44Z), tester, plugin 0.48.33, host MCP,
unattended · **Severity:** medium · **Status:** open; ours (`tools/memory.py`'s `todo` description and
`skills/module-status/SKILL.md`, to the lead); surface, not fix. Asset `assets/todo_module_spelling`, section
"Recheck on 0.48.33".

The description offers two keys for one module, *"optionally `module` (`namespace/name` or a spec directory)"*, and
says *"read the list for a module before resuming it"*; `module-status` teaches
*"`todo(module="<namespace/name or the spec directory>")` returns what an earlier session recorded as still to do or
decide for this module"*. F219's fix decided that *"a `namespace/name` or bare name still matches as written"*, and
nothing bridges the two: record 14, added under `test-sheep/test_hfe_hemochromatosis` (the polygon rehearsal of
`data/interim/r44_hfe_check`), lists under that string and not under the spec directory, nor under the bare
`test_hfe_hemochromatosis`; each miss answers `todos: []`, `open_count: 0`, the shape of "nothing pending". The
person's store already holds the case: records 4 and 5 were filed (2026-11-18, before F219's fix, by a benchmark run
whose cwd was `repro-bench-4/run-sirt6-a`, plugin 0.48.15) under `longevity_sirt6`, which is also the name of a
spec directory under that cwd; listing `.../run-sirt6-a/longevity_sirt6` today, from a server whose cwd is the repo
root, answers `open_count: 0` beside two open records (the stored value is resolved against the reader's cwd). That half is a
legacy record's, not 0.48.33's `add`: record 15, added as `data/interim/r44_hfe_check/`, was stored resolved and
listed under the absolute path.

The same resolution reads a stored value against the **reader's** cwd, so it can also attach another directory's
records. Through the in-process driver (read-only `list`, no host wire), a server started in
`repro-bench-4/run-sirt6-b` lists records **4, 5**, 6, 7, 8 under `.../run-sirt6-b/longevity_sirt6`, `open_count: 5`;
started at the repo root, the same call lists 6, 7, 8. Records 4 and 5 are run-sirt6-a's (*"Settle rs117385980's
consequence with VEP"*), so a session resuming run-sirt6-b reads a sibling run's pending items as its own. F219's
resolution promises a match *"under every spelling of it"*; here the match is under a different module's directory.
0.48.33's `add` stores an existing directory resolved, so a new record does this only when its value named no
directory when it was added (a bare name before `scaffold_module` ran, or a `namespace/name` that a reader's cwd
happens to hold).

Why each obvious repair is a decision: the spec carries no namespace (`r44_hfe_check/module_spec.yaml` has `name`
only; the namespace is the publish call's argument), so nothing on disk maps a directory to its `namespace/name`;
joining on the bare name would merge records 6-10, which keep three benchmark runs' directories of one
`longevity_sirt6` apart; and a stored relative key carries no record of the cwd it was written from. The cheap part
is the wording: the description and the skill could say the two keys are separate lists, and that an empty answer
under one does not mean nothing is pending under the other.

Read, not exercised: `_spec_path` tests `is_dir()` against the server's own cwd, and Codex starts the server in the
plugin's copy (CLAUDE.md §4), so there a relative spec directory would never resolve and would be stored as written.

---

**Resolved here 2026-12-15:** a stored `module` value is compared as written and never resolved against the reader's cwd, and a query naming an existing directory matches its resolved path alone, so a session in run-b no longer lists run-a's `longevity_sirt6` records as its own. The two keys stay apart (nothing on disk maps a directory to its `namespace/name`, and a join on the bare name merges benchmark runs); instead `same_name_elsewhere` lists open records filed under another key of the same module name (a directory answers to its folder name and its `module.name`), never counted in `open_count`, and `message` says so when the list is otherwise empty. The `todo` description and `module-status` say the keys are two lists. Tests: `tests/test_localstore.py::test_a_namespace_name_and_its_spec_directory_point_at_each_other`, `::test_a_stored_name_is_not_read_against_the_readers_directory`, both failing on the old code. Not changed: a relative directory under Codex, whose server starts in the plugin's copy, still resolves against that cwd.

## F224 — `compare_modules` reads seven derived sidecars and no `verification.json`, skips the rest without a line, and says `unknown[]` lists what it is not telling you

**Found:** 2026-12-14, tester, plugin 0.48.33 (just-dna 0.11.0), host MCP, unattended, finishing F223 ·
**Severity:** low · **Status:** open; ours (`tools/comparison.py`, `compare.compare_derived`; to the lead). Asset
`assets/compare_modules_unread_files_hfe`.

The answer's note says *"`unknown[]` says what this report is not telling you"*. From the HFE original
(`r40_hfe_rev`) to its reversed, re-enriched, closed copy (`r46_close_enrich`) it returned `content: same`, two
derived sidecars `same`, and `unknown: []`, while `verification.json` differs on both sides (`placement_agreement`
10 → 0 subjects, `skipped: nothing_to_check`; producer 0.7.3 → 0.11.0) and `clin_sig_authority_calls.csv` moved
its ClinVar release label. `derived[]` is `refresh.ROSTER`'s seven sidecars; upstream's `hints.DERIVED_TABLE_MODELS`
names sixteen; `licensing.csv`/`sources.csv` are compared as authored tables, which leaves seven derived tables
unread (`clin_sig_authority_calls`, `clin_sig_concordance`, `colocalisations`, `consequences`,
`expression_effects`, `ld_pairs`, `locus_to_gene`); the two `clin_sig_*` are shown here, the other five are read
off the code. `clin_sig_concordance`'s manifest block carries a fact signature. Taking `DERIVED_TABLE_MODELS` whole
as the roster would report the licence table twice. RM19 and the 0.12.0 changelog record no decision to leave
`verification.json` out. The cheap repair is
an `unknown[]` line per file present and unread; comparing check records is a design question (an outcome, not a
source's answer), so it is the lead's to decide, not to infer.

**Resolved here 2026-12-15:** `compare_modules` now reads every derived table upstream names: `refresh.ROSTER`'s seven plus `compare.SIGNED_ONLY`, the other seven paired with upstream's signature functions (hand-kept, held to `hints.DERIVED_TABLE_MODELS` by a test), and a table nothing reads is a line in `unknown[]`. `verification.json` is compared in a new `checks[]` section, my call on the design question: what each check compared and found (subjects, findings, skip reason), never its release or producer, so `placement_agreement` 10 → 0 shows as `moved`; a side whose records no longer bind its bytes is named in `unknown[]` and not compared (F138's rule). Tests in `tests/test_compare.py` (the F224 block), each failing on the old code. `compare_to_published` reads six manifest fact blocks and no check records: a separate item, the lead's.

## F223 — after `reverse_module`, re-running `enrich_module` restores `placement_agreement` by name with nothing compared; only `refresh_sidecar` brings it back whole

**Found:** 2026-12-14, tester, plugin 0.48.33 (just-dna 0.11.0), host MCP, unattended, finishing F212's re-attest
probe · **Severity:** low · **Status:** open; ours (`reverse_module`'s `next`, `verification.md`; to the lead).
Asset `assets/reverse_reattest_placement_hfe`.

`reverse_module` says *"re-run what produced them on the reversed spec ... Then `close_module`"*, naming each lost
check with its producer but no tool. `enrich_module` on the reversed HFE copy writes all nine names back; eight match
the original's scope, but `placement_agreement` comes back `skipped: nothing_to_check` with 0 subjects where the
original compared 10, because the reversed `resolution.csv` is kept (`source=reversed`) and upstream compares
recorded rows only under `--rederive`. `refresh_sidecar("resolution.csv")` on a second copy re-derives the file
(fact signature unmoved) and the check returns at 10. A record with the right name and an empty scope is easy to
read as restored. Separately, `verification.md`'s producer table (the 0.6.4 walk) lists five members for
`enrich_module`; on 0.11.0 it wrote all nine of these. Closed and compiled later the same day: both copies close and compile strict green with the same six
warnings and content signature, and the manifest ships `placement_agreement` at 0 from the enrich-only copy with no
warning. `audit_module`'s `checks_that_never_ran` does name it (*"recorded rows are compared only under
--rederive"*): findable, but the route, `refresh_sidecar("resolution.csv")`, is named nowhere. `compare_modules`
from the original says nothing of it (F224).

**Scope, corrected 2026-12-14 22:12Z (commit b9c40c5) (wider than `reverse_module`, narrower than every re-run).** Three re-enriches on
0.48.33: the untouched original (`r46_bind`, its 0.7.3 record still binding the authored bytes) keeps
`placement_agreement` at 10, as `verification.md` point 4 says `merge_records` does. A copy whose authored bytes moved
by one `module.name` edit (`r46_store_on`, `r46_store_off`, from `r44_hfe_check`) records it at 0,
`nothing_to_check`, like the reversed copy. So the trigger is a record that no longer binds, which any authored
edit followed by `enrich_module` produces, not only `reverse_module`; `module-refresh`'s *"a re-run does not
refresh anything already recorded"* is about sidecars and says nothing of this. The registry's own rebuild of
`test-sheep/test_hfe_hemochromatosis@0.1.0` (from `r44_hfe_check`, the renamed copy) also records 0, so the
server does not re-derive either (observed on that copy; a reversed spec was not published).

**Resolved here 2026-12-15:** upstream's skip reason names `--rederive`, and nothing said that here it is `refresh_sidecar`. Now `cli_map.FLAGS` maps the flag, so `audit_module`'s `checks_that_never_ran` adds the route beside the reason; `enrich_module` warns when a check it just recorded compared nothing for want of a re-derive (`_checks_awaiting_a_rederive`), naming `refresh_sidecar(sidecar='resolution.csv')`; `reverse_module`'s `next`, `verification.md` (the producer row, gotcha 4) and `module-refresh` say so. Tests: `tests/test_passes.py::test_a_check_left_empty_for_want_of_a_rederive_names_the_route`, `tests/test_audit.py::test_a_skip_that_names_the_rederive_flag_names_the_tool_that_does_it_here`, `tests/test_cli_map.py::test_the_rederive_flag_names_refresh_sidecar_and_not_its_longer_neighbour`, each failing on the old code.

## F226 — `registry_search` drops the subtitle `registry_set_subtitle` sets, so reading the card back shows the change as not taken

**Found:** 2026-12-14, tester, plugin 0.48.33 (registry 0.38.0), host MCP, unattended, first probe of the no-bump edit
tools · **Severity:** low · **Status:** open; ours (`tools/research.py`, `_module_card`; to the lead). Asset
`assets/subtitle_unseen_in_search_hfe`.

`registry_set_subtitle` says the subtitle "overrides what the card renders". After setting one on
`test-sheep/test_hfe_hemochromatosis`, `registry_search` (by `namespace` and `query`, and again by `group` and `gene`)
returned the card with the authored `description` and no subtitle, though the polygon's own listing carried the new
`short_description` in the same answer. `_module_card` has no field for it. `registry_get_module`, the read-back
`module-publish` teaches, does show it, so this misleads someone reading a listing, not an author following the skill. The registry refused an over-long and a
two-line subtitle as promised, `clear=true` restored `null`, and the changelog and readme amends held (digest
unchanged, the manifest's readme hash follows, the download verifies).

**Resolved here 2026-12-15:** `RegistryModule` carries `short_description`, and `_module_card` reads it from the catalog's card, so `registry_search` shows a subtitle `registry_set_subtitle` set. Test: `tests/test_registry_targets.py::test_a_card_carries_the_subtitle_registry_set_subtitle_sets`.

## F225 — `registry_yank` says "new installs land on the previous good version" when it yanked the only version, and the registry then answers "no published version"

**Found:** 2026-12-14, tester, plugin 0.48.33 (registry 0.38.0), host MCP, unattended, first probe of
`registry_yank`/`registry_unyank` · **Severity:** low · **Status:** open; ours (`tools/registry.py`, the yank's
success message; to the lead). Asset `assets/yank_only_version_hfe`.

Yanking `test-sheep/test_hfe_hemochromatosis@0.1.0`, the module's only version, on the polygon returned *"until you
do, new installs land on the previous good version"*. There is none: `registry_get_module` then shows
`latest_version: null`, and `registry_download(version="latest")` answers *"HTTP 404 ... has no published
version"*. Every other claim held (out of listings and `latest`, pinned download verifies, the content claim still
blocks, unyank restores both). The sentence is unconditional; a yank of a first release on the catalog would tell
its author consumers are still served.

**Resolved here 2026-12-15:** the yank's success message and docstring no longer promise a previous version: new installs get the newest version not yanked, and when the yanked one was the module's only one there is none and `latest` answers "no published version". The message names both cases because telling them apart would cost another request. Test: `tests/test_registry_targets.py::test_a_yank_does_not_promise_a_previous_version`, which fails on the old message.

## F227 — `review_logs` reprints a short credential line whole in `detail`, and its `sk-` shape misses Anthropic and OpenAI keys

**Found:** 2026-12-14, tester, plugin 0.48.33 (compiler 0.11.0), host MCP, unattended, first probe of `review_logs` ·
**Severity:** medium · **Status:** open; ours (`logscan.py`, `_redact` and `_CREDENTIAL`; to the lead). Asset
`assets/review_logs_credential_echo`.

`_redact` says a flag that reprints a credential "has copied it somewhere new", yet it shortens only lines over 120
characters, by position: a planted `api_key = ...` line and a `password: ...` line came back whole in `detail`, on
two copies, and a password at the head of a 177-character line came back too.
`\bsk-[A-Za-z0-9]{16,}` matches neither `sk-ant-api03-...` nor `sk-proj-...`, the hyphenated prefixes current
Anthropic and OpenAI keys carry, so neither was flagged; nor were Hugging Face, fine-grained GitHub, AWS key-id or
zuliprc `key=` shapes. Listing what ships (through upstream's `discover_logs`) held.

**Resolved here 2026-12-15:** `logscan` withholds every matched value (`‹withheld›`, the key name or prefix kept so the line stays recognisable) before a flag is shown, wherever on the line it sits, and knows the shapes this finding listed: `sk-` keys with a hyphenated prefix (`sk-ant-api03-`, `sk-proj-`), GitHub (`ghp_`…, `github_pat_`), Hugging Face (`hf_`), AWS key ids (`AKIA`/`ASIA`) and a zuliprc `key=` line. Tests: `tests/test_logscan.py::test_each_credential_shape_is_flagged_and_its_value_withheld` and `test_a_credential_at_the_head_of_a_long_line_is_withheld`, 11 of which fail on the old scanner.

## F222 — the `answer_usage` description names a "store off" state that no documented route on this surface reaches

**Found:** 2026-12-14, tester, plugin 0.48.33 (enricher 0.11.0), installed copy, read only, unattended, probing the
0.48.33 changelog's `Live lookups (answer store off)` line · **Severity:** low · **Status:** open; ours (to the lead).
Asset `assets/answer_store_off_unreachable`.

Every `answer_usage` field says how its line reads *"with the store off"*, and the changelog announces that wording.
Upstream turns the store off with `enrich --no-answer-store`, `LookupClients(answer_store=False)` or
`JUST_DNA_ANSWER_STORE` exported empty. We build `LookupClients` with the default, take no store argument on any tool,
keep `JUST_DNA_ANSWER_STORE` off `remember_setting`'s list and out of `.env.template`, the README and every skill, and
record no reason for leaving `--no-answer-store` unwrapped (§5 parity). So an author, or an agent asked "ask it all
live", has no way in that we document, and the off line appears only if someone exports the variable unprompted. Not
checked: whether a project `.env` line reaches the enricher (needs a server restart).

**Resolved here 2026-12-14:** `enrich_module(answer_store=false)` runs upstream's `enrich` inside `answer_run(False)`, as `enrich --no-answer-store` does, so every lookup nested in the run asks its source live. `.env.template`, `module-enrich` and `cli_map.FLAGS` (`--no-answer-store`) name `JUST_DNA_ANSWER_STORE` set empty for every tool; `remember_setting` stays ours-only (the variable is upstream's, read, never forwarded). Test: `tests/test_passes.py::test_enrich_module_answer_store_false_runs_upstream_with_the_store_off`, which fails with the switch ignored.

## F221 — `SYMPTOMS.md`'s `conclusion_names_other_genotype` entry describes the compile's wording only; `lint_rows` says it another way

**Found:** 2026-12-14, tester, plugin 0.48.33 (compiler 0.11.0), host MCP, unattended, rechecking the 0.11 items ·
**Severity:** low · **Status:** open; ours (`skills/module-101/references/SYMPTOMS.md`, to the lead). Asset
`assets/conclusion_register_lint_vs_validate`.

Two rs1800562 rows whose conclusions each name the other's genotype. `validate_module` gives one warning for the pair,
coded `conclusion_names_other_genotype`, ending `Register: conclusion.` (`compiler.variant_checks`). `lint_rows` on
the same slip, carried into `conclusion` and `conclusion_lay`, gives four uncoded warnings, one per row per register,
worded *"conclusion_lay names genotype A/G (on line 3) at this locus and never this row's A/A …"* (`hints`). The
SYMPTOMS entry quotes only the compile's phrase, says the message *"ends `Register: <field>.`"*, and warns that *"a
count of warnings is not a count of rows"*; none of that matches the lint form, so an agent decoding a `lint_rows`
warning by its text, the step `module-symptom` teaches, does not reach the entry. The advice under it fits both. Not
checked: whether any other entry quotes a compile message whose `hints` twin is worded differently.

**Resolved here 2026-12-14:** the SYMPTOMS entry quotes the `lint_rows` wording beside the compile's (uncoded, `<register> names genotype … never this row's …`) and says the lint counts one warning per row per register, so a swapped pair in two registers is four. The question left open, whether another entry quotes a compile message whose `hints` twin is worded differently, was swept the same night over the eleven `hints` findings: three more entries (the template stub, the ragged row, the PAR twin's duplicate key) now quote their lint form too; the binning sentinel warning has no compile twin to match. Pointer: `skills/module-101/references/SYMPTOMS.md`, `conclusion_names_other_genotype`.

## F219 — `todo(list, module=…)` compares the string: the same spec directory with a trailing slash, or relative, lists nothing

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP, unattended · **Severity:** medium · **Status:** open; ours
(`tools/memory.py`, `r.module == wanted` on the raw string, to the lead). Asset `assets/todo_module_spelling`.

**Resolved here 2026-12-12:** `todo` matches a module under every spelling of it: a value naming an existing directory also answers to its resolved path (through `resolve_dir`, so a directory outside `JMC_WORKSPACE` matches as written), a trailing slash is ignored, and `add` stores an existing directory resolved. A `namespace/name` or bare name still matches as written. Test: `tests/test_localstore.py::test_a_spec_directory_lists_under_any_spelling_of_it`.

The description: *"`module` (`namespace/name` or a spec directory)"*, and *"read the list for a module before
resuming it"*. The person's store holds `longevity_sirt6` as a bare name, which is neither form, and as a run directory. `list(module=<run dir>)` returned records 6-8; the same path with a trailing slash returned
none, `open_count: 0`; `assets/htt_cag_repeats`, relative, missed records 2 and 3 stored absolute. `add` stores what
it is given (`assets/lint_blank_defaulted_htt/` became record 13, which the absolute path then does not list). An
agent resuming a module reads an empty list as nothing pending.

## F217 — a whole-gene `draft_from_clinvar` answers 560,646 characters, 96 % of it one per-row warning; the host saves it to a file

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), Claude Code 2.1.346, host MCP, unattended ·
**Severity:** medium · **Status:** open; ours (`tools/passes.py`, `draft_from_clinvar` passes upstream's `warnings`
verbatim, to the lead); the per-row lines are upstream's (`clinvar_draft.py`, a CLI sub-list under a count line).
Asset `assets/clinvar_draft_result_size_brca`.

**Resolved here 2026-12-12:** an upstream worklist of up to fifty indented lines passes whole; a longer one is aggregated by reason (the text after " — ", allele values masked), one example line per reason with a count of the rest (`tools/passes.py::_cap_sublists`, applied in `_draft_result` so every drafter gets it). A rarer instruction such as upstream's chrY line is kept wherever it falls; the count line is untouched. module-draft and SYMPTOMS say each row's own `ref` and `alts` name its pair. Tests: `tests/test_passes.py::test_a_drafts_long_worklist_is_aggregated_by_reason_under_its_count_line`, `::test_a_short_worklist_passes_whole`.

CLAUDE.md §5: *"Aggregate repeated warnings by reason, with a count."* `draft_from_clinvar(genes=["BRCA1","BRCA2"],
use="unstated")` on a fresh scaffold drafted 6,579 variant rows, and its answer carried 6,584 warnings, 6,579 of them
*"  genotype for rs…: ClinVar publishes A>G — an allele pair from {A, G}"*, under the count line that already says
*"6579 row(s) carry an unreplaced genotype placeholder"*. The answer was 560,646 characters. Claude Code 2.1.346 saves
a background result over 50,000 characters to a file (the liaison's hosts note, f3fa1f2): the agent got ~50,000
characters of genotype lines inline, then a file whose one JSON line Read cannot page, with `tables`, `next_step` and
`panel_provenance_status` after the half-megabyte list.

## F216 — `enrich_facts` reports `rows_written` as the table's length: a run that changes nothing says 156 rows written

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP, unattended · **Severity:** low · **Status:** open; ours
(`tools/passes.py`, `rows[name] = len(result.rows)`, to the lead). Asset `assets/enrich_facts_rerun_hfe`.

**Resolved here 2026-12-12:** `enrich_facts` reports `rows_before` per pass, counted from the sidecar it merges into just before it runs, beside `rows_written` (whose description now says it is the table's length after the merge). A pass whose table's row count did not change is named in a warning (rows counted, not compared), which says upstream does not report whether present rows were asked again. Test: `tests/test_passes.py::test_a_rerun_that_adds_nothing_says_so_rather_than_counting_the_table`.

The second run of F215's probe answered `rows_written: {frequencies: 156, gene_metrics: 2, dosage: 2}` beside
sidecars byte-identical to the first run's, with `covered` and `missing` empty for all three passes. `rows` on
upstream's result is the merged table, so the field counts what the file holds, not what was written, and on a
re-run it even rises (gene_metrics 1 → 2: the ClinGen row is now in the table). Empty `covered` and empty `missing`
on a successful run say nothing about the 16 variants and one gene the file holds; whether the passes skipped them as
already present or asked again is not in the answer (unchecked), and an agent cannot tell this run from one that
consulted nobody.

## F208 — `audit_module`'s derivation signal drops a release upstream cannot speak for once another release changed the table, and calls that release a change

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), host MCP, unattended · **Severity:** low ·
**Status:** open; ours (`audit.derivations_changed_since`, to the lead). Asset `assets/audit_enriched_with_hfe`.

**Resolved here 2026-12-12:** `audit.derivations_changed_since` keeps a release with no derivation record beside the known changes ("gwas_effects.csv: also enricher 0.8.8 has no derivation record, so whether it changed this table is unknown"), and without `enriched_with` it names each table's "newest enricher release that changed it or has no record to say otherwise" instead of "last changed by". Tests: `tests/test_audit.py::test_an_unrecorded_release_stays_beside_a_known_change` and the two `enriched_with=None` tests.

On `assets/reference_examples/hfe_hemochromatosis`, `audit_module(enriched_with="0.8.3")` lists *"gwas_effects.csv:
0.8.4 derivation_corrected, RM428"* and, for the two clin_sig tables, *"cannot say, enricher 0.8.8 has no derivation
record"*. Upstream's `rederive_reasons("0.8.3", "0.10.0", "gwas_effects.csv")` gives changes `[0.8.4]` and
`unknown_releases ("0.8.8",)`; `resolution.csv` the same, with 0.8.8 unknown beside two known changes. Our code reads
`unknown_releases` only when `needs_rederive` is `None`, so where a known change makes it `True` the unknown release
disappears from the detail. The verdict (decide) is still right, Kleene-wise; what is lost is that 0.8.8 may also have
moved these tables, unrecorded. Without `enriched_with`, the same signal says *"gwas_effects.csv: last changed by
enricher 0.8.8"*, from `newest_rederive_release`, about the release the other answer calls one with *"no derivation
record"*: one says a change happened, the other that nothing says whether it did.

## F209 — `registry_upgrade_status` says "21 current version(s) match ..., 21 not current", and explains `held` and `behind` to an answer that is all `would_upgrade`

**Found:** 2026-12-12, tester, plugin 0.48.31 (registry client 0.36.0), host MCP, unattended · **Severity:** low ·
**Status:** open; ours (`tools/research.py`, the message of `registry_upgrade_status`, to the lead). Asset
`assets/upgrade_status_wording`.

**Resolved here 2026-12-12:** the message tallies the matched modules by state ("21 module(s) match ..., each read at its latest version: 21 would_upgrade") and explains only the states present, in our words: `would_upgrade` says the registry's sweep would re-publish it and nothing is asked of the author yet. Tests: `tests/test_registry_claims.py::test_upgrade_status_filters_one_namespace_over_every_page`, `::test_upgrade_status_says_would_upgrade_asks_nothing_of_the_author`.

`registry_upgrade_status(target="test", namespace="test-sheep")` answered *"21 current version(s) match on the
polygon ..., 21 not current. `held` names a sweep verdict to read; `behind` may be a hold from before sweeps were
recorded. Republishing is the author's call, and never needed for a version that reads `current`."* The first
"current" is upstream's `version` field (*"current (non-yanked) latest version"*), the second the state `current`;
read aloud, the sentence says 21 current versions are not current. All 21 items, and 47 of 48 in the catalog, are
`would_upgrade`, which upstream defines as *"the newest recorded sweep was a dry run that would re-publish it"*; the
message names neither that state nor what it asks of the author (here: nothing yet, the registry's sweep would
re-publish them), and spends its guidance on `held` and `behind`, which number zero. An author told "21 not current"
and "republishing is the author's call" reads it as 21 republishes owed. The docstring lists the five states; the
message is what a lay author reads.

## F210 — `check_acmg` with no `acmg_sf` stated says "Every stated acmg_sf agrees with the list", and leaves its own note's decision out of `next_step`

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0, ACMG SF v3.3), host MCP, unattended · **Severity:**
low · **Status:** open; ours (`tools/checks.py`, `_acmg_next_step`, to the lead). Asset `assets/acmg_blank_hfe`.

**Resolved here 2026-12-12:** `check_acmg` reports `stated` (rows that state true or false) beside upstream's `checked`, whose description no longer claims it counts compared values. With nothing stated, `next_step` says nothing was compared instead of "Every stated acmg_sf agrees", and a listed gene with a blank cell is named in `next_step` as the author's decision. Tests: `tests/test_checks.py::test_acmg_with_nothing_stated_does_not_say_every_stated_value_agrees`, `::test_acmg_with_values_stated_counts_them_and_asks_nothing`.

On a copy of the HFE reference, whose 13 rows leave `acmg_sf` blank, `check_acmg` answered `checked: 13`,
`clean: true` and `next_step` *"Every stated acmg_sf agrees with the list, and verification.json records it."* No row
states a value. The same copy with `acmg_sf=true` on every row gets the identical `checked`, `clean` and `next_step`;
only `notes` tells them apart, where the blank copy carries *"HFE is on ACMG SF v3.3 ... set it to true if the module
means to carry the flag"*. That is a decision for the pilot (CLAUDE.md §10: a revisit outputs a decision list), and
the line an agent acts on says there is none. The check itself can fail (`false` on every row gives an HFE mismatch),
and upstream's attestation is honest (*"13 row(s) leave acmg_sf blank for a listed gene"*); the vacuous sentence is
ours. Asked of the green: could "every stated value agrees" have failed with zero stated? No.

## F212 — `reverse_module` drops upstream's notice that the reversed spec loses its attestation and closure

**Found:** 2026-12-12, tester, plugin 0.48.31 (compiler 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/advanced.py`, `reverse_module`, to the lead). Asset
`assets/reverse_drops_attestation_hfe`.

**Resolved here 2026-12-12:** `reverse_module` reads the source artifact's public manifest and, when it records a closure or check records, says in its message that the reversed spec does not carry them, lists them in `data.lost`, names each lost check and its producer in `data.lost_checks`, and says in `data.next` to re-run what produced them (then `close_module` where a closure was lost). The remedy names no single tool: records come from the enricher's passes and from the check tools. Upstream's half (its notice is a log line only) is format S190, answered by compiler triage. Test: `tests/test_pipeline.py::test_reverse_says_the_attestation_it_cannot_carry`.

The docstring: *"Use it to recover a spec from a compiled-only module, or to prove a round-trip"*; the answer:
*"Spec written to …"* and *"Compare `module_signature` on this and on the original spec."* On a compile of the HFE
reference, whose manifest carries a closure and nine check records, the reversed spec's signature matches, and its
recompile has the same `artifact_digest`, but `verification: null` and a new warning, *"This module records no
closure"*. Upstream says so at the reverse itself: `_verification_loss_notice`, *"the reversed spec will carry
neither: ... Re-run the enricher on %s to re-attest, and close it yourself"*, emitted as `logger.warning`, with the
comment *"losing it invisibly is the S16 silent-success shape."* Our wrapper returns none of it, so over MCP the loss
is invisible at the step where it happens, and the agent is pointed at the one comparison that passes. The later compile
warning names closure only; the lost check records and the re-attest remedy appear nowhere in what the agent reads.

## F206 — `study_facts` says the Catalog's ancestry belongs in `population`; 0.10's `studies.csv` has an `ancestry` column for it

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/authoring.py` `study_facts`, `skills/find-evidence/SKILL.md`, to the lead).
Asset `assets/study_facts_hfe`.

**Resolved here 2026-12-12:** `study_facts` names `studies.csv`'s coded `ancestry` beside the free-text `population`, quoting the column's description from the installed `StudyRow`, and says the Catalog's prose is not those codes and translating it is the author's. `find-evidence` says the same and no longer sends a Catalog accession to identifier columns `studies.csv` lacks. Test: `tests/test_study_facts.py::test_the_note_names_the_coded_ancestry_column_from_the_live_model`.

The docstring: *"**Answers `population` without leaving the module.** `studies.csv`'s `population` is the studied
cohort's ancestry"*; `find-evidence` says the same (*"`population` rarely needs to be reconstructed from the paper by
hand"*). The installed `StudyRow` has both fields, and upstream's description of `ancestry` is *"The 1000 Genomes
superpopulation(s) this estimate was measured in (AFR, AMR, EAS, EUR, SAS; multi-valued ...). `population` beside it
stays free text for the cohort."* `ld_pairs.md` says `ancestry` is the panel an LD pair is asked in. So the tool
points an agent with the Catalog's ancestry at the free-text column and never names the coded one that a later pass
reads; the Catalog's strings (*"African American or Afro-Caribbean, East Asian, European, Hispanic or Latin
American"*) are not those codes either, and nothing says the mapping is the author's. `find-evidence` also says *"The
accession belongs in `studies.csv`'s own identifier columns"*, while `module-tables/references/studies.md` says
studies.csv has no `study_accession`. A floor bump that was not adopted (`ancestry` arrived upstream; the tool's text
stayed on `population`).

## F207 — `study_facts` counts the GWAS pass's `not_found` rows as a study with no ancestry, and does not say none of the module's studies joined

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP, unattended · **Severity:** low · **Status:** open; ours
(`tools/authoring.py` `study_facts`, to the lead). Asset `assets/study_facts_hfe`.

**Resolved here 2026-12-12:** `not_found` rows are counted in `not_found_rows`, never as a study; `studies_csv_pmids` and `joined_pmids` say how many of `studies.csv`'s PMIDs the GWAS studies cover, and the note says when none do. Tests: `tests/test_study_facts.py::test_not_found_rows_are_counted_apart_and_are_no_study`, `::test_it_says_how_many_cited_pmids_the_gwas_studies_cover`.

On the HFE copy whose `gwas_effects.csv` the probe of `assets/refresh_first_fill_hfe` filled (200 rows), the answer
is *"181 distinct studies in gwas_effects.csv, 180 carrying an ancestry. Join to studies.csv on pmid."* The 181st
"study" is `pmid: null, study_accession: null, rows: 9`: the nine `status=not_found` rows for rsIDs the Catalog has no
association for. The docstring explains a null ancestry as *"the pass ran with `study_facts` off or the Catalog
published none"*; here it is neither, and it is not a study. Then the join it tells the author to make finds nothing:
none of the 58 GWAS PMIDs is among the 19 that `studies.csv` cites (clinical papers on HFE), so the tool that
*"Answers `population` without leaving the module"* answers it for zero of this module's study rows. The tool reads
both files' directory and could say how many of `studies.csv`'s rows it covers.

## F202 — a first fill tells the author "The source added these" about a copy that did not exist

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP · **Severity:** low · **Status:** open; ours
(`tools/refresh.py`, to the lead). Asset `assets/refresh_first_fill_hfe`.

**Resolved here 2026-12-12:** a first fill (no copy captured) lists no row in `only_in_rederived` and no longer warns "The source added these"; `rows_rederived` carries the count. Test: `tests/test_refresh.py::test_a_first_fill_lists_no_row_as_added_by_the_source`.

Every first fill this probe ran (frequencies, resolution, gene_metrics, literature on the HFE copy) answers
`capture: null` and `next_step` *"There was no sidecar to capture, so this was a plain derivation and nothing was at
risk"*, and in the same answer the warning *"156 row(s) are on subjects your copy did not have. The source added
these."* There was no copy. Read as drift, it says the source changed its answer, which is what `refresh_sidecar`
teaches as the one signal to look for (*"Read `signature_moved` first. It is the canary"*). `signature_moved` is
`null` there, rightly. On a first fill `only_in_rederived` also lists up to 40 rows with every cell (about 45 KB of
answer for `frequencies.csv`), nothing to compare them against.

## F203 — `refresh_sidecar` says literature.csv's pass is "sized by how much has been published"; it is sized by the module's citations

**Found:** 2026-12-12, tester, plugin 0.48.31, host MCP · **Severity:** low · **Status:** open; ours
(`tools/refresh.py`, to the lead). Asset `assets/refresh_first_fill_hfe`.

**Resolved here 2026-12-12:** `literature.csv` is no longer marked `corpus_sized`: its pass checks the PMIDs the module cites. `refresh_sidecar`'s docstring, the module docstring and SYMPTOMS.md name `gwas_effects.csv` alone as sized by what has been published, and the pre-run warning fires for it only. Test: `tests/test_refresh.py::test_the_corpus_sized_sidecars_are_the_ones_the_tool_warns_about`.

The docstring: *"`literature.csv` and `gwas_effects.csv` run passes sized by how much has been published rather than by
the rows you wrote"*; the code comment above `corpus_sized=True`: *"`enrich_literature` searches per variant across
the whole corpus."* A first fill on the HFE copy wrote 19 rows, one per PMID its `studies.csv` cites (19 distinct
over 33 rows, set-equal), and `answer_usage` reads `db=pubmed ... live=19`. Upstream's `enrich_literature`
docstring: *"Fill `literature.csv` from the citations a module makes."* It searches nothing; it checks each cited
PMID (plus DOI and full-text checks per PMID). A literature refresh is therefore bounded by the author's own
citations, which the five-of-seven split puts on the wrong side, and the corpus-cost notice the tool sends before
it runs overstates the bill.

## F201 — `refresh_sidecar` refuses gene_metrics.csv without `use` because "'unstated' silently skips the source", and it does not

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/refresh.py`, to the lead). Asset `assets/refresh_first_fill_hfe`.

**Resolved here 2026-12-12:** `use` stays required for gene_metrics.csv and gwas_effects.csv, but the refusal now says what it is: the declared_use cell of the source's licence row, published with the module; `unstated` is accepted and skips nothing (neither pass asks upstream's gate). The flag is renamed `records_declared_use` and held to each upstream pass's signature. `_shared.normalize_declared_use` and the module-draft guide state the gate's real rule. Tests: `tests/test_refresh.py::test_use_is_asked_of_exactly_the_passes_whose_upstream_records_it`, `::test_the_use_refusal_does_not_say_unstated_skips`.

Asked for `gene_metrics.csv` with no `use`, the tool refuses: *"`use` is required for gene_metrics.csv:
enrich_dosage_sensitivity reads a licence-bearing source ... There is no default because both possible defaults are
wrong — 'unstated' silently skips the source, and anything else asserts a position you may not hold."* On a copy of
the HFE reference example, `use="unstated"` ran both passes and wrote ClinGen's HFE dosage row
(`haploinsufficiency: autosomal_recessive`) with `declared_use_applied_to: [enrich_dosage_sensitivity]`, and a ClinGen
licence row reading `declared_use=unstated`. `use="commercial"` on a second copy wrote the same facts
(`fact_signature_after` equal, `sha256:5e2017a4…`); the one difference is that licence cell. So the refusal makes an
author state a licence position to get data whose terms allow every use, and the reason it gives describes a skip
that does not happen.

Why: upstream's gate (`licensing` fetch gate) skips under `unstated` only a source whose terms forbid sale.
`CLINGEN_TERMS.commercial_use` is `True` (CC0-1.0), and `enrich_dosage_sensitivity` does not consult the gate at
all; it only records the declaration. Our `SidecarPass("enrich_dosage_sensitivity", reads_licence_bearing_source=True)`
is a hand-written fact about a source's terms, which the enricher's `*_TERMS` constants already state. The same flag
sits on `enrich_gwas` for `gwas_effects.csv`; `GWAS_CATALOG_TERMS.commercial_use` is `None`, where upstream's gate
says *"no declared use changes that"*. Run: a first fill of `gwas_effects.csv` on a third copy with
`use="unstated"` wrote 200 rows from the Catalog (`declared_use_applied_to: [enrich_gwas]`), so it skips nothing
there either; `enrich_gwas` does not consult the gate, and only the declaration is recorded. The same sentence
is in `_shared.normalize_declared_use`'s docstring, where it is true only of a source that forbids sale.

## F204 — `draft_from_pubmind` says it "always skips" and "writes nothing whatever you pass"; under `use="commercial"` it wrote 15 rows and a NonCommercial licence row

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/passes.py` docstring, `skills/module-draft/GUIDE.md`, to the lead). Asset
`assets/pubmind_hfe_draft`.

**Resolved here 2026-12-12:** the docstring and the module-draft guide say PubMind is CC-BY-NC-ND-4.0 and drafts under any `use`; under `use="commercial"` a draft that wrote rows leads `source_findings` with a line saying compile will refuse them until the module declares non-commercial use. The compiler's no-sale refusal now maps `--use` in `on_this_surface` to the `use` argument of the tool that wrote the rows (`cli_map.FLAGS`). Tests: `tests/test_passes.py::test_a_pubmind_draft_under_a_commercial_declaration_says_it_cannot_ship` (fails on the old code), `tests/test_cli_map.py::test_the_compilers_no_sale_refusal_names_the_use_argument_here`.

The docstring: *"**Its licence is unknown, so today this always skips.** Measured 2026-09-12 ... this returns
`skipped=true` and writes nothing whatever you pass."* `module-draft` repeats it: *"`draft_from_pubmind` always skips
today, and that is upstream's gate rather than your mistake."* On a copy of the HFE reference,
`draft_from_pubmind(genes=["HFE"], use="commercial")` answered `skipped: false` and wrote 15 `variants.csv` rows
(`written: true`, each with `genotype=<<REPLACE>>` and a PubMind `clin_sig`) and a `pubmind` licence row:
`CC-BY-NC-ND-4.0`, `commercial_use=false`, `declared_use=commercial`. Its own warning says the terms now: *"It may not
be sold, so a module carrying these values compiles only under a non-commercial declaration"*. The skip was never
upstream's: `S99`'s answer (format `CONSUMER_SUGGESTIONS_HISTORY.md`) is *"does not reproduce on the drafter"*, since
the drafter never calls `check_declared_use`, which gates a fetch (RM320, *"acquisition-gate-is-not-a-read-gate"*);
the terms were stated by WGLab on 2026-09-28 and are now reported (`pubmind_draft.py`: *"So the terms are *reported*
and the draft proceeds"*). Our docstring and the guide kept the measurement S99 corrected. An agent reading the docstring will not call the tool, or will read a written draft
as impossible; one that does call it under `commercial` gets rows its declaration cannot ship, told only in a
warning. Checked: with the 15 placeholders filled by hand on a second copy, `compile_module(strict=false)` refuses: *"licensing: ['pubmind'] contribute annotation-layer content under terms that forbid sale, and this module records no non-commercial declaration for them. Re-run the enricher with a declared use (`--use non-commercial`)"*. So the gate holds and the cost is a draft the author must redo; that refusal's remedy names a CLI flag, and its `on_this_surface` maps only `close`, not the `use` argument of the tool that wrote the row.

## F205 — `draft_from_pubmind` says "306 of 41 position(s) the corpus speaks about could be mapped to a coordinate"

**Found:** 2026-12-12, tester, plugin 0.48.31 (just-dna 0.10.0), host MCP, unattended · **Severity:** low ·
**Status:** open; ours (`tools/passes.py`, `draft_from_pubmind`, to the lead). Asset `assets/pubmind_hfe_draft`.

**Resolved here 2026-12-12:** our sentence is gone: `mapped_positions` (ClinVar's positions in the genes) and `spoken_positions` (where PubMind has a record) are read correctly by upstream's own warning. Test: `tests/test_passes.py::test_a_pubmind_draft_under_a_commercial_declaration_says_it_cannot_ship` asserts the line is absent (fails on the old code).

`draft_from_pubmind(genes=["HFE"])` on a copy of the HFE reference answers in `source_findings`: *"306 of 41
position(s) the corpus speaks about could be mapped to a coordinate; the rest name a variant this pass could not
place."* Upstream's own warning in the same answer reads the same two fields correctly: *"PubMind states nothing at
265 of the 306 position(s) ClinVar attributes to HFE."* In `PubMindDraftResult`, `mapped_positions` is the positions
ClinVar attributes to the genes asked (306) and `spoken_positions` the ones PubMind has a record at (41). Our
sentence reads them as numerator and denominator of a mapping rate, so it prints a fraction above one and says some
variants could not be placed, which nothing measured. The arithmetic is upstream's warning already.

## F211 — `draft_from_mitomap` calls itself "the only source here for mtDNA"; on the LHON genes it drafts nothing and `draft_from_clinvar` drafts 23 rows

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0), host MCP, unattended · **Severity:** medium ·
**Status:** open; ours (`tools/passes.py`, the docstring and the empty-run `next_step`, to the lead). Asset
`assets/mitomap_lhon_draft`.

**Resolved here 2026-12-12:** `draft_from_mitomap`'s docstring calls it an increment over ClinVar and says to draft with `draft_from_clinvar` first; an empty draft's `next_step` names `draft_from_clinvar` for the rows withheld as ClinVar's; the module-draft guide says the same. Test: `tests/test_passes.py::test_an_empty_mitomap_draft_names_clinvar_for_what_it_withheld` (fails on the old code).

The docstring: *"MITOMAP is **CC-BY-3.0** and the only source here for mtDNA."* On a fresh scaffold,
`draft_from_mitomap(genes=["MT-ND4","MT-ND1","MT-ND6"])` answered `candidates: 151`, `tables: []`, `withheld`
`photocopy 97` (*"publish an allele ClinVar already carries and were not drafted"*) and `unrated_miss 54`, and
`next_step` *"Nothing was drafted ... it may simply have nothing for what you asked."* The source had 151 rows. The same
three genes through `draft_from_clinvar(dry_run=true)` would add 23 `variants.csv` rows. Upstream's drafter is built
as *"the MITOMAP-miss increment (RM171). **Only the rated misses are written**"*, an increment over ClinVar. An agent
building an mtDNA module reads our docstring, calls this tool, gets nothing and is told the source may have nothing;
neither the docstring nor the answer names `draft_from_clinvar`. MT-TL1 gave the same empty draft
(`assets/mt3243_heteroplasmy`): two runs over four genes. Over all 37 MT genes (`dry_run=true`) the lane would
draft 2 of 1,052 candidates (one `[LB]` in MT-RNR1, one `[VUS]` in MT-TL2), 679 withheld as ClinVar's, so the lane
works and is what upstream says, an increment. `skills/module-draft/GUIDE.md` repeats the claim: *"draft_from_mitomap(...)
# mtDNA, and the only source for it"*.

## F214 — `draft_from_clinpgx` says F508del is recovered; it drafts only the non-carrier genotype and skips every carrier row as a "structural allele"

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0, snapshot `clinpgx_2026-08-05`), host MCP, unattended
· **Severity:** high · **Status:** open; the skip and its warning are upstream's (`just_dna_enricher.clinpgx_draft`,
`skipped_symbolic`, to the liaison); the docstring's claim is ours (`tools/passes.py`, `draft_from_clinpgx`, to the
lead). Asset `assets/clinpgx_f508del_carriers`.

**Resolved here 2026-12-12:** our half. `draft_from_clinpgx`'s docstring no longer says a re-run recovers F508del: it says the carrier genotypes `CTT/del` and `del/del` are still skipped (upstream S193) and to author them, and the pharm_variants dossier says the same. Its scrambled paragraph (the budget line had landed mid-sentence) is rewritten. Upstream's skip is format S193 (the liaison's).

The docstring: *"`CTT/CTT` ... [was] declined, costing CFTR F508del and every MT-RNR1 annotation ... a plain re-run
is the whole repair."* `draft_from_clinpgx(genes=["CFTR","MT-RNR1"], use="non-commercial")` on a fresh scaffold drafts
7 rows for rs113993960, all `CTT/CTT`. The snapshot holds 21: 7 each of `CTT/CTT`, `CTT/del`, `del/del`. The 14
carrier rows are the whole of *"14 annotation(s) skipped: naming a structural allele (del/ins/dup) ... only with a
length, and ClinPGx publishes none ... Add the length by hand if you know it."* The length is in the genotype string:
`del` is the deletion of the record's `CTT`, a 3-base indel, not a symbolic SV. The warning names no rsID, so an agent
cannot tell it lost F508del; the rows it kept say *"as compared to patients with the CTT/del or del/del genotypes"*.
A CF pharmacogenomics module drafted this way holds the drug-response rows for people without the variant only.
MT-RNR1's haploid rows, the other half of the claim, hold.

## F213 — `lookup_old_assembly` reads a strand-flipped SNV as an indel, and the base its `next_step` names recovers a different variant

**Found:** 2026-12-12, tester, plugin 0.48.31 (enricher 0.10.0, Ensembl GRCh37 release 116), host MCP, unattended ·
**Severity:** high · **Status:** open; the `next_step` is ours (`tools/research.py`, `_old_assembly_next_step`, to
the lead); the message's indel-only reading and the overlapping record's alleles left unsaid are upstream's
(`just_dna_enricher.grch37`, to the liaison). Asset `assets/old_assembly_strand_flip_hfe`.

**Resolved here 2026-12-12:** our half. `next_step` reads the alleles' shape: an indel still gets the neighbouring anchor; a substitution is told a neighbour's record is a different variant and to ask at the same position on the other strand (complemented), or without alleles. One side given says the neighbour is for an indel only. Tests: `tests/test_old_assembly.py::test_a_substitution_on_the_other_strand_is_never_sent_to_a_neighbouring_base` and `::test_alleles_given_on_one_side_only_say_the_neighbour_is_for_an_indel_only` (both fail on the old helper). Run live from the checkout: C>T at 6:26093141 now names G>A at the same position, which recovers rs1800562. Upstream's message half is format S192 (the liaison's).

The docstring: *"`ref` and `alts` (comma-separated) narrow it. An indel is matched only where Ensembl anchors its own
record ... there `none` is not absence."* HFE p.C282Y asked as `6:26093141 G>A` recovers rs1800562. Asked on the other
strand, `C>T`, as an old array or paper may print it, the answer is `none` with *"1 dbSNP record(s) overlap the
position ... An indel is recorded at one anchor only: retry at a neighbouring anchor"* and our `next_step` *"for an
indel ... Ask again one base right with the alleles padded from there."* Both alleles are single bases; there is
nothing to pad. Following it, `6:26093142 C>T`, returns `recovered`, rs1177377262, *"author that rs-number instead of
the coordinate"*: a different variant, under the tool's instruction to author it. p.H63D (rs1799945) asked as the
complement `G>A` gets the same advice. Our `next_step` fires on every `none` with alleles given, whatever their length;
the answer never says the overlapping record starts at the position with alleles `G/A`, the exact complement, which is
the reading upstream's `enrich` already gives a strand flip (RM382, F-list in `just-dna-format-pending-fixes.md`).

## F200 — `refresh_sidecar`'s first fill says "commit the file" when one of its two passes did not run

**Found:** 2026-12-10, tester, plugin 0.48.30 (installed copy, just-dna 0.10.0), stdio · **Severity:** low (half a
table, said as whole; nothing lost, a later refresh adds the rest) · **Status:** resolved here 2026-12-10: `next_step` names each pass that did not run and says the file is part of the table; `passes_not_asked`'s description no longer says the source was asked. Tests: `tests/test_refresh.py::test_a_first_fill_with_a_pass_not_run_does_not_call_the_file_whole` and the outage test beside it (both fail on the old `_next_step`).

`refresh_sidecar(sidecar="gene_validity.csv")` on a fresh copy of `assets/htt_cag_repeats`, where STRchive's lane
could not be opened (`[Errno 20] Not a directory` on the cache path), answered `success: true`, `passes_run:
[enrich_gene_validity]`, `rows_after: 1`, and listed STRchive under `passes_not_asked`. Its `next_step` reads
*"There was no sidecar to capture, so this was a plain derivation and nothing was at risk. Commit the file; from here
a refresh has something to compare against."* The warnings say only that a row was added. The file lacks STRchive's
`HD_HTT`, which the same call writes when the lane opens. The field's own description says *"Rows it would have added
are absent, so ask it again once it answers"*; the sentence an agent acts on says the opposite. `_next_step`'s
`fresh_start` branch returns before reading `passes_not_asked`; the same holds for a real STRchive outage on a first
fill (read from the code, not run: STRchive did not go down while probing). A side note: the field says the pass's
*"source never answered"*, and here no source was asked; upstream's `strchive_validity` wraps any `OSError` as
`GeneValidityUnavailable` (one `except` clause; whether that is meant is the liaison's to ask).

**Reproduce:** `assets/gene_validity_first_fill/` (README, "Recheck at the release";
`refresh_half_fill_0.48.30.json`): copy `assets/htt_cag_repeats` and run the call on a server whose environment
leaves `JUST_DNA_PIPELINES_CACHE_DIR` unset, on a machine where the default `~/.cache/just-dna-pipelines` is a file
(this one's guard, CLAUDE.md §11). That is how it was reproduced. Pointing the variable at a regular file should do
the same elsewhere; tried twice, ClinGen's export failed first both times (a 500, a reset), so it is unconfirmed.

## F199 — `refresh_sidecar`'s refusal sends the agent to a CLI command and to a `capture` that is null

**Found:** 2026-12-10, tester, plugin 0.48.29 (just-dna 0.10.0), host MCP; reproduced on main 9eafc63 over stdio ·
**Severity:** low (a first fill of `clinical_assertions.csv` before `enrich_module` is the natural order to try) ·
**Status:** resolved here 2026-12-10: `SidecarRefreshReport.on_this_surface` maps the CLI commands `refused`
and `warnings` name, and `next_step` points at `capture` only when a copy exists. Test:
`tests/test_refresh.py::test_a_refusal_naming_a_cli_step_says_the_tool_and_points_at_no_missing_copy` (fails with
the mapping off).

On a spec with no `resolution.csv`, `refresh_sidecar(sidecar="clinical_assertions.csv")` refuses with upstream's
*"run `just-dna-enricher enrich` first"*. Two things in the same answer:

1. The result carries no `on_this_surface`, so nothing says the step is `enrich_module` here. `ValidationReport`,
   `CompileReport` and `DraftResult` map the CLI commands their messages name (F132); `SidecarRefreshReport` does
   not, and the mapping reads `errors`/`warnings`/`info`, never a `refused` string.
2. `next_step` says *"your copy is at `capture` either way"* while `capture` is `null`. The same answer's `refused`
   says there was no prior file, so there is no copy anywhere.

**Reproduce:** copy `assets/clinvar_shifted_indel_miss/shifted/` without `observed/`, then call
`refresh_sidecar(spec_dir, sidecar="clinical_assertions.csv")` before `enrich_module`.

## F197 — three documents say no tool fills `gene_validity.csv` the first time; `refresh_sidecar` does

**Found:** 2026-12-10, tester, plugin 0.48.29 (just-dna 0.10.0), host MCP · **Severity:** low (an agent is sent to
the CLI for what the server does) · **Status:** resolved here 2026-12-10 in `413a8df`: `cli_map` maps `gene-validity`,
`strchive-validity` and `assertions` to `refresh_sidecar` (its sidecar argument), `CLI.md` names the tool, and
`gene_validity.md`'s first gotcha says it is the one route. `tests/test_cli_map.py` asserts `refresh_sidecar` is
among the mapped tools.

`cli_map.py` says *"no tool fills gene_validity.csv the first time"*, `references/gene_validity.md`'s first gotcha
says the table is *"CLI-only"* and to *"shell out to `just-dna-enricher gene-validity <dir>`. Do that"*, and
`CLI.md` shows `—` in the MCP column for it. On a copy of `assets/htt_cag_repeats` with no such file,
`refresh_sidecar(sidecar="gene_validity.csv")` ran both passes (ClinGen's and STRchive's) and wrote two rows and
their two licence rows, `success: true`.

**Reproduce:** `assets/gene_validity_first_fill/` (README).

## F196 — `draft_from_clinvar` says `genes_unmatched` lists the genes that yielded no row; a hand-authored row of the gene takes it off the list

**Found:** 2026-12-10, tester, plugin 0.48.29 (just-dna 0.10.0), host MCP · **Severity:** medium (the block
publishes into the manifest) · **Status:** the wording resolved here 2026-12-10 in `fe42287`: the tool description,
`panelspec.py`, `module-draft`'s guide, `module_spec.md` and the SYMPTOMS entry give upstream's own definition
(asked genes with no row of any origin in `variants.csv`) and say an absent gene may still have no ClinVar row under
the draft's significance. Whether the field should count by the predicate is upstream's, filed as format S188
(ed5af4d), tracked in `just-dna-format-pending-fixes.md`.

The tool's description says the block carries the *"genes that yielded no row"*, and `skills/module-draft/GUIDE.md`
says that list *"is what tells a reader a gene came up empty from a gene nobody asked for"* (the 0.48.27 changelog
line and `panelspec.py`'s docstring say the same). On a copy of `assets/fto_bmi` (three hand-authored FTO GWAS
rows), `draft_from_clinvar(genes=[FTO, MC4R])` drafted 24 MC4R rows and no FTO row, and wrote
`genes_unmatched: []` under `significance: [likely_pathogenic, pathogenic]`. The FTO row the author wrote counts as
a match. Upstream's field is narrower and the code keeps it (*"Requested genes with no row in variants.csv"*,
`clinvar_draft._record_unmatched`), and our `SYMPTOMS.md` entry for `panel_unmatched_has_rows` even teaches
re-drafting to take such a gene off the list. A reader of the published manifest is told FTO carries a pathogenic
ClinVar row under that snapshot. Rows of another significance (a benign draft whose block was withheld) would count
the same way. What held on the second pass (withheld on a different significance, merged genes, only the key
changed, comments kept, logged without a path) is in the asset's README.

**Reproduce:** `assets/panel_provenance_unmatched/` (README; `fto_block_after_draft.yaml`).

## F193 — F192's fix turns every coordinate lookup on the registry route into a miss, and the live fallback drops the registry's ClinVar call

**Found:** 2026-12-10, tester, main at 3d8a1d5 (41bce45, unreleased), stdio, `JUST_DNA_PIPELINES_CACHE_DIR` an
empty directory · **Severity:** high (a regression, not yet released) · **Status:** resolved here 2026-12-10 in `b906956` (unreleased; F192's fix had not shipped either): only an rsID-only key can miss for want of a locus, so a coordinate lookup the registry answered stays the registry's, ClinVar call included. Test: `tests/test_routing.py::test_a_coordinate_lookup_the_registry_answered_is_not_a_miss` (fails with the old rule).

The fix raises a miss when the registry's report has no locus, and the docstring now says
`local_online_after_registry_miss` *"means its snapshots did not place the key and the live service was asked"*.
But a coordinate key never comes back with a locus: the local route answers
`lookup_variant(chrom="22", start=42130692, ref="G", alts="A")` with `loci: []` and ClinVar's `drug_response`
(2 stars). Before 41bce45 (bf565ae) the registry route answered the same call the same way, ClinVar call included,
`answered_by: "registry"`. Now it says *"no snapshot the registry holds placed this key"*, falls back live, and
answers `clin_sig: []`: the ClinVar call is lost and the route blames the registry for a key it served. The same for
`6:56464724 C>A`. The rsID forms are fine (F192's recheck below).

**Reproduce:** `assets/lookup_route_divergence/` (`registry_coord_bf565ae.json`, `registry_coord_41bce45.json`,
`local_coord_41bce45.json`).

## F194 — on the registry route every upstream finding arrives as `info` with a Python dict as its message

**Found:** 2026-12-10, tester, plugin 0.48.29 and main 3d8a1d5, stdio, registry route · **Severity:** medium ·
**Status:** resolved here 2026-12-10 in `b906956`: `to_findings` reads a mapping by key (`_shared._field`), so a registry finding keeps its `level`, `column` and `message`. Tested in the F193 test above (fails with the mapping read off).

`_shared.to_findings` promises *"preserving `level` verbatim"*. On the registry route the report's findings are
dicts, and `getattr(dict, "level", "info")` returns the default, so each becomes `level: "info"` with
`message: "{'level': 'warning', 'column': 'clin_sig', 'message': \"PubMind's own records disagree here …\"}"`.
That PubMind conflict is a `warning` on the local route for the same key; on the registry route it is demoted to
`info` and its `column` is lost. Present in every registry answer of the asset, 0.10 and 0.11 alike.

**Reproduce:** `assets/lookup_route_divergence/registry_hit_rs1065852_41bce45.json` against `local_coord_41bce45.json`.

## F195 — a registry miss's `route.why` opens by saying the registry's snapshots answered

**Found:** 2026-12-10, tester, main 3d8a1d5, stdio · **Severity:** low · **Status:** resolved here 2026-12-10 in `b906956`: the registry route's `why` says its snapshots were asked, not that they answered, so the sentence a miss keeps stays true. Asserted in `test_a_registry_report_with_no_locus_falls_back_live_and_says_so` (fails with the old wording).

`missed_at_registry` prefixes the original route's text, so a miss reads *"… so this was answered by the registry's
snapshots rather than by fetching. The registry could not serve it either (…), so this fell through to the live
service"*. The label is right; the first sentence says the opposite of the second. F192's fix makes this the text of
every rsID miss.

**Reproduce:** `assets/lookup_route_divergence/registry_miss_41bce45.json`.

## F192 — on the registry route, `lookup_variant` answers an empty locus for an rsID no snapshot holds, labels it answered by the registry, and calls an online call offline

**Found:** 2026-12-10, tester, plugin 0.48.29 (just-dna 0.10.0) and `adopt-0.11` (6f939a5, 0.11.0), stdio, the
`call.py` recipe · **Severity:** medium · **Status:** resolved here 2026-12-10 in `41bce45` (unreleased on main; reaches `adopt-0.11` by merge): the free offline batch stays (an anonymous online batch is refused `401 online_hint_needs_a_token`, measured on the polygon that day); a report with no locus is now a registry miss, so the fallback asks live and the route reads `local_online_after_registry_miss` with the reason; a hit's `route.why` says rsID currency was not asked on that route, and the docstring no longer promises it there. Tests: `tests/test_routing.py::test_a_registry_report_with_no_locus_falls_back_live_and_says_so` (fails with the fix off) and the hit assertion beside it. Seen on the way: the `frequencies=true` single-hint form answers `422` on the polygon for an rsID-only key (the client sends an empty `start`), so that path always falls back; handed to the liaison. Before the fix: The liaison's reading (2026-12-10): the batch half is ours too, since `research.py` never passes `offline=False` and the client and route default to offline; an online batch needs a token, so what an anonymous online miss does is part of the fix. The registry owes only its docstrings' unconditioned *"goes online for the misses"* (registry S38). Currency on a hit is the registry's design today; format S186 would let the offline pass answer it.

The description: *"`route` says who answered — a missing snapshot lane sends the question to a registry that holds
one, and `local_online_after_registry_miss` means no snapshot served it at all."* With the default settings
(`snapshot_route="auto"`, `proxy_target="test"` in `settings.py`) and no snapshot lanes on the machine
(`JUST_DNA_PIPELINES_CACHE_DIR` an empty directory, as before any provisioning),
`lookup_variant(rsid="rs2152382691")` with `offline: false` answers `loci: []`, `rsid_state: null`, the findings
*"rs2152382691: position remains unset"* and *"offline: rsID currency and frequencies were not checked"*, and
`route.answered_by: "registry"`. No snapshot served it (both lanes say *"not in the injected ... snapshot"*), so by
the description the route is `local_online_after_registry_miss`, and the local path would then have placed it: the
same call with the lanes present answers `6:56464724 C>A` from live Ensembl REST. Same answer on 0.10 and 0.11.

Why: `tools/research.py` sends a key-only call as a one-key `hint_variants` batch, whose comment says the batch *"goes
online only for the misses"*; the polygon's batch did not, and returned a report, so our fallback (taken only on an
exception or no report) never fired and `missed_at_registry` never relabelled it. The enricher's `offline:` sentence
is the registry's own offline pass, passed through verbatim to a caller who asked online. It is not only a miss's
symptom: for rs1065852, a snapshot hit, the registry route also answers `rsid_state: null` with the same `offline:`
line, where the local route asks dbSNP and answers `live`. So on that route rsID currency is never reported, and the
description's *"rsID currency"* holds on the local route only.

What an author meets: an rsID dbSNP and Ensembl both place comes back unplaced, attributed to the registry, and the
description warns only that *"under `offline=true` an empty result means unchecked, not absent"*: this one was
asked with `offline: false`. Asking with `chrom`/`start` or setting
`frequencies=true` (the non-batch `hint_variant` path) was not tried.

**Reproduce:** `assets/lookup_route_divergence/` (`registry_0.10.json`, `local_0.10.json`).

## F190 — `enrich_module` answers `success` for a row it just marked withdrawn, which then refuses the compile in both modes

**Found:** 2026-12-10, tester, branch `adopt-0.11` (09d7de6, just-dna 0.11.0, not released), stdio on that
worktree's server · **Severity:** low · **Status:** resolved on branch `adopt-0.11`
2026-12-10, ships with the 0.11 adoption: `enrich_module` reads `rsid_status=withdrawn` back from the rows it
wrote and names each such rsID in `warnings` with its placement and the remedy (`passes._withdrawn_lines`); the
`stale_rsids` description now says it holds the identifier check's verdicts, which an offline run does not ask.
Test: `tests/test_passes.py::test_a_withdrawn_rsid_is_named_in_the_answer`.

`enrich_module(offline=true)` on `assets/dbsnp_withdrawn_rsid` (rs2152382691, which dbSNP lists as unsupported, and
the merged rs332 as a control) writes what 0.11 promises: rs2152382691 at `6:56464724 C>A` with `authority=dbsnp`,
`rsid_status=withdrawn`, `source_release=dbsnp_157`. But its answer is `success: true`, `resolved: 2`,
`unresolved: []`, and its only warnings are the offline ref check and VRS coverage. Nothing says that one row is
withdrawn and will stop `validate_module` and `compile_module` in `best_effort` too. Upstream's
*"dbSNP history: dbSNP classifies as unsupported (1 rsID(s): rs2152382691)"* is a `logger.warning` in
`just_dna_enricher.dbsnp_history` and reaches only the server's stderr. The value is in the sidecar the run just
wrote (`resolution.csv`'s `rsid_status`), so reading it back is ours (CLAUDE.md §10, a derived value a sidecar
already carries).

Second half, a claim: `stale_rsids` is described as *"rsIDs that were merged or withdrawn"* and comes back `[]`
with one merged and one withdrawn row. Upstream fills it from its identifier check, not from the history lane, so
the description promises more than the field holds offline.

Held: `validate_module(strict=false)` and both compiles refuse with upstream's sentence, and the skills' remedy
(drop the rsID, keep the coordinates, through a logged edit) clears it. So the cost is one round trip: the agent
learns at validate what enrich already knew.

**Reproduce:** `data/interim/t011_withdrawn` (re-keyed; the first run's answer in the README of the asset).

## F189 — `draft_from_civic` on a gene the snapshot does not carry answers an empty success

**Found:** 2026-12-07, tester, plugin 0.48.28, stdio · **Severity:** low · **Status:** resolved here 2026-12-08:
a draft that wrote nothing says so in `next_step` instead of asking to curate stubbed cells (every drafter,
`passes._draft_result`); `draft_from_civic` warns when none of the genes asked had a row, naming the snapshot, its
germline-only build and the somatic rows it dropped (`passes._civic_found_nothing`), and its docstring says the
snapshot is germline-only (tests `test_a_draft_that_wrote_nothing_does_not_ask_to_curate_stubbed_cells`,
`test_the_civic_snapshot_drops_somatic_rows_as_the_warning_says`). Previously: open; ours (the answer and the
docstring).

`draft_from_civic(genes=["EGFR"], use="commercial")`, online and offline, with and without a FASTA, answers
`candidates: 0`, `tables: []`, `warnings: []`, `withheld: {"gene_not_requested": 507}`, and a `next_step` of
*"Curate the stubbed cells — genotype, state, weight, conclusion are yours"*, when there are no cells. EGFR is
the gene CIViC curates most, but somatically: the local snapshot (`civic_01-Nov-2026`, 507 records, 476 of them
VHL) is germline-only, its `release.json` counting 4160 rows dropped as `non_germline_origin`. Neither the tool's
docstring nor the answer says the snapshot is germline-only, or that nothing was found for the gene asked. The
only trace is `gene_not_requested` equal to the whole snapshot, which reads as "you asked for something else".

**Reproduce:** `data/interim/r28_civic_nofa` (offline), `r28_civic_egfr_on` (online).

**`draft_from_civic(sequence_uri=)` offline, what held:** VHL's 120 drafted rows are identical with no FASTA,
NCBI's and Ensembl's (`r28_civic_vhl_{nofa,ncbi,ens}`). The indels that need anchoring are the 138 placed only
through the ClinGen Allele Registry, which offline does not consult, so offline the FASTA has nothing to serve in
this snapshot. Ensembl's run adds the unread-contigs warning, correctly.

## F188 — online, a `sequence_uri` FASTA that does not match GRCh38 costs rows, and the warning says it costs nothing

**Found:** 2026-12-07, tester, plugin 0.48.28 (enricher 0.10.0), stdio on the installed plugin · **Severity:**
medium · **Status:** ours resolved here 2026-12-08: online, the line says the FASTA is read in place of the
remote reference, that a row on an unread contig gets no bases and a draft withholds the indels it cannot anchor,
and to pass online only a FASTA that binds all of GRCh38; offline it keeps the old reading
(`passes._unread_contigs(offline=)`, tests `test_online_the_unread_contigs_line_says_the_fasta_replaced_the_remote`
and `test_the_drafts_name_the_contigs_a_fasta_does_not_supply`); the guides and the three docstrings say the same.
Upstream's half, an online fallback to the remote reference for an unbound contig, is format S183 / their RM504,
tracked in `just-dna-format-pending-fixes.md`; the online sentence comes out when it is in our lock. Previously:
open. The warning is ours (`passes._unread_contigs`, F186's fix); not falling back to the remote reference for an
unread contig while online is upstream's `SequenceProxy`, for the lead to route.

F186's fix names the contigs a FASTA does not supply and says: *"A row there is treated as if no FASTA were given:
offline, its indel is not left-aligned or minted and its ref is not checked."* That is true offline. Online it is
not: without a FASTA an online run reads the remote reference, but with a FASTA it reads only the file, and on an
unread contig it gets nothing.

| call, online | no `sequence_uri` | Ensembl's `Homo_sapiens.GRCh38.dna.primary_assembly.fa` (1, 2, 3, 6, 7, … unread) |
|---|---|---|
| `enrich_module` on `assets/cftr_shifted_indel` | `vrs_minted: 3`, `ref_checked: 2`, the indel gets `ga4gh:VA.1XMYiWeH-zAzuRLwPcJGQaQ1MHV5Sf0n`, no warning | `vrs_minted: 2`, `ref_checked: 0`, `ref_not_checked: "unreachable"` (*"local FASTA: 7 digest mismatch"*), the indel has no VRS id |
| `draft_from_civic(genes=["VHL"])` | 204 `variants.csv` rows | 170 rows; `withheld.anchor_base_unreadable: 39`, *"the GRCh38 reference could not supply its anchored, left-aligned spelling … local FASTA: 3 digest mismatch"*. The 34 missing rows are all indels |

Each run's own lines name the local FASTA as the cause, so the file was read in place of the remote reference, not
beside it. An author who passes the FASTA "to be safe" on a networked run loses rows, and the one warning that
mentions it tells them the rows are handled as if they had passed nothing.

**Reproduce:** `data/interim/r28_seq_on` and `r28_seq_on_ens` (enrich, about a minute each);
`r28_civic_vhl_on` and `r28_civic_vhl_on_ens` (CIViC online, about 20 minutes each; the no-FASTA run outlived a
25-minute client timeout and finished writing on its own).

## F187 — `audit_module(enriched_with=)` names `sources.csv` in a module whose file is `licensing.csv`

**Found:** 2026-12-07, tester, plugin 0.48.27 · **Severity:** low · **Status:** resolved here 2026-12-07 (unreleased): the signal keys upstream's records by
`sidecar_key` and shows each table as the file on disk (`audit.derivations_changed_since`, test
`test_the_licence_table_is_named_as_the_file_on_disk`). Previously: open; ours (`audit.py`,
`derivations_changed_since`).

On a copy of `assets/shox_par` with its sidecars (`data/interim/r27_audit`), `audit_module(enriched_with="0.9.0")`
decides *"2 derived table(s) are derived differently by enricher 0.10.0 than by 0.9.0"*, listing *"sources.csv:
0.10.0 derivation_corrected, RM350"* and *"sources.csv is written a row at a time … re-run the pass that owns the
rows"*. The directory has no `sources.csv`; it has `licensing.csv`, the preferred spelling. With `licensing.csv`
removed (`r27_audit2`) the line goes away, so the file on disk is read, and its canonical key (`sidecar_key`) is
printed instead of its name. The `enriched_with`-less answer names it the same way (*"sources.csv: last changed by
enricher 0.10.0"*). CLAUDE.md §2: the rename stops at the CSV, so an author should see the name of the file they
have. What held: without `enriched_with` the signal is `not_computed` with its reason, and with it the two
tables 0.10.0 changed (`literature.csv` RM471 being the other) are named, and the three it did not are left out.

**Reproduce:** `audit_module(spec_dir="data/interim/r27_audit", enriched_with="0.9.0")`.

## F186 — `enrich_module(sequence_uri=)` says nothing when the FASTA is not read, and says the ref check did not run when it did

**Found:** 2026-12-07, tester, plugin 0.48.27 (enricher 0.10.0), stdio on the installed plugin, first use of
`sequence_uri` · **Severity:** medium · **Status:** resolved here 2026-12-07 (unreleased): `enrich_module` reads upstream's `RefCheck` (`ref_checked`,
`ref_not_checked`, the unread rows' reasons) instead of keying a line on `offline`, passes `MintResult.coverage_warnings`
through, and it and both drafts name the contigs a `sequence_uri` FASTA does not bind (`passes._unread_contigs`).
Tests: `test_the_ref_check_line_reads_what_upstream_did_not_whether_it_was_offline`,
`test_the_drafts_name_the_contigs_a_fasta_does_not_supply`. Upstream half for the liaison: a draft's withheld
reason never names the FASTA passed. Previously: open; ours (`tools/passes.py`, the answer's projection of
upstream's result). The enricher reports both facts; our answer drops one and contradicts the other.

The 0.48.27 changelog says the argument reads bases *"on the contigs whose bases match GRCh38; the others are named
as not read"*. Probe: a right-shifted CFTR F508del, authored `7,117559591,TCTT,T` (left-aligned it is
`117559590 ATCT>A`), plus rs421016, enriched `offline=true`:

| FASTA | upstream CLI, same copy | `enrich_module` answer |
|---|---|---|
| Ensembl `Homo_sapiens.GRCh38.dna.primary_assembly.fa` (indexed, already digested on this host) | *"local FASTA: 7 digest mismatch"*, same for 1; *"VRS coverage … 1 still carry no ga4gh:VA. id"*; *"reference-allele check with local FASTA not run: unreachable"* | `success`, `vrs_minted: 2`, no contig named, no allele named; one warning: *"No ref mismatches reported — but this ran offline, where the check needs sequence access and therefore did not run at all."* `resolution.csv` byte-identical to the run without `sequence_uri` |
| NCBI `GCF_000001405.40_GRCh38.p14_genomic.fna` (bound, every contig) | — | `vrs_minted: 3`, the indel gets a VRS id and `left_aligned=false`; the same "did not run at all" warning |
| NCBI, the indel's ref made wrong (`GCTT`) | — | `ref_mismatches` names it (*"authored ref 'GCTT' disagrees with GRCh38 … 'TCTT'"*), and the warning is gone |

So (a) on a FASTA whose contigs do not match, the author is told nothing: the file was given and nothing was read
from chromosomes 1 and 7, and an allele went without its VRS id while `vrs_minted` reads as normal. (b) With a FASTA
that does match, the check ran (the third row shows it would have caught a wrong ref), and the warning says it did
not. The warning is `passes.py`'s, raised on `offline and not mismatches` regardless of `sequence_uri`; upstream's
result carries the check's own skip reason.

The Ensembl file is a plausible first pick for an author: it is the GRCh38 primary assembly, indexed, beside the
other caches. Why its contigs differ from GRCh38's digests was settled by the tester on 2026-12-08 (`44bcd05`): NCBI's
GRCh38 carries 99 IUPAC ambiguity codes, on exactly the 15 contigs that fail, and Ensembl writes `N` in their place,
so the bases differ by design, not by damage. (This disk's Ensembl `.fa` is also damaged on chr1 and chr10, found
the same day; the mismatch on the other 13 contigs does not depend on it.)

**The same on `draft_from_cpic`** (shared `_host_sequences`; UGT1A1, `offline=true`, `data/interim/r27_cpic_*`):
with NCBI's FASTA the six TA-repeat alleles are spelled (`*28` = `2:233760233 C>CAT`, `*36` `CAT>C`, `*37`
`C>CATAT`; 14 haplotype rows against 8). With Ensembl's FASTA the answer is the no-FASTA answer, word for word:
*"6 defining allele(s) … not spelled … the reference could not be read this run (offline, an unreachable sequence
service, or a contig with no refget accession)"*. The FASTA the caller passed is not among the causes it names.

**What held:** the success path. With the NCBI FASTA the shifted and the left-aligned spelling get the same VRS
id (`ga4gh:VA.1XMYiWeH-zAzuRLwPcJGQaQ1MHV5Sf0n`), and a wrong `ref` is caught offline. Reference example:
`assets/cftr_shifted_indel`.

**Reproduce:** `data/interim/r27_seq` (Ensembl), `r27_seq_ncbi`, `r27_seq_bad`, `r27_seq_nofa` (no FASTA), and
`r27_seq_cli` for the CLI's lines (`just-dna-enricher enrich --offline --sequence-uri fasta+file://…`). Delete
`resolution.csv` before a re-run.

## F183 — a pseudoautosomal variant authored on Y is called "a different variant" and "reference disagreement"

**Found:** 2026-12-01, tester, plugin 0.48.25 (enricher and compiler 0.9.0), host wire, SHOX PAR1 probe ·
**Severity:** low · **Status:** resolved here 2026-12-07 (unreleased): upstream's half shipped in 0.10 (RM492), and
`different_events` now words a Y twin with the compiler's own `pseudoautosomal_twin_reading`
(`passes._pseudoautosomal_twin_of`, test `test_a_pseudoautosomal_twin_reads_as_one_place_not_a_different_variant`);
`SYMPTOMS.md` has the entry. Previously: open; the verdict and the compile's wording are upstream's (enricher
`authored_event`, compiler `rsid_coordinate_disagrees`), for the liaison to file. Our half: `different_events`
passes the verdict on as written, and `SYMPTOMS.md` has no entry for this case.

`lookup_variant(rsid="rs137852556")` lists X:640851 and Y:640851 as two equal loci (`ambiguous: 2 locus/loci …
a pick among equals`), so an author can take either. With rs137852556 authored at `Y,640851,C,T`:

- `enrich_module`: `different_events: ["rs137852556: rs137852556 resolves to X:640851, a different variant
  from Y:640851:C (placement unplaced)"]`; `resolution.csv` has `authored_event: different_event`,
  `judged_coordinate: Y:640851:C`.
- `compile_module(strict=True)` refuses: *"rs137852556 authored as Y:640851:C, but the resolution table maps
  it to ['X:640851:C'] (reference disagreement)"*. The polygon's `registry_check` blocks with the same text.
- Best-effort compiles, with `rsid_coordinate_disagrees` as a warning, and `weights.parquet` keeps the row at
  Y:640851, the spelling upstream's own log says *"could match nothing"* in a standard GRCh38 analysis set.

Refusing is right: X is the spelling a VCF carries. The reason is false. It is one place spelled twice, which
upstream itself says: `resolution.csv`'s `source_loci` doc calls Y *"a Y pseudoautosomal twin for its X
partner"*, and `SYMPTOMS.md` quotes an upstream *"rsN is pseudoautosomal … 1 place(s)"* line, which neither
`lookup_variant` nor this path printed. Nothing tells the author the fix is the X spelling. The X copy
(`Y` → `X`) and the rsID-only copy compile strict and clean.

Also tried: one row on X and one on Y for the same rsID and genotype. Lint refuses it, *"duplicate of row 0 —
same key ('rs137852556', 'C/T')"*, which is correct for one place; the message does not say the rows differ only
by contig.

**Reproduce:** `data/interim/test_shox_par_y` (enrich, then compile strict and best-effort);
`test_shox_par_x` is the control.

**Recheck 2026-12-07, release 0.48.27 (enricher and compiler 0.10.0, RM492), fresh copies, stdio on the installed
plugin: upstream's half holds, ours does not.** `data/interim/r27_y` (the Y-authored copy, no `resolution.csv`):
the strict compile still refuses, now with *"(reference disagreement — Y:640851 is the pseudoautosomal twin of
X:640851, one place spelled on two contigs, and the X spelling is the one a GRCh38 analysis set calls and enrich
records: author X:640851)"*. `lookup_variant(rsid="rs137852556", ambiguity=true)` adds an `info` finding: *"Y:640851
and X:640851 are one pseudoautosomal place spelled on two contigs, not two variants to choose between: author
X:640851"*. `lint_rows` on the X+Y pair now ends *"the two rows differ only as Y:640851 and X:640851 … keep the
X:640851 row"*. **Still open, ours:** `enrich_module` on the same copy answers `different_events: ["rs137852556:
rs137852556 resolves to X:640851, a different variant from Y:640851:C (placement unplaced)"]`. That sentence is
`passes._different_event_lines` (F181's), and it now contradicts upstream's own `authored_event` description, which
says a Y twin reads `different_event` as *"the same place on the other contig"*. So the author still hears "a
different variant" from enrich and "the same place" from the compile, in one session.

## F182 — `enrich_module` drops upstream's pseudoautosomal report, and the skills name a `--keep-par-twin` no tool takes

**Found:** 2026-12-01, tester, plugin 0.48.25 (enricher 0.9.0), host wire, SHOX PAR1 probe ·
**Severity:** medium · **Status:** resolved here 2026-12-01 (unreleased)

Enriching two rsID-only SHOX rows (rs137852556, rs137852552), each of which dbSNP places at X and at Y in PAR1,
writes `resolution.csv` with the X spelling alone and answers `success`, `warnings: []`. Upstream reported the
choice: called in-process on a fresh copy, `just_dna_enricher.enrich.enrich(...)` returns
`par_twins_dropped = [('rs137852552', 'Y', 641037), ('rs137852556', 'Y', 640851)]`, a field its own comment
says is *"Surfaced rather than only logged: the table is half the size an author might expect, and a selection
nobody can see is indistinguishable from a silent repair."* `tools/passes.py` builds `EnrichReport` without
reading it (no `par_twin` anywhere in `src/` or `tests/`).

Our skills promise the opposite: `SYMPTOMS.md` says the line *"pseudoautosomal: kept the X spelling of N
locus/loci; left out …"* is *"printed rather than silent precisely so a table half the size you expected is
never a surprise"*, and `SYMPTOMS.md` and `module-enrich` both tell the author that `--keep-par-twin` records
both spellings when their reference is unmasked. `enrich_module` takes `spec_dir`, `strict` and `offline`
only, so that is a step the surface names and cannot do (§5's parity signature).

The choice itself held: X is the spelling ClinVar uses (`clinvar-*.parquet` has rs137852556 at X:640851 C>T
and nothing on Y), and the strict compile and the polygon's `registry_check` both pass with one row per rsID.

**Reproduce:** `data/interim/test_shox_par` (reference example `assets/shox_par`), delete `resolution.csv`,
`enrich_module`.

**Resolution.** Ours, parity (§5): `enrich_module` takes `keep_par_twin` and passes it to upstream's
`enrich`, and `EnrichReport.par_twins_dropped` names each Y twin left out as `rsID chrom:start`
(`tools/passes.py`). `SYMPTOMS.md` and `module-enrich` now name the field and the argument; the CLI's
`--keep-par-twin` and its printed line are kept as the CLI's. `refresh_sidecar` re-derives with upstream's
default (X only), which it did before. Test:
`tests/test_passes.py::test_a_pseudoautosomal_twin_left_out_is_named_and_the_switch_reaches_upstream`.

## F181 — `enrich_module` reports a clean success while it writes a resolution row that contradicts the authored locus

**Found:** 2026-11-30, tester, plugin 0.48.24 (enricher 0.9.0), host wire, m.3243A>G heteroplasmy probe ·
**Severity:** low · **Status:** resolved here 2026-11-30 (unreleased)

`enrich_module`'s docstring calls it *"the only thing that can catch the mistake no offline gate can"*. On a
`heteroplasmy.csv` whose rows author `chrom=MT, start=3243` beside `rsid=rs1800562` (HFE, chromosome 6), it
returned `success: true, resolved: 1, warnings: [], allele_mismatches: [], ref_mismatches: []`. The
`resolution.csv` it wrote in the same call says otherwise: the rsID placed at `6:26092913`,
`placement_verdict: unplaced`, `authored_event: different_event`, `judged_coordinate: MT:3243:G`. Nothing in
the answer points at that row. The contradiction surfaces one step later: `compile_module` carries
`rsid_coordinate_agreement` (1 of 1) and `positional_identity_contradicted` for all three rows, as warnings, so a
strict compile still succeeds.

Upstream records the verdict by design (`just_dna_enricher.events.AUTHORED_EVENT_VERDICT`); what is missing is a
line in the pass's own answer. Nothing in `src/` reads `authored_event` or `placement_verdict`.

**Reproduce:** the reference example's `heteroplasmy.csv` with `rsid=rs1800562` on all three rows,
`enrich_module`, then read `resolution.csv` (`data/interim/test_mt3243_wrong`, which also carries a wrong
`ref` and a nonexistent `pmid`).

**Resolution.** Ours: the sidecar already carries the verdict, so reading it back is this layer's
(CLAUDE.md §10, "if a sidecar already carries a derived value, joining it is ours"). `EnrichReport`
gains `different_events`, one line per variant key the pass wrote as `authored_event: different_event`:
where the rsID landed, the authored coordinate judged, and the placement verdict
(`passes._different_event_lines`). `undecided` is left out on purpose. Pinned by
`tests/test_passes.py::test_a_row_judged_a_different_event_is_named_in_the_answer`, built on upstream's
own `ResolutionRow`. Whether the enricher's own result should say it too stays open for the liaison.

## F178 — `authenticate`'s refusal on the 2026-07-28 wire offers "a session-bearing HTTP transport", and this server's own `http` mode is not one on that wire

**Found:** 2026-11-30, probing `authenticate` on the modern wire at v0.48.24 · **Severity:** low · **Status:** resolved 2026-11-30 (unreleased)

`authenticate` on the 2026-07-28 wire refuses to store a token and ends its message with the third way out: *"Put it
in the environment instead … or the account saved with `registry_accounts` … — or connect over a session-bearing HTTP
transport."* `session_state_persists`' docstring names that transport: *"the only stable key is a transport-level
session id — streamable HTTP's `mcp-session-id`"*.

Reproduced with fastmcp 4.2.5's own `Client`, over the wire, against `just-module-creator http --port 3019`:

| client | protocol | `authenticate` | next `registry_whoami` |
|---|---|---|---|
| default, stdio | 2026-07-28 | `authenticated: false`, the message above | the saved `sheep` account (expected) |
| default, HTTP to the plugin's `http` mode | 2026-07-28 | **the same refusal, the same advice** | the saved `sheep` account |
| `mode="legacy"`, HTTP | 2025-11-25 | stored | uses the stored string: the polygon answers 401 (the probe sent a non-token on purpose) |

A raw `initialize` POST to the same server gets an `mcp-session-id` header back; the modern client never sends
`initialize`, so it never gets one, and the branch in `session_state_persists` that would say yes on that wire was
not reached by any client tried. An agent that follows the third remedy starts the plugin's own HTTP server, connects
the default way, and gets the refusal it started from. What actually lets the token live is the **handshake wire**,
which the client picks, not the transport. Claude Code 2.1.330 negotiates the modern wire (CLAUDE.md §11), so for it
the first two remedies are the only ones that work. CLAUDE.md §5's "unless a transport session id carries the state
(stdio and in-memory have none)" reads the same way, as if HTTP had one.

Not reached: a modern-wire client that does send `mcp-session-id`. If none exists, the branch and the clause are
dead; if one does, the message should name it. The repro driver (`modern.py`) is in `docs/UX_TESTER.md`, "In flight".

**Resolution.** The third remedy is gone from `auth._no_session_note`. The refusal now names what the
caller controls: the env var, a saved account, and over HTTP the per-instance request header
(`Settings.api_key_header_for`), which `resolve_api_key` reads first on every call. It also says that
starting the server in `http` mode does not help by itself, since the client picks the wire. The
`session_id` branch of `session_state_persists` stays, its comment saying no client tried reaches it.
CLAUDE.md §5 step 5 reworded to match. Pinned by
`tests/test_discovery_levers.py::test_the_refusal_names_only_remedies_the_caller_can_use`.

## F176 — `check_identifiers` on a module with no `variants.csv` sends the author round a loop that cannot close

**Found:** 2026-11-28, rechecking F174 at main c55fd05 · **Severity:** low · **Status:** resolved in the release after 0.48.23 (built 2026-11-28)

After F174 the check runs on a PGx-only module, which is right. On a fresh copy of
`assets/reference_examples/cyp2c19_star_alleles` it checks CYP2C19 clean and says the gene-to-chromosome leg did not
run: *"the module carries no variants.csv rows"*. Its `next_step` then says an rsID-only row has no chromosome
until resolved: *"run enrich_module, which writes resolution.csv from the rsIDs, then call check_identifiers again"*.

That cannot help this module. It has no `variants.csv`, so it has no row for that leg to place, and it already ships a
`resolution.csv`. An agent that follows the step enriches, calls again, and gets the same skip and the same advice.
The skip reason is right; `next_step` was written for an unresolved `variants.csv`, and the no-`variants.csv` case
reaches it too. That case wants no step at all, or one saying this leg has nothing to compare here.

**Resolution (2026-11-28):** `next_step` is offered only when resolution can let the comparison run: `variants.csv` was among the gene tables read and HGNC placed at least one authored gene (`checks._resolution_would_unblock`, read off the report's structure, not the skip's wording). Upstream's three other reasons (no `variants.csv` rows, no gene, no HGNC chromosome) still show in `gene_locus_check_skipped`, with no step. `tests/test_checks.py::test_a_skip_resolution_cannot_cure_offers_no_loop`.

## F175 — a table-scope `record_override` keeps neither its counts nor its history outside the log

**Found:** 2026-11-28, a drafting agent's candidate relayed by the lead, reproduced by the tester at v0.48.23 · **Severity:** low · **Status:** resolved in the release after 0.48.23 (built 2026-11-28)

`record_override`'s docstring says a table-scope move (`variant_key` = a table's file name, `field` = `rows`) is one
record with "the counts and the derivation" as the record, and that `review_queue` lists it. Reproduced on a scratch
copy of `assets/reference_examples/hfe_hemochromatosis`, two calls on `studies.csv`/`rows` six seconds apart, each with
its own counts:

1. **The counts don't come back.** `review_queue` lists the record with `authored_value: ""`, `current_value: null`,
   `still_bound: null`. For a cell record the empty value is documented (upstream's `ProvenanceItem` has no slot; ask
   `current_value`), and `current_value` recovers it. A table record has no cell, so nothing recovers the counts:
   the queue shows only the reason.
2. **The second move replaces the first.** The second call returns `replaced_existing: true`. `provenance.json` holds
   one item for `studies.csv`, the second reason. `logs/authoring.log` keeps both lines, the second marked
   `[replaced an earlier record]`. One record per `(variant_key, field)` is right for a cell, which holds one value;
   two trims of one table are two moves, and the first now survives only in the log.

Both come from one shape: `provenance.json` keys on `(variant_key, field)` and stores no value, and a table move is
fitted into that key. The log, which publishes, is complete; the queue and the ledger, which a reviewer reads first,
are not.

**Resolution (2026-11-28):** in our layer, since upstream's item is not at fault (it is a provenance record, not a ledger of table moves). A table-scope record's identity now includes when it was recorded and its digest (`OverrideRecord.subject`), so a second move is a second item and `replaced_existing` is false; a cell still holds one record. Its counts travel in `rationale` after the reason (`Moved: …`), the way the source's answer does, and are read back into `authored_value`. `tests/test_overrides.py::test_two_table_moves_are_two_records_and_each_keeps_its_counts`.

## F174 — `check_identifiers` checks nothing on a module with no `variants.csv`, while upstream checks every gene table

**Found:** 2026-11-28, a drafting agent's candidate relayed by the lead, reproduced by the tester at v0.48.23 · **Severity:** medium · **Status:** resolved in the release after 0.48.23 (built 2026-11-28)

Our `check_identifiers` returns early when `variants.csv` is absent (`tools/checks.py`, the `NOT_APPLICABLE` branch):
`attested: false`, every tally null, note *"no variants.csv — the check does not apply"*. The comment above it says
upstream raises on a missing file. That stopped being true with upstream's S86: `just_dna_enricher.identifiers.check_identifiers`
now reads nine authored tables for genes and traits and treats an absent `variants.csv` as a module shape.

Reproduced on a scratch copy of `assets/reference_examples/cyp2c19_star_alleles`, a real PGx module with no `variants.csv`:

- Ours, over the wire: not applicable, `genes: []`, no `verification.json`.
- Upstream on the same copy (`spec_dir=`, `write=False`): reads `allele_function.csv`, `diplotypes.csv` and
  `haplotypes.csv`, returns CYP2C19 `approved` (HGNC:2621), and says only the gene-to-locus leg could not run.

So every PGx-only module, and any whose genes or traits sit in `model_organisms.csv`, `meta.csv`, `pgs.csv` and the
other tables upstream lists, gets no HGNC or OLS4 check from us. The answer it gives is the "convincing-looking" kind:
"does not apply" reads as considered, and nothing says a check that would have run was skipped.

**Resolution (2026-11-28):** the early return now asks upstream's own rosters (`identifiers.authored_identifiers` over `gene`, `trait_efo_id` and `pgs_id`) whether any id-bearing table is present, and only a module with none is *not applicable*. Otherwise upstream's check runs on the directory as it is. The answer now carries `tables_read` (the union of the three rosters' tables) and `tables_unreadable`, so the check names its own scope. `tests/test_checks.py::test_a_pgx_module_with_no_variants_table_is_checked_from_its_own_tables` runs on a copy of `cyp2c19_star_alleles`. `module-check`'s scope paragraph, the `meta.md` and `model_organisms.md` lines, and CLAUDE.md's example were rewritten to match.

## F173 — six tables upstream names have no module-tables dossier, and no test holds the coverage rule

**Found:** 2026-11-28, on the lead's ask (from the liaison's 0.10 preview) · **Severity:** low · **Status:** resolved in the release after 0.48.23 (built 2026-11-28)

`CLAUDE.md` says the dossiers under `skills/module-tables/references/` *"must cover
`hints.DERIVED_TABLE_MODELS ∪ draft.DRAFTABLE`"*. No test checks it; `tests/test_skills.py` never reads either set.
Read at v0.48.23 (just-dna-compiler 0.9.0), the union has 30 names. 24 are covered: 22 by a dossier of their own,
`clin_sig_authority_calls.csv` inside `clin_sig_concordance.md`, and `sources.csv` as `licensing.csv`'s old spelling.
Six have nothing:

| Table | Set | Model | Where the skills name it at all |
|---|---|---|---|
| `locus_to_gene.csv` | derived | `locus_genes.LocusToGeneRow` | `module-101/references/CLI.md`, as `opentargets enrich` output |
| `colocalisations.csv` | derived | `locus_genes.ColocalisationRow` | the same CLI.md lines |
| `consequences.csv` | derived | `consequences.ConsequenceRow` | the same CLI.md lines |
| `ld_pairs.csv` | derived | `ld_pairs.LdPairRow` | CLI.md, as `ld-pairs <dir>` output |
| `meta.csv` | draftable | `meta.MetaRow` | one `SYMPTOMS.md` entry on its members |
| `model_organisms.csv` | draftable | `model_organisms.ModelOrganismRow` | nowhere |

Re-derive: `uv run python -c "from just_dna_compiler import hints, draft; print(sorted(set(hints.DERIVED_TABLE_MODELS) | set(draft.DRAFTABLE)))"`,
then compare with the stems in `skills/module-tables/references/`.

What it costs: an agent at stage 4 or 5 that meets one of these tables (an inherited module, a `remote_derive`
output) has no page saying who fills which cell or what an edit moves; `model_organisms.csv` an author may write
and nothing tells them it exists. The rule in `CLAUDE.md` claims a coverage the tree does not have, which is the
"enforcement claim needs its surface named" shape: it reads as checked and is not.

Not mine to settle: whether a test should hold the rule (with the two aliases above as named exceptions, so a
combined dossier counts), or whether the rule should name the exceptions in prose. Either way the six pages are the
lead's.

**Resolution (2026-11-28):** six dossiers (`locus_to_gene.md`, `colocalisations.md`, `consequences.md`, `ld_pairs.md`, `meta.md`, `model_organisms.md`), each linked from `module-tables/GUIDE.md`'s rosters. `tests/test_skills.py::test_every_table_upstream_names_has_a_dossier` reads both upstream sets live and fails naming any table with no page; the two tables covered inside another's page are listed with their host, which must name them. Drafting also found `studies.md` calling `ancestry` and `sample_size` absent, the guide's merge-never-clobber rule untrue for the Open Targets and `ld-pairs` passes, and `refresh_sidecar`'s refusal for these four tables not naming `remote_derive`; all three corrected.

## F172 — on the 2026-07-28 wire `record_decision` cannot ask the person, so an author's decision stays unseen

**Found:** 2026-11-23, lifting the fastmcp `<4` pin · **Severity:** medium · **Status:** resolved in 0.48.20 (built 2026-11-23)

fastmcp 4 removed the back-channel a server uses to push a question on the 2026-07-28 wire: `ctx.elicit` raises
`ToolError` ("elicitation via server-initiated requests is unavailable on 2026-07-28 connections") before anything
reaches the client, whatever the client declared. 0.48.15's approval step (RM32 slice 3) asks that way. Since 0.48.19
a modern connection reads as a host that cannot ask: the decision is kept as stated, `approved: null`, and the note
says to record only wording the person approved in the chat. A handshake-era host (the `make_client` fixture's
`mode="legacy"`) still gets the question.

What would close it: the wire's own shape for asking, a tool that returns an input-required result and re-runs with
the person's answer (`ctx.input_responses`), which fastmcp 4 offers and this tool does not use yet. Which hosts
negotiate the modern wire is not measured here; until one that authors modules does, the guard costs nothing.

**Measured 2026-11-23 (tester, release 0.48.19): Claude Code negotiates the modern wire, so the guard costs the
approval step in the main host.** Claude Code 2.1.330's debug log, in a `claude -p` session and in an interactive one
(tmux), reads `"protocolEra":"modern","negotiatedProtocolVersion":"2026-07-28"` for this server. In the interactive
session `record_decision(basis="author")` showed the person nothing and returned `approved: null`, "This host cannot
show the wording to the person from inside a tool". On 0.48.15 through 0.48.18 the same interactive setup asked, and
a decline came back `approved: false` (the RM32 probe and F166 recheck, 2026-11-18). Since 0.48.19, then, no Claude Code
author is asked from inside the tool, and every author decision lands unapproved unless the agent asked in the chat
first. Not measured: Codex, which would need its own install from git. Not regressed: a registry read through a
saved account (`registry_whoami(target="test")` answered from the host).

**Measured 2026-11-23 by the tester (5c39beb):** Claude Code 2.1.330 negotiates the 2026-07-28 wire with us, in a
`-p` and an interactive session. So 0.48.19 asked no Claude Code author, a step that held on 0.48.15 to 0.48.18, and
the line above that the guard "costs nothing" was wrong the day it shipped.

**Resolution:** `record_decision` asks the wire's own way. On a modern connection whose client declares
elicitation, the first call returns an `InputRequiredResult` holding the yes/no question, and the host's second
call carries the answer in `ctx.input_responses`; both wires' answers go through one reading (accept with yes,
accept with no, decline, dismiss, failure). The tool writes nothing, so running twice is safe.
`tests/test_trace.py::test_the_modern_wire_asks_the_person_too` and its no/dismiss companion fail on 0.48.19's code.
Not yet seen: a real Claude Code session putting the question to a person through this round.

## F171 — 0.48.17's strict compile refuses an rsID at a mirrored indel site after an offline enrich, and says to pass a parameter our tool pins

**Found:** 2026-11-21, recheck of release 0.48.17 · **Severity:** medium (a strict compile, the one the registry runs, stops, and nothing on our surface says how to continue) · **Status:** fixed here, 2026-11-21 (released 0.48.18); upstream's RM453 is in just-dna 0.8.10, adopted in 0.48.21 (2026-11-26), where the case compiles strict (the liaison's trial, 8e66535); earlier note: RM453 (just-dna 0.8.10, not on PyPI as of 2026-11-21) removes the refusal for this case

**What happens.** just-dna 0.8.9, adopted in 0.48.17, refuses under `--strict` an rsID row at a mirrored
insertion/deletion site when `resolution.csv` places neither spelling (RM449). Our own `enrich_module(offline=true)`
writes exactly that. Reproduced over the wire on fresh v0.48.17 `stdio` servers with upstream's v0.8.8
`pathogenic_clinvar` spec, its two `rs80356821` resolution rows deleted:

1. `enrich_module(offline=true)` writes both spellings (`C>CAAAG`, `CAAAG>C`) as `placement_witness=clinvar`,
   `placement_verdict=unplaced`, and reports success.
2. `compile_module(strict=true)` fails: `strict compile: 1 variant(s) have unresolved genomic positions after
   resolution: ['rs80356821']. A partial artifact would not be byte-reproducible; inject a complete Ensembl reference
   (ensembl_cache=) or compile without strict.` `actionable` is null and `on_this_surface` is `[]`.

**Why an author is stuck.** Both remedies in the message lead nowhere on our surface. `compile_module` pins
`ensembl_cache=None` on purpose (module-compile, "the two traps"), so the first can't be done. A plain compile leaves
the row unpositioned in a module the registry then compiles strict. No skill matches the message: SYMPTOMS.md has no
entry for "unresolved genomic positions after resolution", and module-compile's strict table says unresolved rows
"count against publishability", not that they error. The 0.48.17 changelog line says only that 0.8.9 *fixes* the
mirrored site, not that it adds this refusal.

**What does work, checked the same way:** `refresh_sidecar(sidecar="resolution")` with the network on. It writes
`same_event` on both spellings, witnessed `clinvar+dbsnp`, and the strict compile then succeeds. A default (online)
`enrich_module` on a table with no rows for the rsID writes the same. Upstream's v0.8.9 spec unmodified
(`unplaced` on one spelling, `same_event` on the other) also compiles strict.

**Scope, not measured:** how often an author enriches offline. The trigger needs `offline=true` or `JMC_OFFLINE`
plus an rsID whose indel one position hosts as both an insertion and a deletion.

**For the lead to decide:** route the message (a SYMPTOMS line naming the online `refresh_sidecar` repair, or our
own `actionable`) or wait for 0.8.10, which keeps both spellings under a warning instead of refusing. Either way
the changelog line under-states 0.8.9. Probe files are in the tester's scratchpad (`rm453/`); the case rebuilds from
upstream's tag `v0.8.8` with the two edits above.

**Resolution (the lead, 2026-11-21): routed, not waited for.** The refusal is upstream's general strict refusal of
any row left with no position (`resolution_step.unplaced_refusal`), older than 0.8.9; 0.8.9 only made a mirrored
site one more way to reach it, and 0.8.10 removes that way, not the refusal. So the routing outlives 0.8.10:
`compile_module` returns `next_step` naming the online `enrich_module` / `refresh_sidecar(sidecar="resolution")`
repair whenever that refusal fires (`tools/authoring.py`, `_unplaced_next_step`), SYMPTOMS.md carries the message,
and `module-compile`'s strict table now says strict refuses unresolved rows (it said they "count against
publishability", wrong before 0.8.9 too). The changelog's Unreleased section corrects 0.48.17's line. Test:
`tests/test_pipeline.py::test_a_strict_unplaced_refusal_names_the_repair_this_surface_has`, which fails with the
helper returning None.

## F170 — `provision_caches` says the default cache path "is not a problem, and the small set fits there" while its own fields say nothing can be written there

**Found:** 2026-11-20, over the wire on 0.48.16 (a fresh `stdio` server started from `/tmp`, so no `.env` names the
cache), rechecking F167 · **Severity:** medium · **Status:** fixed here, 2026-11-20 (unreleased)

With `JUST_DNA_PIPELINES_CACHE_DIR` unset, the caches resolve to `~/.cache/just-dna-pipelines`. On this box that path
is a read-only file, so nothing can create a directory there. One `provision_caches()` result answers both ways:
- **Right:** `cache_dir_usable: false`, `offer: null`, and `offer_withheld`: *"that path cannot be written: something
  that is not a directory is in the way … nothing here is offered until they have somewhere to go."*
- **Wrong:** `note`: *"The caches resolve to ~/.cache/just-dna-pipelines because JUST_DNA_PIPELINES_CACHE_DIR
  is unset — which is a default, not a problem, and the small set fits there."* And every one of the 17 lanes reads
  `fits: true`, with `prewarm_lanes` listing three lanes and `prewarm_mb: 305.0`.

An agent that reads the prose (`note`), or a lane's `fits`, tells the author the default is fine. One that reads
`offer_withheld` tells them it is blocked. `fits` appears to compare sizes with `free_mb` (28859.9, the free space of
the volume above the path) and never asks whether the path can be written. The note's sentence is written without
looking at `cache_dir_usable`. Here the path is unusable only because of the guard this machine sets up on purpose
(CLAUDE.md §11). An author meets the same thing when a file sits at that path or their cache folder is read-only.

**Fixed.** `fits` is measured only where the caches can go: when `cache_dir_usable` is not `true` it is null,
which the field's description now names, so no lane claims room at a path nothing can be written to. The note
follows the same three states: "a default, not a problem" only when the unset location is usable; when it is not,
it names the path and points at `offer_withheld`; when usability cannot be told, it says so.
`tests/test_provisioning.py::test_an_unusable_unset_location_never_reads_as_a_fine_default` fails with the old
`fits` line restored; `test_a_usable_unset_location_is_still_called_a_default` holds the other side.


## F168 — `module-curate` hands every benchmark run the sirt6 fixture's variant and the direction debate it is scored on

**Found:** 2026-11-19, benchmark round 4 (run d volunteered it; confirmed from the transcripts) · **Severity:** high
for the benchmark, none for authors · **Status:** fixed here, 2026-11-19 (unreleased)

`skills/module-curate/GUIDE.md` ("The worked case, and it is why this paragraph exists") names SIRT6 `rs117385980`. It
gives the two cohorts' p ≈ 0.073 and 0.074, OR 3.58 (95% CI 0.96–13.4), the 28.4% power, the `negatives` entry with
`flags: pleiotropic`, and that two runs wrote `risk` and `unknown`. That is the answer key's hardest cell, plus the
debate around it, for the `sirt6` fixture (`assets/benchmarks/sirt6`). It is the shape `docs/BENCHMARKING.md`
pitfall 1 warns of: *"the skills all reach the agent unasked … Grep the injected context for the answer before each
round, not once"*. It came in with 8f651a7 (2026-08-31 04:04Z), and every tag since v0.27.0 carries it.

Who read it, from the `tool_use` blocks:
- **Round 4:** c (`sed -n '1,200p'` of the guide) and d (`Read`, twice) read it; a and b never did.
- **Table 3** (`runs/1-3`, 0.27.0): none of the three opened `module-curate`. Their "OR 3.58" is the number they
  wrote into their own `studies.csv` from their sources. Table 3 is clean of this.
- In both c and d the variant first arrived from `lookup_citation` on the DOI, before the guide was read.

Run d said so unprompted: *"the benchmark is partly primed … It quotes OR 3.58 (95% CI 0.96–13.4) and 28.4% power,
and none of those numbers appears in PMC12624115"*. I haven't verified the second half: Table 3's runs wrote 3.58
without the guide, so some source of theirs has it.

The repair pitfall 1 used was to mask the quote, since the lesson doesn't need the rsID. Here the paragraph needs a
real case, so it needs one that no fixture uses.

**Fixed, and wider than filed.** A guard over every fixture's answer found two more: `module-curate` and
`module-start` used the centenarian paper (PMID 41057961) and two of its variants as the build-mismatch example,
and `find-evidence`'s supplementary ladder (and `supplementary.py`'s comments) used the ARDS and centenarian papers'
DOIs as worked examples, with measured facts about the ARDS paper's supplementary files. Each case keeps its shape
and its measured numbers and loses the identity; the Springer stem example is now `10.1038/s41467-018-03242-8`
alone. The tester asked for a swap to a case no fixture uses; masking was chosen instead because the lessons are
the shape (a concordant non-significant trend; a megabase shift; a stale index flag), and a swapped case would
need its own measurement to stay true.

`tests/test_bench_fixtures.py::test_no_skill_or_tool_text_names_a_fixtures_answer` reads each fixture's DOI, every
PMID a run cites in `studies.csv`, and every rsID and PMID in a reference, and fails on any of them in `skills/` or
the source. Run against the old text it failed on all four; with `41057961` planted in a skill it fails naming it.
Round 4's runs c and d stay flagged as primed (the tester's notes); a and b and Table 3 are the clean comparison.
**Then the shape went too (2026-11-19, after the reruns).** The masked worked case still described the sirt6
fixture's shape and said "the paper is a benchmark fixture", which tells a run where to look. The tester's reruns
found no measurable effect (run a wrote the same cells without reading it), but a fixture measures how a run handles
that case unaided, so `module-curate` now keeps the rule and the fact that two runs split, without the case's
statistics; the build-mismatch and supplementary passages no longer say the paper is a fixture or date it.


## F167 — `provision_caches` says its sizes are not the lanes' declarations, while every lane's result says they are

**Found:** 2026-11-19, over the wire on 0.48.15, rechecking F94 · **Severity:** low · **Status:** fixed here, 2026-11-19 (unreleased)

F94's lift holds: every lane in `provision_caches()` comes back with `estimate_basis: "declared by the lane
(approx_mb)"` beside its own `estimate_mb`, and present lanes add `measured_mb` (ensembl 15000 / 13866.44,
opentargets 5500 / 5202.837). But two texts shipped with that result still describe the old pricing:
- The result's `note`: *"Every size but one is an estimate measured on a provisioned box on 2026-09-11, not a
  declaration by the lane (upstream S97)"* (`provisioning.py`).
- The description: *"Sizes are estimates measured on a provisioned box and dated in the source, not declarations by
  the lane"* (`tools/caches.py`).

An agent that reads either one discounts a number the result labels as declared. The description also counts lanes,
*"Ten of the fifteen lanes are published parquet … Five are not ours"*, while the same call lists 17 lanes
(`alphagenome_avi` and `clinvar_gkm` are new). That's the counted-claim shape CLAUDE.md's prose rules warn about.

**Fixed.** F94 removed the measured table and left the prose that described it: my miss, since I grepped for the
removed names and not for the sentences about them. The `note` now says each size is the lane's own declared
estimate; the description says the same, and it and `module-start`, `module-101`, `settings.py` and
`provisioning.py` no longer count lanes ("most lanes", "some are not ours to publish", the five named). Checked
2026-11-19: 17 lanes, 12 with a pull, 5 built (`acmg`, `mane`, `mitomap_miss`, `pharmvar`, `pubmind`).


## F166 — on a host with nobody to ask, an author's decision is dropped and the agent is told the person refused it

**Found:** 2026-11-18, probing RM32 slice 3 on main ab441e8 (unreleased) · **Severity:** high for unattended runs ·
**Status:** fixed here, 2026-11-18 (unreleased; ships in 0.48.15)

`record_decision(basis='author')` promises that *"a host that cannot ask leaves `approved: null`, kept as stated"*.
Claude Code in print mode (`claude -p`) can't ask anyone, but it never returns the `McpError` the code waits for. It
answers the elicitation itself, at once: its debug log reads `Elicitation request received in print mode:
mode=form fields=[]`, and the tool completes 9 ms later. That answer is not `AcceptedElicitation`, so the tool
returns `approved: false` with the note *"The person did not approve this wording, so nothing is recorded. Ask how
they would put it, then call again with their wording."* The hook then drops the event.

Two headless runs (`scratchpad/rm32a`, `rm32b`, Sonnet, `--plugin-dir` this checkout) show the same result:
- The ledger holds the search and the edit, and no decision.
- `trace_module` reports `author_decisions: 0`, with nothing to say a decision was stated and then lost.
- The agent was told a person declined, though no person was present. Following the note, it would ask a person
  who isn't there, or retry and be "declined" again.

The same host run interactively behaves as promised (`rm32c`, driven through tmux):
- The dialog shows the wording, with Accept and Decline.
- Declined: `approved: false`, and the declined text is nowhere under the module or in the hook's cache.
- Accepted: `approved: true`, and `trace_module` reads "its wording approved by them".
- An answered `AskUserQuestion` is recorded as `asked: 1, answered: 1`. Neither the question's words nor the
  option's words appear under the module.

So the defect is narrow: a host's automatic answer reads as a person's refusal. MCP has two non-accept actions,
`decline` (an explicit no) and `cancel` (dismissed with no choice). The log doesn't say which one print mode sends,
and the tool treats both as a no. Untested: the Agent SDK, which runs the same CLI, and Codex.

**Fixed.** Measured first: a probe server whose tool elicits and returns the raw action, run under `claude -p`,
returned `action=cancel`. So `decline` and `cancel` are now read apart in `record_decision`: `decline` is the
person's no (`approved: false`, nothing recorded, the note says they declined); `cancel`, whether a person closed
the dialog or print mode answered for nobody, is no answer seen, kept as stated with `approved: null`, as on a host
that cannot ask. A failure mid-question stays `false`. `tests/test_trace.py::test_a_dismissed_question_is_not_a_refusal`
fails when `cancel` is read as a refusal (run against that change, restored after).


## F165 — a session that edits its tables through the shell leaves no ledger at all, and `trace_module` blames the era

**Found:** 2026-11-18 (tester, headless sessions with `--plugin-dir` this checkout at v0.48.14+1) · **Severity:** medium ·
**Status:** ours.

The hook buffers searches, fetches and `record_decision` calls, and writes them into the module's ledger at the next
table edit it sees. It sees `Write`, `Edit`, `MultiEdit` and `apply_patch` only, by design (no shell text in the
matcher). One of three identical sessions (transcript `35a364a0`) ran `literature_search`, three `fetch_fulltext`,
`paper_citations` and two `record_decision`, then wrote `studies.csv` with a Python `csv` script through `Bash`, a
common way to add a quoted CSV cell. No edit was seen, nothing was flushed, and the `end` phase deleted the session
buffer (`shutil.rmtree(session.dir)`), pending events included. The module was left with a new quoted row and no
`logs/trace/` at all. The two sessions that used `Write` produced full ledgers; the debug log shows every hook firing
with status 0.

`trace_module` on such a module says "This module has no ledger, so every row reads not_traceable: it was authored
before the ledger existed, or with JMC_TRACE=0". Neither is true here, and nothing told the session or the author that a
recorded session's work was discarded. Two halves: the discard is silent (the end phase knows it holds pending events
and which spec directory they were for), and the no-ledger message names only two of the causes.

Harness note, not a finding: a session started from a shell inside this repository inherits `JMC_TRACE=0` from
`.claude/settings.json` and passes it to any `claude -p` it launches, so a test session needs `env -u JMC_TRACE`.

**Resolved 2026-11-18 (lead).** The hook now knows every module a session names to one of this plugin's tools (by `spec_dir`) or edits, keeps the last seen copy of its tables, and after each shell call, each of our tool calls and at the session's end records what changed there with the route (`Bash`, the tool, or `unobserved`); the command's text is never read. Live: a headless session that appended a row with a Python script through Bash left a ledger of search, fetch and the edit `via: Bash`, the quote anchored at 38043/176. Three tests fail on the old hook. `trace_module` no longer names a cause for a missing ledger it cannot know. Still unseen: a shell write in a module the session never named to any tool of ours.

## F164 — `trace_module`'s released description still promises F161's `contradicted`, and never mentions decisions

**Found:** 2026-11-18 (tester, over the wire on 0.48.14) · **Severity:** low · **Status:** ours.

The description shipped in 0.48.14 lists `contradicted` as "a citation no search returned, a quote that is the
article's own title, a quote not in the text fetched for its citation". F161's fix made the first of those
`not_traceable`: over the wire, a recorded row citing PMID 26287746 with no recorded search reads `not_traceable`, "no
recorded search or citation list returned PMID 26287746: recalled, or found by a route the ledger does not see". So
an agent reading the description expects evidence against such a row, and the result says the opposite.

The description also covers rows only. The result's `decisions` list (`anchored` / `declared` / `recalled`, each with
`passages`) is not mentioned, so the one rule that matters most for reading it, that `anchored` says where a passage
sits and never that it supports the reason, reaches an agent only through `next_step` and `module-check`. A new tool,
so this is not the host's description cache: `git show v0.48.14:src/just_module_creator/tools/authoring.py` carries the
same text.

**Resolved 2026-11-18 (lead).** The description now lists under `contradicted` only a title (or piece of one) as the quote and a quote not in the fetched text, says a citation no recorded search returned is an unknown route, never evidence against the row, and describes decisions as anchored, declared or recalled, with anchored never support. `test_the_description_says_what_the_states_mean_now` fails on the 0.48.14 description. The logic was right in 0.48.14; only the words lagged it.

## F163 — on a ledger written before 22a4ef4, `trace_module` reads a passage that never names the subject as `anchored`

**Found:** 2026-11-17 (tester, re-joining the F162 sessions' ledgers on `rm31-build` e5540dc, merged to main as
6d0aeee for 0.48.14) · **Severity:** low · **Status:** ours.

e5540dc derives a decision's tie from its own subject and reason, so an older ledger is graded the same way as a new
one. It cannot re-check the passage, though: whether the passage names a variant was computed by the hook from the
text it buffered, and stored as `unnamed`. A ledger from 18b6cec's hook stored `unnamed: []` for decision C (subject
`rs1421085`, a weight reason naming no variant, passage a sentence about Irx3 dominant-negative mice), because it read
variants from the reason only. Re-joined now, C reads `anchored`, "the passage sits in a fetched text and names the
reason's variants". The same decision written by today's hook reads `declared`, "the passage never names rs1421085".
One decision, two labels, and the older one claims a fact the join cannot know. Where the stored field predates the
tie it is checked against, the honest reading is that the naming was not checked.

**Resolved 2026-11-17 on main, before 0.48.14.** Where an event records no `tied` (an older hook's), the join names the variants its `unnamed` was never computed against (those in the subject alone) and reads the decision `declared`, "the passage was never checked for …: the ledger predates that check". `test_an_old_ledger_never_claims_a_check_it_did_not_make` fails with that check off.

## F162 — `trace_module` calls a decision `witnessed` when its passage contradicts it, or when the reason names no variant

**Found:** 2026-11-17 (tester, a headless Claude Code session with `--plugin-dir` on branch `rm31-build` 18b6cec,
unreleased) · **Severity:** medium · **Status:** ours.

`witnessed` asks two things of a `basis="read"` decision: the passage sits verbatim in a text fetched that session,
and it names every rsID the reason names. Neither asks whether the passage says what the reason says. Four decisions
were recorded after fetching PMID 26287746, two of them deliberate negative controls:

| reason | passage | read back |
|---|---|---|
| rs1558902 left out: perfect LD with rs1421085 | the paper's sentence stating exactly that | `witnessed` (right) |
| rs1558902 left out: "not associated with obesity and unrelated to rs1421085" | the same sentence, which says the opposite | `witnessed` |
| a weight of -0.5 "because the effect on body mass is large" (names no rsID) | a methods sentence about Irx3 dominant-negative mice | `witnessed` |
| rs9939609 left out: LD with rs1421085, `recalled` | none | `recalled` (right) |

So the label the join presents as evidence is reached by a reason its own passage contradicts, and by any reason
that names no variant, since "names every rsID the reason names" is vacuous over none. Weights, directions and
conclusions are the reasons that usually name no rsID. The run's `next_step` mentions no decision at all.

**The reviewer brief in `module-check` cannot do the check that would catch it.** It hands a fresh agent "only the
spec directory", and the ledger keeps a passage as a hash and offset, never its text. Reading the passage beside its
reason is the check that caught the hand trial's rs9939609 reason, and the brief's reviewer has no passage to read
unless it re-fetches. The brief also asks the reviewer to read `trace_module`'s result, which hands it `witnessed` on
the two controls above before it has looked. What the cold read on 2026-11-16 used that the brief leaves out: fetching
the cited texts to read the anchored spans, the judged cells by name, the candidates a search returned and nobody
read, and the shipped files that are not tables (README, licensing notices, the spec's version).

**Resolved 2026-11-17 on branch `rm31-build` (`22a4ef4`, unmerged).** The state is renamed `anchored` and says only where a passage sits: verbatim in a fetched text, not cut from a title, and naming the variants the subject or reason names, at least one. Case C (a reason naming no variant) now reads `declared`, and its test fails with that check off. Case B (a passage contradicting its reason) still reads `anchored`, because no check here can read meaning; the label and its `because` now say so, and each anchored decision carries `passages` (PMID, offset, length) to read it at. `next_step` counts the anchored decisions to read. The reviewer brief now re-fetches each cited article, reads every anchored span beside its reason, checks judged cells and the non-table files, notes unopened search results, and reads `trace_module`'s labels last.

## F161 — `trace_module` reads a paper found by following citations as evidence against its row

**Found:** 2026-11-17 (tester, one headless Claude Code session with `--plugin-dir` on branch `rm31-build` 63fcbc8,
unreleased; a scratch copy of `assets/fto_bmi`) · **Severity:** medium · **Status:** ours.

The hook records `literature_search`, `fetch_fulltext` and `lookup_variant` only, and the join counts a PMID as
searched only if a recorded `literature_search` returned it. Every other route to a paper is invisible:
`paper_citations` (citation traversal, which CLAUDE.md names as normal agent work), `lookup_citation`,
`lookup_open_access`, a drafter's rows. In the session, PMID 42968160 came from `paper_citations(26287746,
"citing")`, was fetched, and a verbatim sentence from it was written as the quote. `trace_module` answered
`contradicted`, "PMID 42968160 came back from no recorded search", and its next step told the author to fix the row
or cite another paper. The ledger holds no `paper_citations` event at all. A route the ledger cannot see is an
unknown, so this row is `not_traceable` at most; `contradicted` asserts evidence that does not exist.

The rest of the run held: the ledger (5 events) carries no path; the row quoting a sentence from the fetched
26287746 reads `traced`; a quote equal to that article's whole title reads `contradicted` as the title. Not tested,
and worth a case: a quote that is only part of the title is verbatim in the fetched text, and the title check
matches the whole title only, so it should read `traced`.

**Resolved 2026-11-17 on branch `rm31-build` (`eef1fb4`, unmerged).** A PMID no recorded search or citation list returned now reads `not_traceable` with that reason, never `contradicted`; `paper_citations` is recorded as a route. The untested case named above is now a test: the hook keeps search titles in the session buffer and marks a quote cut from one, which reads `contradicted`, and the test fails with that check off. The small one (a rewritten row reads `written: recorded` though only one cell changed) stands: `written` is per row, and cell-level basis is part 3.

## F160 — `registry_publish` lets the name differ by a `test_` prefix, and the registry refuses exactly that

**Found:** 2026-11-17 (tester, over the wire on 0.48.13) · **Severity:** low · **Status:** ours.

F158's fix refuses a call whose `version` or `name` differs from `module_spec.yaml`, "or `name` from its
`module.name` by more than a `test_` prefix". The allowance is what a first rehearsal reaches for, and the polygon
refuses it: a copy of `assets/fto_bmi` (spec name `fto_bmi`) published as `test-sheep/test_fto_bmi@1.0.0` passed the
local check, went out, and came back `HTTP 422: name_mismatch`, "module_spec name 'fto_bmi' != path
'test_fto_bmi'". So the one difference the description permits is one the registry never accepts, and the author
learns it from the server after an upload. The rest of F158 holds: version `9.9.9` against the spec's `1.0.0`, and
the name `test_other_bmi`, were both refused locally with nothing sent.

**Resolved 2026-11-17 (lead).** The allowance was mine, taken from `module-publish`'s rehearsal recipe without checking it against the registry. `registry_publish` now refuses any `name` that differs from `module.name`, prefix included, and says to set `module.name` to the rehearsal name; `module-publish`'s recipe says the same. The `test_fto_bmi` case is a parametrization of `test_a_spec_naming_another_module_is_not_published`, and fails on the code that allowed it.

## F159 — the pre-publish log check read only `*.log` while compiler 0.8 ships `.jsonl`, `.json`, `.md`, `.txt` and images from `logs/`

**Found:** 2026-11-16 (lead, reading `registry_publish` while fixing F158, after the RM31 rehearsal had shipped
`logs/trace/2026-11-16-lead.jsonl` to the polygon) · **Severity:** medium · **Status:** resolved the same night.

`logscan.logs_in` globbed `*.log` and `logs/**/*.log`, and its docstring said it "mirrors what `_collect_logs`
collects ... if it ever widens, this is the line that has to move with it". It widened in 0.8 (RM337/RM338)
and the line did not move. So `review_logs` and the note `registry_publish` appends listed nothing for a `.jsonl`
ledger, a `.md` note or a `.txt` dump that the compile then shipped: exactly the files a provenance ledger
(RM31) is made of. The rehearsal's ledger carried nothing sensitive; nothing had read it to say so.

**Resolved 2026-11-16 (lead).** `logs_in` now returns what upstream's `discover_logs` says ships (the function
the compile copies from), so it cannot fall behind again; `scan_file` weighs an image by size only. Two tests
fail on the old code. The `logs` dossier, `module-publish` and `LAYOUT.md` said only `*.log` ships and now say
what 0.8 ships, pointing at `review_logs` for the exact list.

## F158 — `registry_publish` ships a spec whose `module.version` disagrees with the version it publishes, and nothing says so

**Found:** 2026-11-16 (tester, reading `test-sheep/test_fto_bmi_trace@0.1.0` from the polygon) · **Severity:** low ·
**Status:** ours.

`registry_publish` takes `version` as its own argument and never compares it with `module_spec.yaml`. The lead's
trace rehearsal was published as `0.1.0` (manifest `identity.version: 0.1.0`, `version_coerced_from: null`), and the
`module_spec.yaml` it ships, which `registry_download` hands to the next author, says `version: '1.0.0'`. Someone
revising from that download reads the published version as 1.0.0 and bumps from the wrong base. `validate_module`,
`registry_check` and the publish itself all passed. The same gap would hold for `module.name` against `name`.

**Resolved 2026-11-16 (lead).** `registry_publish` loads the spec with the compiler's `load_spec` after the strict pre-flight and refuses a version that differs from the call's, and a name that differs by more than the rehearsal prefix (`test_<name>` over an unprefixed spec is the taught polygon flow, so it passes). Nothing is published, and the message names both values. `test_a_spec_naming_another_module_is_not_published` fails on the old code.

## F157 — `search_trait_terms` reads a misspelt ontology as "no term matched", and a refused request as an outage

**Found:** 2026-11-16 (tester, same run) · **Severity:** low · **Status:** ours.

1. `ontologies=["nosuchontology"]` returns `current: []`, `obsolete: []`, no failure, and "No term matched this
   name in these ontologies". OLS4 ignores an ontology it does not hold, so a typo such as `ebo` reads as the trait
   having no term. OLS4 lists its ontologies at `/api/ontologies`.
2. `limit=100000000000` makes OLS4 answer `HTTP 400` on both halves, and the next step says "Try again later".
   A 4xx is the request's fault and a retry gets the same answer; `limit` has no upper bound locally.

**Resolved 2026-11-16 (lead, before release).** An ontology outside the default four is checked at OLS4's `/api/ontologies/<name>` first (one request each) and a 404 is refused by name; `limit` is capped at 100 (each obsolete hit costs a request, and OLS4 400s a huge one); a 4xx on both halves now says the request was refused, not "try again later". Three tests in `tests/test_trait_search.py`.

## F156 — `search_trait_terms` reports an imported copy as defined by the ontology that imports it, and lists it twice

**Found:** 2026-11-16 (tester, in-process on main 8ab47c5, unreleased) · **Severity:** medium · **Status:** ours.

`TraitTerm.ontology` is described as "the defining ontology's prefix", and `traitsearch._ask` sends
`isDefiningOntology=true` so that "the defining copy is the one a CURIE names". OLS4's `/api/search` ignores
that parameter: the same request with `true`, `false` or the snake-case spelling returns the same six docs for
"longevity", three of them carrying `is_defining_ontology: false` in the response itself. The tool neither asks
for that field nor filters on it, so:

- "longevity": `MONDO_0015903` appears twice (as `MONDO`, then as `EFO`); `PR_000009681` and `PR_Q8N5B7`
  (ceramide synthase proteins) read `ontology: "EFO"`.
- "life span": `PATO_0000050` appears as `HP` and again as `OBA`; it is defined in neither.
- "cancer", `limit=40`: 40 current hits, 38 distinct; `MONDO_0004992` listed as `EFO` and as `OBA`.
- `ontologies=["go"]`: `CL_1000428` (a cell type) comes back as `GO`.

The cost is that the field a reader uses to tell a trait term from an imported protein or cell type says the
wrong thing, and duplicates eat into `limit`. The core case holds: "longevity" lists `EFO_0007796` (parental
longevity) and, separately, the obsolete `EFO_0004300` with `replaced_by: OBA_VT0005372`. A half that fails
reads `null`, never empty (a `limit` OLS4 refuses gave both halves `null` and `HTTP 400` in `failures`).

**Resolved 2026-11-16 (lead, before release).** `isDefiningOntology` is ignored by OLS4, as found; `local=true` is the flag that keeps the defining copy, measured live ("longevity": 6 docs without it, the 3 defining ones with it). The tool now sends `local=true` and also drops any doc whose own `is_defining_ontology` is `false`, so the filter holds if the flag is ever ignored too. `test_an_imported_copy_is_dropped_even_if_the_server_sends_it` fails with the client-side filter removed.

## F79 — the CURIE verifier turns a wrong guess into a confident wrong answer, because nothing finds one

**Found:** 2026-08-31 · **Severity:** medium · **Status:** ours to build, deferred as `RM28` with the
reason recorded there.

`lookup_identifier` verifies a trait CURIE you already hold. Nothing produces candidates, and its own
docstring says writing an id from memory is the failure it exists to prevent — so the only source of a
candidate is the thing the tool forbids. A run guessed four times: `EFO_0007796` is "parental
longevity", `EFO_0007797` is "language measurement", `HP_0025153` is "Transient".

**The first guess is the finding.** "Parental longevity" is a real, current EFO term, so
`lookup_identifier` answers `current` — a green verification of a CURIE naming a different trait, with
nothing in the answer able to say so. That is a check that cannot fail for the error actually being
made. The id the module carries, `OBA_VT0005372`, was reached only through the **obsolete**
`EFO_0004300`, whose record names its successor.

**Surface it rather than patch it.** Making `lookup_identifier` return near-misses would blur verify
and search; a hardcoded map of common traits is the hardcoded-vocabulary defect. The tool is a
search against OLS4, which `check_identifiers` already reaches — `RM28`. And whatever ships must
**report** obsoletion rather than filter on it: the obsolete record was the only one that led anywhere.

**Resolved 2026-11-16 as `search_trait_terms` (RM28).** OLS4 search, current and obsolete kept apart, each obsolete hit with the successor upstream's `lookup_trait` reads. Live: "longevity" lists `EFO_0007796` (parental longevity) beside the obsolete `EFO_0004300` → `OBA_VT0005372`. `lookup_identifier`'s docstring now says a current id can name a different trait and points to the search.

## F155 — `compare_to_published` never lists a file you added, and calls a file you removed "unknown"

**Found:** 2026-11-16, probing 0.48.12's `toolchain` line (the lead asked) · **Severity:** medium (the pointer an
agent is told to follow points nowhere on the normal second pass) · **Status:** resolved here 2026-11-16 (unreleased)

The description says *"Use `files` to decide where to look."* I downloaded `antonkulaga/apoe_epsilon@1.1.1` from
prod with `registry_download` into a scratch directory. Compared as downloaded, `content` was `same` and all four
files were `same` (good). Then two edits, one at a time, each undone:

1. **Added a table kind** by putting a `variants.csv` beside the haplotype tables, which is the "1, to add a table
   kind" re-entry `create-module` names. `content: moved` and a new local signature. Yet `files` listed the same
   four entries, **every one `same`**, and `variants.csv` appeared nowhere, in `files` or in `unknown`. The verdict
   says something changed, and the pointer says nothing did.
2. **Removed `diplotypes.csv`.** `content: moved`, and `files` listed it as `verdict: "unknown", local_sha256:
   null`, while `unknown: []` stayed empty. The file's absence is a known fact. The verdict reads as "could not
   compare", and nothing explains it.

The cause is in `tools/comparison.py`: `names = sorted(published_files)`, so only the published manifest's
`inputs` are walked, and a missing local digest falls through `_verdict(None, x)` to `unknown`. What would close
it: walk the union of the published inputs and the local authored files (the same input set `file_entries` hashes
on a compile), with a verdict for "only here" and one for "only published". Ours, not upstream's: the manifest is
complete, and we choose which names to walk.

Also seen, holding, on 0.48.12 over the wire:
- **`compile_module` reports `toolchain`.** A fresh compile of a copy of `assets/fto_bmi` gave `toolchain:
  {polars: 1.44.2, python: 3.14.8}`, with the same `content_signature` as the polygon rehearsal recorded.
  `compiler_version` is not in the result: it is in the manifest's `compilation` block and in the server's header.
  `compare_to_published` prints the two side by side, so an author comparing a fresh compile has to find this
  install's compiler elsewhere. Small, not separately filed.
- **The `toolchain` line in `compare_to_published` works on both kinds of version.** On a version compiled under
  0.8 (`apoe_epsilon@1.1.1`, compiler 0.8.4): `polars 2.1.0, python 3.13.13`. The registry's polars is a major
  ahead of ours, which is exactly the moved digest the line exists to explain. On one compiled before 0.8
  (`antonkulaga/cognitive_intelligence@1.0.0`, compiler 0.5.4): *"(not recorded: compiled before just-dna 0.8)"*.
- **A downloaded spec can't be compared without naming it.** Its `module_spec.yaml` carries `name` and no
  `namespace`, so the call refuses with *"Pass them explicitly"*, though `manifest.json` beside it names both.
  Accurate as described. Noted in case the default should read the manifest too.

**Resolution (2026-11-16, lead):** `_compare_published` in `tools/comparison.py` walks the union of the published inputs and the local authored set (`compiler.authored_input_entries`, names only; the digests stay raw `file_entries`). A file present on one side only reads `only_local` or `only_published`; `unknown` is left for a digest that is missing on a present file, or a local side that could not be read. `FileDelta.verdict` names the two new values and that `only_local` may also be a file the published compiler did not hash. Tests: `tests/test_compare_published.py::test_a_file_authored_since_the_publish_is_listed` and the tightened `test_a_missing_local_file_is_reported_rather_than_dropped`; both fail on the previous walk. The two small notes above (`compiler_version` beside `toolchain`, the namespace read off `manifest.json`) are not part of this fix.

## F154 — a highlighted review marks the card `curated: true` whatever its verdict, and our descriptions say "curated" bare

**Found:** 2026-11-15, probing 0.48.11's review tools over the host wire (the lead asked) · **Severity:** low
(wording here; the upstream half rides on registry `S33`) · **Status:** resolved here 2026-11-15 (unreleased); the upstream half rides on registry `S33` with the liaison

On the polygon, as `sheep`, I posted a review of `test-sheep/test_statin_response@0.1.1` with `rating=3,
verdict="concerns"`, then highlighted it. The card (`GET /api/v1/modules/test-sheep/test_statin_response`) went to
`curated: true, review_count: 1, avg_rating: 3.0`. The registry defines the group as *"Has an owner-highlighted
review/audit"* (`groups.py`), so a highlighted `concerns` (or `rejected`) audit lists the module under the
`curated` tab, and the card's bare boolean doesn't say which way the audit went. `registry_reviews` says a
highlighted review *"is what a card counts as curated"*, and `registry_review` says the same. Both are accurate, and
neither says the verdict plays no part. An agent reading `curated: true` as a trust signal (the `module-start`
"who else built one" read, or a prod suggestion) would count a module whose owner pinned a negative audit.

Why it matters: S33's accepted fix ("count only outside reviewers") would close the self-highlight route and leave
this one open. An outside reviewer's highlighted `rejected` audit would still read as `curated: true`.

What would close it: here, the two descriptions say "whatever its verdict" (one clause). Upstream (liaison,
appended to registry S33 as a corroboration, not a new S): the card names the highlighted verdict, or `curated`
counts `verified` only. Their call which.

Also seen, all holding over the wire on 0.48.11:
- **F152:** `next_step` on `7:117199644 ATCT>A`.
- **F151:** the gene message on `registry_claims(gene="APOE")`. The host still shows the 0.48.10 description,
  because it caches the tool's schema from its first connection, while `v0.48.11:src/.../research.py` carries the
  fix.
- **`lookup_citation(pmcid="PMC3564898")`:** names Nilsson 2012 and withholds the PMID and DOI as
  `redundancy_bearing`.
- **`registry_members` refusals:** listing `test-sheep` gives `sheep`/owner, `org` with `namespace` is refused
  locally, and a bad role names the three valid roles. A missing org gives `HTTP 404: org_not_found`.
- **`registry_review`:** post to a missing version gives `HTTP 404: version_not_found`, and `highlight` without
  `reviewer` is refused locally. `delete` now says *"No review of yours is on … now"*, which no longer claims an
  act.

Every write was undone, and the card read back as `curated: false, review_count: 0, stars: 0`. Not exercised: the
`add` and `role` actions of `registry_members`, because the host's auto-mode classifier denied both (adding a
nonexistent `test-` account to `test-sheep`) as unauthorized access. Filed to the kit.

---

**Resolution (2026-11-15):** both descriptions now say a card counts a highlighted review as curated
*whatever its verdict*, and `registry_reviews` sends the reader to the verdict it lists. Pinned by
`tests/test_registry_people.py::test_curated_is_said_to_ignore_the_verdict`, which fails on the 0.48.11
wording (run against it). Whether `curated` should weigh the verdict is the registry's call, on S33.

## F153 — a module's owner can review and highlight their own module, and the card then reads `curated: true`

**Found:** 2026-11-14, probing main at 24e782d in-process, on the polygon in `test-sheep` · **Severity:** medium
(a trust signal) · **Status:** resolved here 2026-11-14 (unreleased); the rule is the registry's (S33)

`registry_review`'s description: *"`highlight` and `unhighlight` take the `reviewer` whose review the owner marks,
which is what a card counts as curated."* On the polygon, as `sheep` (owner of `test-sheep`):
`registry_review(test-sheep/test_statin_response@0.1.1, rating=5, verdict="verified")`, then
`action="highlight", reviewer="sheep"`. `registry_get_module` went from `review_count: 0, curated: false` to
`review_count: 1, curated: true`. The owner reviewed their own module "verified" and highlighted it, and the
card counts it as curated. `registry_star` on one's own module is accepted the same way (`stars: 1`). Both
undone afterwards, read back as 0 reviews, 0 stars, `curated: false`.

Why it matters: CLAUDE.md §10 makes trust *"a signal read off the module"*. `registry_stats` sums `curated`, and
the publish skill judges a module on checks. A curated flag the owner can raise alone is a signal anyone can
fake, and an agent that follows the description ("post one only with the person's own rating") would do it
for an author who asks.

Two smaller things seen in the same cycle:
- `action="delete"` with no review of yours says *"Your review is removed from ..."*, and `unhighlight` of a
  review that does not exist says *"sheep's review is no longer highlighted"*, both `success: true`. `highlight`
  of the same missing review is `HTTP 404: review_not_found`. The registry answers the two halves differently;
  our messages claim an act either way. `registry_star(starred=false)` when not starred says "Unstarred", though
  its `starred_by_me: false` keeps that one honest.
- The refusals pass through verbatim, as claimed: `verdict="approved"` → 422 naming
  `['concerns', 'rejected', 'verified']`; `rating=0` → 422 `greater than or equal to 1`. The `rating` and `verdict`
  parameter descriptions are the registry model's own (*"Overall rating, 1-5"*, *"Optional audit tier, one of
  [...]"*). `notes` does not carry its model text (*"Free-text review/audit notes"*), which is harmless.

What would close it: whether an owner may curate their own module is the registry's rule (filed through the
liaison). Until it answers, our description says a highlight is the owner's mark, and on the owner's own review
it is self-curation the card does not tell apart.

Also exercised, holding: `registry_stats` (prod default listing: 24 modules, 5 namespaces; polygon `test-sheep`: 20
modules), `registry_members` (`test-sheep`: `sheep`, owner). Not exercised: `registry_profile`,
`registry_amend_version`, `registry_set_subtitle` (the lead already cycled the subtitle live).

**Resolution (lead, 2026-11-14, on main, unreleased):** our wording. `registry_review`'s description says the
registry accepts an owner highlighting their own review and the card does not tell that apart. A delete or an
unhighlight now reads the list the registry returns instead of claiming an act: *"No review of yours is on …"*, and
*"The registry lists no review by …, so none is highlighted"*. Pinned in `tests/test_registry_people.py`. Whether
an owner may curate their own module is the registry's rule: the liaison's registry `S33`.

## F152 — `lookup_old_assembly` answers "dbSNP records nothing here" for the CFTR F508del deletion as VCFs spell it

**Found:** 2026-11-14, probing main at 24e782d (unreleased) in-process · **Severity:** medium · **Status:** resolved
here 2026-11-14 (unreleased); the upstream half is format S155

The description says *"`start` is the 1-based position as the source prints it. A candidate must start exactly
there"*. Sources print VCF. F508del in gnomAD v2's GRCh37 spelling is `7-117199644-ATCT-A`:

| Asked | Outcome | Message |
|---|---|---|
| `7, 117199644, ref=ATCT, alts=A` (gnomAD/VCF, left-aligned) | `none` | *"GRCh37 dbSNP records nothing here. 5 dbSNP record(s) overlap the position, none starting at it with the alleles given."* |
| `7, 117199644` (no alleles) | `recovered` | `rs1801178`, an SNV at that base. The wrong variant for an author who meant the deletion |
| `7, 117199646` (HGVS-style, unpadded) | `none` | *"... records nothing here. 6 dbSNP record(s) overlap ..."* |
| `7, 117199645` | `ambiguous` | `rs113993960`, `rs869189980`, reported and never picked. With `ref=TCTT, alts=T` it recovers `rs113993960` |

Ensembl's GRCh37 record for rs113993960 is padded too (`TCTT/T` at 117199645), just anchored one base right of
the left-aligned spelling. So the one spelling that finds it is neither VCF's nor HGVS's. The anchored match
itself is right (an overlapping record can be a different event, and picking one would be worse). What misleads
is what the answer says:

1. **The headline is false here.** dbSNP does record this deletion, one base over. "Records nothing here" with
   `outcome: none` reads as "no rs-number exists". The overlap count in the second sentence is the only clue.
2. **Without alleles, an indel's VCF position returns the SNV at the anchor base** as `recovered`. Nothing says
   the anchor base of a padded indel is a different variant. The description never mentions indels at all.
3. **The ambiguous message says "Narrow it with --ref/--alts"**: the CLI's flags, passed through `str(found)`.
   The tool's arguments are `ref` and `alts`.

What would close it, ours: the description says a padded indel (VCF, gnomAD) is matched only at Ensembl's own
anchor and may come back `none` or as the anchor base's SNV. A `none` with overlapping records says so as a
reason to retry (ask the alleles, try one base right) rather than as absence. Upstream's half (liaison): the
enricher's `recover_rsid` docstring blames padding against *"Ensembl's unpadded record"*, but the record here is
padded, at a different anchor. Its `none` sentence *"records nothing here"* is also its own wording.

Holding: SNVs are clean (`19:45411941` → `rs429358` with or without `T`/`C`; `chr19` accepted). The
several-candidates case is reported and never picked, as claimed.

**Resolution (lead, 2026-11-14, on main, unreleased):** our half. The description says an indel is matched only
where Ensembl anchors its own record, that `none` there is not absence, and that without alleles the anchor base's
SNV can come back. A new `next_step` field beside upstream's verbatim `message` says a `none` for given alleles is
not evidence dbSNP lacks the variant and names the base one right to try; an ambiguity names this tool's `ref` and
`alts` arguments rather than the CLI's flags. Pinned in `tests/test_old_assembly.py`. Upstream's half (the
`recover_rsid` wording and docstring) is the liaison's format `S155`.

## F151 — `registry_claims` says `conflicts` is "always whole", and a gene answer carries none

**Found:** 2026-11-14, probing 0.48.10 over the host wire · **Severity:** low (wording) · **Status:** resolved
2026-11-14 on main, unreleased

The tool's description ends: *"`modules`, `claims_by_module` and `conflicts` are always whole."* On production,
`registry_claims(gene="APOE", target="prod")` answered 57 claims from 8 modules with `conflicts: null`, and its
`message` said only how many claims were shown. The model's field description has it right (*"The registry's
disagreement marker, verbatim (variant only)"*), but the description is what an agent reads before calling, and
the field text never reaches it: the result is a plain dict.

Why it matters: a curator asking "do modules disagree about APOE?" by gene gets a null marker and a message silent
on it, which reads as "nothing to report". The disagreement marker exists only per variant. Asked the same
question per variant (`variant="rs429358"`), the answer is honest: `compared: 0`, `incomparable: {no_trait: 15}`,
and the message says *"No pair of weight claims could be compared, which is not agreement."*

What would close it: the description says `conflicts` is per variant only, and a gene answer's `message` says the
marker is not computed for a gene (ask per variant from `claims`). Not upstream's: the null is the registry's
documented shape, so this is our wording.

Also seen, all holding: `RS429358` answers empty with the S32 spelling message; `19:44908684:T:C` expands to
`rs429358` and finds the same 5 modules / 14 claims; the polygon (0.30.0) refuses `registry_claims` and
`registry_search(pgs_id=)` by release. The `pgs_id` refusal says what to do instead, and the claims one does
not (*"The test instance runs registry 0.30.0, and the variant-level catalog is registry 0.31."*). A small
asymmetry, not separately filed. `registry_rename_account` dry run (`sheep` → `test-sheep-probe`, polygon): 44
versions, 24 of them in `versions_unattributed` (all the `registry upgrade` successors), no conflicts, no
namespace renamed (`test-sheep` is not spelled like `sheep`). The raw report gives no reading of
`versions_unattributed`. Upstream's model says those versions are amended too, so there is nothing to decide.

**Resolution (lead, 2026-11-14):** the description now says `modules` and `claims_by_module` are whole and that
the registry computes `conflicts` per variant only, so a gene answer is asked again per variant from its
`claims`. A gene answer's `message` says it tells nothing about disagreement and names that call. The refusal on
an instance older than 0.31 now says what to do there: `registry_search(gene=...)` lists the modules naming a gene,
without their claims. `src/just_module_creator/tools/research.py` (`claims_message`, `registry_claims`), pinned in
`tests/test_registry_claims.py` (the APOE and 0.30 tests).

## F150 — `remote_derive`'s `passes_report` is always null: the server sends `passes` as a list, and we read only a dict

**Found:** 2026-11-12, released v0.48.8 source, in-process driver, with the raw archive captured · **Severity:**
medium (the one field that says what a requested pass did is never filled) · **Status:** resolved 2026-11-13, released in 0.48.9

`remote_derive(passes=["gwas"], live=true)` on `recheck_08/fto_remote_nov` (a copy of `assets/fto_bmi`
without its local `verification.json`, so F149 does not stop it). I wrapped `RegistryClient.derived` to keep the
archive. It sent `passes=["gwas"], offline=False`, and the archive's `check.json` holds:

```
"enrichment": {"offline": true, "ran": true, ...},
"passes": [{"command": "gwas", "status": "skipped", "tables": ["gwas_effects.csv"],
            "detail": "offline: this pass needs a live source (ask with offline=false)"}]
```

Our `tools/proxy.py` `_passes_from` returns `passes` only `if isinstance(passes, dict)`, so a list (the shape the
server sends, and the shape its docstring describes: "what each did") comes back as `None`. The result then said
`passes_report: null`, and `gwas_effects.csv` sat in `not_produced` beside 12 tables nobody asked for. An agent
cannot tell "the pass was skipped and why" from "this server reports nothing". On main at b255c5f the check is
unchanged.

**Why it was skipped is the registry's half.** In registry 0.30.0's `api/routers/publish.py` the live leg runs only
`if passes and not (offline or settings.enrich_offline)`, and `enrich_offline` defaults to `True`.
`check.json`'s `enrichment.offline: true` shows the polygon runs that way. So a caller's `offline=false` cannot
reach a live pass there, but the skip detail still tells it to "ask with offline=false", which it did. The
GWAS pass has no snapshot, so on this deployment `passes=["gwas"]` can never produce a row.

**Resolution:** `passes` read as upstream's list (`2a4b421`).

## F149 — `remote_derive` crashes on any spec that already holds a `verification.json`

**Found:** 2026-11-12, released v0.48.8 source (`git archive v0.48.8`), in-process driver, the polygon on
registry 0.30.0 · **Severity:** high (the tool cannot run on most real modules) · **Status:** resolved 2026-11-13, released in 0.48.9

`remote_derive(target="test", namespace="test-sheep", name="test_fto_remote")` on a copy of `assets/fto_bmi`
(`data/interim/recheck_08/fto_remote/`). With or without `passes=["gwas"]` it fails with:

> Error calling tool 'remote_derive': 'verification.json' is not a machine-produced table of this format.
> Known: ['clin_sig_authority_calls.csv', ..., 'sources.csv']

The traceback ends in upstream's `just_dna_compiler.hints.key_fields` → `derived_model_for`. The path in
`tools/proxy.py`: `_unpack` keeps every archive member whose basename is in the registry's `DERIVED_FILES`,
which includes `verification.json` (checked: 16 names, `verification.json` the only non-CSV). Then
`_displacement_lines` finds the local `verification.json` and calls `_read_local_keys` → `_key_columns` →
`hints.key_fields("verification.json")`, which raises `DraftError`, uncaught.

The same copy **without** a local `verification.json` (`fto_remote_nov/`) returns normally. So the crash needs
two things: the server returns a `verification.json`, which it did on every call here, and the spec already has
one. Every module that ran `check_identifiers` or another cross-check has one; of the reference modules,
`assets/fto_bmi` and `assets/mthfr_folate` do. Until 0.48.7 every `remote_derive` on the polygon stopped at
the format-skew 409, which is why this was not seen earlier.

**A second, open question, from the copy that does run:** `passes=["gwas"]`, with `live` false or true, returns
`passes_report: null` and lists `gwas_effects.csv` under `not_produced`. The live call took 10 s, where the
same pass locally took 4 min 45 s for this rsID. `notes` says the archive carried `check.json`, but
`_passes_from` found no `passes` object in it. Capturing the raw `check.json` waits on the polygon's rate limit
(429, enrich bucket, after six calls in about four minutes).

**Resolution:** a non-table member is replaced whole with a decision line (`d9651d1`, `26009a1`, `8f5b473`).

## F148 — `registry_lane_lookup` serves rows from lanes the same registry refuses to redistribute, and says nothing of their terms

**Found:** 2026-11-12, plugin 0.48.8 over the host wire, registry 0.30.0 on both instances · **Severity:** medium
(a licence question, not a crash) · **Status:** resolved 2026-11-13, released in 0.48.9

`registry_caches(target="test")` gives a `remote_reason` per lane. For three of them it is a refusal or an open
question about redistribution:

- `pharmvar`: "refused: the bulk data is pulled under a key PharmVar's terms §2 make personal and
  non-transferable".
- `pubmind`: "refused: the ANNOVAR-distributed table is CC BY-NC-ND 4.0, and the snapshot is adapted material
  NoDerivatives forbids sharing".
- `mane`: "unestablished: ... whether a snapshot of these bytes may be redistributed has never been answered".

`registry_lane_lookup` reads all three by key, anonymously (the tool says no token is needed), with
`served_from: "local"`:

| call | rows |
|---|---|
| `pharmvar`/`alleles`, `CYP2C19*2`, on **test and prod** | 1 row: `function: "no function"` |
| `pubmind`/`pubmind`, chr19:44908684 (APOE rs429358), test | 36 rows with `clin_sig` and `pathogenicity_score` |
| `mane`/`summary`, `APOE`, test | the full MANE Select record |

The registry's changelog for 0.30 ("Every lane answers keyed lookups ... Keyed and bounded per request; nothing
enumerates a lane") does not mention licences. Whether a bounded keyed read is redistribution is the registry's
and the person's question, not ours, so it went to the liaison for the registry's intake.

**Our half:** the result names `served_from` but not the lane's terms. An agent reading PubMind's rows has
nothing on the result saying they are NC-ND adapted material. The docstring warns against copying a value into
a cell, but for the check-only reason. The licence that `registry_caches` already knows could travel with the
rows (its `remote_reason`, or a `licence` field), so a module that leans on them can carry a `licensing.csv` row.

**Resolution:** the lookup carries the lane's licence, notice, URL and redistribution status (`d9651d1`); serving by key is the registry's ruled design (S29).

## F147 — `no_gene_candidates` lists 32–33 genes alphabetically, once per row, and drops the containment upstream gives

**Found:** 2026-11-12, main at 7e8291d (unreleased), in-process driver, not the host wire · **Severity:** low
(the hint is right, but hard to act on) · **Status:** resolved 2026-11-13, released in 0.48.8

`enrich_expression_effects(rows=true, dry_run=true)` on a copy of the APOE scratch module
(`data/interim/recheck_08/apoe_nogene/`), with `gene` blanked on its 9 coordinate-only rows (3 sites in the
APOC1/TOMM40 region; nothing else changed). `row_status.no_gene` is 9, and `no_gene_candidates` comes back:

- **9 entries for 3 sites.** One per `variants.csv` row, so each site repeats once per genotype row. One site
  also appears under two keys, its VRS id (the alt rows) and `19:44919171:A` (its reference-homozygote row).
- **Each list holds every MANE gene within 512 kb, sorted by name:** 33 genes for 19:44919171, 32 for each
  TOMM40 site, with APOC1, APOE and TOMM40 somewhere among ZNF180 to ZNF296.

Upstream's `genes_covering` returns each span's `start` and `end` (`GeneSpan`), so which gene contains the site,
and how far the others are, is already in hand. Measured from those spans:

| site | genes in reach | containing | next nearest |
|---|---|---|---|
| 19:44919171 | 33 | APOC1 | APOE 9.8 kb, TOMM40 15.5 kb |
| 19:44891698 | 32 | TOMM40 | NECTIN2 2.5 kb, APOE 14.1 kb |
| 19:44891678 | 32 | TOMM40 | NECTIN2 2.5 kb, APOE 14.1 kb |

An agent acting on the hint cannot tell the containing gene from a ZNF 400 kb away, and each gene it then asks
the Atlas about is a window of its own (minutes, F141). Ordering by distance, or marking the containing gene,
would not pick a gene for the row, which `GeneHint`'s docstring rules out; it only keeps what upstream already
gave. Separately, one hint per site rather than per row would cut the repetition.

**Resolution:** hints are one per position, naming every row key there, with each gene's span and `distance_bp` in upstream's order (`bed200b`).

## F146 — under enricher 0.8.3, `enrich_gwas_effects` fails on every module: the GWAS Catalog v2 search refuses a page of 1000

**Found:** 2026-11-10 22:53 UTC, branch adopt-0.8 at 113150c (enricher 0.8.3), in-process driver ·
**Severity:** high on both builds: the pass cannot run at all, on the 0.8 branch (below) or on main (the v1 API
it reads is retired, see the end) ·
**Status:** resolved 2026-11-12

`enrich_gwas_effects(use="non_commercial")` on a copy of `assets/fto_bmi` (one rsID, rs1421085):
`success: false`, `rows: null`, warning `GWAS Catalog returned 400 for
https://www.ebi.ac.uk/gwas/rest/api/v2/associations?rs_id=rs1421085&size=1000`.

The page size is the cause. `just_dna_enricher/gwas.py` has `_PAGE_SIZE = 1000` and sends it as `size`.
The same request by hand:

| `size` | HTTP |
|---|---|
| 100, 200, 500 | 200 (`size=500` returns all 223 associations of rs1421085 on one page) |
| 501, 999, 1000 | 400 `Bad Request` |

Upstream's trunk has the same constant (checked in `../just-dna-format/enricher/src/just_dna_enricher/gwas.py`,
same evening). Our result reports the failure honestly (`success: false`, the URL in `warnings`). Nothing to
change on our side, except that the branch's commit 5b7684e describes a pass that cannot run until the
enricher is fixed.

**Main fails too, for a different reason** (checked 23:59 UTC on the shipped 0.48.5, host wire, a copy of
`assets/fto_bmi` at `data/interim/recheck_08/fto_gwas_main`): `success: false`, warning `GWAS Catalog returned
410 for https://www.ebi.ac.uk/gwas/rest/api/singleNucleotidePolymorphisms/rs1421085/associations`. By hand the
same URL answers 410 with "This legacy GWAS Catalog REST API is no longer available", naming the v2 migration
guide; `/api/studies/GCST000001` is 410 too. So enricher 0.7.x's GWAS pass is dead for every module, and the
only route back is 0.8 with S143 fixed. On our side: the result shows a bare "returned 410", which does not
tell an author that the API is retired and no retry or spec edit will help, and the tool's description still
states the v1 budget (`1 + 2N`).

**Resolution (2026-11-12, released in 0.48.7):** upstream's RM428 (enricher 0.8.4) asks for 500 per page and retries a first-request 400 once without a size; adopted with the 0.8 merge. Measured live on `assets/fto_bmi`: 223 associations, 218 requests. 0.48.6's v1 410 note came out with the merge, since 0.8.4 raises its own `GwasRetired`. The page-size refusal now reaches the caller through the S144 interim (`_gwas_catalog_client`; upstream's RM429 replaces it).

## F145 — on the adopt-0.8 branch, `draft_from_strchive` says "No `strchive` lane on this machine" after drafting from that lane

**Found:** 2026-11-10, branch adopt-0.8 at 113150c (format 0.8.3), in-process driver, not the host wire ·
**Severity:** low (a false sentence beside a correct result) · **Status:** resolved 2026-11-12

`draft_from_strchive(genes=["HTT","FMR1"], use="non_commercial")` with no `catalogue`, on a scratch copy of
`assets/htt_cag_repeats` without its `repeat_alleles.csv` (`data/interim/recheck_08/strchive/`). It drafted
both loci (`added: 2`, HTT with `MONDO_0007739`) from the provisioned lane at
`$JUST_DNA_PIPELINES_CACHE_DIR/strchive/` (`STRchive-loci.json`, `release.json`, present since 2026-09-03).
Its `source_findings` opens with:

> No `strchive` lane on this machine and no `catalogue` given: `provision_caches(lanes=["strchive"])` builds the lane.

6715725 (F129) dropped our fallback because enricher 0.8 resolves the lane itself, and kept this sentence. In
`tools/passes.py` it is now conditioned on `source is None`, which only means "no `catalogue` argument". Every
call without one says the lane is missing, including every call that succeeded from it. An author told to
provision a lane they already have may spend a provision on it, or doubt the rows.

What is true at that point: no catalogue was passed, and upstream resolved its own lane. Read in the
installed enricher 0.8.3 (`strchive_draft.draft_repeat_loci`): with `catalogue=None` it calls
`resolve_strchive_reference()`, and if that finds nothing it sets `skipped` and writes its own warning naming
`just-dna-enricher strchive build`. So a draft that added rows read the lane, and the absent-lane case already
carries upstream's sentence. Ours is true in neither case as written.

**Resolution (2026-11-12, released in 0.48.7):** the missing-lane sentence waits for upstream's skip (`8ac4c82`), merged with the 0.8 adoption.

## F144 — `remote_derive` and `remote_draft` answer a contract-skew 409 with advice about 503 and 422

**Found:** 2026-11-10, plugin 0.48.5 on the host wire, the polygon on format 0.8.0 · **Severity:** low ·
**Status:** resolved 2026-11-10

`registry_check` and `remote_derive` were run on the same spec (`assets/htt_cag_repeats`) with
`target="test"`, while the polygon serves format 0.8.0 and the plugin 0.7.1. Both got HTTP 409
`just-dna-format contract mismatch`. They explained it differently:

- `registry_check` appends `targets.instance_note`: "This is the instance, not your module ... Nothing about
  the spec will change the answer and recompiling will not either ... an operator's call, not an author's."
- `remote_derive` appends advice for other codes: "A 503 naming a lane means the deployment lacks that
  snapshot ... A 422 means the spec did not validate there ...". It never says the 409 is the instance's, and the
  text has a doubled full stop (`downloading..`), because upstream's message already ends in one.

An author reading the second message would look at their spec. The cause is in the source:
`tools/proxy.py` does not import `instance_note`. `remote_derive`'s arm (`client.derived`) and
`remote_draft`'s arm (`client.draft`) build their own text. `remote_draft` was read in the source only, not
run. The other registry tools (`registry.py`, `research.py`, `comparison.py`, `advanced.py`) all append the note.

Not a fix proposal, but a shape: the same suffix the other arms carry, appended to both arms here.

**Resolution:** both arms append `targets.instance_note(exc)`, and on a contract skew it replaces the 503/422 advice rather than following it; upstream's trailing full stop is stripped before ours. `instance_note` now takes any exception, since these arms catch broadly. Pinned by `tests/test_routing.py::test_a_remote_route_says_a_contract_skew_is_the_instance_not_the_spec` (both tools; it fails on the previous code).

## F132 — upstream text that names a CLI command reaches the agent with no mapping to this surface

**Found:** 2026-11-07 by the tester as F125's second instance (HTT probe); split out by the lead 2026-11-08 ·
**Severity:** low · **Status:** resolved 2026-11-10

`validate_module` and `compile_module` pass on the closure warning's
*"Run `just-dna-compiler close <spec-dir>`"* where this surface has `close_module`. Any upstream text that names a
CLI command reaches the agent unmapped, not only the drafters' flags.

Measured 2026-11-08 on the installed 0.7 packages: about twenty distinct `just-dna-compiler …` /
`just-dna-enricher …` commands are quoted in upstream message text, most of them lane builds
(`clinvar build`, `pubmind build`, `strchive build`, …) whose equivalent here is `provision_caches(lanes=[…])`,
plus `close`, `compile`, `enrich`. F100's `_translate` maps three drafter flags; nothing maps a command, and
nothing touches `to_findings`. Shape of the fix: one CLI-command-to-tool map in `src/`, guarded by a test that
enumerates upstream's typer commands (both directions, as
`test_every_enricher_check_command_has_a_tool_or_a_written_reason` does), applied where upstream text crosses
(`to_findings`, the drafters' warnings, `_translate`) as our own field beside the verbatim message, never
spliced into it: a `source="upstream"` message must stay upstream's. A structured remedy key from upstream would
replace the map's text matching; that ask is the liaison's to weigh.

**Resolution:** `src/just_module_creator/cli_map.py` maps every command upstream's two typer apps register (80 on the installed 0.7 packages): 54 to the tool that does it here, the lane builds generated from upstream's `CACHE_LANES` as `provision_caches(lanes=[…])`, and 26 abstained from with the reason (publishing a snapshot, signing, a release sweep, or a parity gap named as one). `LintFinding`, `ValidationReport`, `CompileReport` and `DraftResult` gain `on_this_surface`, computed from upstream's text and set beside it; the messages stay byte for byte. `tests/test_cli_map.py` holds the map to upstream's enumeration in both directions, checks every tool a mapping names against the live listing, pins the `clinpgx build` / `build-labels` prefix pair, and runs `validate_module` on an unclosed spec to see the closure warning answered with `close_module` (the module does not exist on 0.48.4, so every test there fails). Not done: the other result models that carry upstream `warnings` (the fact passes, refresh, checks) do not have the field yet; upstream text naming a command no app registers (`clinvar pull`, in `assertions.py` and the enricher's `cli.py`) maps to nothing and went to the liaison with the structured-remedy-key ask.

## F126 — `registry_register` says it grinds a new install-id when omitted; it reuses the environment's or the saved one first

**Found:** 2026-08-11 as an unfiled note (live: the result said `install_id_origin: "environment"`); checked
again on 0.48.2's code, 2026-11-07 · **Severity:** low · **Status:** resolved 2026-11-10. Not re-run live: the polygon answers
502, and re-registering would reissue `sheep`'s key.

The docstring: *"omitting `install_id` grinds one for you … calling again without one silently creates a
different account."* `auth.py` (the install-id resolver beside `registry_register`) takes the argument, then
`JMC_INSTALL_ID`, then **the saved account's** (0.47.0: *"A later register with no install-id reuses the saved
one"*), and grinds only when all three are empty. On any machine that has registered once, both sentences are
false. The consequence runs the opposite way from the warning: an agent avoids the call for fear of orphaning
the account, or pastes the live secret in to be safe, when omitting it would have reused the account. A second
note from August belongs with it: the result echoes the install-id back even when it came from the environment
or the saved account, which writes an existing secret into the transcript. `install_id_origin` without the value
says everything the caller needs.

**Resolution:** the docstring now gives the order an omitted install-id is taken in (`JMC_INSTALL_ID`, then the account saved on this machine, then a fresh grind) and says a ground one makes a new account; the two false sentences are gone. A reused install-id (origin `environment` or `saved account`) is no longer echoed: `install_id` is left empty and `install_id_origin` names where it lives. A passed or freshly ground one is still returned, since the caller may need to save it. Tests: `test_a_reused_install_id_is_named_by_origin_and_not_echoed` and `test_the_register_description_names_the_order_an_install_id_is_taken_in` (both fail on 0.48.4's code).

## F141 — the Atlas pass's dry-run cost is a constant two seconds a window, and the real calls took up to three minutes

**Found:** 2026-11-09 by the tester, Atlas probe (`assets/fto_bmi_atlas`) · **Severity:** low · **Status:** resolved 2026-11-09 (reported, not explained)

The dry run's "about N s at ~2 s each" is `planned * 2` (`tools/passes.py`), not a measurement. The docstring
says a 4 kb window "takes seconds". These are five live calls on one 21 bp window of 63 candidates, timed from
the host's log:

| call | took |
|---|---|
| `rows=true` (FTO), first | 3 min 2 s |
| `rows=true` (FTO), a fresh copy | 4 s |
| `gene="IRX3"`, interval, first | 1 min 5 s |
| `gene="IRX3"`, interval, a fresh copy | 2 min 45 s |
| `gene="IRX3"`, interval, merged into the FTO copy | 9 s |

Every repeat wrote identical rows, apart from `fetched_at`. The host moved two of the calls to the background at
120 s.

- **Not "first call per gene":** the second IRX3 call was slower than the first.
- **The cause is not known.** The server's narration doesn't reach the host's log after startup, so nothing here
  shows where the time went, and upstream latency is a guess. After F133, this seat does not name a cause from
  five calls.
- **What the author sees:** a plan for 377 windows (longevitymap) says about 12 minutes. If some windows take
  minutes, it is hours, and the result carries no elapsed time to correct the next estimate.

Shape of a fix: report the measured time per window in the result, and word the dry run's figure as the best
case.

**Later the same day:** `rows=true` on `longevity_2026` planned 13 windows at "about 26 s". Two runs on fresh
copies took 11 s and 14 s and wrote identical rows. The estimate held there. The slow calls above are
intermittent, so the case for the fix is "the figure is not a measurement", not "the figure is always wrong".

**Resolution:** the `rows` path now times each window and returns `seconds_elapsed` and `slowest_window_seconds`.
The dry run's figure is worded as a floor ("at best about N s … single windows have taken minutes, so this is a
floor, not an estimate"), and the docstring says the same. The cause of the slow windows is still unknown and is not
guessed at here. Tests: `test_the_rows_path_reports_the_time_it_measured` and the extended
`test_a_rows_dry_run_is_a_plan_and_asks_nothing`, both failing on 0.48.3's code.

## F140 — `top_expression_effects` reads "the Atlas does not score this gene here" off whatever the sidecar happens to hold

**Found:** 2026-11-09 by the tester, Atlas probe (`assets/fto_bmi_atlas`) · **Severity:** medium · **Status:** resolved 2026-11-09 (the wording; the split is not)

`module_rows_only=true` gives every authored row a status. `expression.report_rows` sets `gene_not_at_locus` when
the sidecar has rows at the position but none for the row's `gene`. Its docstring, and the field's description in
`models.py`, read that as a fact about the model: *"the row's `gene` label is not one the Atlas scores there (a
`LOC…` symbol, an antisense transcript, a gene on another chromosome)"*. What it actually reports is which gene
the author queried.

On rs1421085 (row gene FTO), three copies of `assets/fto_bmi` gave three answers:

| sidecar holds | status of the two non-reference rows |
|---|---|
| a `gene="IRX3"` interval query only | `gene_not_at_locus: 2` |
| `rows=true` only (FTO) | `scored: 2` |
| both, merged | `scored: 2` |

The first reading tells the author the Atlas has no FTO prediction at 16:53767042. It has one: the second copy
wrote it (−0.0026, 314 of 371 tracks). An author who believes the status drops a question the model can answer.

The query that triggers this is the one the pass exists for. The docstring says *"the distal ones are usually
what the query was for"*, and rs1421085's mechanism is distal (Claussnitzer 2015, PMID 26287746: IRX3 and IRX5,
about 516 kb away). However, `rows=true` asks about each row's own `gene` and nothing else. Reaching IRX3 takes the
interval form with `gene`, `chrom`, `start` and `end` filled in by hand, and neither the `rows` path's text nor
its `next_step` mentions that.

Two fixes look possible.

- **The status:** split the cause the classifier cannot see. "The sidecar holds other genes here, and this one
  was never asked" differs from "this gene was asked and the Atlas returned nothing for it". Only the second
  supports the docstring's reading. Whether a gene was asked is not recorded anywhere today.
- **The `rows` path:** let the author name extra genes per row, or say in the `rows` docstring and the
  `next_step` that a distal target needs the interval form.

**Resolution:** the wording, in all three places (`expression.report_rows`, `ExpressionRanking.row_status`'s
description, `module-tables/references/expression_effects.md`): `gene_not_at_locus` now says the sidecar holds other
genes at that position, that this is not a fact about the model, and that the row's gene may never have been asked.
The guide says to run `rows=True` before concluding. The `rows` path's docstring and `next_step` now say it asks each
row's own gene only, and that a distal target takes the interval form. Not done: splitting the status into "never
asked" and "asked, nothing returned", because nothing records which genes were asked; that needs a record of the
queries, and the sidecar's columns are upstream's. Test: `test_the_rows_path_says_a_distal_target_takes_the_interval_form`
(fails on 0.48.3's code).

**Recheck of 0.48.4 (tester, 2026-11-09):** the wording holds in the descriptions, but a host kept the old tool descriptions across a server restart, so an agent could still read the old meaning. `top_expression_effects` now puts the reading in the call result too: when any row is `gene_not_at_locus`, `next_step` opens with the count, the example rows, and that `rows=true` asks each row's own gene. Test: `test_gene_not_at_locus_is_read_out_in_the_call_result` (fails on 0.48.4's code).

## F139 — a re-attestation re-signs checks it did not re-run, so an old check's verdict is stamped onto new bytes

**Found:** 2026-11-09 by the tester, layman probe · **Severity:** high · **Status:** our half resolved 2026-11-09; the writer is
upstream's (enricher 0.7.3), filed as S139 and answered as RM423 (patch half + minor half)

`verification.json` holds one record per check with its own `checked_at`, under one `module_hash` and one
signature for the whole file. On the probe spec dir:

1. 02:38 UTC, `check_identifiers` over 3 triage rows writes `gene_locus_agreement: subjects 3, findings 1
   (rs1801394/MTHFR)`.
2. The author drops rs1801394, then removes `variants.csv` for haplotypes + diplotypes. `validate_module` now
   calls the file stale (*"computed over different module bytes"*). That is correct.
3. 02:45 UTC, `enrich_module` writes the file again: `module_hash` = the **current** bytes, a fresh signature,
   and its own records re-run. `gene_locus_agreement` is carried over unchanged (`checked_at` 02:38,
   `subjects: 3`).
4. `compile_module(strict)` no longer warns of staleness. It reports *"verification.json records 1 finding(s)
   … gene_locus_agreement (1 of 3)"* as `carried` (no edit clears it), and it will publish that finding for a
   module whose tables no longer name rs1801394. `check_identifiers` now refuses to re-attest (*"no
   variants.csv — the check does not apply … no verification.json was created"*), so nothing on the surface
   can retire the record.

That direction publishes a false finding. The other direction is the dangerous one: a clean `gene_locus_agreement`
(or trait, PGS, CIViC record) from an earlier pass is re-signed over rows added after it ran. The manifest then
attests a check that never saw those rows, and the file's `module_hash` says it did. Per-record `checked_at`
survives, but nothing compares it, and the signature covers the file.

Shape of a fix, upstream: a carried record keeps the hash it was computed over, and the compiler reads such a
record as stale per check. Ours meanwhile: `audit_module` could flag records whose `checked_at` predates the
file's newest authoring edit (logs/authoring.log has the times), and a check that no longer applies should
remove its own record rather than leave it.

**Resolution (ours):** a new audit signal, `checks_older_than_the_last_edit`, compares each record's `checked_at`
with the newest dated line in `logs/authoring.log` and lists the checks that ran before it. It is `not_computed`
when there is no `verification.json`, when the attestation does not bind these bytes (the compiler drops it then),
or when the log has no dated line; a `clear` says that hand edits no tool logged are outside what it can see. Not
done here: removing a record when its check stops applying, which is the writer's (RM423).

Measured: it decides on `assets/mthfr_folate` (the probe's own case: five checks at 02:38, last logged edit 02:49) and
on three sirt6 benchmark runs whose logged edits came 40 s to 4 min after the checks; 7 corpus modules are clear and
the rest have no attestation or no dated log line. Tests: three in `tests/test_audit.py`, all failing on 0.48.3's
code.

## F137 — remove a table and its sidecars keep the removed rows; validate, compile and audit all stay quiet, and the manifest attests them

**Found:** 2026-11-09 by the tester, layman probe · **Severity:** medium · **Status:** resolved here 2026-11-09; the compile warning is upstream's RM422 (S138)

The probe triaged three handed rsIDs in `variants.csv` and ran `enrich_module`, then dropped one (rs1801394, the
MTRR variant the summary had called MTHFR's). After reading the papers it removed `variants.csv` altogether,
because the finding is a two-variant pair (`haplotypes.csv` + `diplotypes.csv`). Both moves were logged with
`record_override`. The spec dir still held what the triage enrich wrote: `resolution.csv` with **all three**
rsIDs, including rs1801394 on chromosome 5, plus `clin_sig_concordance.csv` and `clin_sig_authority_calls.csv`.

`validate_module(strict)` passed with no word about it. `compile_module(strict)` passed and hashed that
`resolution.csv` into `manifest.derived` and `resolution_signature`. No parquet carried rs1801394: the
orphan-present and orphan-removed compiles had the same `artifact_digest` (`9427a3f9…`) and `content_signature`
(`62794c0c…`), and only `resolution_signature` and the `derived` hash moved. So the artifact's data is clean,
but the manifest attests a resolution table that names a variant the author dropped as a generated claim. A
spec-dir upload (`registry_publish`, `remote_derive`) would carry the file. That last part is unverified,
because the polygon has answered 502 throughout. `audit_module` didn't see it either. `enrich_module`'s note does
say *"To regenerate resolution.csv after changing the spec you must DELETE it first, or stale rows persist
silently"*. That covers a re-run, but nothing tells an author who **removed** rows or a table that the derived
files now carry subjects nothing authored. The pass that wrote them is the only party that could know.

This is computable offline: a sidecar row whose subject (`variant_key`/`rsid`) appears in no authored table. It
is an audit signal (ours, `audit.py`), and arguably a compiler warning (upstream's, for the liaison to weigh).
The repair has to be `refresh_sidecar`, which captures before it deletes, never a silent prune. Reproduce:
scaffold `variants.csv` with three rsid-only rows, run `enrich_module`, delete one row (or the table), then
`validate_module` and `compile_module`. Both stay quiet and `resolution.csv` keeps the row. The probe dir no
longer shows it, because `refresh_sidecar` was run there (below).

**Resolution (ours):** a new audit signal, `sidecar_rows_nothing_authors`, lists derived rows naming a variant no
authored table names, per sidecar, and routes the repair to `refresh_sidecar`. It reads every variant-keyed sidecar in
upstream's roster (`FACT_CSVS` plus `resolution.csv`) except `expression_effects.csv`, whose rows cover the whole
queried window by design, and `sources.csv`, which is authored. A row counts as still named if its `variant_key`,
`rsid` or `(chrom, start)` appears in any authored table, or in a `resolution.csv` row for an authored variant (an
rsID-only row has its place only there); a row with no variant identity is never reported. `refresh_sidecar`'s F138
"removed by the author" reading uses the same matcher (`audit.unauthored`).

Measured: all 14 modules under `assets/` are clear. On `modules_dogfooding` one of 8 decides: `risk_impulsivity_snps`
has 109 `frequencies.csv` rows at places no authored table and no resolution row names (e.g. 5:81887293). Without
the resolution bridge it was 235, the extra 126 being rsID-only authored variants. Tests: three in `tests/test_audit.py`;
the dropped-variant one fails on 0.48.3's code.

## F138 — `audit_module` reads a stale `verification.json` as current, and never reads `diplotypes.csv`'s directions

**Found:** 2026-11-09 by the tester, layman probe · **Severity:** low · **Status:** resolved 2026-11-09

On the same spec dir, `validate_module` and `compile_module` both say *"verification.json is stale: the
attestation was computed over different module bytes … nothing here describes the rows being compiled"*.
`audit_module`'s `checks_that_never_ran` reads that same file and reports *"9 of 13 recorded check(s) compared
nothing"* as a decision about this module, with no mention that the records describe bytes that no longer
exist. The fix is to check the attestation's digest first, as the compiler does, and report the signal
`not_computed` (why: stale) rather than `decide`.

Second, `directional_claims_without_studies` answers *"variants.csv is not here, so no row could be read"*,
while `diplotypes.csv` carries `direction=risk` on two rows. `clinical_claims_without_studies` already reads
diplotypes (*"activity_phenotype.csv, copynumbers.csv, diplotypes.csv, …"*), so the directional signal is the
narrower of the two for no stated reason. For a diplotype module it is always `not_computed`.

**F137, the repair route, on the same spec dir.** `refresh_sidecar(sidecar="resolution.csv")` is the right tool
here, and it worked: capture verified, 3 rows → 2, rs1801394 left in the capture as `only_in_capture`, nothing
put back. But it reads the result the wrong way. Its `next_step` says *"The fact signature MOVED. If nothing was
reapplied and nothing conflicts, that is the source having changed its answer"*, and its warning says nothing
proves *"a human wrote them rather than the source having withdrawn them"*. Ensembl withdrew nothing: the
**author** removed the subject from every table. The canary has three causes, not two: the source moved, the
author edited a cell, or the author removed the subject. It can tell the third apart, because the subject is
absent from every authored table, and should say so. Otherwise an author who just dropped a row reads that the
source changed its mind.

**Resolution:** all three parts.

1. `checks_that_never_ran` reads the attestation the way the compiler does: upstream's public
   `attestation_failure(doc, module_binding(authored_input_entries(spec_dir)))`. A failure (stale bytes, a
   re-signed record set, a short proof-of-work) is `not_computed`, carrying upstream's reason.
2. `directional_claims_without_studies` reads `diplotypes.csv`'s leaning rows module-level (`StudyRow` names no
   gene or haplotype, so no per-row join exists): a `studies.csv` with rows clears them, said as module-level;
   none is a decision. With `variants.csv` present its per-variant verdict stands and the headline adds the
   diplotype clause.
3. `refresh_sidecar` counts the withheld rows whose every identity (merge-key values, `rsid`, `(chrom, start)`)
   is absent from every authored table (`audit.unauthored`, shared with F137's signal; new `no_longer_authored`), and says those were
   removed by the author, not withdrawn by the source; the matching is generous so the claim errs toward silence.

The audit's test helper now writes real attestations through upstream's `attest` at a lowered difficulty; the old
one wrote a made-up hash, which this fix would read as stale. Tests: `test_an_attestation_over_other_bytes_is_not_computed_rather_than_decided`,
three diplotype tests in `tests/test_audit.py`, and two in `tests/test_refresh.py`; all six fail on 0.48.3's code.

## F135 — triage's gene-on-the-wrong-chromosome check cannot run in the order `module-start` teaches

**Found:** 2026-11-09 by the tester, layman probe (`data/interim/probe_layman_mthfr/`) · **Severity:** medium ·
**Status:** resolved here 2026-11-09; the conflict message's wording is upstream's

`module-start`'s triage puts "**The tell for a generated claim is a real gene name beside an invented rsID**" at
step 2: *"`check_identifiers` answers it: read `gene_locus_conflicts`"*. Its step 0 sets the safe default for
any handed source, rows authored with an **rsID only**. The probe followed both. A machine-written summary named
`MTHFR A66G (rs1801394)`, whose rsID is real but in MTRR on chromosome 5. On three rsid-only triage rows,
`check_identifiers` answered `gene_locus_conflicts: []` with `gene_locus_check_skipped: "no coordinates authored
and no resolution.csv beside the spec"`. After `enrich_module` (1 min 49 s, rows resolved from the cache) the
same call caught it: *"rs1801394 is on chromosome 5, but HGNC puts MTHFR on chromosome 1"*.

So the check works, but at the step that names it there is nothing for it to read. The skill's own rule saves
an attentive agent (*"If `gene_locus_check_skipped` is non-null the comparison never ran"*). Neither the skip
reason nor step 2 says what produces the missing input, and the router's order (curate, then enrich) puts
`resolution.csv` two stages after triage. A layman's agent that reads "skipped" as "nothing to see" carries the
generated pairing into curation. Shape of a fix, the lead's call: the skip reason names `enrich_module` (or a
`lookup_variant` per rsID) as the way to get coordinates, and step 2 says to enrich the triage rows first.
Alternatively, `check_identifiers` resolves rsid-only rows' chromosomes itself from the local Ensembl lane,
which `lookup_variant` already reads.

The conflict message also guesses the wrong half: *"a real symbol beside an invented rsID"*, when here both are
real and the rsID belongs to another gene. Naming the gene the rsID does sit in would settle it in one line.

**Resolution (ours):** `check_identifiers` now returns a `next_step` whenever the gene/chromosome comparison was
skipped (`checks._GENE_LOCUS_UNBLOCK`, keyed on the skip being set, never on upstream's wording): the comparison
reads an authored `chrom` or `resolution.csv`, so run `enrich_module` and call again, and `refresh_sidecar` the
resolution later if rows are dropped (F137's shape). `module-start` step 2 says to enrich the triage rows before the
comparison. Not done: resolving chromosomes inside the check, because upstream's `_variant_chromosomes` declines to
fetch by design (a currency check must not depend on a resolver), and the check is theirs. The message guessing the
wrong half ("an invented rsID" where the rsID was real and in MTRR) is upstream's sentence
(`GeneLocusConflict.__str__`), handed to the liaison. Tests: `test_a_skipped_gene_locus_comparison_names_what_gives_it_a_chromosome`
and `test_a_comparison_that_ran_has_no_unblocking_step` (both fail on 0.48.3's code).

## F136 — `lookup_variant` prints every PubMind record twice, and its first call takes minutes

**Found:** 2026-11-09 by the tester, layman probe · **Severity:** low · **Status:** resolved 2026-11-09

On `rs1801131` the answer lists 29 PubMind records twice, once in full under `pubmind` and once as `withheld`
advisories, each with the same redundancy note. That is about 15 kB, where the verdict (ClinVar's call, the
locus, and one warning that PubMind disagrees with itself) is a few hundred characters. `check_identifiers`
already settled this shape: verdict first, roster behind `detail=true`. The `withheld` entries for PubMind could
collapse to one entry with a count, as `literature_search` does for DOIs ("Withheld for the reason given on the
first withheld row").

Timing, from the host's log: three `lookup_variant` calls issued together on a fresh server finished together
after **2 min 43 s** each, all `answered_by: local`. One more call on the warm server took **9 s**. The
first-call cost looks like the snapshots being opened, not per-call work, but nothing in the answer or the
docstring warns that the first lookup is slow, and the host moved all three to the background at 120 s.

**Resolution:** `lookup_variant` keeps the first PubMind `clin_sig` advisory verbatim and collapses the rest into
it: its note gains the count and the calls across all of them (`research._collapse_pubmind`), and every record stays
whole in `pubmind`. The docstring now says the first call on a fresh server opens the snapshots and has taken
minutes. The `pubmind` roster is not moved behind a `detail` switch: upstream reports every PVID by design, and the
duplication was the part that cost. Tests: `tests/test_lookup_variant_pubmind.py` (the collapse test fails on
0.48.3's code).

## F142 — one in six Atlas rows has an `effect_size` whose sign contradicts its `effect_direction`, and nothing the author reads says why

**Found:** 2026-11-09 by the tester, Atlas probe on `longevity_2026` · **Severity:** low · **Status:** resolved here 2026-11-09;
the field's description is upstream's (format 0.7.1), filed as S140 by the liaison (eb7bde5)

| sidecar | rows | `effect_size > 0` with `decrease`, or `< 0` with `increase` |
|---|---|---|
| `rows=true` on `longevity_2026` | 819 | 128 |
| `fto_bmi`, FTO + IRX3 | 126 | 24 |

`top_expression_effects(module_rows_only=true)` returned two of them among its 13 rows:

- APOE 19:44908822 C>T, +0.024, `decrease`, 212 of 371 tracks
- SLC27A3 1:153778173 C>T, +0.019, `decrease`, 269 of 371 tracks

**The values are as the enricher means them.** `just_dna_enricher.expression._summarise` (0.7.3) documents it:
`effect_size` is the single strongest tissue track keeping its sign, `effect_direction` is the majority sign across
tracks, and *"that disagreement is real"*. In every disagreeing row the majority was 50.4 % to 90.6 %.

Two places describe it otherwise, or not at all:

- **Upstream:** `ExpressionEffectRow.effect_size`'s description (format 0.7.1, and the trunk today) says *"the
  magnitude, aggregated over the scorer's tissue tracks"*. It is one track's value, not an aggregate.
- **Ours:** `enrich_expression_effects` says it records *"which way the variant moves that gene's predicted
  expression"*. `top_expression_effects` ranks by `|effect_size|` and prints both fields side by side, and neither
  says that the size comes from one tissue while the direction is a vote.
  - An author who reads +0.024 / decrease sees a broken row.
  - An author who ranks by size is ranking by each variant's single most extreme tissue.

Shape of a fix: one sentence in both docstrings, and in the result's `next_step` when a returned row disagrees.
Upstream: correct the field description.

**Resolution (ours):** `enrich_expression_effects` and `top_expression_effects` now say that `effect_size` is the
single strongest tissue track, sign kept, and `effect_direction` the majority sign, so the two can split.
`RankedExpressionEffect.effect_size` carries the same as its description, and `top_expression_effects`' `next_step`
leads with a count when a returned row's signs split (`passes._sign_disagreement`). Tests:
`test_a_row_whose_size_and_direction_disagree_is_explained` (fails on 0.48.3's code) and
`test_agreeing_rows_get_no_disagreement_sentence`. The upstream description is S140, the liaison's.

## F133 — `fetch_fulltext` by DOI or by PMCID retrieves nothing where the same paper's PMID retrieves the text

**Found:** 2026-11-08 by the tester, rechecking F122 on the shipped 0.48.3 · **Severity:** medium ·
**Status:** resolved 2026-11-09

F122's join works: `fetch_fulltext(doi="10.64898/2026.10.26.761951")` now names PubMed's record, *"PMID 42990418
and PMCID PMC13733956; the text was looked up by those."* But that call answers `retrieved: false`, and so does
`fetch_fulltext(pmcid="PMC13733956")`. `fetch_fulltext(pmid="42990418")`, run between them on the same server,
answers `text_source: "fulltext"` over the same PMCID. Reproduced three times by DOI, twice by PMCID, 17:2x UTC.
The plain library call `EuropePmcClient().fulltext("PMC13733956")` from this checkout's venv returned 2697
characters at the same time, so Europe PMC was serving it. Neither failing call reports a BioC failure, so both
rungs came back empty without a reason.

So the message claims a lookup "by those" ids that did not reach the text the PMID route reaches, and an agent
holding only a DOI (the F122 case) still gets nothing for a paper in PMC. The cause isn't traced: in
`discovery.fulltext` the three routes all call `client.fulltext(pmcid)` with what reads as the same string. The
visible difference is that only the PMID route calls `client.lookup([pmid])` first. A test that runs the DOI
route through to `client.fulltext` with a stub that answers only the right accession would pin it.

**Traced 2026-11-09: not the route.** Run in-process, all three routes: on one run the PMID route came back
empty and the PMCID route whole, on the next all three empty. Europe PMC's `fullTextXML` answered HTTP 500 to
5 of 10 plain requests for PMC13733956 and 4 of 5 for an unrelated article (PMC3531190), and enricher 0.7.3's
`EuropePmcClient.fulltext` returns `None` for a 500 as for a 404. PMC's BioC rung then answers "No result can
be found" for this preprint (not in its open-access subset), which is a real "no copy", so no BioC failure
was reported either. Which route succeeded was which request Europe PMC happened to answer.

**Resolved** here as far as the installed enricher allows. The "Nothing was retrieved" warning, when a PMCID
was known, now says Europe PMC returned no text for it, that the installed enricher reports a refused request
the same as an absent copy, and to call again before taking the text as unavailable
(`discovery.fulltext`). Upstream already split the two in 0.8.0 (`fetch_fulltext`, their RM258, from our
`S110`); at the 0.8 move this sentence gives way to naming the outage. The F122 finding's "looked up by
those" stays: the lookup did run by those ids. Tests: `tests/test_fulltext_pmid_join.py::
test_a_known_pmcid_with_no_text_says_to_call_again` (fails on 0.48.3's code) and
`::test_no_pmcid_does_not_suggest_calling_again`.

## F134 — `draft_from_strchive` promises bands; upstream drafts none by design, and its `next_step` names the wrong cells

**Found:** 2026-11-08 by the tester, rechecking F129 on the shipped 0.48.3 · **Severity:** medium ·
**Status:** resolved 2026-11-09

F129 is fixed: a fresh `rows=0` scaffold drafts HTT from the provisioned lane (`candidates: 1`, licence row
`strchive_v2.26.0`). The row it writes is `measure_kind=repeat_count`, `trait_efo_id=MONDO_0007739`, `gene=HTT`,
`repeat_unit=CAG`, `conclusion=<<REPLACE>>`, with `measure_min`, `measure_max`, `measure_tiling`, `direction`,
`clin_sig` and `pmid` empty. That is upstream's deliberate design. The enricher's `strchive_draft.py` docstring
says *"Never drafted: the bands"*, because STRchive is a band coarser than the corpus at FMR1's premutation
threshold and its `pathogenic_max` would invent a ceiling HTT leaves open. The bands are checked instead
(`check_repeat_bands`).

Our surface says otherwise:

- The tool docstring says *"the rows are ranges (normal / intermediate / pathogenic) rather than `variants.csv`
  entries"* and *"the only drafter here that writes a BINNING table"*. It writes one identity row per locus,
  with no range.
- The `next_step` says *"Curate the stubbed cells — genotype, state, weight, conclusion are yours"*. That is the
  variant tables' vocabulary. `repeat_alleles.csv` has no genotype or weight column. The cells actually left
  for the author are the bands, which means splitting the row into one per band, plus direction, clin_sig and
  pmid. `check_repeat_bands`, the tool that compares those bands with STRchive, isn't named.

An author who takes the docstring at its word expects bands and gets a locus. The fix is our text: say "one
identity row per locus, the bands are yours", name `check_repeat_bands`, and give the binning table its own
`next_step`.

Small, same probe: `scaffold_module(kinds=["repeat_alleles"], rows=0)` wrote a sentinel row
(`unresolved=true`, `gene` and `repeat_unit` set to `<<REPLACE>>`), not the "header-only table" its docstring
promises for `rows=0`. The drafter appended past it without refusing, so nothing broke. Either the docstring
names the sentinel exception or the scaffold leaves the row out.

**Resolved** in our text, as the finding proposed. `draft_from_strchive`'s docstring now says it writes one
identity row per locus and never the bands, by upstream's design, and that `check_repeat_bands` compares the
bands an author splits the row into. A written STRchive draft gets its own `next_step` in `passes._draft_result`:
split the row into one per band, fill each band's cells (`describe_table` names them), then
`check_repeat_bands` and `lint_rows`. Found while fixing it: the contested-locus finding read upstream's
`contested` as `(locus, why)` and printed *"HTT: published thresholds disagree (CAG)"*; upstream's `contested`
is the `(gene, motif)` keys several catalogue loci claim, withheld undrafted. The finding now says that, and so
does `skills/module-draft/GUIDE.md`; `skills/module-check/GUIDE.md` no longer says the drafter produced bands.
The `rows=0` sentinel is upstream's contract (`stub_template` adds the `unresolved` row every binning table
must carry), so `scaffold_module`'s docstring now names it. Tests:
`tests/test_passes.py::test_strchive_contested_finding_names_the_claimed_key_not_a_threshold_dispute` and
`::test_strchive_next_step_names_the_bands_and_their_check`, both failing on 0.48.3's code.

## F122 — `fetch_fulltext(doi=…)` reports nothing retrieved for a paper it returns whole by PMID

**Found:** 2026-11-07, rechecking F31/F50 on 0.48.2 · **Severity:** low · **Status:** resolved 2026-11-08

F31's fix joins a PMID to its PMCID and DOI through PubMed. Nothing joins a DOI the other way. Run live:

| call | `text_source` | what came back |
|---|---|---|
| `fetch_fulltext(pmid="42990418")` | `fulltext` | the bioRxiv preprint, PMC13733956, via the PubMed join |
| `fetch_fulltext(doi="10.64898/2026.10.26.761951")`, the same paper | `null` | *"Nothing was retrieved … Try the locations below"*, plus the bioRxiv PDF |
| `fetch_fulltext(pmid="11788828")` | `abstract` | Enattah 2002's abstract |
| `fetch_fulltext(doi="10.1038/ng826")`, the same paper | `null` | *"No open-access location came back for DOI 10.1038/ng826"* |

The messages are honest: `null` is called UNCHECKED, and F50's empty branch now names the DOI. So this is a gap,
not a broken claim. It bites where a DOI is all an author holds: a reference list, a supplementary file, a
publisher page. Whichever id the author has decides whether they get the text, and nothing says that a PMID
would have worked. Europe PMC's search (`DOI:` field) and NCBI's id converter both answer DOI → PMID/PMCID.
Whether to join on the way in, or to say "try it by PMID" in the warning, is the lead's call.

**Resolved** by joining on the way in. `discovery._doi_ids`: a call with a DOI and neither a PMID nor a PMCID
asks PubMed's `[doi]` field (one `esearch`, one `esummary`, on the shared NCBI budget), takes the record only
when its own DOI is the one asked, and then runs as a PMID call; a finding says which ids PubMed gave. PubMed
unreachable is a warning calling the PMID route UNCHECKED. PubMed rather than Europe PMC's `DOI:` search
because F31's join already reads PubMed's `esummary` and its parser. Three tests in
`tests/test_fulltext_pmid_join.py` (the join, a record carrying a different DOI, PubMed down), all failing on the
old code. Not re-run live: that is the tester's probe.

## F123 — the no-token refusal points at a session-only token or the environment, not at the saved accounts

**Found:** 2026-11-07, `remote_derive(target="prod")` with no prod account (0.48.1's claim, which holds) ·
**Severity:** low · **Status:** resolved 2026-11-08

0.47.0 made `state.json` the place tokens live (*"Any number of registry accounts per instance … so they
survive plugin updates on every host"*, through `registry_accounts`). The refusal still says: *"Call
`authenticate(token, target='prod')` for this session, send the `X-Registry-Token` header (HTTP), or set
JMC_API_KEY / REGISTRY_TOKEN in the environment … `registry_register` mints one per instance."* An author who
already holds a prod token and follows it gets either a token gone by the next session or an environment
variable, which is the "dev mindset, not users" route §4 warns against. `registry_accounts(action="add",
token=…)` is the durable route, and it is not named. `registry_register` saves what it mints, so that half is
fine. The same text is probably shared with the gated write tools (`unauthenticated_result`). Not read; check
before fixing in one place.

**Resolved**: `auth.unauthenticated_result`, the one copy every gated tool returns, now leads with
`registry_accounts(action="add", target=…, token=…)` for a token the author holds and `registry_register` for
none, and names `authenticate` as session-only and the header and variables as a deployment's routes.
`tests/test_registry_targets.py::test_the_unauthenticated_message_names_the_instance_and_its_variable` pins the
order for both instances and fails on the old text. The saved-accounts branch (`_saved_accounts_note`) already
named `registry_accounts`.

## F125 — F100's repair text never fires since upstream reworded the refusal it keys on, and its test still passes

**Found:** 2026-11-07, re-probing F100 on 0.48.2 (enricher 0.7.3) · **Severity:** low · **Status:** resolved 2026-11-08. Its second instance is F132.


F100's fix appends this surface's repair to two upstream refusals, keyed on their wording
(`tools/passes.py`, `_translate`). The stub-row key is *"does not validate, so a draft cannot be keyed"*. A
fresh three-kind scaffold with default rows, then `draft_from_cpic(gene="TPMT", dry_run=true)`, now answers:

> *existing haplotypes.csv still carries the scaffold's template row (line 2), so a draft cannot be keyed
> against it. Delete that row … or scaffold without `--kind haplotypes.csv` when a drafter will write the
> table.*

Upstream's own text names the deletion (good), but its alternative is a CLI flag, and `_STUB_ROW_REMEDY`
(*"or scaffold that kind with rows=0"*) is never appended, because the key no longer matches. `--kind` is not
in `_FLAG_TO_ARG` either, so nothing maps it. `tests/test_passes.py` (around line 1287) feeds `_translate` a
hand-written copy of the **old** message, so it passes against a refusal that no longer exists. This is the
"could this have failed?" shape §6 warns about: the fixture's expected input comes from our memory of
upstream's text, not from upstream. Low, because the deletion upstream names works. The taught route holds:
`scaffold_module(rows=0)` then `draft_from_cpic` drafted 93/49/1225 rows with the spec's titles still
`<<REPLACE>>`, and the `genome_build` half of F100 is gone with S103.

**Resolved**: `_translate` keys the stub-row repair on the placeholder plus *"cannot be keyed"*, which the old
and the 0.7.1 wordings share, and the repair now names this surface's form of upstream's `--kind` alternative,
`scaffold_module(kinds=[...], rows=0)`. `tests/test_passes.py::test_the_stub_row_refusal_is_translated_into_the_scaffold_repair`
writes the stub with the compiler's own `draft.stub_template` and takes the refusal from `draft.append_rows`, so
a future rewording fails it; on the old code it fails on the 0.7.1 text.

## F129 — `draft_from_strchive` drafts nothing on any machine: the lane is provisioned, the drafter is never told where

**Found:** 2026-11-07, HTT probe, stage 2 · **Severity:** high: the only binning drafter is dead, and its
docstring calls itself the guard against drafting HTT into `variants.csv` · **Status:** resolved here 2026-11-08 (a mitigation). **Fixed upstream in
enricher 0.8.0** (their RM395, `3a5be0bf`, 2026-11-05). It reaches us when the `<0.8` pin moves; until then,
on 0.7.3, the tool cannot work.

`draft_from_strchive(spec_dir="assets/htt_cag_repeats", genes=["HTT"], use="non_commercial", dry_run=true)`:

> *"No STRchive catalogue was provisioned, so nothing was drafted from it. Build one with `just-dna-enricher
> strchive build --release <tag>`, or pass a downloaded STRchive-loci.json."* and `next_step`: *"… for these
> sources it is usually a cache lane that has not been provisioned yet."*

`provision_caches(lanes=["strchive"])` in the same minute: `"state": "present"`, `"release": "strchive_v2.26.0"`,
`measured_mb: 0.478`, under `/data/just-dna-cache/strchive/`. So the message is false on this machine, and both of
its remedies are unreachable from here: `build` is done already, and the tool has no argument to pass a file.

The cause: upstream 0.7.3's `draft_repeat_loci(…, catalogue=None)` skips when `catalogue is None` and never
resolves the provisioned lane. Its sibling `check_repeat_bands` does, through
`just_dna_enricher.strchive.resolve_strchive_reference` (public on 0.7.3). Our wrapper (`tools/passes.py`,
`draft_from_strchive`) passes no `catalogue` and exposes none, where our `check_repeat_bands` exposes one. Two
repairs, the lead's to choose: pass `resolve_strchive_reference()` (a mitigation that comes out at 0.8), and/or
add a `catalogue` argument for parity with the check. Either way the `next_step` sentence should stop reading
"usually not provisioned" over a lane `provision_caches` reports present. The probe carries on with hand-authored
bins, which was its original plan; the drafter's contested-threshold findings are what it loses.

**Resolved** with both repairs. `draft_from_strchive` takes a `catalogue` argument, as `check_repeat_bands`
does, and without one passes upstream's own `locations.resolve_strchive_reference()`, which finds the lane
`provision_caches` builds. That fallback is the mitigation and comes out at the 0.8 move (adoption map item 9);
the argument stays. With no lane and no `catalogue`, the result's findings name
`provision_caches(lanes=["strchive"])`, since upstream's warning names a CLI command. Beside it: both tools'
`catalogue` went through `resolve_dir`, which refuses a file, so `check_repeat_bands`'s documented "or a
`STRchive-loci.json`" never worked; both now use `_shared.resolve_source`. Tests in `tests/test_passes.py`
(lane, explicit file, no lane) and `tests/test_checks.py` (bare file) run on `assets/strchive_htt/`, STRchive's
real HTT record; all four fail on the old code.

## F124 — `check_pgx` reports "compared against cpic, pharmvar and none differs" on a run whose CPIC leg compared nothing

**Found:** 2026-11-07, re-probing F101 on 0.48.2, scratch copy of the ClawBio CYP2C19 module
(`data/interim/clawbio_pgx/modules/cyp2c19`) · **Severity:** medium · **Status:** resolved 2026-11-08

The docstring: *"a module drafted from CPIC is compared against its own source on that leg, which upstream
names (`tautology`) rather than counting as agreement."* The same call's warning says so: *"cpic: … every
authored function_status still hashes to what the drafter wrote — so each is a copy of the value it would be
compared against."* And upstream's attestation in `verification.json` records the check as
`"source": "pharmvar"` alone. Our own summary then says:

> `"next_step": "5 authored function(s) compared against cpic, pharmvar and none differs."`

`checks.py` builds that list from `sorted(result.routes)`, and `routes` names every leg that *answered*
(`{"pharmvar": "snapshot", "cpic": "snapshot"}`), including one that answered with a copy. So the one sentence
a layman reads turns "your CPIC values were not checked, because they came from CPIC" into "verified against
CPIC". That is the vacuous check §2 names, written by our layer on top of an upstream result that got it right.
`next_step` is the only field that says it. The fix is to name only the legs that compared, and to say which one
was a copy. Whether that list comes from the warnings or from a field upstream should expose is the lead's call.
The second "none differs" (`checks.py`, `check_clinpgx`) wasn't reached: this module has no
`pharm_variants.csv`, and that branch answered `not_checked: "nothing_to_check"` correctly.

F101's own claims hold: 5 compared, PharmVar and CPIC both from snapshots, `attested: true`, the same
numbers the fix was measured on.

**Resolved** by reading which legs compared from upstream's own record, not from `routes`: `pgx._attest` sets
the `allele_function` record's `source` exactly when one authority compared and leaves it `None` when both did,
and keeps a tautological leg out of it. `checks._legs_that_compared` reads that field (never the warning's
wording, F125's trap); `next_step` names only those legs, and a leg in `routes` but not among them is called
*"answered with a copy, not a comparison"*. The conflict branch names the sources the conflicts carry.
`tests/test_checks.py::test_pgx_check_calls_a_copied_leg_a_copy_and_not_a_comparison` builds the copy the way
the drafter does (the licence row's `dataset` plus upstream's `stamp_draft_digest`) and fails on the old code
with *"34 authored function(s) compared against cpic, pharmvar and none differs."*

## F120 — every finding the literature tools compute says it is the compiler's own

**Found:** 2026-11-07, rechecking F31 on `fetch_fulltext` (0.48.2) · **Severity:** low · **Status:** resolved 2026-11-07

`LintFinding.source` says what it is for: *"`upstream` for the compiler's own, carried across
field-for-field, or `just-module-creator` for one this authoring layer computed itself. Read it before
quoting a finding as the compiler's."* `fetch_fulltext(pmid="42990418")` returned *"PubMed's record of PMID
42990418 supplied PMCID PMC13733956 and DOI …, which Europe PMC's answer did not carry"* with
`"source": "upstream"`. That join is this plugin's own code (`discovery.py`, F31's fix), and no compiler took
part in the call.

It is not one message. `source` defaults to `"upstream"` (`models.py`, `LintFinding`), and none of the 17
`LintFinding(...)` calls in `discovery.py` set it. So every outage notice, the no-passage note, the PubMed join
and the "nothing was retrieved" warning reach the agent labelled as the compiler's. That is counted by AST on
0.48.2: `authored_checks.py` and `research.py` set it on every call, and one call each in `_shared` and
`refresh` also omit it (not read). The harm is the one the field exists to prevent: an agent told to weigh
upstream findings differently treats a network notice from our layer as compiler policy. A default that
names the most authoritative layer is the wrong default. Whether the fix is labelling the 17 calls or flipping
the default is the lead's call; flipping it moves every `to_findings` pass-through, so a test should pin
both producers.

**Resolved** by taking the default away: `LintFinding.source` is now required, with `models.OURS` and
`models.UPSTREAM` as the two labels. The 17 calls in `discovery.py` say `OURS`; `_shared.to_findings` and
`refresh._as_errors`, which carry upstream's own findings and parse errors, say `UPSTREAM`. A finding that
names no layer is refused when it is built, and pyright reports a missing `source` before a test runs.
`tests/test_finding_source.py` pins both producers and the refusal; two assertions in
`tests/test_fulltext_pmid_join.py` (every finding of a PubMed join, and of a call with both services
down, says `OURS`) fail on the 0.48.2 source and pass now.

---

## F119 — the suite's offline ceiling stopped at the tools, so a test fetched from NCBI and passed

**Found:** 2026-11-05, by the lead seat while fixing F31 · **Severity:** medium · **Status:** resolved 2026-11-05

`offline_settings()` forces `offline=True`, but `offline` is read by the tools (`_shared.offline_for`), not
by `net.HttpService`. A test that calls a `discovery` function directly therefore has an open socket. The
F31 change made `discovery.fulltext` ask PubMed when a Europe PMC record lacks a DOI, and
`test_fulltext_bioc.py::test_no_copy_at_pmc_falls_to_the_named_abstract`, whose Europe PMC stub carried no
DOI, fetched PubMed's live `esummary` for PMID 30820047 and passed: a probe printed the finding
*"PubMed's record supplied DOI 10.1038/s41588-019-0358-2"*. Nothing in the suite could have noticed.

**Resolved** in `tests/conftest.py`: the autouse `_no_live_http` replaces `httpx`'s sync and async
transports with one that raises `LiveNetworkInTest`, a `BaseException`, because the code under test turns
an `httpx` failure into an "unavailable" finding through `except Exception` and would have passed on the
fallback. The whole suite ran green under it (so no other test was fetching), and a throwaway test calling
`Discovery.pubmed_summaries` directly failed with the URL it tried. The rule is in `CLAUDE.md` §6. Not
covered: `urllib`, `requests` and child processes (`test_codex_install.py` starts a real server).

---

## F31 — `fetch_fulltext(pmid=…)` reports "nothing retrieved" for papers whose fulltext it will return by PMCID

**Found:** 2026-08-12, authoring `assets/longevity_2026` · **Severity:** high · **Status:** resolved 2026-11-05

The centrepiece paper of that module — the bioRxiv preprint with the *CGAS* functional work, PMID
`41427385` — came back empty:

```json
{"retrieved": false, "text": null, "text_source": null, "locations": []}
```

with the finding *"Nothing was retrieved. `text_source` is null, which means UNCHECKED … Try the
locations below"* — pointing at an empty list. The same call keyed by PMCID returned **82 KB of
fulltext** immediately:

```
fetch_fulltext(pmcid="PMC12713140")   ->  text_source: "fulltext"
```

**Why.** `discovery.fulltext` resolves the PMID→PMCID hop through Europe PMC alone:

```python
record = client.lookup([pmid]).get(pmid)
pmcid  = pmcid or (record or {}).get("pmcid")
```

Europe PMC does not index preprint-pilot records under their PubMed PMID — `EXT_ID:41427385` returns
**0 hits** — so `record` is None, and with it go the PMCID, the DOI *and* the abstract fallback. Europe
PMC holds the fulltext perfectly well; it just will not answer to that key.

**This is the retrieval half of `F28`.** That one fixed a warning that said preprints have no PMID while
handing you one that does. This is the same class of record failing at the next step: it has a PMID, it
has a PMCID, it has fulltext in Europe PMC, and the one route we offer joins them through the single
service that cannot make the join.

**It compounds with `F30`.** PubMed *did* give us the PMCID in the search result a moment earlier — we
mangled it, and then did not consult it. Either fix alone recovers the paper: read `pmc` in the parser,
or fall back to PubMed's `articleids` when Europe PMC's lookup misses.

**And `locations: []` beside "try the locations below" is its own small defect.** The open-access probe
is keyed on a DOI that the same failed lookup was supposed to supply, so when the hop fails the advice
fails with it. Guidance that names a field should not survive that field being empty.

**Status (2026-09-25): partly addressed.** The `F30` half is fixed: search results carry a clean PMCID (`discovery.pmcid_token`), so a caller holding one can pass it. `discovery.fulltext` still resolves PMID→PMCID through Europe PMC's `lookup` alone. The PMC BioC rung added for `F108` runs only when a PMCID is already known, so `fetch_fulltext(pmid=…)` on a record Europe PMC does not index still returns nothing.

**Resolved 2026-11-05 (unreleased, after 0.48.1).** When Europe PMC's lookup leaves the PMCID out, `discovery.fulltext` asks PubMed's own `esummary` (`discovery._pubmed_ids`) and says which ids it supplied. A missing DOI alone costs no request up front: it is filled from PubMed only when nothing was retrieved, the one place it is read. A Europe PMC lookup that cannot be asked (`LiteratureUnavailable`: any HTTP or transport error) is a warning naming the record UNCHECKED instead of an exception out of the tool; a PubMed that cannot be asked, or answers something that is not JSON, is a warning too. Tests: `tests/test_fulltext_pmid_join.py`, on PubMed's real record for PMID 41427385. **Run live on 2026-11-05:** Europe PMC now indexes that PMID (`EXT_ID:41427385 AND SRC:MED`, 1 hit), so the original miss no longer reproduces; its lookup answered HTTP 503 during the run, and the PubMed join recovered PMC12713140 and the fulltext, where the old code raised. A post-merge audit narrowed the first version (a DOI-only PubMed call spent even when the text arrived, and two messages that overclaimed).

---

## F50 — "Try the locations below" when there are none, because the fallback needs a DOI the caller did not pass

**Found:** 2026-08-20, chasing an author manuscript by PMCID · **Severity:** low · **Status:** resolved 2026-11-05

`fetch_fulltext(pmcid="PMC10508260")` on an embargoed author manuscript returns, correctly,
`retrieved: false` and `text_source: null` — and this warning:

> Nothing was retrieved. `text_source` is null, which means UNCHECKED — not that the paper has no
> text. Try the locations below.

`locations` is `[]`. The reason is one line above the return: `if doi: locations =
open_access(...).locations`. Called with a `pmcid` and no `doi`, the branch never runs, so the advice
points at a list the same call declined to populate.

The three-valued half of that message is exactly right and is the reason the message exists —
`null` is unchecked, not "no text". It is the last sentence that spends the caller's trust: an
instruction that cannot be followed reads as a defect in the caller's own request.

**Candidate fix.** Either resolve the DOI first when only a `pmcid` was given — `lookup_citation`
already gets one from the same `esummary` response — or say the true thing when the list is empty:
*"no open-access locations were looked up, because that needs a DOI; call `lookup_open_access` with
the DOI or PMID."* The second costs nothing and never issues a request the caller did not ask for,
which fits the tier rule better.

**Resolved 2026-11-05 (unreleased, after 0.48.1),** the second candidate fix: the warning says "Try the locations below" only when there are locations; with a DOI and none found it names the DOI and `lookup_open_access`; with no DOI it says none was looked up. It no longer points a PMCID-only caller at `lookup_open_access`, which asks no source without a DOI or PMID. A PMID-only call gets its DOI from PubMed when nothing was retrieved (F31). Tests: `tests/test_fulltext_pmid_join.py`, both branches.

---

## F114 — `list_supplementary`'s Europe PMC rung returns URLs that 404, and `fetch_supplementary` explains the 404 as a 403

**Found:** 2026-08-31 round (2 of 4 runs), no id until 2026-09-25 · **Severity:** medium ·
**Status:** open, ours. The URL is built in `tools/research.py` (`xml_base`), not upstream.

**`list_supplementary`'s Europe PMC rung returned 13 URLs that all 404**, on two runs and two papers,
while the rung it labels *"bounded by a guess"* worked every time and returned sizes. The notes tell
the caller to prefer the EPMC inventory, and the 404 has no entry — the guidance names what a **403**
means. One run blind-downloaded a 50 MB file it never used, because the EPMC listing carried
`size_bytes: null`.

**Re-probed 2026-09-25, plugin 0.40.1.** `list_supplementary(pmid="28448500")` (PLoS Genetics,
PMC5407576) takes the `europepmc_xml` rung and returns eight
`https://europepmc.org/articles/PMC5407576/bin/pgen.1006528.s00N.*` URLs, all `size_bytes: null`.
`fetch_supplementary` on `.s002.docx` returns `retrieved: false` with the note *"HTTP 404. On this host
a 403 means no such object"*. That note contradicts itself: the 404 branch reuses the 403 wording.
The same file name under `pmc.ncbi.nlm.nih.gov/articles/PMC5407576/bin/` is also a 404. The PLoS
publisher URL (`journals.plos.org/plosgenetics/article/file?type=supplementary&id=10.1371/journal.pgen.1006528.s002`)
returns 200 and 37 KB. On the same day, the four Nature Genetics papers tried got HTTP 500 from Europe
PMC's `fullTextXML`, fell through to the `publisher_pattern` rung, and every URL returned 200. So
the listing works where a publisher pattern exists, and the Europe PMC rung is the one that
hands out URLs that don't resolve. Two gaps sit beside it: PLoS (`10.1371`) and Elsevier (`10.1016`) have no
publisher pattern, so `24489884` and `30595370` come back `not_determinable`.

**Status (2026-09-25): resolved in 0.41.0.** Two defects, not one. Europe PMC's `/bin/` links
genuinely don't serve downloads (404/403, and PMC's `/bin/` serves a bot-challenge page). Separately,
`HttpService._get` joined a full URL onto the ESM service's base, so `fetch_supplementary` asked
`https://static-content.springer.com/https://europepmc.org/…` and could fetch from no host except
Springer. Now: `supplementary.resolve_url` addresses each JATS name on the publisher's host (Springer
family or PLOS). `_verify` HEADs every URL before listing it, fills `size_bytes`, and sets `url: null`
for a file no host serves. `net.HttpService` takes absolute URLs and has `head()`, so the Springer
probe no longer downloads the file. `_host_service` paces each host separately. The fetch note words a
403 as "no such object" only on Springer's store. A web page returned in place of a file is refused.
PLOS (`10.1371`) has a pattern rung. Live, same day: PMID 28448500 lists 27 of 27 files with PLOS URLs
and sizes, and `.s006` downloads as `pgen.1006528.s006.xlsx` (84,754 bytes).
`tests/test_supplementary.py`: six of the new tests fail on 0.40.1.


## F83 — two runs picked the identical 49 variants and split on all 49 reference-homozygote rows

**Measured 2026-09-01, one paper, two independent runs** (`10.1007/s11357-025-02044-3`). The agreement
is the striking half and the disagreement is the useful one:

| | `run-ards-c` | `run-ards-d` |
|---|---|---|
| rsIDs selected | 49 of the paper's 263 | the same 49 |
| `(rsid, genotype)` pairs | 147 | the same 147, `key_jaccard` **1.00** |
| `stat_significance` | — | agrees on **147/147** |
| `direction` | — | agrees on **98/147** |

**Every one of the 49 disagreements is the same cell**: the reference homozygote. `run-ards-c` wrote
`direction: neutral` there; `run-ards-d` wrote the variant's own direction. Both wrote
`state: neutral`, `weight: 0.0` and `effect_allele: A` on that row, so the two runs agree on
everything except what `direction` is *about*.

**The schema settles it and no skill of ours said so.** `describe_table` returns `direction` as
*"orthogonal to `state`"* and `effect_allele` as *"the allele that `direction`/`weight`/`effect_size`
refer to"* — a property of the allele, which repeats across the variant's genotype rows. `run-ards-d`
is right. `run-ards-c` read `direction` as per-genotype, which is `state`'s job, and produced a row
whose `direction: neutral` silently answers a different question from the two rows above it.
`skills/module-tables/references/variants.md` carried the orthogonality bullet and never named the
subject; it does now, with the ref-hom row called out as the case that tempts.

**Why this is worth an F rather than a note.** It is a 100% systematic split, not noise: same paper,
same tool surface, opposite readings on every instance, and both compiled green under `--strict`. A
consumer reading `effective_direction` gets a different answer per run for the same genotype at the
same locus. **A vocabulary being closed and validated does not make its subject unambiguous**, and
nothing in the gates can catch a column that is filled consistently with the wrong question in mind.

*(A cosmetic tail: `run-ards-d`'s ref-hom weights are `-0.0000` — negative zero, from dosage-scaling a
negative beta by zero copies. Harmless to the compiler and ugly in a published CSV.)*

**Status (2026-09-25): resolved —** the skill half this entry reports as done is in place: `skills/module-tables/references/variants.md` (the `direction` / `state` bullet) now names the subject of `direction` as the allele, across every genotype row including the reference homozygote, and calls the ref-hom out as the tempting case. The `-0.0000` weight tail was cosmetic and was not acted on.

## F84 — `trait_tally: {checked: 0}` reads as a clean run, and a corrected diagnosis is why it is here

**Found 2026-09-01, and the version that survived verification is narrower than the version reported.**
A run said `check_identifiers`' trait check *never runs*, because it does not read
`studies.csv:trait_efo_id` — and reported that its own wrong CURIE (`EFO_0007796`, which is *parental*
longevity) had therefore passed every gate.

**Half of that is wrong and the transcript says so.** The check ran three times: `checked: 0` on the
first call, then `checked: 1, clean: 1` on the two after it. The `0` was honest for what it read — at
that moment `variants.csv` had no `trait_efo_id` column at all; the run added it later. And the wrong
CURIE never reached a gate: the run's own `lookup_identifier` call caught it before the column existed.
**Recorded because the correction is the lesson** — a run's self-report is evidence, not a finding, and
this one would have gone into the queue as a dead check if the tool calls had not been read back. Same
rule as `F65`.

**What survives is real, and it is two things.** The roster is `module_trait_ids(variants)`, so trait
ids living only in `studies.csv` — which has carried `trait_efo_id` since 0.3 — are never checked. And
`checked: 0, clean: 0, flagged: 0` is **indistinguishable from a module that declares no trait at all**,
which is the three-valued rule at a finer grain: a check that read an empty roster is not a check that
passed. The gene half is the same defect (a `gene` on a binning row is never checked), noted in our own
prose audit on 2026-08-20 and never filed, which was our mistake. Both filed together as format-tree
`S86`.

**Ours to improve too, and cheap**: our wrapper sees both tables, so it can say *"`studies.csv` carries
N trait ids this check does not read"* beside the tally. That is a plaster over a scope question that is
upstream's, and it is worth having anyway, because the `0` is what a reader acts on.

**Status (2026-09-25): resolved —** upstream `S86` shipped as `RM155` and is installed (enricher 0.7.2, `just_dna_enricher/identifiers.py::authored_identifiers`, `__file__` under `.venv/site-packages`): `check_identifiers(spec_dir=…)` builds the trait and gene rosters from every authored table carrying the column, and records the rest in `tables_not_read`. Our wrapper passes `spec_dir` (`tools/checks.py`, `_check_identifiers(spec_dir=target, …)`) and surfaces `tables_read` / `tables_not_read` on the result, so a `checked: 0` now says which tables it read.

## F78 — one PMC accession, two spellings, one session

**Found:** 2026-08-31 · **Severity:** low · **Status:** fixed here, 0.26.0.

`literature_search` returned `pmcid` as `"pmc-id: PMC12624115;"` while `fetch_fulltext` returned
`PMC12624115` for the same article, in the same session. Not a service disagreeing with itself:
PubMed's esummary spells the `pmcid` idtype with its label and a trailing semicolon, Europe PMC and
the OA service return the bare accession, and all three reached the caller verbatim because only
`doi` had a normalizer.

`pmcid_token` now mirrors `doi_token` at all three parse sites. It returns **`None`** for a string
with no accession rather than handing the wrapper back — a value that is not an id but looks like one
is worse than nothing, which is the same reason the DOI helper does it.

**Status (2026-09-25): resolved —** `discovery.pmcid_token` is applied at all three parse sites (PubMed esummary, Europe PMC, Semantic Scholar's `PubMedCentral`) and at the BioC rung. Same defect as `F30`, which retires with it.

## F81 — runs converging on our reference partly measure our own guidance

**Found:** 2026-08-31 · **Severity:** medium, and it is an interpretation defect rather than a code
one · **Status:** stated in the manuscript, `docs/BENCHMARKING.md` and `CLAUDE.md` §11.

Two of three runs matched the adjudicated SIRT6 reference **cell-for-cell on all three genotype
rows**, including the homozygous row that asserts nothing because neither cohort observed a carrier.
The obvious reading is that two independent judgements agreed and the reference is therefore sound.

**One of the runs volunteered the deflation, and it verifies.** `validate_module` names the missing
row explicitly — *"1 genotype(s) at 1 site(s) have no row… a gap in a set the author started rather
than a rule that fires once — e.g. rs117385980 T/T"* — and `skills/module-weights/GUIDE.md:122`
states *"A zero is a claim too — it says this genotype changes nothing, which is different from a
blank."* Its own summary: *"an expert following the same rulebook and receiving the same warning has
a fairly narrow path to anywhere else."*

So the supportable claim is narrower: **the workflow is prescriptive enough to produce consistent
output from independent runs.** That is worth having and it is not confirmation the output is
correct — it is the self-agreement shape the title-as-quote finding already taught us to distrust,
and upstream states the same about a module drafted from PubMind and checked against PubMind.

**The rule this leaves:** when a benchmark scores well, go find the tool output or skill line that
produced the score before crediting the run. The residual variance in this round was a single cell
(`suggestive` vs `not_significant` at p ≈ 0.07, upstream `S83`) that an aggregate score would have
hidden entirely.

**Status (2026-09-25): resolved —** the narrower claim is stated where it will be read — `docs/BENCHMARKING.md` ("the workflow is prescriptive enough to…"), `CLAUDE.md` §11 ("When benchmark runs converge on our reference…") and the manuscript. Nothing in code was owed.

## F76 — `output_dir` inside the spec directory poisons a registry call two steps later

**Found:** 2026-08-31 · **Severity:** medium · **Status:** fixed here, 0.26.0.

`compile_module(spec_dir=X, output_dir=X/build)` is the obvious call and nothing warned. The compile
copies `README.md` into `output_dir`; the registry uploader walks the spec tree recursively; and
`registry_check` then answers `ambiguous_spec_layout — README.md arrives from more than one path` with
a 422. The cost lands nowhere near the argument that caused it — the run that hit it lost a confusing
detour and a full restructure, with nothing pointing back at the compile.

**A warning, not a refusal, and that is the interesting half.** `reference-sirt6/` itself uses
`build/` inside the spec, and its artifact is fine. The layout is legal; what it costs is a later
call. Refusing would condemn working modules to catch a mistake that only matters if you publish.

**Status (2026-09-25): resolved —** `compile_module` appends a `layout_note` when `output_dir` is the spec directory or inside it (`tools/authoring.py`, the `out == source or source in out.parents` branch), naming the `ambiguous_spec_layout` refusal it leads to and telling the author to move the output beside the spec. A warning by design, as argued above. `F62` is the same mechanism and retires with it.

## F75 — one refusal, one reason, ten copies

**Found:** 2026-08-31 · **Severity:** low · **Status:** fixed here, 0.26.0.

A single `literature_search` emitted the same ninety-word DOI-refusal paragraph once per result — ten
copies — which is the repeated-warning shape `CLAUDE.md` §5 names outright: *aggregate repeated
warnings by reason, with a count, never one per row.* It was the run's loudest complaint about output
volume, in a report that had eleven other things to complain about.

The reason is now written once, with the count. Every row keeps its machine-readable
`refusal="redundancy_bearing"` token, so a caller filtering on it loses nothing — the prose was the
only duplicated part, and the prose is the expensive part.

**Status (2026-09-25): resolved —** `discovery._DOI_REFUSAL` is written once, on the first withheld row with the count (`"… ({n} DOIs withheld in this result.)"`), and every later row carries `_DOI_REFUSAL_REPEAT`; each keeps `refusal="redundancy_bearing"`.

## F74 — the same argument, accepted by two of our tools and refused by the third

**Found:** 2026-08-31 · **Severity:** medium · **Status:** fixed here, 0.26.0.

`declared_use` takes `non_commercial`; the enricher's CLI flag is written `non-commercial`. So an
author who has just read a `--use` line types the hyphen. `enrich_facts` and `refresh_sidecar` folded
it; `registry_check` passed it straight through and the server answered 422 without naming the hyphen
or the accepted spellings.

**Two-and-a-half rules, not two.** `passes.py` also carried its own hardcoded
`("unstated", "non_commercial", "commercial")` tuple — the hardcoded-vocabulary defect §2 forbids,
sitting next to a correct call that read format's `VALID_DECLARED_USE`. One helper in `_shared` now,
reading the format's own vocabulary, with all three call sites through it and a test that exercises
the entry points rather than the helper: the defect was never in the fold, it was in a call site that
did not use one.

**Status (2026-09-25): resolved —** `tools/_shared.normalize_declared_use` reads format's `VALID_DECLARED_USE` and folds the hyphen, and every entry point goes through it: `tools/checks.py` (two sites), `tools/registry.py` (`registry_check`), `tools/passes.py` and `tools/refresh.py`.

## F71b — `record_override`'s returned note described a mode the call had not used

**Found:** 2026-08-31 · **Severity:** medium · **Status:** fixed here, 0.26.0.

`F71` split the persisted log line on `source_value` — *outranks* with one, *authored* without — and
left the returned `note` unconditional. So a call recording a judged cell got back *"the cross-check
still reports this mismatch … a recorded outrank is downgraded, never passed"*, when there was no
source, no mismatch and nothing to downgrade. The note is the one field a caller reads to learn what
just happened.

**Kept under `F71`'s number with a suffix on purpose**: it is the same defect, one field over, and
numbering it separately would hide that fixing half a surface is how this happened. The test asserts
both branches and was run against the old code and watched to fail.

**Status (2026-09-25): resolved —** `record_override`'s returned `note` branches the same way as `move_line` (`tools/provenance.py`, the `note=(…)` block with the `F71b` comment): table-scope, outranking (with `source_value`) and authored (without) each get their own sentence.

## F71c — `OverrideRecord.authored_value` promised what the read path cannot deliver

**Found:** 2026-08-31 · **Severity:** low · **Status:** documented here, 0.26.0; not fixable in code.

`review_queue` reports `authored_value: ""` on every entry, always. Upstream's `ProvenanceItem` has no
slot for it, so our field, value, source and timestamp are packed into a `[jmc field=… value_sha256=…]`
suffix inside the free-text rationale and only the digest survives. The code says so in a comment —
`# not stored; the digest is what binds` — while the field's own description said *"What the module
says, at the moment of the record."*

**The description was the defect, not the design.** The digest is the right binding and
`current_value` / `still_bound` answer the question a reader actually has. The field now says it is
set on write and empty on read-back, and points at the two that work. A gap named in a comment and
denied in a description is the shape §7 exists to catch.

**Status (2026-09-25): resolved —** `OverrideRecord.authored_value`'s description (`overrides.py`) now says it is set on write and empty on read-back, explains that upstream's `ProvenanceItem` has no slot for it, and points at `current_value` / `still_bound`.

## F73 — a paper's published coordinates are GRCh37 and nothing warns you; two independent runs caught it, and neither was told to look

**Found:** 2026-08-31, both centenarian benchmark runs, independently · **Severity:** high ·
**Status:** open. The behaviour is correct at every layer; the gap is that nothing *says* so in time.

Both runs authoring from PMID 41057961 discovered the paper publishes **GRCh37/hg19** coordinates
while the module declares **GRCh38**, and both reached the same repair: author `rsid` only, never
paste the paper's `chrom`/`start`/`ref`/`alts`.

**Verified here, not taken on trust** (live Ensembl, both assemblies):

| rsID | GRCh37 | GRCh38 | delta |
|---|---|---|---|
| `rs61849494` | `chr10:51613269 G/A` | `chr10:45982565 C/T` | **5.6 Mb, and strand-flipped** |
| `rs11228733` | `chr11:56468368 C/T` | `chr11:56700892 C/T` | 232 kb |

**Why this is worse than an ordinary mistake.** A pasted GRCh37 coordinate is a *well-formed* row.
`lint_rows` passes it, `validate_module` passes it, and the compile is green — because
`compiler.resolution._verify` compares an authored coordinate against the resolver's, and an author
who pastes both a GRCh37 `chrom/start` **and** the matching GRCh37 `ref` has written a
self-consistent pair. The module then annotates nothing, or worse, annotates the wrong locus. `F73`
is the coordinate half of the same shape as the `provenance_quote` title problem: a check that
passes over a value nobody could have got wrong in the way the check tests for.

**One run put the rule in its own words**, which is the phrasing worth keeping: *"author rsid-only
rows; never paste the paper's chrom/start/ref/alt"*. The other reached it from the methods section
and cross-checked one variant. Two independent arrivals at the same repair, from the same paper, with
nothing in the prompt pointing either of them at it.

**They also agreed on a second consequence.** The paper's supplementary carries **47 variants with no
rsID**, which are unusable without a liftover this plugin does not do. Both excluded them and said so
rather than pasting the GRCh37 positions. That is the right call and it is a real capability gap: a
module cannot carry a position-only variant from a GRCh37 source at all.

**What the skills say today, and why it was not enough.** `module-enrich` covers the off-by-one
signature and the *recovery* of an rsID from an old-assembly coordinate — the repair after the fact.
`module-curate` warns about the coordinate mistake no offline gate catches. Neither says *check the
source's assembly before you author a coordinate at all*, which is the moment the decision is made.
Both runs got there by reading the paper's methods, not by being told.

**Measured properly the next day, and the picture is sharper than the first report.** Probed with a
minimal spec pasting `rs61849494`'s GRCh37 coordinate onto a GRCh38 module: `validate_spec` passes
(correctly — it is offline); **`enrich(mode="strict")` REFUSES**, raising `EnrichmentError` and
leaving the module untouched, with a diagnosis that names the repair outright; `best_effort` reports
all three lines then writes the wrong coordinate into `resolution.csv`; and
**`compile_module(strict=True)` then succeeds silently** over that file. So the enricher's strict flag
already does the right thing, and the hole is that the diagnosis is discarded before the compiler sees
it. Filed as `S78`. Our own default is `best_effort`, which is the path that meets this.

**The ask filed is broader than the coordinate**, on the owner's framing: *a `compile --strict` over a
`resolution.csv` produced by a `best_effort` enrichment should be blocked.* The two strict flags
promise different things — the enricher's means every row was checked against the reference, the
compiler's means the artifact is reproducible — and a module that ran `best_effort` then compiled
`--strict` collects the second stamp without the first having been earned, with nothing in the
artifact recording which happened. That makes the mode a property of the **sidecar** rather than of
the run: `resolution.csv` should carry the mode that wrote it. Refusal rather than a warning, because
the softer option has already failed once here — upstream's diagnosis is excellent and a green
artifact still came out the end, since a report nobody must read is not a gate. Migration cost is
real and stated in the item: an existing sidecar carries no stamp, so absent must read as *unknown*
rather than as `best_effort`, or the rule retroactively blocks recompiling published modules — `None`
is not `False`, at the artifact level.

**Surface it, and the fix is prose plus possibly a check.**

- **The prose fix, which is ours and cheap:** `module-curate` and `module-start` should say that a
  source's genome build is a triage question, and that the safe authoring default from any paper is
  **rsID-only** — let resolution supply the coordinate, so the compiler's rsid-vs-coordinate check has
  something independent to compare. That is the rule both runs invented.
- **A check is harder than it looks and may be upstream's.** "Does this authored coordinate match the
  declared build" is exactly what resolution already answers — but only for rows that carry an rsID.
  A position-only row from a GRCh37 source has nothing to disagree with. That may be worth an `S`
  once we can state the ask precisely; not filed yet, because we have not established what upstream
  could check that it does not already.

**Status (2026-09-25): resolved —** both halves the entry asked for are done. The prose is `skills/module-start/GUIDE.md` step 0: ask what build the source is on, default to `rsid` only, and exclude variants that have no rsID. The check is upstream `S78` → `RM143`, in installed compiler 0.7.1: `verification_findings_recorded` makes strict validate and compile refuse over a coordinate the enricher found to be on the wrong build. Carrying a position-only GRCh37 variant still needs a liftover nothing here does. The skill states that limit and nothing plans to build it.

## F72 — a corpus-sized `enrich` is indistinguishable from a hang, and the fix is upstream's but not ours to wait for

**Found:** 2026-08-31 · **Severity:** medium · **Status:** worked around here, with a dismantle note.
Upstream's real fix is `S66` ask 4, accepted and shipping in **0.7** (`RM128`).

A 263-rsID module ran **20+ minutes** inside `enrich_module` writing nothing. `enrich()` persists
`resolution.csv` only at the end, so silence is the expected appearance of work — and an operator
watching it cannot tell that from a dead process. The run that left the short sidecar in `F70` died
during one of these silences — though the sidecar itself turned out to be a completed write, so the
ambiguity is what made the death invisible, not what shortened the file.

**Upstream already owns this and already answered it.** `S66` ask 4 is the progress callback; it is
accepted, minor-legal, and lands in 0.7 with the transaction and the `flock`. Verified against the
**installed** package rather than the changelog: `inspect.signature(enrich)` has no `progress`
parameter and `just_dna_format.layout` has neither `atomic_writer` nor `atomic_write_text` at 0.6.6.

**So we hold a workaround, and the owner's call is the reason:** 0.7 is being built and is not
expected soon, so waiting means every long run stays ambiguous until it lands.

**What the workaround is careful about.** It reports **elapsed seconds, never a fraction**. We cannot
know the denominator — upstream batches inside `resolver.py` rather than looping per subject, which
is precisely why *they* have not settled what the callback counts — and a percentage of ours would be
a fabricated measurement of another layer's work. A heartbeat answers the question actually being
asked, which is *alive or dead*, and answers nothing it cannot.

**TO DISMANTLE AT 0.7**, and the marker is in the code beside the task group: delete `_heartbeat`,
`_HEARTBEAT_SECONDS` and the task group, pass `progress=` into `enrich()`, report real
`(done, total)`, and delete
`test_a_long_enrich_reports_it_is_alive_without_inventing_a_fraction`. The subject count then comes
from upstream instead of being unknown, which is the whole reason to stop doing it ourselves.

**Status (2026-09-25): resolved —** the upstream half is installed (enricher 0.7.2: `enrich(…, progress=…)`, `RM128`), and `enrich_module` passes a `progress` callback and reports real `(done, total)` (`tools/passes.py`, `_note_progress`, commit `160ee5a`). The heartbeat was kept on purpose, because the callback is silent while the resolver batches. It now says elapsed time only before the first subject completes. Left for cleanup: `_ENRICH_TAKES_PROGRESS` / `_progress_kwarg` and the workaround test's docstring still treat pre-0.7 as possible, and the floor is 0.7.

## F70 — a completed `enrich` can leave a `resolution.csv` covering fewer subjects than the module authored, and nothing in the file says so

**Found:** 2026-08-31, in the benchmark round · **Severity:** medium ·
**Status:** filed upstream as format-tree `S76`, withdrawn there as a duplicate of `S66`, and the
withdrawal's arithmetic was **wrong in the reporter's favour** — corrected upstream 2026-08-31 under
the same entry. The reading that closes it is upstream's `RM141`, which is **in the 0.7.0 tree and not
installable**: 0.7.0 is bumped and untagged, and `uv sync` still gives 0.6.6.

**The heading and the mechanism both changed. What was reported first, and why it was wrong.** The
original write-up said an *interrupted* `enrich` left a *partial* file, that merge-not-clobber made
re-running entrench it, and that the correct recovery was to delete the sidecar or `refresh_sidecar`
first. Two of those three are false, and the preserved artifact is what says so.

**Proven, from the file** (`evidence-S76-partial-resolution/resolution.partial.csv`, hash-verified):
203 rows over **201 distinct rsIDs**, against **263** authored in that run's `variants.csv`. The rows
are sorted by rsid end to end and the last line terminates with a clean CRLF, and the 62 absent rsIDs
scatter across the whole alphabetical range of the authored set rather than falling off the tail. That
is a **complete write of an incomplete resolution set**, not a truncated file.

**Why the enricher produces one, by design.** `_write_resolution_csv` runs once, at the end. A subject
whose live request could not be *made* joins `unreachable_rsids` and is written as **no row at all** —
deliberately, because `status="not_found"` would state that a source was asked and said no, which is a
negative nobody established. So an ordinary `best_effort` run over a source that stops answering
produces exactly this file, with no interruption anywhere.

**Re-running is the correct recovery, and the original advice to delete first was wrong.** In the
installed 0.6.6, `need_pos` and `need_rsid` skip only the subjects an existing row already covers
(`enrich.py`, the partition below the merge). The 62 missing subjects are not in `existing`, have
nothing to merge onto, and go to the resolver like any other. Upstream measured the same on their tree
and on `v0.6.6` from its own tag. **Do not delete a sidecar to recover from this** — that is the
destructive move `refresh_sidecar` exists to make safe, and here it buys nothing.

**What survives, and it is the whole finding.** Nothing in the file, its header or any sibling records
that it covers 201 of 263. A reader opening the directory has to count distinct authored rsIDs and diff
the two sets. The `verification.json` half also survives for 0.6.6: it was written before the run ended
and attests bytes a completed enrich would change, and that half at least announces itself through the
stale-verification warning. Upstream reports the two are inside one commit block in 0.7.

**Where the fix actually comes from, which the first write-up got wrong too.** This is not `S66`'s
family: `RM128`'s transaction and atomic write cannot prevent a file that was never half-written.
`RM141` is what closes it — `validate --strict` refuses a table that cannot place every authored
subject and names them, `validate` warns per uncovered row — and it is a **reading computed from the
spec beside the table**, not a marker in it. Upstream refuses a durable partial marker on the grounds
that it is a fact about a *run* living in a table of facts about *variants*, and that a killed process
writes no marker anyway. Both arguments hold.

**Ours, until 0.7 is installable.** Count `resolution.csv`'s distinct subjects against the authored
set before trusting anything downstream — which is what `enrich_module`'s own refusal text already
tells a caller to do. A detector of ours would belong beside `audit_module`'s decision list, three-valued,
with `unknown` where the authored subject set cannot be determined; it is **not worth building**, because
upstream's own `validate` answers it in the command our loop already runs first.

**Status (2026-09-25): resolved —** upstream `RM141` shipped in 0.7.0 and is installed (compiler 0.7.1). Probed on a copy of `assets/longevity_2026` with `resolution.csv` cut to two rows: `validate_spec` warns `rsid_unresolved: 11` and strict refuses with `strict compile: 17 variant(s) have unresolved genomic positions` and names them. A short sidecar is now caught by the command the loop already runs.

## F69 — a `p_value` and an `effect_size` on one row are asserted to belong together, and nothing records or checks that they do

**Found:** 2026-08-31, reviewing the two-agent reproducibility benchmark · **Severity:** medium ·
**Status:** filed upstream as format-tree `S75`; nothing to build here until the column exists.

The benchmark's two runs overlapped on exactly one row and disagreed on it: `rs117385980` / PMID
41249831, both writing `effect_size 1.42 / OR / not_significant`, one writing `p_value 0.36` and the
other `0.75`. **Neither was a misreading.** The paper reports two tests of the same association —
Table 3/5's allelic Fisher's exact (`OR 1.4, p 0.36`) and Table 6's univariate logistic
(`OR 1.42, CI 0.18–11.67, p 0.75`) — and each run took one.

Run B's row is internally consistent. **Run A's is not**: Table 6's effect size beside Table 3's
p-value, with its own `conclusion` citing Table 6's CI, so the row names one analysis's estimate and
another's p-value. Run A identified this itself when asked, and the run is frozen with the mispairing
in place and annotated, because repairing it would have destroyed the comparison it is evidence for.

**Everything was green** — strict validate, strict compile, `audit_module`, and `quotes_found`. The
provenance quote is verbatim and correct: it grounds the significance *verdict* and contains no
statistic, so quote verification is structurally blind to this. `audit_module`'s
`effect_size_is_its_own_z` is a different check and does not reach it.

`StudyRow` has `study_design` (*"e.g. meta-analysis, GWAS"*), which describes the **study**; nothing
describes the **analysis**. And `key.columns` is `["variant_key", "pmid"]` on equality, so a paper
reporting several analyses of one variant is representable by exactly one — chosen silently, with no
field recording which. A correct row and a mispaired one are byte-indistinguishable to every consumer.

**Ours to file, not to build, and that is the unusual part.** §11 says an authoring-workflow gap is
ours to build first — this is not one. The missing thing is a **column**, which is schema, which we own
none of. Until `S75` lands there is nowhere to put the fact, and a lint of ours could only compare two
numbers it has no way to attribute. What we can do meanwhile is what the reference module does: carry
one analysis, name the other in the README and `logs/authoring.log`, and say which was chosen.

**Surface it, and why the candidate repairs are wrong.**

- **A lint comparing `p_value` against `effect_size`.** There is nothing to compare. Both can be
  verbatim-correct and still come from different tables; correctness is not a property of either number
  alone. Only provenance separates them, and provenance is exactly what is not recorded.
- **Requiring `study_design` to carry the test.** It would overload a field that already means
  something else, on rows six published modules have already written, and it would still not associate
  the test with a *particular* pair on a multi-analysis paper.
- **A convention in our skills — "always take the regression model".** It picks a winner the source
  does not; here the right answer is the *other* one, because a zero cell makes Fisher's exact the
  appropriate test and the logistic MLE unstable. A rule that would have produced the wrong number on
  the first case it met is not a rule.

**Status (2026-09-25): resolved —** upstream `S75` shipped as `RM140` and is installed: `StudyRow.statistical_test` exists in format 0.7.0 (`__file__` under `.venv/site-packages`), described as which analysis produced the row's `p_value`/`effect_size`. `skills/module-tables/references/studies.md` teaches it. It is not part of the row key, so one `(variant, pmid)` still carries one analysis, but which one is now recorded.

## F68 — nothing on the surface reaches a supplementary table, and the skill taught the empty cell because of it

**Found:** 2026-08-30, reproducing a supplementary table retrieval from a PDF the owner supplied ·
**Severity:** medium · **Status:** the skill half is fixed in this change
(`skills/find-evidence/references/SUPPLEMENTARY.md`, plus the corrected passage in `SKILL.md`); the
tool half is open and deliberately not built.

For a GWAS paper the per-variant numbers a `studies.csv` row asserts are almost never in the article
body. The body says *"263 independent variants across 180 genomic loci"*; the rsIDs, positions,
alleles and p-values are in the supplementary workbook. `fetch_fulltext` returns the JATS body and
nothing else, and **no tool on the surface lists, fetches or reads a supplementary file.**

**The cost is not the missing tool. It is what the skill concluded from it.**
`skills/find-evidence/SKILL.md` said, of the exact case it names:

> `fetch_fulltext` returns the JATS body and no supplementary file, so for those rows there is
> nothing in reach to quote — and the honest cell is empty.

That is `F42`'s shape one layer up: a surface limit written up as a fact about the world, teaching an
author to record *nothing available* for something that is available. Measured against its own
example — PMID `29500382`, `10.1038/s41467-018-03242-8`, the 65 `aggression_anger` rows — the
supplementary is **two HTTP requests from the DOI**, on an open host, no authentication, CC-BY, and
its *Supplementary Data 2* carries 504 lead-SNP rsIDs of which **42 of the 65 are present**, with the
per-item association p-values those rows assert. The rows did not get the honest empty cell either:
all 65 shipped carrying the article title (`F42` / upstream `S54`).

**What was measured, on four real articles.** The ladder is DOI → Europe PMC record → `fullTextXML`
inventory → publisher pattern, and the negative results are the load-bearing half:

- `link.springer.com` is behind a JavaScript bot challenge — a `curl` of the resolved DOI returns
  3 KB titled *Client Challenge* under HTTP 200. Scraping the article page finds no links and looks
  like an article with no supplementary material.
- Europe PMC reported `hasSuppl: N`, `inEPMC: N`, `isOpenAccess: N` for `10.1007/s11357-025-02044-3`,
  which is CC-BY and has two openly downloadable ESM files. The flag describes their holdings, not the
  article. Crossref carries no `relation` for the ESM and Unpaywall points only at the article PDF, so
  **no metadata API in our stack exposes supplementary files.**
- Europe PMC's `supplementaryFiles` endpoint works and returns one zip of everything including every
  figure, unselectable: **224 MB** on `PMC12506250` to reach a 14 KB table.
- Extensions are not guessable — `MOESM1` was `.txt` on one article and `.pdf` on another, and
  `MOESM3` was a peer-review PDF rather than data. A 403 across the extensions tried means *unknown*,
  not *absent*, which is the three-valued rule at the corpus level.

**A second counter reads wrong, and this one is ours.** `enrich_literature_pass` searches the Europe
PMC body, so a quote lifted from a supplementary workbook scores `quotes_found: 0` — indistinguishable
from *read and not found*, which the skill teaches "says something". A correct supplementary quote
therefore reports as a suspect one. The skill now names the fifth state and tells the author to record
the source file, because nothing on the surface can.

**Surface it, do not build it yet — and why each candidate repair is wrong today.**

- **A `fetch_supplementary` tool.** The obvious shape, and the reason to wait is that rung 3 is
  publisher-specific: we measured the Springer Nature family only (`10.1007`, `10.1186`, `10.1038`).
  A tool that silently covers one family and returns nothing for Elsevier or Oxford reproduces exactly
  the defect above — a surface limit an author reads as an absence — unless it distinguishes *no
  pattern for this publisher* from *no supplementary material*, which is a three-valued return the
  design has not been through yet.
- **Wrapping Europe PMC's `supplementaryFiles`.** One call, no pattern table, and it is the 224 MB
  route. It also answers nothing for the article that prompted this, which is not in PMC at all — the
  common case for a paper published in the last few months, which is exactly when a module is being
  written about it.
- **Teaching the ladder in prose only, which is what shipped here.** Honest and immediately useful,
  and it costs a network call the `ServiceGate` never sees: §2 says every outbound request goes
  through `net.py` so pacing and the shared NCBI budget cannot drift, and a taught `curl` is outside
  it. The two hosts involved (`static-content.springer.com`, EBI) are not NCBI and are not metered
  against that budget, so the ceiling is not breached today — but this is the argument that makes the
  tool the right end state rather than an optional convenience.
- **Parsing the ESM into rows for the author.** Out of scope and the wrong layer — which sheet answers
  a row's claim is a judgement about that row, the same reason `fetch_fulltext` does not return a
  best-matching passage.

  > **Overturned 2026-09-01, by measurement, and the error is worth naming.** This bullet bundled two
  > different acts under one refusal. *Choosing which sheet answers a row's claim* is a judgement and
  > is still refused — `describe_supplementary` returns no rows and `read_supplementary` picks no sheet.
  > *Handing back the cells of a sheet the author named* is not a judgement; it is decoding a zip
  > container, and the layer argument never applied to it. Four independent authoring runs — 4 of 4 —
  > then hand-wrote an xlsx parser to get past the gap, two with a column-alignment bug that puts a
  > BETA in the chromosome column, one calling it 40% of its run. `read_supplementary` ships in 0.29.0
  > with `openpyxl` as a hard dependency. **The general lesson: a refusal that names a judgement should
  > be checked against what it actually blocks** — this one blocked the mechanical half for a month and
  > sent every author to write the same buggy parser.

**Not filed upstream, and nothing is owed.** This is authoring workflow, which is ours to build
(§11); the schema and the checks are unchanged. `S54` was the obvious place for a corroboration — its
evidence was that a rule against machine-located quotes produced 3668 titles, and the 42-of-65 number
says those rows had a real passage in reach the whole time — but **`S54` is answered and has moved to
`CONSUMER_SUGGESTIONS_HISTORY.md`**, and an answered entry is a closed record rather than an inbox.
The number is recorded here instead. Checked 2026-08-30, so nobody re-investigates whether it was
filed.

**Status (2026-09-25): resolved —** the tool half is built. `list_supplementary`, `fetch_supplementary`, `describe_supplementary` and `read_supplementary` are in `tools/research.py`, and `read_supplementary` shipped in 0.29.0 with `openpyxl` as a hard dependency (see the overturn note above). They return the cells of a sheet the author names and never pick one, which keeps choosing a sheet as a judgement. One thing remains and belongs to upstream: `LiteratureRow.quote_source` records only `fulltext|abstract`, so the pass still cannot say a quote was checked against a supplementary file.

## F61 — `review_queue` reports nothing to review while holding the evidence

**Found:** 2026-08-21, run 1 · **Severity:** high · **Status:** **fixed 2026-08-24**, and the
cause was not the one this entry assumed.

`review_queue` is introduced as the priority list for a review pass — *"these are the rows
to start with … the highest-value judgements in the module and the easiest to forget."*
Run 1 recorded six overrides through `record_override`, including a ten-row correction to
a fabricated `effect_size`, and every one was written to `provenance.json` and
`logs/authoring.log`. The tool then returned `{"total": 0, "entries": []}` on both modules,
with the records shunted into an `other_provenance` bucket of flattened strings.

This entry read the symptom correctly and the cause wrongly, and both halves are worth
keeping. The reading it proposed — that the queue can only decide `clin_sig` offline, so
everything else should surface as `unknown` rather than as silence — describes behaviour the
tool **already had**: `review_queue` emits an entry per record whatever the field, and
`unknown` is one of its three documented states. `RM26` inherited the misreading and proposed
widening a thing that was not narrow.

**The actual defect was a codec that disagreed with itself.** `record_override` appends a
marker to `rationale`; the reader's pattern encoded `source=` as `[A-Za-z0-9_.-]+` and the
writer enforced nothing, so a source named `GWAS Catalog` — or `ClinVar 2024-06`, or
`gnomAD v4.1 (non-neuro)` — was written and then read back as **somebody else's provenance**.
Hence `total: 0` beside a bucket of flattened strings: not a question that could not be put,
but a record that could not be recognised as ours. Fixed 2026-08-24, and the recovery is **measured
on that run's own files** rather than asserted: the six records still sitting in
`modules_dogfooding/work/*/provenance.json` parse **0 of 6 under the old pattern and 6 of 6 under the
new one**. Every one of them names its source as something like *"module's own prior authored value
(big_five_personality_snps@2.1.0 as published)"* — which is a good source name and an impossible
`[A-Za-z0-9_.-]+`.

**What generalises: a round trip that is only ever tested against the values the test author
chose is not tested.** Every existing test used `source_name="clinvar"`, which the pattern
accepted. Ask of a green round-trip what §6 asks of a green fixture — could this have
failed? Four of the five source names in the new parametrization would have failed before
the fix, and every one of them is a string somebody would actually type.

**Status (2026-09-25): resolved —** the marker codec reads `source=(?P<source>.+?)` (`overrides.py`, the pattern under the comment dated 2026-08-24), so a source name with spaces or parentheses round-trips; the parametrized round-trip test covers the real names that failed.

## F62 — `compile_module` accepts an output directory that makes the spec unpublishable

**Found:** 2026-08-21, run 1 · **Severity:** medium · **Status:** open.

`out/` inside the spec directory is the obvious choice. `compile_module` accepts it and
copies `README.md` into it, and the **publish** then fails two steps later:

```
HTTP 422 ambiguous_spec_layout
  "`README.md` arrives from more than one path (`README.md`, `out/README.md`);
   send one copy, since only the author knows which is current"
```

The error is excellent — it names both paths and refuses to guess — but it lands at the
one operation with real consequences, and nothing upstream of it warns. Either
`compile_module` should refuse an `output_dir` inside `spec_dir`, or the copy should
exclude authored files.

**Status (2026-09-25): resolved —** closed by the `F76` fix in 0.26.0: `compile_module` now warns at the call that causes it when `output_dir` is inside `spec_dir` (`tools/authoring.py`, `layout_note`), naming the later `ambiguous_spec_layout` 422. It warns rather than refuses because working modules use that layout, which is the reasoning recorded under `F76`.

## F63 — an aborted `enrich_module` keeps running and overwrites the spec directory afterwards

**Found:** 2026-08-21, run 1 · **Severity:** high, data integrity ·
**Status:** mitigated 2026-08-22; the upstream half is format-tree `S66`, tracked as `F63`
in [just-dna-format-pending-fixes.md](just-dna-format-pending-fixes.md).

The mechanism, localized by reading both trees rather than by reproducing the timeout.
`enrich_module` dispatches through `anyio.to_thread.run_sync` with the default
`abandon_on_cancel=False`, and a worker thread cannot be interrupted at all — so a
client-side abort leaves the work running, unaware and still holding its write. The
enricher reads `resolution.csv` at the start of the run and rewrites it in one truncating,
non-atomic write at the very end, with no lock anywhere in either tree, so the
read-modify-write window is the whole run and two concurrent enrichments are
last-writer-wins.

What that produced: a run aborted client-side at 1800s; the published 330-row
`resolution.csv` restored by hand; a second `enrich_module` returning `resolved: 330,
sources: ["cache"]` correctly and instantly; and then the first call reaching its write and
leaving **162 distinct rsIDs**, plus a rewritten `verification.json`. Subjects that never
resolved contribute no row at all rather than an unresolved one, which is why the file
shrank rather than degrading visibly. The module validated, closed and compiled green.

**Partly fixed 2026-08-22.** A directory with an enrichment in flight is claimed, and a
second enrichment of it raises with what is running and when it began rather than
succeeding into a file about to be overwritten. The claim releases in `finally`, which
covers exactly the window the abandoned write can land in, because `run_sync` defaults to
`abandon_on_cancel=False`. The docstring also carries the reading guard — count
`resolution.csv` against the authored subject count after any timeout.

**What stays open.** The claim is in-process: it cannot see an enrichment started by a
different server process, and there is no lockfile in this tree or upstream's. And
`enrich_module` still destroys `resolution.csv` with no capture, while the sibling
`refresh_sidecar` has exactly the pattern it needs — copy out, read the copy back, hash it,
only then let anything destroy the original. The durable repairs are upstream's: a
tmp+rename write, incremental persistence so an interrupted run keeps what it resolved, and
an advisory lock over the read-modify-write window, which is the whole run.

**Status (2026-09-25): resolved —** the upstream half (`S66` → `RM128`) shipped in 0.7.0 and is installed in enricher 0.7.2 (`just_dna_enricher/transaction.py`: `spec_lock` advisory `flock`, `ResolutionJournal` staging, `atomic_writer`, with `__file__` under `.venv/site-packages`). An interrupted run keeps its staged answers, the table is renamed into place, and a second concurrent run refuses. Those are the three things listed above as upstream's. Our in-process claim stays and is harmless.

## F18 — "a green pre-flight should mean a green compile" is false before `resolution.csv` exists

**Found:** 2026-08-11, authoring `assets/fto_bmi` · **Severity:** medium · **Status:** open

`skills/create-module/SKILL.md` §6 says:

> `validate_module` refuses everything `compile_module` refuses that does not need resolved rows, so
> **a green pre-flight should mean a green compile**.

The qualifier is correct and the conclusion drawn from it is not. On a freshly authored spec with no
`resolution.csv`:

```
validate_module(strict=True)  →  valid: true,  errors: [],  warnings: [],  info: []
compile_module(strict=True)   →  success: false
    "strict compile: 3 variant(s) have unresolved genomic positions after resolution"
```

Green pre-flight, refused compile — the exact implication the sentence licenses. Not one of the three
finding levels carried anything, so there is no hint in the payload that the most consequential step
has not run.

**The compile gate itself is fine** and is the reason this is medium and not high: it refuses, it names
the count, and its warning names the remedy (*"No resolution.csv and no ensembl_cache injected …
Produce a resolution.csv with just-dna-enricher"*). The defect is that the pre-flight advertises
itself as predictive of that outcome when it cannot be.

**Why it matters more than the wording suggests.** `valid: true, strict: true` with three empty
finding lists is the most reassuring output this surface produces, and the state it is reassuring
about is *a module that cannot match any genome*. The skill's own done-checklist carries "every weight
row has a coordinate" as a **manual** checkbox, which concedes that nothing checks it — so the one
condition the author must remember is the one the tool is silent on. It compounds with `F19`: an author
who cannot reach `enrich_module` sees a green strict validate and no reason to doubt it.

**Candidate fix**, cheapest first: have `validate_module` emit an `info` (or `warning` under strict)
when the spec has variant rows and no `resolution.csv` — "resolution has not run; a strict compile will
refuse N row(s)". It needs no network and no resolution, only a file-existence test plus the row count
it already has in `stats`. Then correct the skill sentence to say a green pre-flight predicts a green
compile *once resolution exists*.

**A candidate that is wrong:** having `validate_module` resolve anything itself. It is documented as
writing nothing and touching no network, both worth keeping, and authoring a second resolution path
is how the two sides of a redundancy check end up produced by one process.

**Status (2026-09-25): resolved —** fixed upstream and installed. Measured on compiler 0.7.1 (`__file__` under `.venv/site-packages`): `validate_spec(strict=True)` on `assets/fto_bmi` with `resolution.csv` removed returns `valid=False` with the same `strict compile: 3 variant(s) have unresolved genomic positions` error the compile gives, plus the `resolution_not_injected` warning. A green strict pre-flight no longer precedes a refused compile, so the sentence in `skills/module-compile/GUIDE.md` holds.

## F19 — nothing on the tool surface reports the running server's version, and a stale process is invisible

**Found:** 2026-08-11, blocked mid-probe · **Severity:** medium · **Status:** open, partially
mitigated 2026-08-20

**Partial mitigation (RM13).** Every generated schema answer now carries
`produced_by.format_version` / `produced_by.compiler_version`, and `server.INSTRUCTIONS` names the
same pair instead of a hardcoded `(format 0.5)`. That makes a stale *toolchain* visible without
being asked, which is a strong proxy — a cached plugin build pins its own resolved dependencies. It
is not the whole finding: what is reported is the toolchain, not our own package version, and a
missing tool still reports nothing at all, because a tool that is not registered cannot stamp
anything.

The connected stdio server was missing nine tools the skill lists as **essentials** — `enrich_module`,
`check_identifiers`, `lookup_identifier`, `lookup_open_access`, `fetch_fulltext`,
`authoring_reference`, `module_signature`, `verify_artifact`, `registry_get_module` — which is exactly
the set 0.4.0 moved *into* essentials. The tree registers `enrich_module` in `register_passes`
(`tools/passes.py:297`), the essentials tier, so the code is right and the **process** was old:

```
2669780  Tue Aug 11 17:01:58   uv run --project … just-module-creator stdio
2726281  Tue Aug 11 18:03:54   uv run --project … just-module-creator stdio
HEAD     3a6d20d              2026-08-11 20:30:30 +0300
```

Two of them, both hours older than HEAD, consistent with the known behaviour that `/reload-plugins`
does not re-exec a stdio server and stale ones accumulate.

**The finding is not the staleness — it is that the staleness is undiagnosable from inside the
surface.** No tool reports the server's version, so the symptom presented as *"the plugin does not
have `enrich_module`"*, indistinguishable from *"this tier does not include it"* and from *"the skill
documents a tool that does not exist"*. Diagnosing it took `ps`, `git log` and a grep through
`tools/passes.py` — three moves outside the product, to answer a question the product is the only
authority on.

It is worse for the taught workflow than for an arbitrary missing tool, because `enrich_module` is
step 4 and unreachable means no `resolution.csv`, which `F18` shows a green strict validate will not
mention. The failure chain is: stale process → missing step → silent pre-flight → an author with a
module that compiles under best-effort and matches nothing.

**Candidate fix:** report the version where an agent will see it without asking — appended to
`server.INSTRUCTIONS` at build time from `importlib.metadata.version("just-module-creator")`, which is
already the single source of truth and already read by `tests/test_plugin_manifest.py`. That is
cheaper than a tool and cannot be forgotten, since the instructions are always in context. A
`server_info` tool would also work but has to be *called* to help, and nothing prompts an agent to
call it before the thing it is diagnosing.

**Not a candidate:** having the server detect its own staleness against the working tree. It would
make the server read git state it has no business reading, and it is wrong for anyone who installed
from PyPI, where there is no tree to compare against.

**Status (2026-09-25): resolved —** `server.INSTRUCTIONS` opens with `plugin v{__version__}` beside the format and compiler versions (`server.py`, commit `efc8fa9`, 2026-08-22), read from package metadata, so a stale process shows its own version before the first call. This is the stronger candidate the entry nominated. What it cannot do is stated above and is not a defect: a tool that is not registered stamps nothing, so the reader still has to compare the version.

## F26 — a stale plugin build serves an old tool surface, and no result says which build answered

**Found:** 2026-08-12, authoring a longevity module · **Severity:** high · **Status:** open,
partially mitigated 2026-08-20

**Partial mitigation (RM13).** The stronger candidate below shipped: `server.INSTRUCTIONS` now names
the running `just-dna-format` and `just-dna-compiler`, and the weaker one shipped too — every
generated schema answer carries the same pair, `authoring_reference` included. The first symptom in
the table below would now be visible in the answer itself. **The second and third would not**: a
tool that is absent stamps nothing, and a warning that fires from old code carries no version. So
the "stale build looks like a regression" trap is narrowed to the tool *roster*, not closed.

**Confirmed 2026-08-12 by `/reload-plugins`.** All three symptoms below cleared at once on 0.7.0:
`sources.csv` moved from `sidecars` into `tables` with `SourceRow` and `(source, layer)`,
`check_identifiers` returned `gene_locus_conflicts: []` **and** `gene_locus_check_skipped: null`
explicitly, and the `S23` orphan warning stopped firing. The `artifact_digest` was identical before
and after, so nothing built on the stale surface was wrong — only everything concluded *about* the
surface was.

`/plugin` reported *"Updated just-dna Module Creator. Run `/reload-plugins` to apply."* The reload
did not happen, so **every tool call in that session was answered by the 0.2.0 build** while the
repo, the skill and `docs/` were all 0.7.0. Nothing in any tool result said so, and the mismatch is
invisible: the tools are all still there, they all still answer, and the answers are internally
consistent — with a surface that shipped months ago.

**Four conclusions were drawn and had to be retracted.** Each looked like a defect in 0.7.0:

| Observed | Actually |
|---|---|
| `describe_table("sources.csv")` / `get_template(…)` reject it, `list_tables` files it under `sidecars` | exactly `F20`, closed in 0.5.4. 0.2.0's sidecar literal still contains `sources.csv` and its `_SUBJECTS` does not |
| `check_identifiers` omits `gene_locus_conflicts` / `gene_locus_check_skipped` | 0.2.0's `models.py` contains **zero** `gene_locus` references — the fields do not exist there. Read as "empty, therefore clean", which is the exact inversion the fields exist to prevent |
| the `S23` literature exemption never fires | 0.2.0 pins `just-dna-compiler>=0.5.3`; its resolved compiler predates the exemption |
| the skill's advice was wrong on all three | the skill was right; the server was old |

**Third instance, 2026-08-20, and the window was twenty minutes.** A dogfooding session loaded
`fetch_fulltext`'s schema and got the docstring from *before* `211dac5`, which had reversed it
twenty minutes earlier in the same tree. Nothing said so; the description simply read as the current
contract, and it said the opposite of the policy the session was working under. The narrower
symptom this time is that the surface goes stale **against a commit made in the same session by
another agent**, so "reload after installing" is not the whole discipline — a long-running server is
stale against every edit made while it runs, and only the two version strings `RM13` added would
show it, neither of which moves on a docstring change.

**Second instance, 2026-08-12, and it is not the same one.** A later session authoring
`assets/longevity_2026` found `registry_check`, `registry_validate`, `registry_health` and
`registry_is_published` **absent from the tool surface** while `pyproject.toml`, the manifest and
`skills/create-module/SKILL.md` were all 0.8.0 — and `git log -S "async def registry_check"` puts all
four in `2e77c4e`, the 0.8.0 commit itself. The stale surface also still emitted the pre-`F28` preprint
warning. So this is not "the reload never happened once": a build that had already been reloaded went
stale again at the next version bump, and the symptom moved from *wrong answers about tables* to
*four tools the skill teaches simply not being there*. That is the failure mode §5 of `CLAUDE.md`
names — a surface that teaches a step it cannot run — arriving by staleness rather than by tiering,
where no test can catch it. **The tell that cost the least time was reading `git log -S` for the
missing symbol**, which separates "not built yet" from "built, not running" in one command; nothing in
any tool result does.

Three of those were written into `SKILL.md` as corrections before the cause was found, which would
have enshrined 0.2.0's bugs as 0.7.0's documented behaviour — including restating `SourceRow`'s
columns in the skill, **the exact fix `F20` explicitly rejected**. Reverted.

**The trap is that a stale build is indistinguishable from a regression**, and the natural response
to an apparent regression is to document it. A version skew that presents as a defect will therefore
tend to get written down as one. The give-away was cheap and was found late: our own source already
had the fix, so the code and the running behaviour disagreed — but that check only happens if you
think to make it.

**Candidate fix:** report the build on something every session already reads. `server.INSTRUCTIONS`
is the natural home — it is in front of an agent before the first call, costs nothing, and a version
line there would have ended this in seconds. A `version` field on `authoring_reference()` is the
weaker second choice, since nothing forces an agent to call it.

**A candidate that is wrong:** having tools detect their own staleness by comparing against the
checkout. There is no reliable link from a running server back to "the" repo — the cached copy *is*
a legitimate install — and a wrong answer here is worse than none. Report the build, and let the
reader compare.

**Not an upstream note.** Every symptom is our build being old; the format tree is not involved.

**Status (2026-09-25): resolved —** same fix as `F19`: `server.INSTRUCTIONS` names the plugin version (`efc8fa9`), the candidate this entry called the natural home. The residual is the one the entry already names: a docstring edit made while a server runs moves no version string. The venv-swap variant of a stale server is tracked separately as `F107`.

## F30 — we read PubMed's `pmcid` display string instead of its `pmc` identifier

**Found:** 2026-08-12, authoring `assets/longevity_2026` · **Severity:** high · **Status:** open

`literature_search` returns PMCIDs that are not PMCIDs:

```json
{"pmid": "41427385", "pmcid": "pmc-id: PMC12713140;"}
```

`esummary` publishes the same id twice under two `idtype`s, and only one of them is an identifier:

```
'pmc'   -> 'PMC12713140'
'pmcid' -> 'pmc-id: PMC12713140;'
```

`discovery.parse_pubmed_summaries` does `pmcid=ids.get("pmcid")`, so it takes the display string. Every
PubMed-sourced result in a mixed search carries the mangled form while every Europe PMC-sourced result
in the *same response* carries a clean `PMC12155586`, so the field's shape depends on which service
answered — and an agent reading down a result list has no reason to expect that.

**The cost is that the value cannot be passed on.** `fetch_fulltext(pmcid=…)` wants a real PMCID.
Getting one out of our own search result means noticing the prefix and stripping it by eye, which is
what happened here — and only because the paper mattered enough to chase. The fix is `ids.get("pmc")`,
with the `pmcid` key kept as a fallback that strips `pmc-id:` and `;` rather than trusted.

**The generalisable point: two keys differing by four characters, one of which is a label.** Nothing
downstream type-checks a PMCID, so a display string travels as far as the first thing that dereferences
it, and that thing is usually a network call that comes back empty rather than an error.

**Status (2026-09-25): resolved —** fixed with `F78` in 0.26.0. `discovery.parse_pubmed_summaries` now returns `pmcid=pmcid_token(ids.get("pmcid"))`, which strips the `pmc-id:` label and trailing `;` and returns `None` for a string with no accession, so every service in a mixed search yields the bare `PMC…` form. The retrieval half (`F31`) is still open.

## F32 — `validate_module`'s warnings are a silent subset of the compile's, including one that needs no resolution

**Found:** 2026-08-12, authoring `assets/longevity_2026` · **Severity:** medium · **Status:** open

Same spec, same `strict=True`, `resolution.csv` present for both:

| | warnings |
|---|---|
| `validate_module` | 2 — both the VRS coverage pair |
| `compile_module` | 5 — those two, two locus expansions, **and the licence pair** |

The licence one is the problem:

> *module declares license 'CC0-1.0' but annotation-layer sources report ['public-domain']. Not
> adjudicated here — a compatible pair is legitimate, an incompatible one is a real problem, and only a
> human can tell which.*

It compares `module_spec.yaml` against `sources.csv`. It reads no resolved row and could run on a spec
with no `resolution.csv` at all, yet it is reachable only by compiling.

**`F18` is not this.** That one is about a pre-flight run *before* resolution exists. Here resolution
existed and the pre-flight still withheld a check that does not depend on it.

**Why it matters more than the count suggests.** The message says only a human can adjudicate — it is
addressed to the author, and it is the one warning in the set that asks for a *decision* rather than
reporting a fact about coverage. The documented contract is about refusals, so nothing is technically
broken; but the skill also says to read the warnings on a green run, and an author who pre-flights,
sees two warnings about VRS coverage and stops has not been asked the question.

**Candidate fix:** move the licence-pair check into the shared pre-flight both entry points call, and
say in the docstring that `validate_module`'s warnings are the resolution-independent subset — because
if they are going to be a subset, that should be a stated property rather than something discovered by
diffing two outputs.

**Status (2026-09-25): resolved —** the licence-pair check is in the pre-flight in installed compiler 0.7.1: `_validate_spec` calls `_check_declared_license_agrees` on the `SourceRow` table. Probed on a copy of `assets/longevity_2026`: `validate_spec` reports `declared_license_disagrees: 1`. `skills/module-compile/GUIDE.md` states which checks appear only at compile (those that need resolved rows).

## F46 — the licensing obligation is announced only by the one tool in the chain you need not call

**Found:** 2026-08-20, adding the article licence row after quoting a paper · **Severity:** medium ·
**Status:** open

Quoting an article's text into `studies.csv` puts publisher text in the module's **annotation**
layer, which is the layer where `commercial_use=false` actually bites. `licensing.csv` needs a row
carrying **that article's** terms — not the service's, because the terms are per article.

The product says so, once, in the right words: `discovery._licensing_notes` builds a
`SourceLicenseNote` whose text ends *"If you copy a passage from an article into studies.csv, that
is a SECOND row at layer='annotation' carrying the ARTICLE's licence, not this service's — use
lookup_open_access to read it, because those terms are per-article."*

**It rides on `LiteratureSearchResult` and nothing else.** `lookup_citation`, `lookup_open_access`
and `fetch_fulltext` carry no `licensing` field at all. So:

- the tool that *knows* the article's licence (`lookup_open_access`) says nothing about owing a row;
- the tool that hands you the text you are about to quote (`fetch_fulltext`) says nothing either;
- the only tool that mentions it is `literature_search`, and an author working from a PMID they
  already hold — a remediation, a hand-off, a module somebody else started — never calls it.

**Measured by being that author.** This whole session ran `lookup_citation` → `lookup_open_access` →
`fetch_fulltext`, three tools, six calls, and received not one licensing note. The `sources.csv` row
for the quoted CC-BY article got written because I re-read the skill, not because anything asked.

And a missing `licensing.csv` row is a **warning, not an error**, so the module publishes green.

**The fix is small and the right shape is a question.** Attaching `licensing` to
`OpenAccessResult` is one line of model plus one call to the existing builder — but the note it
would carry is per *service*, and what is owed here is per *article*. `lookup_open_access` is the
one tool that holds the article's own `license` string, so it can say the true thing:
*"you now owe a `licensing.csv` row at `layer=annotation` for `pmid:24489884` carrying `cc-by`"*.
That is more useful than the generic note and it is only available there.

**A candidate that is wrong: writing the row.** `declared_use` is a licence position only the author
can take, and a fabricated licence string is worse than the missing warning. Name the obligation,
name the licence you read, and stop.

**Status (2026-09-25): resolved —** overtaken by a reversal rather than fixed as asked. The row this entry wanted `lookup_open_access` to announce, a `licensing.csv` row at `layer=annotation` for the article, is one upstream `RM46` and our own skills now say must not be written. Per-article terms live on `literature.csv` (`LiteratureRow.license`, `commercial_use`, `share_alike`, `redistribution` in installed format 0.7.0), `discovery._licensing_notes` says so and points at `lookup_open_access` before quoting (`F109`, 2026-09-24), and the installed compiler 0.7.1 warns `quoted_article_license_restrictive` when a quoted PMID's article forbids commercial reuse.

## F51 — `uv run` answers about whichever repo you are standing in, and both report `just-dna-format 0.6.1`

**Found:** 2026-08-20, checking whether an upstream fix had reached us · **Severity:** high ·
**Status:** open

`CLAUDE.md` §8's rule for an upstream fix is *"verify state 2 against the installed package, never
the sibling checkout"*, and it names the exact move: import the symbol and check. That check was run
and it lied, because `uv run` resolves against the project of the **current working directory** and
the command happened to be chained after a `cd` into `../just-dna-format`.

```
cd /data/sources/just-dna-format     && uv run python -c "…'curator' in StudyRow.model_fields"  -> True
uv run python -c "…'curator' in StudyRow.model_fields"  -> False
```

Both print `just-dna-format 0.6.1` from `importlib.metadata`. Both resolve `just_dna_format.__file__`
to a `site-packages` path — a *different* venv, but the path shape is identical and nothing in the
output says which project answered. So the one discriminator the rule relies on is silently
working-directory-scoped, and the version string cannot break the tie because upstream develops in
tree without bumping it.

**It nearly shipped a false status line.** `F43` was seconds from recording `StudyRow.curator` as
available; it is not, and every mitigation resting on its absence would have come out early. The
sibling tree is where a fix appears *first*, so this failure mode is most likely at exactly the moment
it matters most — the hour after upstream answers.

**What actually protects against it, in order of strength.**

1. **Print `__file__` in the same command as the symbol check** and read the venv path, not just the
   symbol. Two lines, no ambiguity, and it is what caught this.
2. **Never chain a symbol check after a `cd`.** Run it as its own command from this repository, or
   use `uv run --project /data/sources/just-module-creator`, which pins the environment regardless of
   cwd. The agent guidelines already say to use absolute paths in git commands for the same reason;
   this is the same trap on a different tool.
3. Do not lean on `importlib.metadata.version` to tell two code states apart. It is right about the
   release and says nothing about an in-tree change, which is the whole of state 2.

**Why this is ours and not a note upstream.** Nothing is wrong with `uv`; the defect is in a
verification recipe of ours that assumes a command means the same thing from any directory. The fix
is the recipe.

**Status (2026-09-25): resolved —** the recipe is fixed where it is read. `CLAUDE.md` §8 now requires `uv run --project /data/sources/just-module-creator` and printing `just_dna_format.__file__` beside the symbol check, and says `hasattr` or the version string alone does not tell the two trees apart. Nothing in code was owed.

## F58 — nothing tells an author how long a `description` should be, and six of seven published cards are paragraphs

**Found:** 2026-08-21, from the owner reading `antonkulaga/cognitive_intelligence`'s catalog card ·
**Severity:** medium · **Status:** mitigated here in `8fb2825` — the norm is homed in
`skills/module-tables/references/module_spec.md` and repeated at `scaffold_module`'s `next_step`. The
upstream half is open as format-tree `S63` and is tracked in `docs/just-dna-format-pending-fixes.md`;
the tool-surface prose change rides into the CHANGELOG at the next bump.

The card's description ran to fourteen rows. The owner's read: *"Although there is no restriction I'd
say 5-15 words length is optimum otherwise it looks bloated."*

There is indeed no restriction, and that is the finding — not that one module overran, but that **no
surface an author touches states a target at all**, so every module that came out long came out long
for the same reason.

**What the published catalog actually looks like.** `registry_search()` against production, all seven
modules, word count of `description`:

```
 79 words  antonkulaga/aggression_anger_snps@2.0.0
 60 words  antonkulaga/cognitive_intelligence@2.0.0     <- the fourteen-row card
 45 words  antonkulaga/bodybuilding@1.0.0
 38 words  antonkulaga/big_five_personality_snps@2.1.0
 36 words  ksuha-dna/placebo_response_claude@1.0.0
 25 words  antonkulaga/risk_impulsivity_snps@2.0.0
  8 words  eric-mods/lactose_tolerance@1.0.1
```

One of seven is inside the band, and it is the outside author's two-variant module. **Measure the
published record, not the sibling checkout** — `../just-dna-format`'s spec for
`cognitive_intelligence` says 33 words where the published version says 60, and the immutable one is
the one a consumer sees.

**The length is the symptom; the repetition is the defect.** Four of the five specs under
`data/output/corrected_modules/` end with the byte-identical sentence *"Curated from the GWAS Catalog
(GRCh38), allele/strand-validated against dbSNP with a gnomAD r4 second witness."* Fifteen words, four
cards, and on a search-results page the description's only job is to tell this module apart from the
ones beside it. A sentence four modules share does the exact opposite of that while spending most of
each card to do it. Methodology already has three homes that persist and are meant for it —
`weighting:`, `authorship:` and `README.md` — and none of them is the card subtitle.

**We had already asserted the norm twice and stated it nowhere.** `tools/registry.py`'s
`registry_amend_readme` docstring says *"`description` is one sentence and cannot carry that"*, and
`skills/module-tables/references/readme.md` says *"because `display.description` is one sentence"*.
Both use the claim as a premise for something else; neither is anywhere an author looks while writing
the line, and the corpus above is what the unenforced claim was worth. This is §8's third prose-rot
shape exactly — an enforcement claim with no surface named. Two restatements, and the field's own
model carries no `Field(description=…)` at all, which is `S63`.

**Fix it.** The norm gets **one home** (`skills/module-tables/references/module_spec.md`, which owns
the field), and it is repeated at the one point an author actually meets the field: `scaffold_module`'s
`next_step`, which is the string an agent reads immediately before replacing the `<<REPLACE>>`. The two
existing assertions are sharpened to agree with it rather than left as independent claims.

**Surface it, do not fix it — and why each candidate repair is wrong.**

- **A `max_length` or a validator on the field.** Refuses a spec that is merely verbose, and refuses it
  at validate time, long after the prose was written and for a property that is taste rather than
  correctness. It would also make six published modules retroactively invalid, which is a false claim
  about finished work — they met every requirement that existed. Argued in `S63` and declined there.
- **A `lint_rows`-style length warning of ours.** Cheaper, but it fires at the wrong end of the stage:
  by the time a module lints, the description has been written, reviewed and forgotten. A warning that
  arrives after the decision is a warning that gets waved through.
- **The registry clamping or folding the card.** Rendering is theirs, and clamping hides content the
  author chose to write — the description would still be a paragraph, just an invisible one. Not filed
  in their intake for that reason.
- **Amending the four long ones.** `description` lives in `module_spec.yaml`, inside the attestation
  binding, so unlike the README it is not amendable — it costs a new version. That is the module
  author's call and not ours, and it is a decision for their list rather than a repair for ours.

**Sharpened the next day, and the correction matters.** Measuring it rather than reasoning about it
showed the cost is *worse* than a version: editing only `module.description` leaves `content_signature`,
`artifact.digest` and `resolution_signature` byte-identical and **wipes `manifest.verification` to
`null`** — a closed module becomes one that "records no closure". So the sentence to quote is *costs a
version and the closure record, in exchange for changing nothing measurable*. That is `F59`, filed as
format `S64` and registry `S16`; the decision-list framing above is unchanged, only its price tag.

**Status (2026-09-25): resolved —** upstream `S63` is released and installed. `ModuleInfo.description` in format 0.7.0 carries *"One short sentence — roughly 5–15 words — saying what this module is about…"*, and `title` and `report_title` have descriptions too. Our point-of-write repetition at `scaffold_module`'s `next_step` stays, as the pending-fixes entry says it should.

## F110 — `lookup_variant(frequencies=true)` is silent on every multi-allelic locus (upstream `S108`)

**Found:** 2026-09-24, same run · **Severity:** medium · **Status:** format-tree `S108` accepted
2026-09-24 as their `RM255`, fixed in tree, **not in a release we install** — close on the release

15 of 25 GWAS lead rsIDs came back with `populations: []` and no finding, because the enricher's
`_lookup_frequencies` returns early when `alts` holds a comma. That left the MAF match, which is the
only way to fix a palindromic pair's strand, with nothing to work from. HLA-DRB1 rs9271058 (T/A) was
dropped from the module for that reason. Our tool passes the upstream result through, so there is
nothing to add on our side beyond a finding, and once upstream answers, that belongs to them.

**Status (2026-09-25): resolved —** upstream `S108` → `RM255` shipped in enricher 0.7.2 (2026-09-25) and is installed. `just_dna_enricher/lookup.py` now splits `alts` on commas and asks about every allele, where it used to return early on a comma. `lookup_variant` passes the result through, so there was nothing to change on our side.

## F104 — a table-level authoring move had no honest home in the log

Found 2026-09-20 by the dogfooding seat. `record_override` is the only writer to
`logs/authoring.log` and its shape is one `(variant_key, field, authored_value)` per call. The tester
trimmed `pharm_variants.csv` in eleven modules to the panel's rsIDs (DPYD: 30 of 233 drafted rows
kept, 203 dropped across ~50 rsIDs) and deleted the file plus its ClinPGx licence row in two. Logging
per rsID would have been a hundred calls, so each module got one record with
`variant_key="pharm_variants.csv"` and `field="rows"` — which the tool accepted without comment,
logged with the cell verb *"authored … (judged; no value from clinpgx to disagree with)"*, and which
`review_queue` would have reported as a row it could not find. §2 says a hand move should go through
a tool that logs, and no tool trims a table.

**Half fixed 2026-09-20 (unreleased on 0.36.0), half surfaced.** The convention the tester improvised
is now the documented one: a `.csv` in the row slot with `field` in `{rows, file}`, counts in
`authored_value`, the derivation in `reason`; any other `field` beside a table name is refused with
the convention in the message. The log line carries its own verb (`table pharm_variants.csv rows=…`),
the returned note says what was recorded, and `review_queue` lists such records as `scope: table`
with a `table_scope` count, no longer folded into `subject_absent`. **Not built: a `prune_rows` that
applies a keep-list and logs the sweep.** Three written rules stand in its way and none is mine to
settle in an unattended run: `module-curate` says twice, in bold, that the trim is a decision no tool
makes; §10's silent-apply rulebook is TO-POPULATE-LATER and forbids settling a boundary case ad hoc;
and a row deletion is authored content destroyed, the strongest form of the write the counterstance
gates on a verified capture. The questionnaire is in the session report; `refresh.capture_now` is the
capture-and-verify step if the answer is build it. The tester's eleven logs are left as written — the
records are valid under the convention, only the verb on the line predates it.

**Fixed 2026-09-24, on the owner's decision** — *"making decision != executing it"* (CLAUDE.md §10). `prune_rows` applies a keep-list the author hands it to one authored table: refuses derived sidecars, an empty list and any keep value matching no row (unless `allow_unmatched`); copies the table outside the spec directory and hash-verifies the copy before rewriting; logs one table-scope record through the same `move_line` `record_override` uses. `module-curate` now says the keep-list is the curation and applying it is not, which leaves *"no tool makes it"* true. Tests in `tests/test_prune.py` over the real DPYD ClinPGx rows, `assets/pgx/dpyd_pharm_variants.csv`.

## F105 — the AlphaGenome pass cannot be aimed at "my rows", so scoring a module means writing a window planner

Found 2026-09-21 by the unattended seat porting `longevitymap` (1033 rows, 527 rsIDs, 272 genes) to
0.7 and adding expression predictions, on plugin 0.37.0 against enricher 0.7.1.
`enrich_expression_effects` takes one `gene` and one interval, and the interval is the corpus: the
whole module's genes span about 2 Mb of positions, roughly 6 M SNVs, an hour and a half of queries
and a table nobody could read. The honest query for an author's module is *the module's own
positions*, and nothing offers it — so the run planned 393 windows of 21 bases (positions merged
within 100 bp, keyed on the row's own `gene`), drove them through an in-memory client at ~2 s each,
and got 23,700 rows of which 714 module rows are actually scored. Two things the tool would have
known and the planner had to rediscover: a row whose `gene` label is not at that locus (the six
`TP53` rows on other chromosomes, the `LOC…`/antisense symbols the Atlas has no gene axis for) comes
back as a window with 63 rows and `withheld: {no_gene_axis: 63}` or a MANE warning, and a row with
no `gene` at all (256 here) cannot be asked about anywhere.

**Surface it, do not build it yet**: a `rows=true` mode that walks `variants.csv` × `resolution.csv`,
groups by `(gene, chrom)`, merges neighbours and reports per-row *scored / no gene / gene not at
locus* is one afternoon, and it is the mode every author of an existing module wants. Whether it
should also take a gene from the reference when the row has none is the question — that is an
authored value written from a source, and the rule is to surface it.

**Built 2026-09-24.** `enrich_expression_effects(rows=true)` plans windows from the module's own rows (`expression.plan_windows`: by row `gene` and chromosome, merged within 100 bp, padded 10 bp; 377 windows for longevitymap), queries them in order, stops at the first failure because of `F95`, and returns `windows`, `windows_run` and the same `row_status` as `F106`. A rows-mode `dry_run` is a plan read off local files and answers under offline too. **Left surfaced, as the finding asked**: a row with no `gene` is reported as `no_gene` and never given one from a reference — that would be an authored value written from a source. Not run against the live Atlas from this seat; the window loop is tested with the upstream call replaced.

## F106 — `top_expression_effects` cannot answer "which of MY variants does the model call disruptive"

Same run. The question the owner asked — *how many of the longevity-favourable SNPs does AlphaGenome
predict to disrupt their gene* — is a join of `expression_effects.csv` onto `variants.csv` through
`resolution.csv`, keyed on `(chrom, start, alt, gene)` with the effect allele read off the row's
genotype minus the locus ref. `top_expression_effects` ranks the whole table and filters by gene,
consensus and magnitude; `in_gene_only` filters by the gene span, not by the module's rows. The
join was fifty lines of script and produced the README's table (441 favourable pairs scored, 237
predicted decreases, 97 at ≥ 80 % consensus). The tool that reads the table back should take
`module_rows_only=true` and report the same per-row status as F105. Two facts to preserve when it
does: `effect_direction` is the track-majority sign and disagrees with the sign of `effect_size` on
some rows, so the direction column is the one to count; and a null direction is a real answer.

**Fixed 2026-09-24.** `top_expression_effects(module_rows_only=true)` keeps only predictions for a `variants.csv` row's own gene and effect allele (placed through `resolution.csv`), reports a `row_status` per authored row — `scored`, `gene_not_at_locus`, `not_scored`, `reference_only`, `no_gene`, `unresolved`, `unreadable` — and a `direction_counts` tally over the track-majority `effect_direction` with null counted as `unknown`. The join lives in `expression.py` so the reader and the `F105` planner cannot disagree. On the longevitymap port it reads 1033 rows as 584 scored, 144 reference-only, 252 without a gene and 53 unscored. Tests in `tests/test_passes.py`, one fixture row per status.

## F108 — `fetch_fulltext` returns the abstract for a PMC author manuscript that PMC's BioC endpoint serves whole

**Found:** 2026-09-24, building a module from PMID `30820047` (Kunkle 2019, *Nat Genet*,
`PMC6463297`) · **Severity:** medium · **Status:** open

The paper's per-locus results — lead rsID, major/minor allele, OR per minor allele — are in the
article's **Tables 1 and 2**, not in its supplementary workbook (ST5 has ORs without alleles, ST9
alleles without ORs). So the body text is the only route to a row, and `fetch_fulltext` did not reach
it:

| call | result |
|---|---|
| `fetch_fulltext(pmcid="PMC6463297")` | `retrieved: false`, `locations: []` — `F50` reproduced |
| `fetch_fulltext(pmid="30820047")` | `text_source: "abstract"` |
| `fetch_fulltext(doi=…)` | `retrieved: false`, seven repository locations, no text |
| Europe PMC `…/PMC6463297/fullTextXML` | HTTP 500 |
| PMC BioC `research/bionlp/RESTful/pmcoa.cgi/BioC_json/PMC6463297/unicode` | **200, 276 KB, both tables intact as table passages** |

The module was finished from the BioC copy, fetched with a raw `curl` — the ad-hoc route the product
exists to remove. **Candidate fix:** add PMC BioC as a rung after Europe PMC in the fulltext ladder,
behind `ServiceGate` under the NCBI budget, and return table passages as text rather than dropping
them: for a GWAS paper the tables are where the rows are.

**Fixed here 2026-09-24; the quote-check half is owed upstream as format-tree `S110`.** `discovery._bioc_fulltext` is the rung after Europe PMC: PMC BioC behind the shared NCBI gate, `text_source: "pmc_bioc"`, tables kept as tab-separated rows, the reference list dropped, and three outcomes kept apart — text, *PMC holds no copy* (an HTTP 200 whose body starts `[Error]`), and *could not be asked* (a warning that says UNCHECKED). Verified live: `PMC6463297` returns 68 KB including Tables 1 and 2. Tests in `tests/test_fulltext_bioc.py` over a trimmed real answer, `assets/literature/pmc_bioc_PMC6463297.json`. The enricher's own `quotes_found` check still reads Europe PMC only and only when `isOpenAccess`, so a module's quotes against this paper stay abstract-checked until `S110` lands — see `just-dna-format-pending-fixes.md`.

## F109 — `literature_search` tells the author to add the `pubmed` licensing row three skills forbid

**Found:** 2026-09-24, same run as `F108` · **Severity:** low · **Status:** open

Every `literature_search` result carries a `licensing` note from `discovery.py`: *"You read pubmed by
hand, so nothing wrote a licensing.csv row for it and the compile gate cannot see it. Add the row
yourself."* But `module-start`, `module-tables/references/licensing.md` and `.../literature.md` all say
**no `pubmed` row, ever** (upstream RM46: literature terms are per article and live on
`literature.csv`), and the 2026-08-31 measurement there found the row changes nothing. An agent that
trusts the tool over the skill writes a row upstream has refused. This run followed the skills and
compiled strict with no licensing warning. **Candidate fix:** drop the "add the row" sentence for
literature services and keep the second half about the article's licence, pointing at
`lookup_open_access`.

**Fixed 2026-09-24.** `discovery._licensing_notes` now says no `licensing.csv` row is owed for a literature service at any layer, that the article's terms live on `literature.csv`, and to read them with `lookup_open_access` before quoting. The old note's second half — a `layer='annotation'` row carrying the article's licence — contradicted the same rule and went with it. `SourceLicenseNote`'s field descriptions followed. Pinned by `tests/test_discovery.py::test_a_literature_source_is_never_told_to_take_a_licensing_row`, which fails on the old text.

## F98 — `clinical_claims_without_studies` keys on `clin_sig`, so a module can assert a clinical direction with no study behind it and the audit calls it clear

Found 2026-09-12 building `apoe_locus_compound` against 0.7.0 — a module deliberately shaped to have
a layer that *should* trip this signal.

Six of its fifteen `variants.csv` rows are `category=alphagenome_predicted`: they carry
`state=protective|risk`, `direction=protective|risk`, a non-zero `weight`, and **no `studies.csv` row
at all**. Their clinical role is assumed from an AlphaGenome expression prediction and nothing else.
That is exactly the shape "a clinical claim with no paper behind it" names.

`audit_module` reports:

```
clinical_claims_without_studies  clear
  "no row in this module asserts a clinical significance"
```

Correct as written, and misleading as read. The signal keys on `clin_sig`, which this module does not
author. `state`, `direction` and `weight` are clinical claims a consumer acts on just as readily — a
report saying "protective" does not first check whether the claim arrived via `clin_sig`.

**This is §8's prose rule 1 in our own code**: *a check is only as wide as the table it reads, and
naming a check without naming its scope is how a reader over-trusts it.* The headline says "no row in
this module asserts a clinical significance" when the defensible claim is "no row authors a `clin_sig`
value".

**Two repairs, and the cheap one is not obviously wrong.** Either widen the signal to count a row with
a directional `state`/`direction` and no grounding study, or leave the scope and fix the headline to
name the column. Widening is the one that would have caught this module; but it would also fire on
every legitimately ungrounded directional row, of which there are many in real modules, so it needs a
severity below `decide` or it becomes noise the first time somebody runs it on a GWAS module. Not
repaired here — it wants the decision, not a patch.

**Fixed 2026-09-12, and the fix had to be measured twice.** `directional_claims_without_studies`
now asks, per row, whether *this row's own variant* is named by a study — not whether `studies.csv`
has any row at all, which is what the sibling asks and what passes a thousand-row module carrying one
citation. `clinical_claims_without_studies` keeps its scope and loses its overclaiming headline: it
now says *"no row authors a clin_sig value"* and names the tables it read.

**The first cut of the new signal was wrong in both directions and the reference corpus caught it.**
Run over 21 real modules it fired on four; two were its own join failing, not a gap in the module:

- `mt_common_deletion` reported all three rows uncited. Its `variants.csv` says `chrM` and its
  `studies.csv` says `MT`, and the hand-rolled fold `lstrip("chrCHR")` turns those into `M` and `MT`.
  The signal was inverted by a contig spelling. It uses `just_dna_format.vrs.normalize_chrom` now —
  the schema-fact rule at a different address.
- `cyp2d6_structural` reported its CNV uncited. A symbolic allele spans an interval and its study
  cites a point 99 bp away. Those rows are now set aside **and counted**, never silently dropped: a
  row the signal could not assess is not a row it cleared.

After both, 3 of 21 fire and all three are true positives, verified by grepping each rsID:
`hboc_palb2` (rs786203382, rs1597101776) and `shox_par1` (rs1170991098) each carry a directional row
whose rsID appears zero times in their own `studies.csv` — two uncited rows in upstream's own
reference examples — plus this module's six. `pathogenic_clinvar`'s 328 leaning rows stay quiet.

**What saved this module is not the audit.** The prediction-only rows are legible because the author
put `PREDICTION ONLY` at the head of every `conclusion`, set `flags=predicted_only`, `method=
alphagenome-expression-prediction` and `stat_significance=unknown`, and said so in the README. All of
that is convention, none of it is checked, and a less careful author gets a green audit over the same
shape.

## F100 — the taught scaffold → draft path dead-ends on a fresh scaffold, twice

Found 2026-09-20 by the dogfooding seat, first module of the ClawBio PGx run, plugin 0.35.0 on
compiler/enricher 0.7.0. `scaffold_module(kinds=["haplotypes.csv","allele_function.csv",
"diplotypes.csv"])` then `draft_from_cpic(gene="TPMT", use="non_commercial", dry_run=True)`:

1. *"cannot read the module's genome_build: module_spec.yaml []: … unreplaced template placeholder
   '<<REPLACE>>' … module.description, module.report_title, module.title … fix module_spec.yaml, or
   pass genome_build= explicitly."* `draft_from_cpic` has no `genome_build` argument, and neither
   does upstream's `draft_gene`: the remedy is the enricher CLI's, relayed raw because
   `EnrichmentError` was not in the tuple `_guard` translates.
2. After filling the three fields: *"existing haplotypes.csv does not validate, so a draft cannot be
   keyed against it: haplotypes.csv line 2 []: … '<<REPLACE>>' in HaplotypeRow row: allele,
   haplotype_name, rsid."* The compiler's `draft.merge_rows` refuses a file that does not validate,
   and the scaffold's stub is a placeholder in every required cell — so the tables scaffolded *for*
   the drafter are what block it. A header-only file drafts cleanly, and upstream's `stub_template`
   takes `rows=0`; our `scaffold_module` refused anything under 1.

Reproduced offline in a scratch directory against the built CPIC snapshot, both errors in order.
The promise it broke is `create-module`'s stage table, 1 scaffold → 2 draft, with nothing in between.
Upstream's own reference README recipe fails identically; the tester filed that as format-tree
`S103` (read `genome_build` leniently, or say to fill the titles and scaffold without `--kind`).

**Upstream half released 2026-09-21 — enricher/compiler 0.7.1 carry `S103` (their RM250):** a
draft reads past the scaffold's stubs in the fields it never uses, so only a placeholder in
`genome_build` itself refuses now, and the compiler names a stub row by its line. Adopted in 0.37.0:
the remedy text and its test moved to that one case.

**Fixed 2026-09-20.** `rows=0` on `scaffold_module`; `EnrichmentError` and `DraftError` translated
by `_guard`, each with the repair this surface can make appended after upstream's verbatim text and
keyed on `<<REPLACE>>`; the order written into `module-start` (stage 1 owns it), the two messages
into `module-draft`'s symptoms and `SYMPTOMS.md`. Not run: the tester's `probe/` directories and the
live CPIC path — the reproduction and the tests use the snapshot, `dry_run` and `offline`. **Not
re-probed**: the run ended with the tester's stdio server still on 0.35.0, and a `/mcp` reconnect is
not something that session could do for itself, so the re-probe needs the user or a fresh session.

## F101 — the two PGx cross-checks had no tool, so a PGx module could not read its own function calls back

Found 2026-09-20 by the dogfooding seat on the second module of the ClawBio PGx run, plugin 0.35.0.
`skills/module-check/GUIDE.md` listed `just-dna-enricher pgx` and `just-dna-enricher clinpgx check`
as bare CLI lines beside four tools, and `CLI.md`'s wrapped-or-not table carried them with an empty
tool column. Eleven of the run's thirteen modules are `haplotypes` + `allele_function` +
`diplotypes`, so none had an in-surface way to compare `function_status` against PharmVar or CPIC,
and a `pharm_variants.csv` module had no check against ClinPGx. The tester ran the CLI instead —
*"sources recorded: 2 … routes: cpic=snapshot, pharmvar=snapshot"* — which is the ad-hoc route the
product exists to remove, and the "surface teaches a step it cannot run" shape §5 names. The parity
rule that wrapped `check_acmg`, `check_repeat_bands` and `check_literature_coverage` at 0.35.0 had
left these two, with no written reason.

**Fixed 2026-09-20, 0.36.0.** `check_pgx` and `check_clinpgx` in the `pgx` toolbox group beside the
drafters they pair, carrying upstream's `PgxResult` / `ClinPgxResult` field-for-field: `compared` as
the denominator, `routes` for who answered, the licence skip and the offline skip as two lists, and
`not_checked` verbatim as the third value. Neither exposes `mode`, on the tester's point and the
guide's own ROADWORKS: upstream stores it and never reads it. Both let upstream attest and read
`verification.json` back for `attested`. Measured on a scratch copy of the tester's CYP2C19 module
against the built snapshots: 5 compared, PharmVar answered, CPIC reported `tautology`. Tested with a
disagreeing snapshot client injected under the real comparison, and hermetic offline runs.

**Left open, named rather than forgotten**: `clinpgx check-labels` (a module's drug claims against
five regulators' labels) is the third PGx check and is still CLI-only; `CLI.md` says so on its own
row. Not run: the tester's module directories and the live PharmVar path. **Not re-probed**: same as
`F100` — the tester's server stayed on 0.35.0 for the whole run, so a `/mcp` reconnect by the user or
a fresh session is what the re-probe needs.

## F102 — eleven dry runs in one batch: one verdict, four `503 enrichment_busy`, six `429 rate_limited`, and nothing said which budget or what to do

Found 2026-09-20 by the dogfooding seat, thirteen modules into the ClawBio PGx run, plugin 0.35.0.
`registry_check` fired once per module against the polygon; the tool surfaced each refusal raw —
*"the polygon could not complete the dry run: HTTP 429: rate_limited"* — with no bucket named, no
`Retry-After`, and no `next_step`. Read from the registry's own tree: `/check` sits on the `enrich`
bucket (operator default five an hour, refilling one per twelve minutes) plus a concurrency gate that
answers `503 enrichment_busy`; `/validate` is on its own `validate` bucket (sixty an hour), `/publish`
on `publish` (ten). So the taught rehearsal — a dry run before every publish — caps an author at five
modules an hour, and the tester switched to `registry_validate` + `registry_publish` for the remaining
eleven; only two went through the full dry run. The registry-tree half (name the bucket in `detail`,
derive `Retry-After` from the bucket's refill) is the tester's `S23`.

**Fixed 2026-09-20 (unreleased on 0.36.0).** `targets.throttle_note` is the suffix beside
`instance_note` on the three write arms: a 429 names the bucket (`enrich`, `validate`, `publish`) and
says it is the instance's budget rather than the module, and on the dry run's bucket points at
`registry_validate` as the pre-flight for a batch; a `503 enrichment_busy` says the instance runs one
dry run at a time and to re-run sequentially. No retry inside the tool: a five-an-hour bucket cannot
be waited out in a call, and a retry on the busy gate would be a policy invented here.
`registry_check`'s docstring and `module-publish` state the rule — rationed by design, never batched,
validate for a batch — and deliberately not the numbers, which are the operator's settings. Not run
against the live polygon from this seat; the refusal shapes come from the registry's source.

## F103 — `resolved: 5, sources: ["authored"], vrs_minted: 0` read as a clean run on every CPIC-drafted module

Found 2026-09-20 by the dogfooding seat on `cyp2c19`, and the tester corrected their own reading the
same day. Every CPIC-drafted `haplotypes.csv` row carries `rsid` + `chrom` + `start`, and the
enricher's last resolver branch — *"already complete, or has a position — nothing to resolve"* —
restates the authored coordinate into `resolution.csv` under `source=authored` with empty `ref`/`alts`
and no VRS id. `compile_module` then warns *"VRS allele identity covers 0/5 allele(s)"* on all
thirteen modules. **What is true and what is not**: the coordinate-agreement check *does* run —
`verification.json` carries `rsid_coordinate_agreement` with five subjects on CYP2C19, and on CYP2D6
it found five CPIC positions off Ensembl's — so the skills' sentence *"the resolution table is the
independent second value the cross-check needs"* was right about the check and wrong about the
sidecar, which holds no second value for this shape. Upstream half is the tester's `S104`.

**Upstream half released 2026-09-21 — enricher 0.7.1 carries `S104` (their RM251):** a row authoring
both an rsID and a coordinate takes the forward branch when the reference knows its rsID, so a fresh
`enrich` records the loci and mints an id, and a pair that disagrees with Ensembl warns in
`best_effort` and refuses in `strict`. A sidecar written before the fix keeps its `authored` rows under
merge-not-clobber, so the warning below now names `refresh_sidecar` as the repair instead of calling
the shape expected; the thirteen polygon rehearsals from 2026-09-20 are exactly that case. Adopted in
0.37.0.

**Fixed 2026-09-20 (unreleased on 0.36.0).** `enrich_module` now appends a warning counting the rows
that came back `resolved` under `source=authored` with an rsID and no VRS id, naming the shape, the
compile warning it will produce and `S104`. The sentence in `module-start` and `module-curate` is
narrowed to what the sidecar actually carries per shape; `module-draft`'s CPIC section says the VRS
warning is expected on every drafted module and why; `SYMPTOMS.md`'s VRS-coverage entry gains the
fourth cause. Nothing here alters the sidecar — the second value is upstream's to record. The tool
path is tested with a faked enrichment result; the predicate was measured over a real sidecar, the
scratch copy of the tester's CYP2C19 `resolution.csv`, where it counts 5 of 5 rows.

## F71 — `record_override` logged every authored cell as "outranks", claiming disputes that never happened

**Found:** 2026-08-31, reading six benchmark runs' `logs/authoring.log` · **Severity:** medium ·
**Status:** fixed here. Not upstream's — their field is scoped correctly and we were misusing it.

`record_override` has two jobs, stated in its own docstring: *"outranks a source, **or** that you
edited"*. `server.INSTRUCTIONS` rule 2 tells every agent to call it for **every** hand edit. Both
outputs said only the first thing:

```
override rs117385980 weight='-0.2 on C/T…' outranks authored judgement, no source consulted
```

**Six of seven records across two runs were judged cells** — `weight`, `conclusion`, `genotype`,
`state`, `stat_significance`, `direction` — cells no source supplies. One record was a real
disagreement (`effect_size='3.58' outranks pmid:28399814 ('3.53')`). The agents were compliant; the
surface mislabelled them.

**Both artifacts publish.** `logs/**.log` is swept into every compile with no opt-out, and
`provenance.json` is in `RECOGNIZED_SPEC_FILES`. So a module reaches the catalog asserting its author
overruled sources they never consulted — and it corrodes the signal `overrides.py` exists to protect:
if most records say *outranks* but mean *authored*, the real disputes stop standing out.

**Upstream is not at fault and there is no `S` to file.** `ProvenanceItem.outranks` is documented as
*"per-column justification for this row deliberately disagreeing with a source"*, and *"a key's
presence is what a tool may read"*. That is exact. We were writing a key for records that are not
disagreements. `rationale` — *"why this annotation was made"* — is the right shelf and every record
already filled it.

**The fix, and it needed no schema change:** `source_value is None` already separated the two cases.
The log now writes `authored … (judged; no value from X to disagree with)` where there is no source
value, and `to_items` leaves `outranks` empty for those records while still writing the reason to
`rationale`. Verified by reverting the fix and watching
`test_a_judged_cell_claims_no_dispute_it_did_not_have` fail.

**One agent diagnosed this unprompted**, which is the part worth keeping: *"the log renders my entries
as 'outranks [the sources]' when I passed no `source_value` and was recording authorship of a judged
cell, not overriding a source. That wording publishes verbatim."* A run asked for blunt feedback about
the surface produced a defect report about the surface.

## F77 — the version handshake certifies a registry pair that then refuses our own rows, and our workspace note said the opposite

**Found:** 2026-08-31, in a single-run SIRT6 benchmark on plugin 0.25.0 · **Severity:** high ·
**Status: CLOSED 2026-09-12** — both instances now serve format 0.7.0 and the column is accepted.
Filed as registry-tree `S18`; symptom entry shipped; `CLAUDE.md` §11 corrected at the time.

> **Closed on a measurement rather than on the handshake**, because the handshake is what made this
> finding possible: `assert_compatible()` passed throughout the outage. The proof is the call that
> failed, re-run — a `studies.csv` carrying `curator` put through `registry_validate` against the
> live polygon on 2026-09-12 returns `valid: true` with **zero findings**, where it returned
> `studies.csv line 2 [curator]: Extra inputs are not permitted`. `registry_health(target="test")`
> reports `server_format 0.7.0 / client_format 0.7.0 / contract_compatible true` beside it.
>
> **What generalises is the closing procedure, not the fix.** A contract finding is closed by
> re-running the call that produced it, never by reading a version line: the whole content of this
> entry is that the two disagree. Plugin 0.35.0 moved the floor to `>=0.7.0,<0.8` for the same
> reason in the opposite direction — the instances moved first, so a 0.6.6 client is now the
> refused end.

A module green through every local gate — strict validate, strict enrich, strict compile, verified
digests, closed with eleven check records — is refused by both live registries:

```
valid: false — studies.csv line 2 [curator]: Extra inputs are not permitted
```

`StudyRow.curator` shipped in format **0.6.5**. Both instances validate at **0.6.1**
(`/api/v1/version`, prod and polygon, measured) and `StudyRow` is `extra="forbid"`. Removing that one
column returns `verdict: true, blocking: []`.

**The part that is ours is the claim we had written down.** `CLAUDE.md` §11 said *"every 0.6.x
interoperates"*, measured on `assert_compatible()`, which is scoped to major.minor below 1.0 and
therefore **cannot fail** for the class of change that actually breaks a publish — a field added in a
patch release. That is the "could this check have failed?" defect, in our own workspace facts, and it
stood for ten days.

**The obvious repair is the wrong one and the run got that right.** Dropping `curator` makes the
publish go green and silently deletes the per-row record of *who located a quote* — the attribution
that field exists for, and which `server.INSTRUCTIONS` rule 5 pushes an author toward filling. The run
kept the column, published nothing, and surfaced it as a decision. Conforming a module to a registry
that lags the format is the stale-source move §2 forbids.

**Surface it, and why one candidate is wrong.** Pre-stripping fields the target instance does not know
would require us to model their validation, would delete authored provenance, and would make a
module's bytes depend on which registry it was aimed at. `S18` asks instead that the refusal name the
version gap. **A product guard is worth building** — compare the fields a module uses against the
target's reported format version and warn by name — and is deferred rather than dismissed: it needs a
version-to-model mapping and a probe, which is more than a patch.

## F65 — four of the runs' registry findings did not survive verification, and one was ours

**Found:** 2026-08-22, verifying before filing · **Severity:** n/a ·
**Status:** closed. Recorded so nobody re-investigates.

Checked against the live instances and the registry's own source before filing upstream.
Four claims from the two runs were **not filed**, because they are wrong:

- **"Every warning a local strict compile produced was discarded at publish."** Refuted
  three ways. Production manifests carry `compilation.warnings` — two to four each —
  **including the licence-conflict warning the finding said was dropped**. The server's
  compiler version is readable at `/api/v1/version`, and digest non-reproducibility across
  compiler versions is documented twice in their API reference (*"a recompile of the same
  spec need not produce the same digest"*). The remaining true part is a **deployment lag**,
  not a defect: their 0.20 roadmap already adopts 0.6.6.
- **"`module_spec.yaml` never matches its own published digest."** Refuted by sweep: every
  input of all eight production modules fetched through `/files/` and hashed — **29 of 29
  match on both `sha256` and `size`**. The "374 bytes recorded vs 1198 served" observation
  does not reproduce.
- **"The `/files/` endpoint is undocumented."** It is documented in their API reference, and
  the supported client route to authored source is `download(include_inputs=True)`, also
  documented. Our own tier is what made it unreachable, which is `F60`'s neighbour and is
  fixed.
- **"The registry truncates the gene list without saying so."** The truncation is real and
  documented, and `gene_count` sits beside the three genes in the live payload. **The bug
  was ours**: `_module_card` read `genes` and never read `gene_count`, so a module naming 22
  genes projected three and looked complete. Fixed; a caller filtering on `genes` now has
  the number that says the list is a sample.

**The pattern worth keeping.** Every one of these read as a confident measurement in a
careful report, and three of the four dissolved on contact with the source. One run said it
of itself — two of its three findings needed retracting, and the toolchain contributed to
neither retraction. **Verify before filing, and verify against the producer rather than
against the observation**; a note filed on a refuted claim costs upstream a triage cycle and
costs us the next note's credibility.

## F60 — the surface answers "will this build?" four ways and "is this any good?" not at all

**Found:** 2026-08-21, two independent unattended runs · **Severity:** high ·
**Status: closed 2026-08-24.** The tier and discovery half shipped 2026-08-22; the audit surface
shipped in 0.20.0 as `audit_module` (`RM26`).

Run 1 curated the eight modules then on the production registry; run 2 revised the ten
modules in `just-dna-lite`'s v1 port. Neither had prior context. Both ran in the default
tier. **Every module passed `validate_module(strict=true)` with zero errors**, and every
real defect either run found was found by writing arithmetic over the CSVs.

`registry_check`, `registry_validate`, `validate_module`, `compile_module` and `lint_rows`
all answer *"will this build?"*. The offline gate is **right** to pass those modules and
says so itself — *"strict means reproducible, not correct"* — so this is not a broken
check. It is that the entry point to a curation pass tells you nothing, and the caveat
that says so is prose while the green result is a tool call.

What run 1 measured in modules that passed every gate, all by hand:

| defect | how it was found | scale |
|---|---|---|
| `effect_measure` says `beta` on a Z-statistic | compare `effect_size` against `-Φ⁻¹(p/2)` | 242 variants, 4 modules |
| `effect_size` dosage-doubled on hom rows | hom value = 2 × het value | 10 of 13 variants, 1 module |
| `weighting:` never declared | read `module_spec.yaml` | every module in both runs |
| the reference-base check had never run | read `verification.json` | every module in run 1 |
| `gene: KIBRA` not HGNC-approved | `check_identifiers` — the one tool that found anything | 1 module |

A "beta" of 7.29 on an item-level irritability score is not a possible effect size; it is
the Z for that row's own p-value to three decimals, and in one module that column then
held Z-statistics beside genuine per-allele betas of order 0.02 under one unit label.

Run 2 found the same shape from the other side: a module with **190 rows and an empty
`weight` on every one**, no `weighting:` block, passing strict and compiling green with
`weights_rows: 190`. Nothing distinguishes "the author deliberately authors none" from
"the author forgot", which is the question `weighting:` exists to answer.

**Every signal in that table is computable offline from files the plugin already reads.**
That is what makes this a gap rather than a wish, and `audit_module` now computes them: it
reproduces `superhuman`'s 190 empty weights, the six curated modules' undeclared scale, the 52
`detail: null` findings split 20/32 across two modules, and `clinical_significance` recorded at
`subjects: 0` on all eight modules of the other corpus — measured against those directories rather
than against fixtures. **It also finds seven rows the hand-repair pass missed**, still labelled
`beta` while carrying the Z of their own p-value, which is the argument for the tool in one line.
The one row in that table it does **not** cover is `gene: KIBRA` — that is `check_identifiers`,
which needs HGNC and is therefore a check rather than an audit. See `RM26` in
[ROADMAP_HISTORY.md](ROADMAP_HISTORY.md) for what was deliberately not built and why.

## F6 — two of five literature sources refuse this host, and the tool is right to say so

**Found:** 2026-08-11, capturing fixtures · **Severity:** medium ·
**Status:** **RESOLVED 2026-08-20 — and the diagnosis below was wrong.** Both fixtures are
captured and both parsers are tested; `RM6` is closed in
[ROADMAP_HISTORY.md](ROADMAP_HISTORY.md). The tri-state finding this entry exists for **stands
unchanged** and is why it stays here.

> **Corrected 2026-08-20.** *"IP block"* was the wrong conclusion from a real observation.
> Re-probed through our own client: **arXiv answers HTTP 200** — six requests, no throttling —
> and Semantic Scholar's 429 is **intermittent and endpoint-specific**, `paper/search` shedding
> load while `paper/{id}` answers reliably. arXiv had a genuine rate-limit incident in late
> February 2026 that its maintainers acknowledged and fixed; we measured it during that window
> and then carried the conclusion for six months without re-probing. **The lesson is the
> re-probe, not the block:** an environmental verdict is a measurement with a date on it, and
> ours had no expiry. `assets/literature/` now holds `arxiv_query.xml` and
> `semanticscholar_search.json`, captured through `Discovery` itself so each is a real response
> to the exact request the client makes.

The original observation, which was accurate on the day: Semantic Scholar and arXiv both answered
HTTP 429 from this machine regardless of user-agent, arXiv on a *first* request with no prior
traffic. Confirmed with plain `curl` outside the client.

Reported here rather than routed around because it is the best available
evidence that the tri-state design earns its keep. A live `literature_search`
returns `results=null` and `rate_limited=true` for those two, plus a warning that
their part of the literature is **unchecked, not empty** — while PubMed and
Europe PMC answer normally. Had the model used `0`, the same call would have
read as "no preprints exist on this subject", which is a conclusion an author
would act on.

The cost was real while it lasted: `parse_semantic_scholar` and `parse_arxiv` had no committed
fixture and therefore no test, for six months. Both now have both — six tests, including the
`arxiv:doi` branch that only fires for a preprint that was later published, which is the branch a
fixture-less parser was most likely to have got wrong.

## F7 — a `limit` was spent entirely on whichever source was asked first

**Found:** 2026-08-11, first live search · **Severity:** medium ·
**Status:** resolved same day, kept here as the reason the ordering rule exists

The first working `literature_search` asked four sources with `limit=5` and
returned five PubMed papers. Europe PMC had answered with five of its own and
none of them appeared: the merge preserved first-appearance order, so source one
filled every slot.

Nothing was broken and every count in `sources` was accurate — which is what made
it easy to miss. It only showed up because the live run printed `found_in` per
paper and every row said `['pubmed']`.

Merge now interleaves by each source's own rank, so every source's top hit
outranks anyone's second. Ties break on first appearance, so the order stays
deterministic.

**Why it stays in this file rather than moving to previous_issues.md:** the
finding is not the bug, it is that asking several sources can silently degrade
into asking one, and nothing in the result said so. A future federated tool wants
the same guard.

## F28 — `literature_search` tells you a preprint has no PMID while handing you one that does

**Found:** 2026-08-12, authoring a module from three PDFs · **Severity:** medium ·
**Status:** fixed in this change

`discovery.py` fired this on `any(p.preprint for p in papers)`:

> *"Some results are preprints: not peer-reviewed, and they carry no PMID, so they cannot ground a
> studies.csv row (pmid is required)."*

It fired on a result whose `pmid` was **`41427385`** — a bioRxiv posting with a PMID *and* a PMCID
(`PMC12713140`), because bioRxiv and medRxiv are indexed in PubMed under the NIH preprint pilot. The
warning contradicted the payload in the same response.

**The cost is a citation not made.** An agent reading the warning rather than the field concludes the
paper cannot ground a row, and either drops the finding or hunts for a journal version that may not
exist yet. Here it was the *centrepiece* — the cGAS variant with the functional work — and only
re-reading the raw `pmid` recovered it.

**Fixed by counting instead of assuming**: the finding now reports how many preprints carry a PMID and
how many do not, and leads with the part that is always true and got buried — none of them is peer
reviewed, so a row grounded on one must say so in its `conclusion`. `skills/find-evidence/SKILL.md`
carried the same false claim ("A preprint has **no PMID** … full stop") and is corrected.

**The generalisable bug is a class claim standing in for a field read.** "Preprints have no PMID" was
true of the arXiv index and got written as a property of the category; the fix is that the record
answers, never the class.

---

## F80 — a benchmark's isolation was breached by our own memory index, and by "read" not covering "list"

**Found:** 2026-08-31, running three scored benchmark runs on 0.27.0 · **Severity:** high ·
**Status:** memory entry retired the same day; runbook in `docs/BENCHMARKING.md`.

Every benchmark prompt banned reading `data/interim/` and `assets/benchmarks/`, where the
adjudicated reference and the sibling runs live. Two things got past that, and neither is the
agents' fault.

**The project memory told each run to open the answer key.** A memory entry read *"read
`data/interim/repro-bench-2/HANDOFF.md` first"* — the round's own handoff, naming the reference, the
scores and the findings. One run flagged the contradiction and refused; nothing in the setup would
have detected compliance. **The prompt is not the isolation boundary**: `CLAUDE.md`, the memory
index and the skills all reach a subagent unasked.

**"Read" did not cover "list".** A run's first bundled command included `ls data/interim/` and it
saw five directory names. Names only, no contents, it never descended, and it disclosed this before
being asked — but the clause has to say *list* too.

**Neither voided a run, and that is why they are worth writing down.** Both were caught by an agent
volunteering against its own interest, which is not a control.

**Surface it, and the candidates that are wrong.** Rewriting prompts is necessary and not
sufficient, since the leak was in injected context. Removing the memory entirely loses a real
pointer. What is built instead is a transcript audit that does not depend on anyone's honesty —
parse `tool_use` inputs in the subagent JSONL for forbidden paths, check which tool first surfaced
the answer, and ask for the reasoning chain separately, since grep cannot tell a derivation from a
reconstruction. **Counting name mentions does not work**: `registry_download` and `registry_search`
appeared 18 times in one transcript with zero invocations, the hits being tool-schema text.

## F47 — a skill can teach a step the running tier cannot run

**Found:** 2026-08-20, trying to refresh `literature.csv` from a default-tier session ·
**Resolved:** 2026-08-27 in 0.21.0, by removing the tier

`find-evidence`'s loop ended with `enrich_literature_pass(spec_dir="spec")` as the verify step, with
`paper_citations` in the same code block. Both were extended, so on a default install neither
existed, and nothing in that skill said so — the only mention of a tier anywhere near the topic was
one parenthesis in `literature.md`. The guard written for exactly this,
`test_the_taught_workflow_runs_in_the_default_tier`, read `server.INSTRUCTIONS` and not the skills,
which are the other half of the taught workflow and much the larger half.

**What it cost.** `literature.csv` needed re-deriving (`quotes_authored: 0` beside authored quotes —
`F44` / upstream `S56`). The two tools for that were both extended, so on a default server there was
no route at all: the module was published with the sidecar as found, and the log says so.

**How it was closed, and why not the way this entry proposed.** The candidate fix here was a test
extracting `name(` call sites from every `skills/**/*.md` block and requiring an `EXTENDED` marker on
any that was not in the default roster — and the entry explicitly ruled out moving the passes into
essentials, on the grounds that *"the tier line is cost, and a pass that rewrites every row of a
corpus is squarely extended. The defect is the silence, not the tier."*

The cost argument was right and the conclusion was wrong, which took three more instances to see.
This was the fourth time the same shape shipped — `enrich_module` taught while extended-only (0.4.0),
`compare_to_published`'s docstring naming `registry_download` from a tier that lacked it,
`refresh_sidecar` invisible to both 2026-08-21 unattended runs — and each of the first three was
fixed by moving one tool across the line rather than by asking what the line bought. **What it bought
was nothing a caller could not be told in prose**: hiding a tool never made its pass cheaper, and the
sessions that could not see it were exactly the ones doing the work that needed it. 0.21.0 removed
`JMC_MODE`, `--mode` and the `extended` tier; the cost moved into each expensive tool's own
description, where a caller can weigh it, and
`tests/test_surface_and_auth.py::test_the_corpus_sized_tools_say_what_they_cost` fails if one stops
saying it. The skills-scanning test was not written: with one surface, the check that matters is
"does this name resolve", and `test_docstrings_only_name_tools_that_exist` asserts that over every
tool description.

## F52 — the review queue accused an author of an edit nobody made

**Found:** 2026-08-20, dogfooding `review_queue` on `assets/fto_bmi` · **Resolved:** same session

`record_override` was recorded against `rs1421085`'s `clin_sig`, and `review_queue` came back
`still_bound: false` — which reads as *the authored cell was edited again after the reason was
written*. Nobody had edited anything. `fto_bmi/variants.csv` **carries no `clin_sig` column at all**,
so there was no cell to compare, and the boolean had collapsed "no value" into "a different value".

That is the failure `CLAUDE.md` §2 names in its own words — *never collapse "unknown" into a boolean;
`None` is never `False`* — committed by the very tool written to satisfy §2's other half. It shipped in
0.11.0 and was found an hour later by using the surface rather than by testing it, which is exactly the
split §7 describes: the tests asserted the two states the author of the tool had in mind, and a real
module had a third.

`QueuedOverride.still_bound` is now `bool | None`: `true` the reason still describes the value, `false`
the value moved under it, **`null` there is no such cell — the row is gone or the column does not
exist**. `ReviewQueue` counts them apart as `unbound` and `subject_absent`, and the ranking puts a
broken binding first, an unanswerable one second, a live one last.

Pointer: `src/just_module_creator/overrides.py`, `QueuedOverride` / `review_queue`;
`tests/test_overrides.py::test_a_record_for_a_column_the_table_does_not_carry_is_unknown_not_unbound`
reproduces the `fto_bmi` shape.

---

## F3 — a strict compile failed with no indication of which step was missing

**Found:** 2026-08-11, first end-to-end run · **Resolved:** 2026-08-11

Compiling a complete, valid spec with `strict=True` returned `success: false`.
The spec was fine; it had simply never been enriched, so no `resolution.csv`
existed and strict refuses what it cannot reproduce.

The finding was not the refusal — that is correct — but that our result gave no
signal about *where in the workflow* the caller was. Fixed by surfacing upstream's
`errors` verbatim in `CompileReport` (it names the unresolved variants and says
what to inject) rather than reducing the outcome to a boolean, and by stating the
enrich→compile ordering in `compile_module`'s docstring and in the skill.

Pointer: `src/just_module_creator/tools/authoring.py`, `compile_module`;
`tests/test_pipeline.py::test_strict_compile_refuses_unresolved_rows` pins that
the refusal arrives as structured errors rather than an exception.

## F4 — the test suite could not import its own helpers

**Found:** 2026-08-11 · **Resolved:** 2026-08-11

`from tests.conftest import offline_settings` resolved to a `tests` package
shipped by a transitive dependency inside `site-packages`, not to this repo's
`tests/`. Collection failed with a confusing `ImportError` naming a path in
`.venv`.

Fixed by importing as `from conftest import ...`, which resolves through the
directory pytest puts on `sys.path`. Recorded in `CLAUDE.md` §6 so the next agent
does not "fix" it back.

Pointer: `tests/test_modes_and_auth.py` import block.

## F12 — the first step of the publishing workflow was not in the tool surface

**Found:** 2026-08-11, asked to create an account and a namespace on the live
registry · **Resolved:** 2026-08-11, 0.3.0

Every registry tool needed a token, and the only route to one the surface named was
`registry-client register` — a shell command in another package, pointed at by
`authenticate`'s docstring. So the plugin gated every registry action behind a
credential nothing in it could mint, and onboarding quietly cost a second toolchain
despite install instructions that promise one command.

Not an upstream gap: `RegistryClient.register(install_id, account)` is public in the
**published** 0.9.1, `POST /auth/register` needs no auth because it mints the token,
`allow_self_register` defaults true (no admin, no email), and
`generate_install_id()` grinds the proof-of-work locally in 0.3–1.2 s. A public
onboarding API we had simply never wrapped.

Fixed by `registry_register(account, install_id=None, difficulty=None)`. Three
decisions worth keeping:

- **It lives in `auth.py`, always on.** It writes to the registry but cannot be
  token-gated — it is what produces the token — and extended-only would have
  reproduced the same dead end behind a mode flag. `CLAUDE.md` §5 now states the
  exception and its test: a registry write is gated *unless the token is its output*.
- **The token goes into the caller's own session slot**, so registering leaves the
  session usable and no secret has to be copied back through the transcript.
  `authenticate` is now only for a token you already hold.
- **Both secrets come back, and the install-id carries the warning.** It is the
  account's only recovery path; re-registering it reissues a key for the same
  account, while registering again without it creates a *different* account and
  strands the first. `JMC_INSTALL_ID` was added so a later session can reuse it,
  which is a value we read and never write — persisting it ourselves would widen the
  write surface. The `account_taken` error says outright that retrying will not help.

Pointer: `src/just_module_creator/auth.py` — `registry_register`,
`resolve_install_id`, `_registration_failure`;
`models.RegistrationResult`; `settings.install_id`;
`tests/test_modes_and_auth.py::test_an_illegal_account_name_is_refused_before_any_socket`
and `::test_install_id_precedence_and_origin`.

**Not verified end to end from this side, deliberately.** The wrap, the local
refusals and the offline ceiling are covered by the suite, and the live service was
exercised read-only plus one real failure path (a deliberately invalid install-id
returning `422 invalid_install_id`, mapped to actionable text). Actually minting an
account and claiming a namespace belong to the dogfooding side — a builder who also
runs the irreversible probe has graded their own work. **A shipped fix is not a
passed probe.**

## F13 — an irreversible claim had no pre-flight, though upstream shipped one

**Found:** 2026-08-11, same session · **Resolved:** 2026-08-11, 0.3.0

`registry_claim_namespace`'s docstring warned that a namespace "is claimed once and
then owns every module published under it, so this is not a step to run
speculatively" — and then offered no way to be non-speculative. The only way to
learn whether a name was free was to try to take it.
`RegistryClient.namespace_available` is public, read-only and needs no token, and
was unwrapped.

Fixed by `registry_namespace_available` in `research.py`, essentials — beside
`registry_search`, which was already the home for token-free registry reads, and in
the default surface because a pre-flight for an irreversible step belongs there.

**`valid` and `available` are returned separately, and the live registry proves why:**
it answers `test_modules` with `valid: false, available: true`. Collapsing them into
one boolean would have told an author that an illegal name was claimable.

The naming half was the sharper finding. Accounts are validated with the *namespace*
rule (`is_valid_namespace`, `^[a-z0-9]+(-[a-z0-9]+)*$`), so `test_creator` and
`test_modules` were rejected before anything else could happen — and our docstring
said only "Lowercase, hyphen-separated", which reads as a style preference rather
than a hard reject. Module names are the opposite rule, `^[a-z][a-z0-9_]*$`, which
is why a spec holds `my-ns/lactose_tolerance`. That asymmetry is now stated in
`registry_claim_namespace`, `registry_register`, `registry_namespace_available`, the
server instructions, the skill and the README, and an illegal account name is
refused locally with the pattern named, before a round trip is spent.

Pointer: `src/just_module_creator/tools/research.py` —
`registry_namespace_available`; `models.NamespaceAvailability`;
`src/just_module_creator/tools/registry.py` — `registry_claim_namespace`'s docstring.

## F9 — `lookup_citation` could not detect a fabricated PMID, and our docs said it could

**Found:** 2026-08-11, designing the search tool · **Resolved:** 2026-08-11 ·
**Upstream:** `S12`, released in compiler/enricher **0.5.4**

`CitationHint` carried `pmid_exists`, `doi`, `pmcid`, `open_access` — and no title, journal
or year. PMIDs are densely allocated across roughly 1–40,000,000, so a recalled 8-digit
number is almost always a real record for a **different** paper, and `lookup_citation`
answered `pmid_exists: true` for it. Both our skill and the tool docstring said "verify each
PMID with `lookup_citation`", a rule the surface could not enforce: fabrication is a failure
of *identity*, and that call only answered existence.

**Two things fixed it, and the order matters.** First, ours: this is the finding that put
`literature_search` in the **essentials** tier rather than extended, because discovery is the
missing half of an anti-fabrication promise the default surface had already made. Then
upstream's: 0.5.4 added `CitationHint.title` / `journal` / `year` / `first_author`, which
arrive in the same `esummary` response that answers existence and therefore cost no extra
request. Both tools now report a title, and the docs tell a caller to read it and compare.

The working rule survived the fix unchanged, for a reason that was never about titles: a
title checks an id you already hold, and only a search finds the id you should be citing.

Pointer: `models.CitationLookup`, `tools/research.py::lookup_citation`;
`tests/test_discovery.py::test_upstream_supplies_the_bibliographic_fields_identity_needs`
asserts the fields exist on the *installed* package, so the docstring's promise fails with
them if they ever go away, and
`test_an_offline_citation_lookup_withholds_the_title_rather_than_denying_it` pins that a
missing title reads as unchecked rather than as "no such paper".

## F20 — `list_tables` advertised `sources.csv`; `describe_table` and `get_template` rejected it

**Found:** 2026-08-11, authoring `assets/fto_bmi` · **Resolved:** 2026-08-11 ·
**Upstream:** `S21`, released in **0.5.4**

The done-checklist required `sources.csv`, and every route to its columns refused:
`list_tables()` named it under `sidecars`, while `describe_table("sources.csv")` and
`get_template("sources.csv")` both answered *"Unknown table kind"* and helpfully listed
eleven alternatives, none of which was what was asked for — which reads as "you invented
that filename", not "this kind is real but undescribed".

**Two separate defects, and both had to be fixed.** Upstream's: `authoring_reference()`
omitted `SourceRow` entirely, and the root cause was a level below the report —
`SourceRow.layer` and `.declared_use` ran closed-vocabulary validators with no `vocabulary=`
marker, and the guard that discovers enforcement by behaviour iterates `_ALL_MODELS`, which
the model was not in. One omission hid the other. 0.5.4 fixes both and puts `sources.csv`
in `draft.DRAFTABLE` with `(source, layer)` as its natural key.

Ours: the sidecar list in `tools/authoring.py` was a hardcoded literal while the authorable
set came from `draft.DRAFTABLE`, so one tool named a file the next two denied existed. With
upstream's half released, that literal made it *worse* — `sources.csv` appeared as a table
kind **and** as a "do not hand-author" sidecar, telling an author two opposite things.

Fixed by giving it a `_SUBJECTS` entry and removing it from the sidecar list, so all four
schema tools now answer for it. `authoring_reference`'s sidecar sentence says it is the one
fact sidecar a human writes rather than carrying an "except" clause.

What was at stake was not cosmetic: `share_alike` / `commercial_use` / `redistribution` are
three independent axes where an empty cell means **unknown** and never *permitted*, and
`sources.csv` is the only input the compile licence gate reads. An author reconstructing that
from the filename gets the licence declaration wrong in the permissive direction. The
candidate fix we rejected — restating the columns in the skill — would have been the exact
drift the "never hardcode a schema fact" rule forbids.

Pointer: `tools/authoring.py::_SUBJECTS` and `list_tables`;
`tests/test_authoring.py::test_sources_csv_is_a_table_kind_not_a_sidecar`. The related
strengthening is worth noting: `test_list_tables_covers_every_draftable_kind` asserted
`all(t.subject and t.keyed_on)`, which the placeholder fallback satisfied — so it passed
while telling an author nothing, and did not notice `sources.csv` arriving. It now names the
placeholders, verified by removing the entry and watching it fail.

## F21 — the skill's `sources.csv` rule was backwards: compliance warned, omission was silent

**Found:** 2026-08-11, compiling `assets/fto_bmi` · **Resolved:** 2026-08-11 ·
**Upstream:** `S23`, released in **0.5.4**

The skill said a missing `sources.csv` row "is a warning, not an error, so it is easy to ship
without noticing". Both halves were wrong for the literature layer, found by doing what it
said — declaring `pubmed` and `europepmc` earned *"sources.csv declares 2 source(s) no table
in this module uses"*, and deleting the file entirely was completely silent.

Upstream's cause: the orphan and undeclared checks both compared `declared` against a
`used_sources` set gathered from the `source` **columns** of the generated tables, and
`studies.csv` has no `source` column by design — the same design that already exempts the
annotation layer. So `pubmed` could never enter `used_sources` and both branches followed
mechanically.

**The harm was the incentive, not the warning.** An author who reads a warning makes it go
away, and the only way to silence this one was to delete a true row, after which the module
carried no record of the literature terms and the compile was clean. Our skill sent them to
write the row; the compiler told them it was superfluous; the tidy resolution was the wrong
one.

0.5.4 puts `literature` into the same exemption as `annotation` whenever the module's
literature evidence is `studies.csv`, and adds the converse warning: a source a fact table
*does* cite with no `sources.csv` row now reports that its terms are unrecorded. Verified on
the real asset's three rows — compliance is silent, omission warns, exactly inverted from
before:

```
0.5.4, studies.csv has rows:  []
same rows, clinvar row removed:
  ["sources.csv has no row for 1 source(s) the module's fact tables cite:
    ['clinvar'] — their terms are unrecorded."]
```

Ours was a doc fix, and the two candidates we rejected are worth keeping on record: telling
authors to omit literature rows to keep compiles clean would have optimised the warning count
and lost the provenance, and suppressing the warning in `to_findings` would have hardcoded a
judgement about which layers are joinable — a schema fact we do not own.

Pointer: `skills/create-module/SKILL.md` §"sources.csv and licensing".

## F23 — the `gene` column was unverified, and it is the column that exposes a fabricated source

**Found:** 2026-08-11, triaging an LLM-written source · **Resolved:** 2026-08-11 ·
**Upstream:** `S24`, released in **0.5.4**

`variants.csv:gene` was checked against nothing, so a deliberately wrong pairing linted
clean: `rs2252481` (chromosome 6) beside gene `NEGR1` (chromosome 1) gave zero errors and
zero warnings. `check_identifiers` did not cover it — it asked HGNC whether the *symbol* was
current and answered `state: "approved"` for `FTO` without ever asking whether `rs1421085`
is in FTO. The two questions read alike in a result payload, which is what made this easy to
believe already handled.

**Why it mattered more than an unchecked free-text column usually would.** This was the
single check that separated the honest half of a machine-written source from the fabricated
half: four of seven rows named a real gene with an rsID on another chromosome, and every
other check passed on each half separately — the rsID resolved, the symbol was approved, only
the *pairing* was false.

0.5.4 adds `IdentifierReport.gene_loci` (a `GeneLocusConflict` per disagreeing row, naming
both chromosomes) and `gene_loci_not_checked`, which exists for the same reason
`clin_sig_not_checked` does: an empty conflict list otherwise says two opposite things,
"compared everything, nothing disagreed" and "never compared". Upstream kept the granularity
at chromosome level on the argument our note made — a variant legitimately names a distal
gene (`rs1421085` sits in an FTO intron and acts on IRX3/IRX5), so an inside-the-gene-body
check would fire on correct rows until somebody disabled it.

**Adopted rather than merely available**, which is the part that closes this: our
`IdentifierReport` carries `gene_locus_conflicts` and `gene_locus_check_skipped`, and
`check_identifiers`' docstring says to read them even when `stale` is empty. Upstream's own
sentence is passed through verbatim rather than reformatted — it already names both
chromosomes and what to do — because a second wording in front of one finding is how two
answers to one question start. **The manual step is out of the skill**: triage step 2 now
names the tool instead of sending an author to a service outside the toolchain, which was the
consequence this finding was filed for.

We were right not to build the lookup here: `identifiers.py` already resolved symbols against
HGNC and `resolution.csv` already carried the chromosome, so upstream held both halves and
the value was entirely in the comparison.

Pointer: `models.IdentifierReport`, `tools/research.py::check_identifiers`;
`tests/test_discovery.py::test_the_gene_locus_conflict_check_reaches_our_model_three_valued`.

## F24 — the suite's hermeticity was a convention with no guard, and a bare `Settings()` read the real `.env`

**Found:** 2026-08-11, while adding tests for the contact-email chain · **Resolved:** 2026-08-12 ·
**No upstream half** — ours entirely

`CLAUDE.md` §6 claimed "the suite is hermetic: every fixture forces `offline=True` and
`_env_file=None`, so no test can reach the network or read a developer's `.env`." The first
half was a mechanism; the second was discipline, and it held only for as long as every
construction remembered the kwarg.

**Re-confirmed live on 2026-08-12 before fixing, and it had got worse.** `.env` by then held a
real polygon token, so from inside the suite under the real `conftest.py`:

```
JMC_TEST_API_KEY in os.environ           : False        # .env never reaches the process env
Settings(_env_file=None).test_api_key    : None         # hermetic, as documented
Settings().test_api_key                  : 'mk_live_…'  # the developer's REAL polygon token
Settings().offline                       : False        # ← worse than the finding said
```

That last line is the part the original note missed: a forgotten kwarg lost **both**
hermeticity properties, so a test could reach the network *while holding a live credential*.
Nothing failed when the kwarg was forgotten — the test simply started reading whatever the
developer happened to have configured, which is the worst failure shape available: it passes
locally, passes in CI where `.env` is absent, and quietly means something different on each
machine.

**Fixed with the mechanism the note proposed**, as an autouse fixture in `tests/conftest.py`
(`_hermetic_configuration`), in two halves because the file is not the only route:

1. `env_file` is pointed at a path that cannot exist. **Not** removed from `model_config` —
   the rejected candidate — because the product genuinely needs it: that is how one `.env`
   serves both this surface and the enricher, and breaking the product to protect the suite is
   the wrong trade.
2. The ecosystem's variables are cleared from `os.environ`, so an *exported* shell variable
   cannot do what the file no longer can.

`delenv` rather than `setenv(VAR, "")` there, which does not contradict §6's rule: that rule is
about `load_dotenv(override=False)` skipping a key that is merely present, and nothing in the
suite calls it. With the dotenv source neutralized, pydantic reads `os.environ` directly, where
absent genuinely means unset. A test that means "no credential" to a reader doing
`x or os.environ.get(...)` still uses `setenv(VAR, "")`, and running after the autouse fixture
it wins.

**The clear-list is derived, not written, and that mattered immediately.** Every field on
`Settings` is readable as `JMC_<FIELD>`, so a hand-written list drifts the first time a setting
is added — and it did, within the same change: the first draft covered the credentials and
missed `JMC_API_KEY_HEADER`, `JMC_TRANSPORT`, `JMC_PORT`, `JMC_HOST`, `JMC_LOG_LEVEL`,
`JMC_REGISTRY_TIMEOUT` and `JMC_TEST_API_KEY_HEADER`. An exported `JMC_API_KEY_HEADER` changes
what `test_the_two_instances_read_different_http_headers` asserts just as effectively as a
token does and far less visibly. Deriving removes the failure mode rather than testing for it;
only the four upstream names — read by code we do not control, so no field of ours can name
them — stay hand-maintained.

Pointer: `tests/conftest.py::_hermetic_configuration`;
`tests/test_modes_and_auth.py::test_a_bare_settings_reads_no_developer_configuration` fails on
the old behaviour by exposing the real token (verified by flipping the fixture to
`autouse=False` and watching it fail), and
`test_the_clear_list_covers_every_variable_settings_reads` pins that the list stays derived.
A companion test records whether this checkout even has a `.env`, so a green suite cannot be
mistaken for proof the leak is closed when there was nothing to leak.

## F33 — our registry floor pinned us below the fix upstream shipped, and `amend_readme` was unwrapped

**Found:** 2026-08-12, publishing `assets/longevity_2026` · **Resolved:** 2026-08-12 ·
**Upstream half:** `F27` / registry `S5`, released in **0.14.0**

The defect was upstream's — a spec-directory `README.md` never reached the module card — and it was
fixed in registry 0.14.0. What was ours: our floor said `>=0.13.0`, so `uv sync` gave us a client
without `amend_readme`, `longevity_2026@1.0.0` had an empty readme, and **our own pin was what kept
us off the fix**. Released upstream, state 2 for us — the exact case the three-states rule exists to
name.

All three pieces of the filed work list are done.

**1. The floor is `just-dna-registry>=0.14.0`**, verified the way the rule requires — by importing the
symbol from the installed package rather than reading a changelog:

```
installed just-dna-registry: 0.14.0
amend_readme present: True
```

**2. `amend_readme` is wrapped** as `registry_amend_readme`, and it earned a wrapper for the reason
the finding gave: the readme sits **outside `artifact.digest`**, so this is the one write against a
published version that spends nothing and can be redone. Everything else about a published version is
permanent.

Two refusals were worth building into it, and both are tested:

- **A path is not prose.** Upstream's `amend_readme(readme=…)` disambiguates a file path from markdown
  *by type*, and every MCP argument arrives as a string — so one collapsed parameter would let
  `readme="spec/README.md"` publish the path itself as the card's text, quietly, on a module whose
  whole problem was an unreadable card. Hence `spec_dir` and `readme_text` as separate arguments, with
  both-at-once refused.
- **An empty body is refused.** The field is last-publish-wins, so empty prose replaces what is there.
  A tool for fixing a blank card must not be able to make one.

The checks that need no credential run **before** `require_key`, matching `registry_publish`'s
order and its stated reason: sending an author to fetch a token for a call that could never have
succeeded is a dead end. The first draft had that backwards and the tests caught it — they were
written to assert refusals and instead got an unauthenticated result.

**Verified on the waiting caller rather than a fixture.** `test-sheep/longevity_2026@1.0.0` on the
polygon went from `readme` of length 0 to 6860 characters, and the artifact digest afterwards was
byte-identical to the one `published.json` recorded at publish time:

```
digest now     : sha256:809facbf…de2f
digest recorded: sha256:809facbf…de2f
unchanged by the readme amend: True
```

That check is the tool's central claim, so it is worth having actually run.

**3. `README.md` is taught.** The skill's directory layout listed `logo.png` as optional and mentioned
no readme at all, so an author following it shipped a blank card. It now names `README.md` as the file
that *becomes* the card, says what to write in it (what the module claims, which population the
evidence came from, what it does not cover), and records that `MODULE.md` is renamed on upload with a
warning while any other spelling is carried but never read.

**A record correction went upstream as registry `S8`.** Their `specfiles.py` comment and changelog
both attribute `MODULE.md` to "`just-module-creator`'s `write_module_md` tool". That tool has never
existed here — no match in the tree, and `git log --all -S` finds none in the history either. It lives
in `just-dna-pipelines`, in a file named `module_creator.py`, which is a good enough reason for the
mix-up. Their rename decision is unaffected and correct; the cost is a wrong address for anyone who
later wants the producer to emit `README.md` at the source.

## F36 — re-drafting a pre-0.6.3 ClinVar panel restores the lost rows and keeps the wrong ones, with nothing to tell them apart

**Severity:** medium · **Status: CLOSED 2026-08-19 — filed as format-tree `S45`, accepted, fixed
and released in enricher 0.6.4 the same day, installed, and adopted here in 0.10.2.** Verified by
driving a real stale-then-re-draft cycle through our own `draft_from_clinvar` and reading the
notice off the tool result, not off their changelog.

Enricher 0.6.3 fixed `multi_allelic_rsids` (upstream `S41`): the site key included `ref`, so an
ordinary ClinVar dup/del mirror pair — `A>AT` beside `ATT>A` at one position — landed in two groups
of one alt each, the rsID was never flagged as multi-allelic, both records reduced to the same
rsid-only identity, and `append_partial_rows` dropped the second as `already_present`. Upstream
measured 725 records lost over five genes, 187 of them dropping the *better*-reviewed half, and said
already-published modules "need a re-draft" while stating plainly that they had not measured that
end to end.

**We measured it, because our surface is where an author performs the remediation.** One gene,
`MLH1`, `min_review_stars=2`, against the local snapshot on installed 0.6.3, drafting three times:
once with the predicate monkeypatched back to 0.6.2 (a stand-in for a pre-fix module), once fresh
with the fix (the ground truth), and then re-drafting the first into its own directory.

| | rows | distinct identities |
|---|---:|---:|
| first draft, 0.6.2 predicate | 996 | — |
| fresh draft, 0.6.3 | 1,030 | 882 |
| re-draft of the first, 0.6.3 | 1,061 | 913 |

`added=65, already_present=965`. Against the ground truth: **0 identities missing** and **31
present that a fresh draft does not contain** — 1,061 − 1,030 = 31, and 913 − 882 = 31. The re-draft
is additive, so it adds the correct coordinate-keyed rows *beside* the collapsed rsid-only rows
rather than retracting them, and the module then states both the right answer and the wrong one for
the same locus. Those 31 are exactly the rows carrying `S41`'s downstream consequence: the surviving
rsID resolves onto both loci and renders the dropped record's coordinate under the survivor's
`clin_sig`, gene and condition.

**The reason it is worth an `F` rather than a changelog line: the stale rows are not findable.** The
obvious predicate — an rsid-only row whose rsID also appears on a coordinate row — finds **0 of 31**,
because `draft_gene_panel` writes no `rsid` onto a coordinate-identity row (327 such rows in both
drafts, none carrying one). No column separates a stale row from a legitimate rsid-only row, so an
author who reads "re-draft" as "re-run the drafter" gets a module worse-formed than either the one
they had or a fresh one, and nothing says so.

**Mitigated as advice, deliberately not as code.** The docstring now says to draft into a *fresh*
directory and reconcile, and says why re-running over the existing file looks like it worked. We do
not attempt detection: we would have to re-query the snapshot to know which rsIDs the current
predicate flags, which is `draft_gene_panel`'s own job and where the fix belongs. Our upstream
candidate is that `append_partial_rows` name those rows on the draft report — it already holds both
halves at merge time — and explicitly **not** that it delete them, since by re-draft time a human may
have curated the `genotype`, `state` and `conclusion` on a drafted row.

**The contrast that names the condition, measured the same day.** The equivalent probe on
`clinpgx_draft` for `S44`'s genotype-gate widening — with a stand-in gate deliberately *broader* than
0.6.2's, so 12,410 rows where the fix gives 18,895 — re-drafts to **18,895 rows, 0 stale, 0 missing**,
exactly the fresh draft. `S44` *skipped* rows; `S41` *wrote them under an identity that has since
moved*. Only the second leaves anything behind, which is why `draft_from_clinpgx` carries the opposite
advice in its docstring and why the two notes must not be collapsed into one rule about drafters.

**How it closed.** `clinvar_draft._superseded_rsid_rows` now names those rows after the append,
counted and aggregated through the house `examples` helper, reading the written file back through
`DraftReport.path`. Confirmed arriving through our tool on the same MLH1 cycle that produced the
numbers above — `added=65, already_present=965`, and the notice naming **31 rows** with five rsIDs and
"and 26 more".

**Our candidate was accepted in substance and corrected on location, and the correction is the part
worth keeping.** We proposed `append_partial_rows`, reasoning that it holds both halves at merge time.
It holds the *file* but not the *predicate*: it is the compiler's generic drafting helper, shared by
every provider, and teaching it about rsIDs would put a source's identity rule into the tier that must
not carry one. The rule belongs in `clinvar_draft`, where the source convention already lives. Worth
remembering the next time we name a layer in a suggestion — "it has the data" is not "it is the right
tier".

**Report-and-never-remove was upheld for our reason**: by re-draft time a drafted row is authored
material, a human may have curated its `genotype`, `state` and `conclusion`, and deleting curated work
to repair a drafting defect is a trade only the author can make. Our fresh-directory advice went into
their reference as the cleaner remediation, with the notice framed as the net for an author who
followed the shorter instruction.

**One thing upstream left open and it is ours to watch.** Neither side re-measured the downstream
label errors — both established only that the rows carrying them survive a re-draft. If a module
drafted after 0.6.4, with its superseded rows deleted, still shows mislabelled expansions, that is a
separate defect and upstream wants it as its own item.

**Still not guarded by a test here, deliberately.** Reproducing it requires monkeypatching an
upstream private predicate to manufacture the old behaviour — a fixture for someone else's
regression, which would fail the day they rename the function and would be testing their fix
rather than our wrapper. Upstream carries three tests for it, including the MLH1 measurement
asserted as a relationship. Ours is the pass-through, and the warning list is already covered.

---

## F48 — a reversed rule reached the docstring and not the message the agent reads while acting

**Found:** 2026-08-20, remediating a real module's quotes · **Resolved:** 2026-08-20, `fdbc5f9`

`CLAUDE.md` §2 reversed the machine-located-quote prohibition, and `211dac5` corrected
`fetch_fulltext`'s docstring to match: *"Retrieve a paper's text so you can read it — and you may
quote it."* The **finding emitted on every retrieval** was not corrected. `discovery._NO_PASSAGE_NOTE`
still read *"a machine-located quote asserts a reading that did not happen. Locate the passage
yourself."*

So the tool handed over the article, told the caller in its description that quoting was
legitimate, and told the same caller in the payload that it was not — the second one arriving
attached to the text itself, at the moment the decision is actually made. Found by being that
caller.

Two smaller sites carried the same inherited claim: `describe_table`'s gloss that
`attestation_bearing` cells *"assert that a **human** read something, so filling one from a fetched
document states something false"*, and `discovery.py`'s own module docstring, whose *never extract a
passage* rule is still correct behaviour and rested on the retired reason.

Fixed in `fdbc5f9`. The note now carries what survives — locate it yourself because relevance to a
row is a judgement about a row nothing here has read; never the article's title, with the
one-string-per-PMID signature named; and the pairing-check cost stated rather than used to refuse.
`discovery.py`'s prohibition keeps its behaviour and gets a reason that is ours: a tool-picked
sentence would be pasted unread, and that is the actual failure.

**The general lesson, and it is not fixed.** A policy reversal reaches docstrings because docstrings
are where a reviewer looks. It does not reach constants like `_NO_PASSAGE_NOTE`, `SourceLicenseNote.note`
or a `Field(description=...)`, which is where an agent reads it under time pressure. Nothing pins the
two against each other, and a grep for the retired sentence was what found this — cheap, and worth
running after any §2 change.

Pointer: `src/just_module_creator/discovery.py`, `_NO_PASSAGE_NOTE` and the module docstring;
`src/just_module_creator/tools/authoring.py`, `describe_table`.
