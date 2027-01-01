---
name: module-publish
description: >-
  Publish a module: rehearse on the polygon, read the verdict, then promote to the catalog on an explicit yes. Production is immutable and claims your data by hash, so the rehearsal is the part that is meant to go wrong.
  Triggers: "publish", "release it", "put it in the catalog", "send it to the registry", "rehearse", "polygon", "claim a namespace", "registry token", "yank", "unpublish", "is it published", "promote to prod", "version bump".
---

# Stages 7–8 — rehearse, then publish

**Lifecycle stage:** 7 (rehearse) and 8 (publish).

Getting a module into a catalog without spending something irreversible. **The polygon exists because
on production a botched publish is permanent in two ways at once.**

## Two registries, and every registry tool takes a `target`

| | `target="test"` — the polygon | `target="prod"` — production |
|---|---|---|
| what it is | where a publish is a **rehearsal** | the catalog everyone installs from |
| `test-` namespaces / `test_` module names | accepted | `422 test_data_on_prod`, at the claim as well as the publish |
| deleting what you published | `registry_delete_version` / `registry_delete_module` | not possible — `yank` delists and does **not** free the content claim |
| renaming a namespace | `registry_rename_namespace`: every version moves, the old name stays an alias; dry run first. Into `test-` the operator's sweep deletes the whole namespace, out of it nothing there is swept | the same; a `test-` name is refused |
| renaming your account | `registry_rename_account`: each manifest's `owner` is amended, nothing changes identity, the old handle stays yours, a namespace spelled like it renames too; dry run first. **Never to a `test-` name**: see [Rehearse](#rehearse) | the same; a `test-` name is refused |
| a namespace a team shares | `registry_create_org`, then `registry_create_org_namespace`: members publish by their role in the organisation. `registry_whoami` lists your organisations (`orgs`) and the namespaces you reach through them (`member_of`), and the saved account keeps such a namespace. No call deletes an organisation | the same; this plugin refuses to claim a `test-` namespace there, or to create a `test-` organisation, as the registry does from 0.46 |
| who may publish there | `registry_members`: list, add, re-role or remove the members of a namespace or an organisation; even the listing needs a token | the same |
| the funding link a card shows beside your handle | `registry_profile`, for you or an organisation you own; only the fields passed are sent. Cards show the account handle, never `display_name` | the same |
| default for writes | **yes** | only when you ask |
| default for catalog reads | **none — `target` is required on every tool that reads a catalog**, `compare_to_published` included | **none — `target` is required** |

**Nothing is shared between them.** Separate databases, so an account, a token and a namespace exist on
one instance only, and promoting a rehearsal means **publishing again** with `target="prod"`.

**A polygon result is never evidence about production.** Its namespace table, its catalog and its
duplicate-content rule are its own — the polygon scopes `duplicate_content` to the publishing account,
so a rehearsal cannot prove somebody *else's* identical data would be refused.

`registry_health(target=…)` confirms you are pointed where you think you are: **both instances report
their own mode**, so a target is verified rather than declared, and a publish aimed at the polygon that
would land on production refuses before spending anything.

**Read `contract_compatible` on that answer, not `status`.** A registry serves one `just-dna-format`
contract and refuses a client on a different `0.x` minor — but only on the guarded calls, so an
instance in that state answers health, search and whoami normally and refuses every publish. `false`
means stop: no edit to the spec and no recompile changes it, and the repair is a deployment upgrade or
a client pinned to the contract the instance serves. `null` means the deployment did not say, which is
not a pass.

## Three pre-flights that cost nothing

```
registry_is_published(target="prod", spec_dir="spec", namespace="ns", name="m")  # held by ANOTHER module?
registry_check(namespace="test-ns", name="m", spec_dir="spec", target="test")
registry_validate(...)                                    # the same call without the network tier
```

`registry_check` is the full dry run: the server's own publish gates, **without spending a version
number**. It answers two things your machine cannot — whether `module.name` matches the path, and
whether identical authored data is already published under someone else's name.

**It is also the one call that is rationed, so never fire it in a batch.** Every registry write sits
on a per-account bucket that refills by the hour, and the dry run's is the smallest by design: it
spends the deployment's shared standing with gnomAD and NCBI, and the instance runs one dry run at a
time. Eleven `registry_check` calls at once (2026-09-20) measured one verdict, four `503 enrichment_busy` and six
`429 rate_limited` — both about the instance, neither about the module. For a batch, `registry_validate`
each module (its own, larger bucket) and spend a dry run only where the network tier matters; re-run a
throttled call later, one at a time. The refusal names the bucket it hit.

