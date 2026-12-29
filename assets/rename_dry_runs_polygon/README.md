# The two rename tools, dry-run on the polygon — and the handle that deletes itself

`registry_rename_account` and `registry_rename_namespace` both default to `dry_run=true`, so the cheap
first arm is free: the registry returns its report and changes nothing. Run 2026-12-29, 19:35Z–19:49Z,
plugin **0.48.70**, Claude Code 2.1.358's own server, **polygon 0.45.2**. Answers: `answers_0_48_70.json`.

## What held

| claim (from the docstrings) | answer |
|---|---|
| *"`dry_run=true` (the default) returns the registry's report and changes nothing"* | **PASS**, both tools. `registry_whoami` read before the first dry run and after the last is identical: account `sheep`, namespace `test-sheep`, the org and its namespace unchanged, no alias minted. |
| *"the old handle stays reserved to you"* | the report carries `aliases: ["sheep"]` — the reservation is visible before you commit to anything |
| *"Rename a namespace you own"* on an **org-owned** namespace | **works through the personal token**: `test-sheepfold-pgx` is owned via `org:test-sheepfold`, and the call went through, the `namespace` argument doing double duty as the saved-account picker |
| *"each version whose manifest `owner` names you is amended"* | **true, and wider than it sounds**: the amend set is every manifest naming any handle the account has held, 190 versions here. `versions_unattributed` is a **subset** of that list, not an exclusion from it — see the correction below |

## What it found (F343): a `test-` handle is taken on the polygon without a word

`registry_rename_account(new_name="test-sheepdog", dry_run=true, target="test")` returns a report
**identical** to the one for a plain `sheepdog` apart from the name. `warnings: []`. Nothing in the tool's
answer, and nothing in its docstring, says what the registry's own reference says plainly:

> `registry purge-test-data` deletes accounts whose **current** handle starts `test-`, so an account
> renamed into one is an account a routine purge removes.

The purge's own code is blunter: it sweeps *"Accounts (users **and** orgs) whose handle is prefixed"*, and
what goes with the account is *"keys, memberships, org links, retired handles"*. Modules in a namespace of
that account **without** the prefix are listed and **kept by default** — upstream's wording is *"modules in
a namespace of its own without the prefix are listed, and kept by default"*. (Corrected 2026-12-29: this
README first said the purge takes the modules of every namespace the account owns, which overstates it in
the direction that makes the finding sound worse than it is.)

**Why this one bites here and not in theory.** The polygon is where this plugin tells every author to put
everything: `module-publish` and `server.INSTRUCTIONS` say to prefix the namespace *and* the module name
`test-` on a first rehearsal, precisely so `purge-test-data` collects them. An author who has just learned
that rule, looking at an account called `sheep` among a dozen `test-` things, has every reason to tidy it
up — and that one call, with `dry_run=false`, arms the routine cleanup against their own account. Upstream
gates it on production (`allow_test_data`, plus a warning in the response); on the polygon there is no
gate, no warning, and our docstring never mentions the purge at all.

The namespace tool has the same hazard pointing the other way: rename a namespace **out of** `test-` and
its rehearsal data stops being collectable, which is how a polygon fills up with data nobody sweeps.
Neither direction is named in either docstring.

## Two smaller gaps in the same two texts

- **`max_handle_aliases`.** *"The old handle stays reserved to you"* is true until the fourth rename:
  upstream refuses a self-service rename once the account would hold more than `max_handle_aliases`
  (default 3) retired handles, `409 alias_limit_reached`. Renaming back to one it already holds is always
  allowed. Our docstring states the reservation and not its ceiling.
- **`versions_unattributed`.** 160 of this account's 190 versions come back in a list our surface never
  explains. Upstream's reference says they are *"the versions with no recorded publisher (successors
  `registry upgrade` minted, versions from before 0.9)"*. An author reading our report sees two long lists
  of version ids and no way to tell what the second one means for them. **Corrected 2026-12-29**: it is a
  *subset* of `versions`, built as `[v for v in mine if v["published_by"] is None]`, and every one of them
  is amended — the amend set is *"every manifest naming any of this account's handles"*. This asset first
  subtracted one list from the other and reported that only 30 versions would be amended. That was
  arithmetic on an assumption about two field names, not a reading of what either means, and the lead
  caught it. The gap that stands is the one the number was meant to illustrate: our surface returns the
  field and explains nothing.