**Read the verdicts as three-valued, because they are:**

- **`verdict: null` is not a pass.** The dry run never reached one — an invalid spec, or no token. The
  errors beside it are already the answer.
- **`module_level_clear` means "nothing module-level blocks this"**, never "it will publish". It covers
  three gates and excludes the network tier entirely.
- **`verdict: false` beside `rerun_rather_than_fix` means RE-RUN.** A strict publish against an
  unreachable Ensembl really does refuse, and the variants may be perfectly findable. **Changing the
  spec here is how real rows get deleted.** Unless `next_step` says other blockers stand too: then a
  re-run clears only those rsIDs.
- **An unresolved position names its cause in `unresolved_causes`**, where the registry gave one, and
  each `unresolved:` line carries the remedy: a genotype on the other strand, alleles the source does
  not offer, two authorities placing an indel differently (author the coordinate), no variation in
  dbSNP. Those are answers, so a re-run repeats them; only `unreachable` and `unanchored` are transient.
- **`unchecked` is worth reading on a green run.** A `clin_sig` check the operator has no snapshot for
  never blocks a publish and is not a passed check either.
- **`passes` says which optional passes ran.** Silence about a pass means it found nothing only beside
  `ran`. `literature=true` is the one to ask for before a first publish: it names PMIDs that do not exist
  and papers quoted by their own title.
- **`non_blocking` too.** Identifier findings never move the verdict, because a publish does not run
  that pass — but `gene_locus_conflicts` living in there is the clearest sign of a fabricated row.

## Onboarding: two secrets that exist nowhere else

`registry_register` needs no token — **it makes one**, which is why it is the single registry write
that is not itself token-gated. Onboarding is self-service, gated only by a proof-of-work install-id
ground locally in about a second.

```
registry_register(account="my-name", target="test")
```

It hands back **the token and the install-id, and saves both on this machine by itself**, with the
account's namespaces, before it answers. `registry_accounts` lists what is saved: every account on
each instance, its namespaces, and whether its token was still good when the server last started
(`valid`, `invalid`, `unreachable` or `timeout`, with the time). **Read that before spending a call to
find out.** A token in the environment (`JMC_TEST_API_KEY`, `JMC_API_KEY`, with `JMC_INSTALL_ID`) is
saved at start by the server itself; one held from elsewhere goes in with
`registry_accounts(action="add", target=…, token=…)`, which asks the registry whose it is.

**Which token a call uses is decided by the namespace.** A publish, check, yank or delete names a
namespace, and the saved account that owns it is used; a call naming none (`whoami`, a claim) uses the
instance's default account. When nothing matches, the tool refuses with the saved accounts listed —
**ask the author which one**, then `authenticate` with it or `registry_accounts(action="set_default")`.
A claim records the new namespace on the account that made it, so the next publish there needs no
choice.

- **The install-id is the account's only recovery path.** There is no email and no admin. Re-registering
  that same id reissues a key for the same account; registering again *without* it creates a
  **different** account and leaves the first unreachable.
- **Register on each instance with the same install-id.** They are separate accounts either way, but
  reusing the id keeps them recognisably yours. A token is only ever a credential for the instance that
  issued it — presenting the production key to the polygon fails as an unknown key rather than degrading.
- **The account name is not a secret and needs no saving.** `registry_whoami` reports it from the token,
  and re-registering with the same install-id returns the account that id already owns and **ignores**
  the `account` argument. So a second register will not rename an account, and it mints a fresh key
  every time — the last one you saved is the one that works.
- **Never paste either into a module, a fixture, a commit or a note.** The saved state is outside the
  tree, owner-only, and backed up before every change; everything else here is not.
- **A token that leaked is replaced, not kept.** `registry_rotate_key(target=…)` trades the key in use
  for a new one: the old key stops working at once, and the saved account takes the new one. Add
  `revoke_others=true` when you cannot tell where else the account's keys went; it revokes every other
  key of the account, other machines' included, so each of those needs a fresh one. A key held only in
  the environment cannot be updated there: the reply hands over the new one, once, to put back.
- **`forget` deletes a saved account.** Ask first. The backup keeps it, but an author who does not know
  that has lost the install-id as far as they can tell.

**Names split two ways and both rules are enforced, not normalised.** An account or namespace is
lowercase letters and digits with single hyphens — `my_ns` is rejected. A *module* name is the opposite,
`[a-z][a-z0-9_]*`, so it takes underscores and rejects hyphens. Hence `my-ns/lactose_tolerance`.
`registry_namespace_available` costs nothing and reports `valid` and `available` **separately**, because
the registry will call an illegal name "available"; claiming one cannot be reversed.

## Rehearse

```
registry_namespace_available("test-my-ns", target="test")
registry_claim_namespace("test-my-ns", target="test")
registry_publish(namespace="test-my-ns", name="test_my_module", version="1.0.0",
                 spec_dir="spec", changelog="…", target="test")
registry_get_module("test-my-ns", "test_my_module", target="test")   # read back what the server made
registry_delete_version("test-my-ns", "test_my_module", "1.0.0", target="test")
```

**For a first module, prefix the module name as well as the namespace.** `purge-test-data` matches by
prefix on **both** halves, so an unprefixed module name inside a prefixed namespace is litter nobody
sweeps — and a first-time author is precisely the person who will not come back to run
`registry_delete_module`. **The registry requires `module.name` in `module_spec.yaml` to equal the
`name` you publish** (`422 name_mismatch` otherwise, prefix or not), and `registry_publish` refuses the
mismatch before uploading: set `module.name: test_my_module` for the rehearsal, and back to
`my_module` before publishing for real.

**The prefix is for namespaces and modules, never for your account.** The same sweep deletes an account
whose own handle starts `test-`, with its keys and memberships. On the polygon the registry warns when a rename does this, and not when a
registration does; `registry_register` here says it. Production refuses a new `test-` account from 0.46. Keep the account's handle plain, however many `test-` names sit under it. An organisation
is swept too, which is what a rehearsal one on the polygon wants: no call deletes it by hand.

**Rehearsing under the name you will actually publish** is the most faithful rehearsal there is and is
accepted on the polygon; the consequence is that the operator's sweep will not collect it, so delete it
yourself. For a first module, trade that last scrap of fidelity for a rehearsal that cleans up after
itself.

**You upload the spec, not the parquets.** The server enriches, strict-compiles and stores the artifact
itself, which is why a published digest is **trusted rather than claimed**. `registry_publish` also
re-runs `validate_module(strict=True)` locally first and refuses rather than shipping a spec the server
will reject. **The server's enrich does not fetch PGS Catalog terms**: a module whose `pgs.csv` binds a
`model` to a Catalog score uploads its `catalog_score_terms.csv` (filled by `enrich_module` online, with
`use`), and without it `registry_publish`, `registry_check` and `remote_derive` refuse it as `invalid_spec`
(registry 0.39, its D3). A spec over the 25 MiB transfer bound goes up with `pack=true`, one compressed archive
in place of loose files; an instance older than registry 0.27 refuses it, and `registry_health` shows
what each one runs.

**Read the rehearsal back.** What came back is what a consumer sees; the card, the readme projection and
the resolution facets are all server-side. On the card, read `quotes_found` against `quotes_checked`,
never against `quotes_authored`: the difference between authored and checked is how many quotes no
retrieved text settled either way, not quotes that were looked for and missed. A card compiled before
`quotes_checked` existed shows it null; there, `abstract_only_count` above zero is the only sign.

**Give the author the link.** Every successful `registry_publish` returns `data.page_url`, the module's
page in that registry's web console: polygon for a rehearsal, catalog for a promotion. Paste it into
your reply verbatim and say which registry it is. For a rehearsal that page is the thing to look at before
deciding on production. It opens on the module's latest version, so after publishing an older version
the one you just published is on the page's version list.

## Promote

```
registry_register(account="my-name", target="prod", install_id="…")   # the SAME install-id
registry_whoami(target="prod")                        # the first call that actually checks the token
registry_namespace_available("my-ns", target="prod")  # read-only, no token
registry_claim_namespace("my-ns", target="prod")      # once, and it cannot be undone
registry_publish(namespace="my-ns", name="my_module", version="1.0.0",
                 spec_dir="spec", changelog="…", target="prod")
```

**Both production calls need an explicit yes, and what needs it is the irreversibility, not the
worthiness.** A version is immutable *and* its authored rows are claimed by a **name-independent content
hash that `yank` never releases** — so a botched publish spends the version number **and** the right to
publish that data under any other name. There is no overwrite, no cleanup and no admin to appeal to. Put
that cost *in* the question and name which of the two calls you are asking about.