## What is not measured here

- **The live arm of either rename.** Not run, and not for want of nerve: `sheep` is this seat's only
  registry identity, every `test-sheep/*` rehearsal in these assets hangs off it, and the lead's
  `scripts/release.sh` rehearses on the polygon under it — a live rename is a change to a peer's working
  surface, not a probe. So the claims that need an applied rename — *"each version keeps its digest,
  content signature and signature"*, *"the old name becomes a permanent alias, so `old/module` links keep
  resolving"*, and *"Running the same rename again finishes versions listed under `failed`"* — stay
  unmeasured (**U22**).
- **The empty namespace was no substitute.** `test-sheepfold-pgx` is disposable and could have been
  renamed live, but it holds no module, so the alias claim would have had nothing to resolve.
- **The production half.** *"A `test-` name is refused on production, as at a claim"* needs a production
  credential this seat does not hold and must not hold (U20).

## What it broke on the old behaviour

Nothing: both tools behave as their docstrings say. What this probe breaks is the reading that a dry run
is the whole safety net. The dry run tells you what would move; it does not tell you that the name you
typed is the one a cleanup job looks for.

## Rechecked on the shipped 0.48.71

2026-12-29, 20:45Z–20:52Z, installed consumer copy, own stdio server, polygon still 0.45.2. Answers:
`answers_recheck_0_48_71.json`. The fix lands on the arm an author meets first — the **dry run** — because
the sentence is computed locally rather than waited for from the registry (`warnings` stayed `[]` in all
three arms).

| arm | 0.48.71 |
|---|---|
| account → `test-sheepdog` | *"…the operator's `purge-test-data` sweep would **delete this account itself, with its keys and memberships**. The `'test-'` prefix is for namespaces and module names; an account to keep needs a name without it."* |
| account → `sheepdog` (control) | no purge sentence; same report, 190 versions, `aliases: ['sheep']` |
| namespace `test-sheepfold-pgx` → `sheepfold-pgx` | *"…the sweep no longer collects what is in it: delete rehearsals there yourself."* |

Note the fixed text says only what the purge does, and does not repeat my overstatement about modules.

**Read, not run**: in both tools the note is concatenated outside the dry-run ternary, so it reaches the
applied message too. The applied arm stays U22.

**Not reached**: a namespace rename *into* the prefix. It needs an unprefixed namespace on the polygon, and
claiming one to produce the arm would leave exactly the uncollectable rehearsal data this finding is about.

**Seen, not filed**: our account note fires on `test-a` → `test-b` too, where the rename changes nothing
about the sweep (upstream's `purge_reaches` returns `None` there). What it says is still true of the
account; it is just not news.

**Upstream moved the same evening**: the liaison filed the polygon half as registry **S52**, and their tree
already carries `testdata.purge_reaches`, whose docstring names S52 and says *"through 0.45.2 the sentence
about the purge went silent"* on the instance where the purge is the routine.

## The two call sites the first recheck missed (and F344)

F343's fix touched four calls, not two: `registry_rename_account`, `registry_rename_namespace`,
`registry_create_org` and `registry_register`. The recheck above covered the renames. The other two,
2026-12-29 22:0xZ, 0.48.71:

- **`registry_create_org(name="test-sheepfold-f343", target="test")`** — live on the polygon, since this
  call has no dry run. The warning fires. It also calls the organisation *"this account itself, with its
  keys"* and tells the author that *"an account to keep needs a name without it"*, which for a rehearsal
  org on the polygon is backwards: being collected is what the prefix is for. **Filed as F344.**
- **`registry_register`** — **read, not run**. `auth.py` computes the note from `granted`, the handle the
  registry actually issued, not from the one asked for, which is the right input: the registry may reissue
  an existing account for a known install-id, and the note then describes what the author really holds.
  Running it would mint a second polygon account and a second saved token on this machine, which is more
  registry and local state than the arm is worth; the reading is stated as a reading.

**Left on the polygon**: the organisation `test-sheepfold-f343`, prefixed so `purge-test-data` collects
it, beside `test-sheepfold` and its empty namespace `test-sheepfold-pgx`.