**"Publish it" from someone who has not been told there are two registries still means: say so.**
Explain the polygon in one sentence, rehearse there, then ask about production as its own decision.
That is a rule about being clear, not about stalling.

### Do not turn "are you sure?" into "are you worthy?"

**An honest AI-authored first version belongs in the catalog.** An agent that keeps withholding
production because the module feels thin is enforcing a bar that does not exist — usually against a
person who cannot argue back on the genetics. Trust accrues afterwards, from use and from later
contributors, and none of it can start before the module is published.

**There is no versioning contract.** `2.0.0` does not mean reviewed, `1.0.0` does not mean unreviewed,
and no agent may withhold a publish or a bump waiting for a milestone that does not exist.
`module-revise` has the whole of it.

### And when it genuinely is good, say so

The default is against **assuming**, not against **advocating**. When both halves below are true, raise
production yourself rather than waiting to be asked.

**Half one — the catalog is actually missing it.** Not a guess; a call. `registry_search(target="prod",
gene=…)` and `registry_search(target="prod", query=…)` — the reads take no default, so production is
something you state. If something overlapping exists, read it
with `registry_get_module` — the honest options are then extending it or saying why yours differs, not
publishing a near-duplicate.

**Half two — the module clears every bar, and these are checks rather than impressions:**

- `validate_module(strict=True)` **and** `compile_module(strict=True)` pass, with `fully_resolved: true`
  read beside `resolution_subjects`;
- every weighted row has a coordinate, and `resolution.csv` was **produced**, not authored;
- every PMID came out of a `literature_search` result whose **title you read**;
- a licence is declared and `licensing.csv` covers every source cited, honestly filled or honestly blank;
- **no row's `state` or `direction` was settled by guessing** — having *dropped* rows for that reason is
  evidence in favour;
- a polygon rehearsal was published and **read back**;
- `authorship` declares the kind honestly.

**Not on that list: whether a specialist would endorse it.** That is a question a later reviewer answers
in their own entry. A module that waits for it waits forever, because a reviewer arrives *after* there
is something to review.

**A green check is evidence only where it is `independent`.** A check record whose `independence` is
`self_consistent` compared the values with the source they were copied from (the verification dossier), so
count it as unchecked when you judge a module for the catalog.

**Underrepresented is necessary and nowhere near sufficient.** A stub occupies the search result a real
module would have had. The bar that applies is honesty, and failing it looks like: a `state` settled by
guessing, a PMID recalled rather than searched, a licence flag written `false` where the terms were
merely unknown, a coordinate authored beside the `resolution.csv` that verifies it, or an `authorship`
block that does not say an agent wrote it. Each ships a module that *looks* checked and is not.

## What publishes that you did not intend

**Keep exactly one logo in the spec directory.** Discovery sorts `LOGO_EXTENSIONS` and takes the
first hit, so **`jpeg` beats `jpg` beats `png`** — a directory holding two ships the jpeg and does not
even copy the loser. `verify_manifest(check_logo=True)` will not report a missing logo — an absent file
is not a failure there — so confirm the logo you meant is the one that got uploaded.

**A stray file under `logs/` publishes silently.** Any `*.log`, and since 0.8 the text, JSON and images there, is swept up by every compile and published **with no
opt-out**, and real bundles carry system prompts and local paths — a measured submitted transcript
runs to 450 KB with single lines past 8000 characters. It is the one subtree whose contents are kept
verbatim, and a published version is immutable: `yank` delists without removing.

**`review_logs(spec_dir)` shows you what would travel**, and `registry_publish` appends the same
warning to its own result, so nothing publishes a log unseen. It **reports and never strips** — a log
is a provenance record, and publishing a flagged one is often the right call. The question it asks is
narrow: *would you be surprised to see this in the catalog?* An honest hand-written run log comes back
clean; the calibration case is `assets/logs/quote-remediation.log`, which really did travel to two
rehearsals and flags nothing.

**Two modules differing only in `weighting:` are `409 duplicate_content`**, because that block sits
outside `content_signature`. Declare it at scaffold time — [`module-start`](../module-start/GUIDE.md).

**The gate stops a second name, not a second version.** `weighting:`, the README, `authorship:` and the
verification record are all outside the content claim, so a revisit that only declares the weight
scale, adds an authorship entry or re-runs the checks leaves `content_signature` as it was. Published as
a later version of **the same module** it goes through; the same rows under another name are refused.
`registry_check` shows the first in `published_as` and only the second in `published_elsewhere`. A
README alone still needs no version: `registry_amend_readme` exists for that.

**Do not manufacture a change to get past a refusal.** Any trivial row edit defeats the hash, and the
resulting module looks identical to an honest one: same green compile, same provenance record, same
closure, and nothing flags it. If the rows are held under another name, publish a new version there, or
leave it unpublished and record why. An agent measured against "modules published" will feel the pull
here, which is exactly why it is written down.

## Prose costs no version

Changelog, logo and readme each have an amend endpoint (`registry_amend_readme`, and `registry_amend_version`
for the changelog and logo), and the card's subtitle has `registry_set_subtitle`, module-level, overriding
`module.description` without touching the spec. None moves a digest or the content claim. **Do not spend a
version on prose.** Making the picture itself, and placing it, is [`module-logo`](../module-logo/GUIDE.md).

**Version deliberately.** A rebuild that changes the compiled shape moves `artifact_digest` and needs a
version either way; a rebuild that changes *what variants are in the module* or how they are grounded is
a **major**, because someone pinned to the old major would silently receive different content. Write the
changelog as a continuation of the previous one, not a fresh "initial release" — and remember a changelog
is a claim: the catalog contains an unrecorded rewrite of 990 rows and its unrecorded revert, both
described as something else.

**Bump `module.version` in `module_spec.yaml` to the version you publish.** The registry publishes under
the call's `version` and ships the spec as written, so the next author who downloads it reads the spec's.
`registry_publish` refuses when the two differ, and when the call's `name` differs from the spec's
`module.name` at all: the registry refuses that too, a `test_` rehearsal name included. Nothing is uploaded; edit the spec and publish again.

## What needs a pilot, and what you may simply fix

**Apply it and say nothing:** renaming `logo.jpeg` to `logo.png`; clearing a stray `logs/*.log` out of the
spec directory before publishing; deleting your own polygon rehearsal; fixing a readme through the amend
endpoint rather than a version.

**Surface it, and let a pilot settle it:**

- **Whether to spend a production version.** Irreversible in two ways; always an explicit yes.
- **Whether a near-duplicate should be extended instead of published.**
- **What the changelog says.** Nothing derives it and nothing checks it.
- **Which name to rehearse under**, and therefore who cleans up.

## What this stage cannot do

**Nothing un-publishes.** `yank` delists a version; it does not remove it and does not release its
content claim.

**Nothing notifies a consumer that a new version exists.** No badge, no SemVer comparison anywhere in
the install path.

**A rehearsal cannot prove a production outcome.** Different database, different duplicate scope,
different namespace table.

**The registry will not read your attestation as a verdict**, and cannot: it compiles the spec itself
but cannot reproduce offline what your enricher saw against live sources.

## Symptoms

`../module-101/references/SYMPTOMS.md` maps upstream message text to cause and action. Here the
messages are mostly the registry's:

- `422 test_data_on_prod` — a `test-` namespace or `test_` module name aimed at production, refused at
  the claim as well as the publish.
- `409 duplicate_content` — this authored data is already published under another name.
  Check `weighting:` before assuming it is the rows. On the polygon, `registry_delete_version` on every
  version it names frees the claim; on production nothing does, so publish a new version of the module that holds them.
- `409 version_exists` — this module already has that version number, yanked ones included. If an earlier try
  lost its answer it may have landed: call `compare_to_published` with the namespace, name and version. It landed
  if `content` and every one of `files` read the same; `content` alone also matches an older version with the
  same rows. Otherwise take another number; on the polygon `registry_delete_version` also frees this one.
- *"the registry rejected your token"* — usually the wrong instance's token, not a broken account.
- `422 too_many_variants` from `just-dna-pipelines`' `marketplace check` — that check declining to run,
  never a verdict on your module.

## Where to go next

| You need | Load |
|---|---|
| **running it on a genome without publishing at all** | `module-install-local` — a different seam, not a substitute for the polygon |
| the closure and the record the card projects | [`module-close`](../module-close/GUIDE.md) |
| publishing a second version | `module-revise` |
| what the download layouts look like | [`module-tables`](../module-tables/GUIDE.md) → `references/LAYOUT.md` |
| what the card renders from | [`module-tables`](../module-tables/GUIDE.md) → `references/readme.md` |
| the client surface and the operator commands | `../module-101/references/CLI.md` |
