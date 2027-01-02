# UX tester — working memory

Read this to resume dogfooding cold. It is the tester's state, not a spec: what the
role is, what has been established, and what was in flight. Everything durable has
already been filed in `dogfooding.md`, `just-dna-format-pending-fixes.md` or upstream —
this file is the thread connecting them, and it should stay short enough to stay true.

## The role

**Use the shipped surface for real work and report what is missing. Do not fix it.**
A second agent implements; this seat tests. That split was set deliberately on
2026-08-11 ("The second agent will fix it, you stay in tester role") and it is the whole
value of the arrangement — the moment the tester patches the thing, nobody is left
experiencing the product.

The tango: probe → hit friction → record it → hand over → user reloads → probe again.

Two rules do most of the work here:

- **Reaching for a script to get around the tooling is the finding.** Not an obstacle to
  route around — the signal that the product is missing something. Stop and write it up.
- **File upstream findings the moment you find them.** Not after the probe finishes, not
  batched at the end. A note that arrives after the release window buys nothing.

Attack claims, not gaps. A documented deferral is a decision; what counts is where a
docstring or doc *promises* something the code does not do.

## Credentials — polygon: yes. Production: none.

**As of 2026-11-07**, read with `registry_accounts(action="list")`, which is the call to make rather than
trusting this line. There is one saved account: `sheep` on the polygon (`target="test"`), namespace
`test-sheep` claimed, the default for that instance. It lives in the plugin's `state.json` (0.47.0+), not in
`.env`. `JMC_TEST_API_KEY` and `JMC_INSTALL_ID` in `.env` are the fallback that the 0.48.0 start-up import
copied in. **Production: no account, no token, nothing claimed.** A prod call refuses before sending anything,
and that refusal is the 0.48.1 behaviour probed today.

The install-id is a proof-of-work string and the account's only recovery path; it exists nowhere else.
Destroying it is the person's call, never this seat's. How to obtain and save a token is
`skills/module-publish/SKILL.md`'s job. Read it there, don't restate it here.

**Two instances, no shared database**: an account, a token and a namespace live on one only. Production
refuses `test-` data, a publish there is immutable, and its content claim survives `yank`. The polygon's
publishes are deletable. **This seat publishes to the polygon only** (its priming), and the module name
is `test_`-prefixed as well as the namespace, so `purge-test-data` collects it.

## What has been established

- **A seat cannot bring its own plugin server back once the host gives up on it** (checked 2026-11-07, host
  Claude Code, seat sessions in this clone). At 13:51 UTC the host's 30 s connect timeout fired on a server that
  answers `initialize` in 7.7 s when started by hand (`uv run --no-dev --project . just-module-creator stdio`).
  The cause was load, not the server: at that minute the machine restarted every repo's sessions, watchdogs and
  `uv run` servers at once (the kit's pin moving to v0.1.140; 15-minute load average still 13.7 at 14:39 UTC).
  What the logs show:
  - the start that timed out was the **liaison's** session (`a85b4db8`, 13:51:04–13:51:34 UTC); the host log
    holds only its own lines, no server stderr, so where those 30 s went is not recorded anywhere;
  - **the tester's session (13:58) never tried**: it has no log file for this server at all. The host keyed the
    cached failure to the project, so one session's lost race left every later session in the repo without
    the product;
  - the same burst gave prepare-annotations' 0.47.0 copy a 12 s connect at 13:49, so 30 s is within reach;
  - normal-load costs, measured 14:40 UTC: `uv run`'s sync check 0.03 s, `import just_module_creator.server`
    2.2 s, `build_server()` 2.4 s, a full start to the `initialize` answer 7.7 s. The headroom is about 4×.

  What the session could then do about it, each tried:
  - the host's own message, *"retries automatically in 15 min"*: no new connect attempt in
    `~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`
    after 46 min;
  - its other hint, *"edit the plugin config to retry now"*: a `touch` of `.claude-plugin/plugin.json` started
    nothing (a content edit was not tried: the manifest is the lead's file);
  - `ListMcpResourcesTool` on the server: answers "no resources" from the cache and connects nothing;
  - `/mcp` and `/reload-plugins` are typed by the person; a session cannot invoke either.

  So an unattended seat whose server lost the start-up race stays without the product until the person returns.
  The fallback that keeps work going is F107's in-process driver (`fastmcp.client.Client` on a server built in
  the script), which tests the tools but not the host wire; a probe run through it says so.
- **`/mcp reconnect all` retries only the servers that failed; a connected one keeps running old code**
  (2026-11-08 08:20 UTC). The kit typed it for 0.48.3, the host answered "Reconnected 4 of 22", and this
  session's server was still the 19:38 process (v0.48.2) with no new line in its connect log. The kit's typer
  types only that fixed text. What does work: kill the session's own server child (the python under its
  `uv run`; it **ignores SIGTERM**, so `kill -KILL`), the host marks it failed, then
  `watchdog.sh reload --mcp`. Find the child by the session's pid (`$PPID` of a Bash call) as the `uv run`'s
  parent; never another session's.
- `/reload-plugins` does **not** re-exec a stdio MCP server; `/mcp` reconnect does.
  Verified by process start times against the commit time — a reload spawned no new
  process and the old tool list survived. Stale servers accumulate rather than being
  replaced.
- The plugin runs from this working tree (`uv run --project ${CLAUDE_PLUGIN_ROOT}`), so
  Python edits need only the subprocess restarted, never a reinstall.
- Upstream's intake is split: `CONSUMER_SUGGESTIONS.md` is the inbox and holds **only
  unanswered** items, so an empty one means nothing is owed. Never number a new `S<n>`
  from what it shows, and never from a count written down here either — ids are claimed
  between sessions and by the other seat. This command answers it, and it is the one that
  runs rather than the one that reads right: run from anywhere, no `cd`, and the
  interpreter is explicit because a bare `python`/`python3` is not on this box's PATH.

  ```
  uv run python /data/sources/just-dna-format/.claude/triage-state.py --next
  ```

  **Run verbatim 2026-09-11 and it answered.** Three things this line had wrong until
  then, each of which stops it dead: `python3` with nothing behind it, `triage-state.sh`
  for a script since renamed to `.py`, and a relative path that needed a `cd` nobody
  wrote. It also carried *"S1–S18 are answered; S19 is filed and open"*, which was a
  counted claim about a moving corpus — exactly what the rule two lines up forbids.

## History

The August 2026 rounds (F12–F22, S18–S23, the `assets/fto_bmi/` assisted session) are all filed:
`previous_issues.md`, `just-dna-format-pending-fixes.md`, and `assets/fto_bmi/README.md` for the write-up. The
tables that used to sit here are in git (`git log -p -- docs/UX_TESTER.md`, before 2026-11-07). The last two
unfiled notes from then became **F126** on 2026-11-07. **What held up then and needs no re-probe:** every
refusal fired; the strict compile refused an unresolved module and named the remedy; `artifact_digest`
reproduced across a local recompile and the registry's own; an unanswered source was reported `null`, not `0`.
**The shape worth repeating:** a layman bringing a machine-written source. It exercised the lookups against
claims that were plausibly wrong, and it found more than solo probing.

## The unmeasured ledger (U#)

Ruled by the lead acting for the pm, 2026-12-25 (655053597): *"give each unmeasured item a stable U# id, one
entry each with what it waits on and why it is not merely undone, so an item can be pointed at and closed."*
The store and a desk view go to the kit's beads seat after tonight's release; until then this is the ledger.

**Ids are never reused.** A closed item keeps its number and its closing line. **Why the second column
matters**: an item here is not work nobody got to — each is blocked on an input this seat cannot manufacture,
and saying which input keeps anyone from "just running it" and reporting a vacuous pass.

| id | the item | waits on | why it is not merely undone |
|---|---|---|---|
| **U1** | S256's `variant_impact` `ran()` arm | an `ALPHAGENOME_API_KEY` **the Atlas accepts**. Refined 2026-12-27: a key it *rejects* is measured (F334) and writes `skipped: null, subjects: 1, findings: 1` — a record that reads as having run while nothing was compared, so it is **not** the `ran()` this waits on — **0.48.63 does not unblock it**: the new `use` gate adds a *keyless* refusal (`not_permitted`), which is a skip, and `ran()` is still only reached by a real Atlas call. **2026-12-27, 0.48.67**: F334's fix glosses each finding *kind*; only the `refused` gloss is measured, so the `ref_mismatch` wording rides this | Every skip arm is measured. The 0.48.59 control (enricher 0.13.0) writes byte-identical `detail` strings, so RM662's fix cannot be read off a skip: only the `ran()` records it guards would show it. |
| **U2** | the gnomAD live leg answering `open: true` | the registry operator (`REGISTRY_HINT_ALLOW_GNOMAD`) | Not ours to open. Re-read **2026-12-25 17:05Z**: still `open: false`, same reason; `alphagenome` open. |
| **U3** | the registry `stale` lane state | a lane whose snapshot no longer matches its **parents** | **Not** `release_differs`, which is measured (four lanes, 2026-12-25). Upstream's `LaneStatus.stale` is a different state and I nearly logged it as closed. |
| **U4** | `verify_caches`' **manifest** route, `differs` arm | a way to alter one byte of a 27 GB Ensembl lane | The *path* route's `differs` is measured by copy-and-flip; that does not scale here, and the manifest route supplies the reference differently (entry `size` + `sha256`), so the measured arm does not stand in for it. |
| **U5** | `dropped_positions: null` from an upstream CPIC client | an upstream client that returns no positions | `[]` and `null` are kept apart deliberately; the `[]` side is measured. Faking the null side would test my fixture, not the client. |
| **U6** | `enrich_gwas_effects`' `unanswered` **timeout** branch | a real timeout against the live service | The other `unanswered` reasons are measured. A manufactured timeout exercises my stub. |
| **U7** | `list_supplementary`'s Europe PMC **429** body | a real 429 | Provoking one means hammering Europe PMC, which is not a probe this seat will run. |
| **U8** | F220's ClinGen date move | the file's date line moving again, **and** RM540 in our lock | Both runs read one date, so the duplicate-row path cannot be re-entered on demand; `r39_hfe_facts` cannot be re-made. |
| **U10** | whether the Ensembl pull announces itself on stderr | a deliberate decision, not a blocker | **Not run on purpose**: measuring it means letting a ~15 GB pull start for one stderr line, and one attempt already filled 5.8 GB of scratch. The cheap version (a lane directory the process cannot write) measures the **refusal**, not the announcement. |
| **U11** | F329's **Springer and PLOS** not-found sentences | an article whose publisher pattern rung is actually reached | Elsevier's is measured. Three attempts were each answered first by the authoritative Europe PMC rung — including F274's own asset DOI, which used to reach the pattern rung and no longer does since F274 taught a `doi`-only call to look the PMCID up. So *"every numbered walk"* is read in code for two of three publishers. |
| **U12** | the registry dry run rendering `rsid_warnings` | a valid module put through it | Judged **not worth building one**: the gap the liaison named is in `enrich_module`, not in the dry run. Kept here so the judgement is visible rather than forgotten. |
| **U13** | `drafted_from: null` (nobody can say) | a published module whose drafter cannot name its source | Three of the four states are read live on the polygon (`dataset` populated, `dataset: null`, `[]`); only this one has no live example. `assets/registry_0_43_live`. |
| **U14** | the dry run's `subjects: 0` sentence (0.48.66, enricher RM686) | a module whose always-run tier considers **no** variant *and* reports `subjects` as `0` rather than `null` | `registry_check` on the `hirisplex` reference example — `variant_count: 0`, `unresolved_causes: {}` — did **not** produce it, and the dry run does not expose `subjects`, so from outside there is no telling whether the tier counted something or reported `null` (*"not counted, and says nothing"*). Not a finding: both readings are the documented behaviour. The claim stays unverified until a module makes the number 0. **2026-12-27, 0.48.67**: `enrich_module`'s own `subjects` is measured (12 and 24, both matching an independent count), which is a **different tool** and does not close this. |
| **U15** | `check_variant_impact`'s **`unreachable`** arm (0.48.66, RM711) | a handshake that fails while building the client — `new_atlas_client` raising `ExpressionUnavailable` | A **rejected key does not reach it**: `atlas_absence()` only reads whether the variable is set, the client builds, and the refusal arrives per request as a finding (F334). Upstream's own gloss rules the substitute out — `unreachable` is *"the source was asked and never answered (a failed request, not a no)"*. Reaching it means breaking name resolution for the probe's process, which is the kind of workaround this seat does not run silently. |

| **U16** | the `refused` gloss with **more than one** refused row | a module with several *straddling* rows and a key the Atlas rejects | The sentence counts refusals (`Counter`) but quotes only the **first** `detail`, which carries one row's coordinates — so with N refusals it names one locus. Not reachable with the assets we hold: `avi_knot_straddle` has one straddling row by construction, and every `hfe_hemochromatosis` row is a point estimate (`phred_lo == phred_hi`), so no threshold makes two straddle. Building a module to order would measure my own fixture. **2026-12-28, 0.48.69 (enricher 0.15.2)**: further out of reach — a rejected key now records `skipped: no_credential` with **no** findings, so `refused` findings can only come from some other per-variant cause. |
| **U17** | `enrich_module`'s `subjects: null` arm | an upstream that does not count them | Measured on 0.15 it is always an integer; `null` is the pre-0.15 reading, and a 0.14 server has no such field at all rather than a null one. The `0` arm is not reachable either with a module that has any variant key. |
| **U19** | the summary-statistics pass's **successful** read | a study that publishes harmonised statistics **and** overlaps a module we hold | **Not an egress problem** (corrected 2026-12-27 21:30Z from a first reading that blamed the host): `ftp.ebi.ac.uk:443` answers this machine intermittently, and three consecutive tool runs got through. GCST008598 simply publishes no harmonised folder (`not_published`, and a `curl` 404). Three failure reasons are measured (`time_limit`, `not_published`, `unreachable`), so `rows`, `found`, `not_in_study` and `bytes_read` past the study record have never been non-empty. The Catalog's download API answers `410` here, so locating a suitable study is itself work rather than a lookup. |
| **U20** | a **guarded write** against production on 0.45 | credentials this seat does not hold, and must not hold | Production's reads are measured today (health, caches, download). `registry_check` and `registry_publish` there need a prod token; publishing to production is forbidden to this seat, so the release note's *"guarded calls work there"* is **unmeasured**, not passed. |
| **U22** | an **applied** rename, either tool | a registry identity whose rename costs nobody else | `sheep` is this seat's only registry identity, every `test-sheep/*` rehearsal hangs off it, and the lead's `scripts/release.sh` rehearses on the polygon under it, so a live rename is a change to a peer's working surface rather than a probe. The dry runs are measured (F343); *"each version keeps its digest, content signature and signature"*, *"the old name becomes a permanent alias, so `old/module` links keep resolving"* and *"running the same rename again finishes versions listed under `failed`"* need an applied one. The one disposable namespace, `test-sheepfold-pgx`, holds no module, so the alias claim would have nothing to resolve there.

**Closed, keeping their ids:**

| id | the item | closed by |
|---|---|---|
| **U21** | `record_decision`'s **F172 `InputRequiredResult`** branch | **measured, and the id lasted two hours.** I opened it believing no client I can drive reaches that branch, on a misreading of the host's call log; the branch is what Claude Code 2.1.358 actually took, so the 78.4 s round trip of that same evening **is** its first end-to-end measurement. What is still unreached is the other arm: `ctx.elicit` on the handshake wire, with `CancelledElicitation`, `AcceptedElicitation` and the `MCPError` note — the library client stops at `can_ask` and Claude Code is on 2026-07-28. Asset `assets/record_decision_no_elicitation`. |
| **U18** | `publish_notes` populated | **measured 2026-12-28** on the `test-sheep/test_clawbio_pgx_cyp2c9@0.1.7` publish: two notes, both saying `draft_rows.csv` is kept beside the spec and not carried into a download. The empty arm was already measured, so the reading is now whole. |
| **U0** | `verify_caches`' `_lane_row` `not_checked` / `unreadable:` arm (`looked_in is None`) | **F330**, 2026-12-25: answered by reading the producer rather than by a sixth fixture — upstream catches `OSError` and returns the directory anyway, and every lane error is an `OSError` subclass on purpose, so no input reaches it. Fixed on main at `ea6af177`, ships in 0.48.63. |
| **U9** | the contract-**409** wording | **measured live 2026-12-27, both directions, no finding.** v0.48.66 raised us to format 0.15.0 while **production still serves 0.14.2** — the minor skew this waited on, and it arrived on the instance where we hold no token, which did not matter: `registry_download(target="prod")` is a catalog read that needs none, and it is refused. The body carries every clause issue #18 asked for (not an outage, both formats named, which side is behind) plus two more (recompiling will not help, the author has nothing to change), writes nothing to the destination, and `registry_health` reports `contract_compatible: false` under `status: "ok"`. **The other direction is the one an author meets**: the 0.48.65 copy still in the plugin cache (client 0.14.1) against the 0.15 polygon, where we do hold a token, and `registry_check` is refused with the same body **flipped** — *"The plugin is behind: update it to a release on 0.15 (reinstall the plugin, then start a new session or reload plugins)"* — and *"An author has nothing to change"* correctly **absent**, replaced by the repair. The sentence is per-direction, not boilerplate. Asset `assets/contract_refusal_wording` (`answers_0_48_66.json`). |

## Keyed for 0.48.63 — the 0.14 adoption, run these rather than read them

The release the lead is cutting after the polygon moves carries **85 files, ~5,160 insertions**: non-human
modules, a GWAS drafting pair, a licence gate on the Atlas, a new table, and my F330 and F331. Written now so
the next session runs instead of reading, each item **keyed to the claim it must break**, as the F326 recheck
was.

1. **F330** (`ea6af177`, already on main) — the `looked_in` arm. Its asset carries the five permission states;
   the fix should change the *comment and the reason*, so the recheck is that the arm's text no longer claims
   a failed lookup leaves the directory unknown, not that a new state appeared.
2. **F331** (`9bd0a4e1`, on `adopt-0.14`) — claim: *"the header tells a pre-RM270 table from a blank
   verdict"*. `assets/audit_indel_verdict_era` carries the three fixtures; the two messages must stop being
   byte-identical, and the **blank-verdict** one must keep saying the reference was unread.
3. **`check_variant_impact`'s `use` gate** — claim: *"`commercial` is refused before any Atlas query"* and
   *"without it a straddling variant stays straddling, with the reason `not_permitted`"*. **Reachable without
   a key**, unlike U1: `assets/avi_knot_straddle` with `threshold=2.8016` is the straddling row already built.
   Attack: does `unanswered_by_reason` now distinguish `not_permitted` from `no_client`, and does the
   `licensing.csv`-declared path really override `unstated`?
4. **The species surface** (RM185) — claim: a human-only pass refuses for a non-human module
   (`pass_species.require_species`), and `enrich`/`check`/`close` say what changes. Attack the D4 condition a
   tester can test: **is a non-human module reachable end to end from the routers**, or does the surface name
   species while a step still assumes human? `species_mismatch` is the other half.
5. **`draft_from_gwas` / `enrich_gwas_summary_stats`** (RM186) — new drafting surface, so the parity rules
   apply: a corpus-sized tool must state its cost in the docstring, and the taught workflow must name it.
6. **`haplotype_open_positions.csv`** — a new table. D4's third condition: reachable from `create-module`'s
   entry points and `module-101`, not only from its dossier.
7. **`species` on the registry card reaches an author, not only the partition.** Verified offline on 0.48.62
   that the guard is real: `CARD_FIELDS_READ | CARD_FIELDS_LEFT_OUT` **equals** `ModuleCard.model_fields`
   exactly (29 fields, set equality not a subset, an anchor assertion before it, every left-out field needing
   a reason), and `species` is absent from the installed 0.43.0 client. **It then worked end to end**: the
   0.44 client bump on `adopt-0.14` turned that test red and `species` was added to `CARD_FIELDS_READ` with
   the projection reading it — a field the catalog added was caught, not dropped unseen. **No finding; the
   claim held in practice on a real bump.** What is left for after the release is the author's side: that
   `registry_search` / `registry_get_module` actually carry `species` into `RegistryModule`, so the decision
   reached the output and not just the partition.
8. **The Atlas licence refusal and `errors_summary`** — a refusal must not produce a convincing-looking
   artifact instead of an honest gap.

## In flight

**State, 2027-01-01 00:55Z. Nothing is half done.** Registry 0.45.3 is on the polygon and **F346 is fixed there**
(`assets/older_line_rewrites_card` section 4); the README alone stays behind after a yank or a delete of the latest.
The lead owes `module-revise`'s bullet; recheck its wording in the release that carries it. After the restart at 00:51Z
the host gave up on this session's plugin server, so the run went over the installed 0.48.72's own stdio.
The seat's watchdog was dark from 00:51Z to about 02:05Z and is lit again (kit #2385, fixed in v0.8.48): the machine's `serve` process kept
the account for ten minutes after a timed-out add, and only the next prompt tried again.

**State, 2026-12-31 21:10Z. Nothing is half done.** Both registries are still 0.45.2, so F346's rerun waits.
`registry_unyank` against the card **holds** (`assets/older_line_rewrites_card` section 3), and that module was yanked
back. This session's host server is 0.48.72 now.

**State, 2026-12-30 21:25Z. Nothing is half done.** F344, F345, F347 and F348 **hold on 0.48.72** (polygon only, the
installed copy over its own stdio server; `assets/logo_served_bytes` section 3). The host's server in this session was
still 0.48.71 after three `/reload-plugins`: read the version off the process, not the installed file.

**State, 2026-12-30 03:15Z. Nothing is half done.** `assets/logo_served_bytes`: the served logo is the placed one after
every swap (**holds**). Looking at the folder instead of the answer found **F348**: `registry_download` into a used
folder leaves the earlier version's files, or wipes a hand edit, and says "verified"; on production's `bodybuilding`
nine withdrawn scores came back into a compile.

**State, 2026-12-30 00:55Z. Nothing is half done.** `assets/older_line_rewrites_card`: the version-number half of
a delete's promise **holds** (an occupied number refused, the deleted one took different rows, read back
byte-identical). Reading the card afterwards found **F346**: publishing a patch to an older line rewrites the
card's title, description, licence and README while `latest_version` stays, and deleting the patch does not
restore it. The registry's, sent to the liaison. A **yank** of the newest version does the same (measured 01:02Z, asset section 3): the older version is
listed under the withdrawn one's title and licence. **F347** is ours: `409 version_exists` came back as the bare code.
What found F346 was reading the whole card before and after a call whose answer was already green.

**State, 2026-12-29 22:41Z. Nothing is half done, my paths are clean.** This session
is the reseat the last one cleared for, but the clear did **not** restore the default model: it came back at
22:26 UTC on `claude-opus-5`, the fallback, and the F345 probe ran on that. The bosun's `/model opus` put it on
`claude-opus-5-6` afterwards. My first report to `#agent-chat>safeguard` (656451380) called `claude-opus-5`
"no fallback line"; that was wrong, and is corrected there. **After a reseat, compare the exact model id with
`claude-opus-5-6`**; a clear alone is not the repair.

**This session's probe is finished: `assets/duplicate_content_polygon_remedy`, and F345 is filed.** Two
claims nobody had measured, chained because the first unblocks the second. `registry_delete_version`
really does free a content claim on the polygon — refused `409 duplicate_content`, deleted the version
holding it, `published_as: []`, and the identical publish then went through with the same
`content_signature` the refusal had named. And `org_funding_url` reaches a card: the organisation's link
shows on a module published under its namespace while `author_funding_url` stays null, and changing the
org's link moves the card's, which is the half that could have failed. **F345** is the third claim: on the
polygon the `409` is the registry's raw Python dict with no remedy, while the **production** arm of the
same tool refuses locally in prose — the instance where nothing can be done explains itself, the instance
where one call is the whole repair does not.

**F344 is open**: F343's fix reuses one sentence for four calls, and on `registry_create_org` it calls an
organisation *"this account itself, with its keys"* and tells a rehearsal org to drop the prefix that is
what gets it swept. Found by rechecking the two call sites my first recheck missed — the fix touched four
calls (`registry_rename_account`, `registry_rename_namespace`, `registry_create_org`, `registry_register`)
and I had read "both renames" as the whole of it. `registry_register` is read, not run: it would mint a
second polygon account and a second saved token here.

**F343 is found, fixed and rechecked inside three hours.** `registry_rename_account` took a `test-` handle
on the polygon with `warnings: []`, while `purge-test-data` deletes accounts whose **current** handle
starts `test-` — a hazard our own `test-` prefixing rule invites an author into. **0.48.71** carries the
fix and it holds on the dry run, which is the arm an author meets first: the sentence is computed locally
(`targets.account_purge_note`), so it does not wait for the registry, whose `warnings` are still `[]`. The
reverse direction — a namespace renamed *out of* the prefix, which makes rehearsal data uncollectable — is
answered too. The liaison filed the polygon half upstream as registry **S52** the same evening, and their
tree already carries `testdata.purge_reaches`.

**Two things in my own write-up were wrong, and the lead caught both.** `versions_unattributed` is a
**subset** of `versions`, and all of them are amended — I subtracted one list from the other and reported
that only 30 of 190 would be amended, which was arithmetic on an assumption about two field names. And a
purged account's modules in a namespace **without** the prefix are listed and kept by default, not
deleted; my wording overstated the blast radius in the direction that makes a finding sound worse. Both
are corrected in place, in the entry and the asset, saying what they said before. The live arm is still
U22: `sheep` is this seat's only registry identity and the lead rehearses releases under it.

**The owed host round trip is run, and it passes.** This session's server is the installed **0.48.70**
(a host keeps the server from the version installed when the session began, so the first session after
the cut is the first that could measure it). On **Claude Code 2.1.358**,
`record_decision(basis="author")` put the question to the person at the pane and came back
**`approved: true`, `waited_s: 78.385`**, by the **F172 `InputRequiredResult` branch** — its first
end-to-end measurement on the host it was written for. The call **waits with no timeout**: the host
printed "still running" at 30 s and 60 s and held.

**I got the branch wrong first, and filed F342 on it.** I read the host's MCP log — one
`Calling MCP tool` line, a `Received elicitation request` 79 ms in, one completion after 1m18s — as the
`ctx.elicit` branch, and concluded Claude Code had left the 2026-07-28 wire. The same file answers it
directly eight minutes earlier: `"negotiatedProtocolVersion":"2026-07-28"`. The liaison read it there
(656379508) and the lead confirmed it across all four of the day's sessions. Claude Code logs the
question and its own second request as **one** call, and logs the `InputRequiredResult`'s embedded
`ElicitRequest` as a received elicitation request; `waited_s` is computed on that branch too. §11 was
right and stays; the lead wrote the log-reading rule into it (`44d5435c`). **F342 is withdrawn in its
first claim and moved to `previous_issues.md`**, keeping the trap, and the derived token consequence goes
with it — `authenticate` still does not store on this wire. The lesson is mine to keep: I asked *could
this check have failed?* of the probe's arms and never of the discriminator.

**The night's work, all of it on the installed consumer copy.** 0.48.69 shipped F337's fix and just-dna
0.15.2; 0.48.70 shipped F338, F339, F340 and 0.15.3. Everything this seat found since the restart is now
fixed and **rechecked on the release that carries it**:

| finding | what it was | verified on |
|---|---|---|
| F337 | any file reached a published card through `registry_amend_version(logo_path=…)` | 0.48.69 — refused before any request, and the changelog in the same call stays unsent |
| F338 | the org surface told the author to keep the name in their head | 0.48.70 — both texts name `registry_whoami`, `orgs` and `member_of` |
| F339 | `registry_create_org` stated the name rule and did not apply it | 0.48.70 — refused locally with the rule, and **before the credential**: the `target="prod"` call, where this seat holds no token, answers the name rather than asking for one |
| F340 | the name/bytes warning reached only the author whose call succeeded | 0.48.70 — every mismatch refused locally, naming the file to pass; the `.txt` case too, which 0.48.69 did not warn about at all |

**F341 is closed.** `module-publish`'s production cell said a `test-` organisation is refused there,
while 0.48.70's new `registry_create_org` note said production takes the handle and marks it. I filed it
as a contradiction between two shipped texts rather than as a measurement, because the production half is
**not measurable from this seat** (no production credential, U20). The lead repaired the row the same
morning (`f18d76cb`, not yet released when october went down): it now says a `test-` organisation is
created on production and that this plugin refuses the `test-` namespace.

**Next, in order:**

1. **Recheck `module-revise`'s card bullet and `references/readme.md`** in the release after 0.48.72 (F346). The lead's
   rewrite is on main, 3d511ea1, unreleased; read on 2027-01-01 it agrees with section 4 of
   `assets/older_line_rewrites_card`. Its "display" holds too: icon and colour
   measured on 2027-01-02 (the same asset).
2. **The next probe is the tester's to pick.** The logo's served bytes are done (`assets/logo_served_bytes`).
   Still unrun: an applied rename, which stays **U22**.
3. **Desk #1393** waits on the person (Codex sign-in and `/hooks`), deadline 2027-01-03. Default on
   silence: drop the check and record it unmeasured.
4. **The rehearsal state left on the polygon** for `purge-test-data`: the organisations `test-sheepfold`,
   `test-sheepfold-f343` and `test-sheepfold-f344`, the namespace `test-sheepfold-pgx` and, from this session,
   `test-sheepfold-pgx/test_mt3243_heteroplasmy@0.1.0` in it. All prefixed on both halves, so the sweep
   collects them — which is the behaviour F344's sentence advises against.
   `test-sheep/test_mt3243_heteroplasmy@0.1.0` was deleted on 2026-12-29 and refilled with other rows on 2026-12-30,
   which put its README on that card; its later versions through 0.2.4 are untouched.
   `test-sheep/test_logo_served` 0.1.0 and 0.2.0 stand too.
   `test-sheep/test_card_older_line@0.2.0` and `test-sheep/test_card_after_yank` (0.2.0 yanked) stand; registry 0.45.3
   corrected their cards, the README of the second excepted.

**What this stretch taught, beyond the findings.** A registry claim is dated by the **instance**, not by
our release: F340's `.jpg` arm was accepted at 20:33 under registry 0.45.1 and refused at 21:05 under
0.45.2, same plugin, same file. Every registry measurement in these assets now carries the server version
it was made against. And a refusal is evidence of what was consulted: two `409 duplicate_content` answers
proved content, never capability — the `403` on an unowned namespace is what proved the org gate.

**Two habits this session paid for.** A recorded answer is not a control until it is rerun — F333's own
asset was wrong where I was leaning on it. And a quoted value that was cut short must say so: the cut is
what made the asset read as evidence of something it never measured.

**F337: the logo's byte check is on the local tool only, and the registry's check is the file's name
(2026-12-28 14:27-14:36Z, 0.48.68, installed copy, own stdio server, polygon).** The subject is this seat's
own rehearsal `test-sheep/test_clawbio_pgx_cyp2c9@0.1.7`, which had no logo; the card was restored to a real
picture in the same sitting.

- **The named claim held**: `place_logo` → `registry_amend_version(logo_path=…)` works end to end, and
  "no version was spent; the artifact digest is unchanged" is true to the field — the card moved only
  `logo_url`, `latest_manifest.logo` and `views`, and 0.1.7 kept the digests of its publish.
- **There is no logo size limit.** An 8,686,512-byte PNG was accepted in 12 s. Our 1 MiB warning is the only
  brake, and upstream's reference names `422 invalid_logo` (bad extension) as the logo's one refusal, with
  `max_upload_bytes` (100 MiB) bounding the whole upload. So the question these notes carried — "is an
  oversized logo refused at publish?" — has no limit behind it to find.
- **F337**: 123 bytes of plain text named `not_an_image.png` are refused by `place_logo` ("The bytes are not
  an image format a logo can be") and accepted by `registry_amend_version`, which checks only `is_file()`.
  The control is the same bytes as `.txt`: `HTTP 422 invalid_logo`. Name checked, content not, on both sides.
- **The hand-copy path holds as written**: a text `logo.png` copied in by hand passes `validate_module(strict)`
  with `valid: true` and is carried into the artifact by a strict compile — which `module-logo` states
  outright ("Nothing else checks that the bytes are an image"). That is why F337 is about the amend call and
  not about the compile.
- **What I could not do with the shipped surface**: compare the bytes the card serves with the bytes I placed.
  `module-logo` asks for exactly that read-back; the surface answers `logo_url` and the digest in
  `latest_manifest.logo` (which matched every time), and fetching the file means `curl`. Recorded in the
  asset's "Seen, not filed" rather than done.

**`place_logo`'s three unrun claims met on 0.48.68, and a fourth case nobody had named. No finding
(2026-12-28 03:48-03:53Z).** Installed 0.48.68, own stdio server, each arm on its own copy of
`assets/reference_examples/hfe_hemochromatosis`; the images are a real MX wallpaper JPEG
(`/usr/share/backgrounds/Mountain-In-A-Lake.jpg`, 1920x1200) and the 603x546 RGBA PNG of the 0.48.67 pass.

- **Named by its bytes, not by its name**: the JPEG copied to `disguised.png` is written as `logo.jpg`, with
  the three size and format warnings, none of which refuses.
- **Cross-format replacement leaves one spelling**, both ways: `logo.png` → `logo.jpg` and back. The old file
  is captured under `~/.cache/just-module-creator/sidecar-captures/…`, outside the spec directory, and the
  capture's bytes hash to the original's digest (checked with `sha256sum`, not read off the answer). The log
  names both digests.
- **`prompt` reaches `logs/authoring.log` verbatim** beside `made_by`, and the entry carries no filesystem
  path: the source path appears only in `next_step`, which does not publish. The docstring's *"never a path
  or a paste"* is an instruction to the caller, not a filter the tool applies, and nothing claims otherwise.
- **The case nobody had named, and the one an author can really reach**: both spellings present at once (a
  hand-copied `logo.jpg` beside the tool's `logo.png`). `place_logo` with `replace=true` captures **both**,
  removes both and leaves one, and the log carries two `replaced` digests. This is the state
  `existing_logos` exists for, and it holds.
- **A compile ships the JPEG spelling**: `manifest.logo` is `{name: logo.jpg, sha256: 450f8b30…, size:
  1941834}` on a strict compile. The 0.48.67 pass measured the PNG side.

Unrun on this tool after today: whether a logo over the registry's size limit is refused at publish, and
`registry_amend_version(logo_path=…)`, which `next_step` names at every placement and nothing here has run.

**v0.48.68 rechecked on the installed consumer copy (2026-12-28 03:33-03:46Z), every claim met, no finding.**
Installed 0.48.68, enricher 0.15.1, compiler/format 0.15.0, own stdio server. Each arm names the control.

- **The hand guard is gone** (`refuse_cpic_withheld_drugs` in no file of the installed copy) and the drafter
  itself withholds. Phenytoin drafts **0 rows on both routes**, and the two routes word it differently, as
  `SYMPTOMS.md` says they do: live (`JUST_DNA_CPIC_CACHE` at an empty directory) names the partner —
  *"CPIC keys every recommendation for it that names CYP2C9 on more than one gene (CYP2C9 together with
  HLA-B)"* — while the September lane says *"14 cell(s) withheld for conflicting CPIC advice"* and names no
  gene. **The control is celecoxib in the same call**: 6 rows each time, so the refusal is per drug and not a
  dead draft. Watch the route: a call that is not `offline` still reads the local lane unless that variable
  points elsewhere, so an unset variable measures the old snapshot while looking live.
- **The prose warning sees both eras**, which is what my F333 correction turned on: 12 rows on the September
  ClawBio module, **1,332** on the full December draft (8,550 rows, 5,700 phenytoin). Both are `valid: true`
  with the warning in `authored_findings`, so a strict validate passes over it, as a warning of ours does.
- **`prune_rows` keeps the rows naming no drug**: with `""` in `keep`, `dropped: 12, blank_key_rows: 0`;
  without it, `dropped: 18, blank_key_rows: 6`. The second is the 0.48.67 answer, kept as the red control in
  `assets/cpic_redraft_keeps_withdrawn_rows/answers_0_48_67.json`.
- **F336's three texts ship**: `check_pgx`, `check_drug_labels` and `module-check` each say the licence
  table's declaration decides when `use="unstated"`. The behaviour was already right; only the promise moved.

**The polygon re-draft is published: `test-sheep/test_clawbio_pgx_cyp2c9@0.1.7` (03:44:44Z).** It replaces
the seven yanked versions, which stay yanked. Local half in `data/interim/cyp2c9_redraft_0_48_67/live`;
`data/interim/clawbio_pgx/modules/cyp2c9` is still the only local "before" and was not touched.

- Five NSAIDs, 36 rows equal cell for cell to the old table, **no phenytoin row**, and the README says the
  module does not cover the drug and why, so the absence cannot be read as "no adjustment needed". The
  withdrawal is in `logs/authoring.log` through `record_override` (`field` takes a column name, not a phrase:
  `diplotypes.csv rows` is refused, `drug` accepted).
- `enrich_module` placed 89 loci with no ref mismatch and minted 133 of 143 VRS ids; `check_pgx` and
  `check_clinpgx` each compared three cells against the release they were drafted from and say so — neither
  agreement is evidence. Strict validate and strict compile green, `species: 9606` now stated.
- **The dry run measured what was published**: `content_signature` `f6de9ac9…` identical in
  `registry_check` and in the publish, and the read-back gives `yanked: false`, `compile_success: true`,
  `species.source: "stated"` (the yanked ones read `pre_0_14_default`).
- **U18 is closed by this publish**: `publish_notes` came back **populated**, two notes, both about
  `draft_rows.csv` being kept beside the spec and not carried into a download.

**Unattended pass, 2026-12-28 00:00-01:00Z, 0.48.67: `check_drug_labels` and `place_logo`, the two
least-probed tools by a count over these notes and the assets.** F336 filed (low): `check_drug_labels` says
`unstated` skips and it compares and attests; `licensing.csv` decides, and the control with it removed skips.
Asset `assets/drug_labels_unstated_fallback`, which also carries five more modules of the ClawBio set put
through the check (CYP2D6, CYP2C19, DPYD, TPMT, VKORC1): every difference is regulators contradicting each
other, and three `position` arms are read apart.

**`place_logo` holds, within a limit its own documents state. No finding.** A real 603x546 RGBA PNG places,
logs, and is refused a second time without `replace=true`; with it, the old file is captured outside the spec
directory and the log names both digests; a text file is refused by its bytes. **Its limit**: a PNG truncated
to 400 bytes (its header intact, no IEND, `zlib` refuses the image data) is accepted, reported as
`603x546, size 400, warnings: []`, compiled and shipped as `manifest.logo`. That is the written contract —
`references/logo.md`: *"`place_logo` reads the header before it writes"*, and no layer opens the bytes as an
image — so it is a limit, not a false claim. The fixture is constructed (`head -c 400`); a real road to it
would be an interrupted write by a generator, which was not measured. Unrun claims on this tool: `logo.jpeg`
beside `logo.png`, JPEG bytes under a `.png` name, and `prompt` reaching the log.

**F333's evidence was wrong, and I had used it as a control (corrected 2026-12-28 03:13Z).** It said a December
CYP2C9 phenytoin draft names no HLA gene. Rerun, the same call on the same 0.48.64 writes 1,332 rows naming
`HLA-B*15:02`, in a sentence about a negative test; the answers file had cut the conclusions short before it. I
had noticed the September rows name it, and explained the difference by era instead of rerunning the call; the lead
then began writing that era split into `SYMPTOMS.md` on my word. The defect itself stands (no row says "do not
use"). **A recorded answer is not a control until it is rerun, and a quote cut short must say it is cut.**

**0.48.68 read before its release (main, enricher 0.15.1, 03:10-03:20Z); every arm is owed again on the installed
copy.** The guard is gone. Phenytoin drafts 0 rows on both routes: live (`JUST_DNA_CPIC_CACHE` at an empty
directory; without that a call that is not `offline` still reads the local lane) names HLA-B as partner; the
September lane says "14 cell(s) withheld for conflicting CPIC advice" and names no gene, as `SYMPTOMS.md` says.
Celecoxib drafts 6 rows beside it. The prose warning fires on both eras: 12 rows of the September module, 1,332 of the
full December draft. `prune_rows` with `""` in `keep` drops 12, without it 18.

**F335 filed (2026-12-27, after the reset), correcting my own 0.48.65 recheck.** I had written that "the documentation
half holds" because `SYMPTOMS.md` tells an author to re-draft a phenytoin row under 0.15.1. I read that sentence and
did not run it. Run, it leaves the row: a draft never removes one. Asset `assets/cpic_redraft_keeps_withdrawn_rows`.

**v0.48.67 rechecked on the installed consumer copy (2026-12-27 20:45–21:05Z): F334 fixed, five new surface
claims met, production newly on 0.45.** Asset `assets/surface_0_48_67` (README + `answers_0_48_67.json`).
Every arm names the control that would have undercut it.

- **F334's `refused` gloss is fixed, and only that arm is measured.** The rejected-key run now ends *"The Atlas
  declined 1 request(s) and looked at no row (`refused`): … Nothing about the module was checked; if it names
  the key, repair `ALPHAGENOME_API_KEY` …"*. All three of the lead's claims hold. The `ref_mismatch` gloss needs
  a key the Atlas accepts, so it **rides U1**; "fixed" means fixed for `refused`. Controls held: an empty key
  still gives `no_credential`, `offline=true` still gives `offline`. **The attestation is unchanged** —
  `subjects: 1, findings: 1, skipped: null` — which is the upstream half the liaison holds, not a new defect.
- **Production moved to registry 0.45 / format 0.15 at 21:08 CET** (20:08Z), before the round began. Everything the 409
  probe measured earlier that evening is now historical: `contract_compatible` **true**, the `registry_download` that
  returned 409 and wrote nothing now **downloads and verifies**, and `remote_table_terms` went from `null` on
  all 23 lanes to 22 `{}` plus a populated `cpic`. The three-valued reading is now measured on **two server
  generations of one instance**. Guarded *writes* there stay unmeasured (U20).
- **`enrich_module` reports `subjects`, and the denominator is real**: 12 for `hfe_hemochromatosis` (13 rows,
  12 distinct keys) and 24 for `hirisplex` (no `variants.csv` at all; 24 distinct rsIDs in `model_terms.csv`).
  Both match a count taken from the authored tables, not from the tool. Does **not** close U14 — different tool.
- **A `module_spec.yaml` that does not load gets words**, with 0.48.66 as a measured red control (it raised
  `Error calling tool 'module_signature'`). `compare_modules` with one broken side reports
  `content: "unknown"`, never "no difference", and adds the `defaults:`-not-folded caveat 0.48.66 lacked.
- **`check_pgx` names `pharmvar=false` only where it works — and the advice was then taken.** A licence table
  with no no-sale row: *"Pass `pharmvar=false` …"*, and it runs. The asset as shipped (`cpic_definitions`,
  CC-BY-SA-4.0): *"no leg can run commercially on this module, `pharmvar=false` included"*, and it is refused.
  The working arm is honest about proving nothing: `compared: 0` with the tautology warning.
- **The summary-statistics pass says why each study went unread**: `time_limit` (forced at 0.5 s),
  **`not_published`** (GCST008598's real state, stable over three runs and confirmed by a `curl` 404) and
  `unreachable` (one attempt whose connection failed), each carrying upstream's sentence, the warning reading
  them as *"unchecked, not absent"*. **Corrected the same evening**: I first wrote that this host cannot reach
  `ftp.ebi.ac.uk:443` at all. That generalised one transient failure — egress is intermittent (`curl` on the
  same URL: fail, 404, fail; the tool then got through three times running). The successful-read path is still
  unmeasured (U19), but for a different reason: no study was located that publishes harmonised statistics
  *and* overlaps this module.
- **A polygon rehearsal published**: `test-sheep/test_cyp2c19_0_48_67@0.1.0`, dry run `verdict: true`, the
  publish's `content_signature` identical to the dry run's, and the new `publish_notes` is **`[]`, not null**
  (U18 for the populated arm). Beside it the documented 500-subject cap met honestly: `metaprs_cad` (510)
  refused with `HTTP 422 {'subject_count': 510, 'limit': 500}`.
- **F333's guard holds**: phenytoin refused, directory left with **zero** entries, enricher still 0.15.0 in the
  lock — so it is correctly still in, and comes out when 0.15.1 lands.
- **Desk #1393 unchanged**: `git diff v0.48.66 v0.48.67 -- src/just_module_creator/tracehook.py hooks/` is
  empty, so nothing it asks about moved, and the probe home stays pinned at v0.48.66 (the approval is bound to
  the installed copy's hash). No `**Update:**` posted — nothing moved.

**Desk #720 withdrawn, #1393 filed in its place (2026-12-27 21:0xZ), after the secretary's sweep asked me to
read it against now.** The drift was mine and larger than drift:

- **The sign-in #720 asked for was given on 2026-12-15**, and two of its three Codex checks ran that day on
  0.177.4 (`c723d0d`, `assets/codex_first_install`). So most of that question had been answerable for twelve
  days while it sat open.
- **Today's blocker is different**: the throwaway `CODEX_HOME`'s token is **expired** — `codex login status`
  says *"Logged in using ChatGPT"* while the API answers `token_expired`. The status command alone would have
  told me the opposite of the truth.
- What is left is one check: whether Codex 0.175+ reports a shell-made patch twice (`Bash` **and** the patch),
  which `tracehook.record_edit` would write as **two `edit` events**, the second `baseline: null`, into
  `logs/authoring.log` — and that publishes with every compile, no opt-out. Read off our code; only Codex's
  side is unmeasured.
- Before asking, I repinned the throwaway marketplace from `v0.48.39` to **`v0.48.66`** and reinstalled there,
  so the approval covers today's code. The pin matters for F266: approval is bound to the installed copy's
  content hash, and a pinned ref is the one thing that holds it still.
- Filed as a **Your move** with the exact commands, because a yes alone would not unblock me. Deadline
  2027-01-03: the sign-in expires again in about a fortnight, which is why option 1 is cheap or wasted on
  timing alone. Default on silence: drop the check and record it unmeasured.

**v0.48.66 rechecked: the 0.45 polygon answers again, and the 409 arm was finally reachable (2026-12-27
18:35-18:50Z).** Installed 0.48.66 (the consumer copy in the plugin cache), format/compiler/enricher 0.15.0,
registry client 0.45.0; own stdio server throughout. The lead's three asks, plus F333's guard and one thing
nobody asked for.

- **A polygon check and publish work.** `registry_check` on a renamed `hirisplex` (a *model* module, no
  variants table) → `valid: true`, `verdict: true`, 1.0 s; `registry_publish` →
  `test-sheep/test_hirisplex_0_48_66@0.1.0`, whose `content_signature` is **identical to the dry run's**, so the
  pre-flight measured what was published; `registry_get_module` read it back with `compile_success: true`. The
  first subject was refused before it could publish: the HFE reference example's data is already claimed by
  `test-sheep/test_hfe_hemochromatosis@0.1.0`, and retitling it did **not** move the signature — the claim is
  over authored data, not prose. Asset `assets/polygon_0_45_rehearsal`.
- **`check_variant_impact` says `no_credential`** with `ALPHAGENOME_API_KEY` set to the empty string and
  `use="non_commercial"`: `unanswered_by_reason: {"no_credential": 1}`, `phred: null` beside the lo/hi interval,
  and the warning keeps the interval standing. That is **S271 / upstream RM689 landed and in our lock** — the
  member this seat recommended — where 0.13.1 wrote `skipped: "offline"` on a run that had egress. The ladder
  ran `offline` → `no_client` (0.48.63) → `no_credential`. The liaison's interim ("pass the record through
  verbatim") can come out. Asset `assets/avi_knot_straddle` (`answers_0_48_66.json`, and its
  `verification.json` now carries the new record).
- **`registry_caches`' `remote_table_terms` on `cpic`** names the four CC0 tables; the definitions table is
  absent **by design**, and our field description states the rule. 22 of 23 lanes answer `{}`, none `null`.
- **F333's guard holds across the floor bump**: phenytoin refused with the directory left empty, celecoxib
  drafts. Byte-identical data tables on 0.48.65 and 0.48.66.
- **Not asked for, and the only thing that moved: `licensing.csv`.** 0.15 splits CPIC's one strict row into
  CC0 curation plus a `cpic_definitions` row that keeps PharmVar's no-sale bar. Re-drafting a 0.14-era module
  with 0.15 **keeps the author's old row** and says so — *"kept the earlier CPIC restrictions … A fresh draft
  separates CC0 curation"* — which is the counterstance working: a licence position is authored, so the
  decision is surfaced, not conformed. No finding. Asset `assets/cpic_licensing_split_0_15`.

**Three controls run after the fact, each of which would have undercut a claim above had it failed.**

- `check_variant_impact` with `offline=true` still records **`offline`**, *"nobody-asked, not a decision"* — so
  `no_credential` is a new member, not a rename of the old one.
- `registry_caches(target="prod")` against the 0.44.1 server answers `remote_table_terms: **null**` on all 23
  lanes, where the 0.45 polygon answers `{}` on 22 and the populated map on `cpic`. Null, empty and populated
  are three states measured on two real server generations, not on a fixture. **Superseded as a live reading
  2026-12-27 ~21:00Z**: production moved to registry 0.45 and now answers 22 `{}` plus the populated `cpic`
  too, so the `null` side is the 0.44.1 era's record. The three-way reading survives it — it is now measured
  on two generations of the *same* instance, which is stronger.
- `use="commercial"` is refused before any handshake, with the AlphaGenome terms, their URL and the repair.

**F334 filed (medium, ours), found by the fourth control.** With a key the Atlas *rejects*, `next_step` still
says *"a `ref_mismatch` says the row's identity is wrong"* — there is no `ref_mismatch`, the one finding is
`kind: "refused"` carrying *"API key not valid. Please pass a valid API key."*, and `warnings` is empty. The
sentence is emitted for any finding and names the kind without reading it. Asset `assets/avi_refused_key`;
upstream's half (a rejected credential attests as `subjects: 1, findings: 1, skipped: null`, and the skip
vocabulary has no member for it) goes to the liaison as a question, not a claim.


**v0.48.65 rechecked: F333's guard holds on both routes, with the control (2026-12-27 17:26-17:35Z).**
Installed 0.48.65, offline for the local route, polygon for the remote one.

- **Both routes refuse, before writing or uploading.** `draft_from_cpic` on phenytoin and on fosphenytoin
  writes **nothing at all** — the spec directory stays empty — and `remote_draft(source="cpic")` refuses in
  **7 seconds**, locally, with our own words rather than a server 4xx. The message names the cause: the
  drafter drops CPIC's HLA-B condition, *"so it would write 'No adjustments needed' (strong) where CPIC says
  not to use the drug for HLA-B\*15:02 carriers"*, and adds that the published snapshot has the same fault,
  **so offline does not avoid it**.
- **The control is what makes the refusal honest**: celecoxib on the same gene still drafts, **2,850
  celecoxib-naming rows of 5,700** (the other 2,850 carry no drug: the phenotype rows CPIC gives whatever the
  drug, the same convention as F333's "8,550 rows, 5,700 phenytoin"). The block is drug-scoped, not a blanket
  stop on CPIC, which is the way it could have been wrong. Re-measured on the 0.48.65 copy on 2026-12-27:
  byte-identical, so nothing moved across the floor bump.
- **The documentation half holds** (wrong, corrected by F335: the repair it gives does not remove the row): `SYMPTOMS.md` carries the message with its cause, and tells an author
  that **a phenytoin row a module already carries has the same fault and wants re-drafting under 0.15.1
  before publishing** — which is the part that reaches modules already written, not just new drafts.
- **The rehearsal question answered itself in timing.** Upstream asks for `test-sheep/test_clawbio_pgx_cyp2c9`
  to be withdrawn or re-drafted **after 0.15.1**, and says plainly that nothing is asked tonight. So the fork
  I put to the person is no longer urgent: re-drafting under 0.15.1 gets both halves at once, which neither
  option gave on its own. **Still nothing deleted.**
- **Corrected 2026-12-27 20:1xZ, read from the polygon rather than from this note.** All **seven** versions of
  `test-sheep/test_clawbio_pgx_cyp2c9` are **yanked** — `latest_version: null`, and they are the only seven
  yanks on the whole polygon — which the lead did and recorded (`LEAD_NOTES.md`: *"all seven versions yanked
  (reversible). Delete vs re-draft after 0.15.1 put to the person (default: re-draft after 0.15.1)"*). So the
  withdrawal upstream asked for **is in effect**, by the reversible route, and my own wording to their
  correspondence seat — *"re-drafted, not withdrawn"* — reads as if nothing had moved. Nothing is deleted, the
  default is unchanged, and the re-draft after 0.15.1 now means unyanking or publishing a fresh version. Told
  them once; the lesson is the one that bit me before: **the live state, not my own note, is the source.**

**F333 filed: the phenytoin draft reproduced on our own surface (2026-12-27 16:53-17:05Z).** The liaison
relayed upstream's RM754; my job was to show it on the shipped product rather than pass the claim on, and it
reproduces worse than the relay reads.

- **8,550 diplotype rows, 5,700 phenytoin, none carrying the HLA-B contraindication** (1,332 name it in passing), and six concluding *"No adjustments
  needed from typical dosing strategies"* at `recommendation_strength: strong` for `*1/*1` and `*1/*9`. The
  draft reads as "phenytoin, covered" while CPIC's contraindication for HLA-B\*15:02 carriers is absent.
- **The split matters and I kept it**: the root fault is upstream's and already filed (RM754); **ours is the
  silence** — `module-draft` says HLA-A/HLA-B draft as `allele_function.csv` rows, true when those genes are
  drafted, and nothing says a drug's guidance can span genes, so a gene-scoped draft that omits half a
  guideline looks complete.
- **Nothing deleted.** The polygon rehearsal `test-sheep/test_clawbio_pgx_cyp2c9@0.1.0` is this seat's and
  carries 12 such rows. It is a real fork — delete and lose a reproduction of the very defect, or leave
  wrong clinical guidance published even behind a `test-` prefix — so it goes to the person, who is back.
- **Severity high, which is a first for this seat's own filings**: the drafted cells are clinical guidance
  and what is missing is a contraindication, so the usual "low, it is only wording" does not apply.

**Probing resumed; the live skew is a patch skew, and a real check passes across it
(2026-12-27 04:21Z).** Installed 0.48.64, polygon on registry 0.44.1.

- **The skew is real but the wrong kind for U9.** Both servers now serve `server_format: 0.14.2` while our
  `client_format` is `0.14.1`, and `contract_compatible` is still `true` with no note — correct, since
  `assert_compatible` checks major.minor only. **U9 needs a *minor* skew to raise the 409**, so its row now
  says that rather than "a live format skew", which was loose enough to look satisfied today.
- **The thing our own docs say only a real check can settle, settled for one module.** CLAUDE.md: *"a field
  added in a patch release is refused by an older server's `extra="forbid"` model while every local gate
  passes… Only a real `registry_check` against the target instance proves a publish."* So I ran one:
  `assets/fto_bmi` against the 0.14.2 server answers **`valid: true`**, and the single `blocking` entry is a
  genuine module-level one I caused (*"`module.name` does not match the name you published under"*, because
  I checked it under a different name). **No contract complaint at all.**
- **Its honest limit**: this module is small and I do not know which fields 0.14.2 added, so what is measured
  is *"the patch skew does not bite this module"*, not *"patch skews are harmless"*. The documented hazard
  stays documented; it simply did not fire here.

**The film hold is lifted and two standing facts changed with it (2026-12-27 04:10Z).**

- **Thread pools go to 6 physical cores, not 8** — cores 6 and 7 are reserved for the desktop and the
  stream. The standing constraint is corrected; the old 8 is wrong from now.
- **`/data` loses writes silently** (the sysadmin, b300c50: a 121 GB copy took a 128 MiB hole of zeros with
  `rsync` exit 0, an `fsync` returned EIO, Btrfs counts 32 write errors). **Nothing of this seat is on
  `/data`**, checked rather than assumed: `/sources/just-module-creator` and `/just-dna-cache` are both on
  `sda2` (root) and the scratchpad is on `sdb2` (`/tmp`). So there is nothing of mine to re-hash, and new
  probe output keeps going to the scratchpad and the repo.
- **The lead agreed on `haplotype_open_positions.csv`** (655382483): a companion met at the stage that
  drafts it, so D4's router condition does not bite. The judgement I offered them to overrule stands.

**Probing held at the person's own word, 2026-12-26 21:15 CET.** `october-mx/sysadmin` relayed it
(655330611): the person's film is lagging on october, so no new suite, build or long script until they say
it is over. Addressed to our lead, but each of my probes is a 30-300 s `uv run`, so I took it as mine and
said so (655345651). **Nothing of mine was running** — the 0.48.64 recheck finished and is committed — and I
stopped nothing of anyone else's; the `uv` processes on the box are the compiler's and enricher's suites and
a docs build, none mine.

**This hold is not a load reading, and the distinction matters after today.** D255 forbids me to *wait on a
load figure*; it does not touch an instruction from the person, relayed by a seat, which is their word and
outranks my own view of whether a probe is cheap. Yesterday I made the opposite mistake — parked work for
~15 h on load 228, which the forge gate rightly refused. **The test is whose decision it is, not what the
number says.**

**The 0.48.64 plan is finished: all eight keyed items run, no finding in the last five
(2026-12-26 19:20-19:40Z).** Installed copy 0.48.64, own stdio server, polygon on registry 0.44. The 0.14
surface holds everywhere I pushed on it, and the species half is the part I most expected to break.

- **Species, end to end, on a real dog module.** `scaffold_module(species_taxon=9615,
  genome_build="ROS_Cfam_1.0")` writes both; **an animal with no build is refused** — *"without one the
  build would default to the human GRCh38. Builds known for it: CanFam3.1, ROS_Cfam_1.0,
  UU_Cfam_GSD_1.0"* — while a human module with no build proceeds, which is the documented default.
  Then both human-only drafters refuse it in the owner's own register: *"it reads ClinVar, which covers no
  module for species 9615. Skip this step for this module; **it is not a fault in the module, and nothing
  about it was checked**"* — the no-fault wording and the could-not-run/did-not-pass distinction in one
  sentence. `module-start` matches: *"Offer no human-only drafter or pass for an animal."*
- **`species` reaches an author, not only the partition** (the half the card test cannot cover): a polygon
  `registry_search` card carries `species: 9606` with `species_name` and `species_source` beside
  `genome_build`. So 0.48.62's guard, which went red at the 0.44 client bump, was carried through to the
  output.
- **`haplotype_open_positions.csv` is reachable where an author meets it**: named in `module-draft`'s guide
  (the stage the router owns for drafting) and in `module-tables` with its own dossier. **Not** in
  `create-module` or `module-101`, and I do not read that as a D4 miss — it is a companion table to
  `haplotypes.csv`, not a new kind of module, so an author drafting star alleles meets it at the stage that
  produces it.
- **`errors_summary` on a module with real errors**: `{"module_spec_rejected": 1, "no_recognized_table": 1}`
  beside the full strings, with `verdict: null` and *"the network tier was skipped (invalid_spec)"* — a
  count that aggregates without hiding, and a null verdict rather than a false one.
- **The GWAS pair's cost** and **the Atlas `commercial` refusal** were measured earlier in the round.

**Nothing of mine is open against 0.48.64.** The U# ledger is unchanged: U1-U13 open, U0 closed.

**v0.48.64 rechecked: F332 and F277 both fixed, and the 0.14 licence chain is coherent
(2026-12-26 19:01-19:15Z).** Installed copy 0.48.64, own stdio server, polygon on registry 0.44. **No new
finding this round** — recorded as plainly as a defect, since four of these could have been one.

- **F332 fixed, as the lead chose**: `next_step` now says the kept record's *"counts describe the run at
  2026-12-25T01:52:32Z, not this one"*, and that the envelope *"is restamped at every write and dates the
  document, not that record"*, then points at this run's own `skipped` and `unanswered`. The two merge-rule
  repairs went upstream, which is the right half to hand over.
- **F277 fixed on the polygon, all four lanes**: `source_licences` now carries each source's own licence —
  `mitomap` CC-BY-3.0 with its attribution sentence, `clinvar` public-domain, `civic` CC0-1.0, `strchive`
  MIT — beside a `licence` that stays null because it is the declared-use gate. The attribution duty is now
  visible where the rows are read, which was the finding.
- **`lookup_eqtl` keeps its three-valued state at the refusal too.** With no lane on this machine it answers
  *"No GTEx eQTL lane on this machine, so nothing was looked up (**this is not "untested"**)"* and names both
  routes. The distinction the lead flagged is defended before the lookup, not only inside it.
- **A thread I followed and dropped, because the chain holds.** GTEx's `source_licences` entry has
  `license: null` — F277's shape — but carries `license_url`, the required attribution, a `notice` naming the
  v8 caveat, and `commercial_use: null` for unknown. The model calls this field *"what a `licensing.csv` row
  cites"*, and `table_requirements(licensing.csv)` lists **`license` as optional**, so a null licence is
  citable rather than a hole. **No finding: the null is honest and the table accepts it.**
- **The GWAS pair's cost** (plan item 5): `enrich_gwas_summary_stats` states it per study — a record, a
  folder listing, the index and one range read per variant window — and `draft_from_gwas` reads a lane
  rather than scaling with a corpus, so the rule does not bite it.

**Plan items left**: species end to end from the routers, `haplotype_open_positions.csv`'s reachability,
`errors_summary`, and whether `species` reaches `RegistryModule` for an author.

**v0.48.63 rechecked: F330 and F331 hold, the `use` gate works, and F332 came out of it
(2026-12-25 23:12-23:25Z).** Installed copy 0.48.63, enricher 0.14.1, own stdio server. Items 1-3 of the
keyed plan are done; 4-8 (species end to end, the GWAS pair's cost, the new table's reachability, the Atlas
refusal, `errors_summary`, and `species` reaching `RegistryModule`) are next.

- **F331 fixed, in its own words.** The pre-RM270 fixture now reads *"resolution.csv was written before the
  enricher recorded a left_aligned verdict (format RM270), so none of its 2 indel(s) was checked:
  enrich_module adds the column and writes each verdict"* — the era named and the remedy naming the column;
  the blank-verdict fixture keeps the unread-reference wording. The two are no longer byte-identical, which
  was the claim.
- **F330 fixed as text, which is what its recheck was.** The arm still is not reached — that was the
  finding — so I read the code: the comment now states the mechanism (`OSError` caught, the directory named
  anyway, no input has produced `None`) and says why the arm is kept (upstream types the field `Path | None`
  and its `except Exception` could land there), and the reason reads *"the lookup raised before naming a
  directory"* instead of claiming a failed lookup.
- **The `use` gate measured on all three values, and it does what its docstring says**: `unstated` →
  `not_permitted`, `non_commercial` → `no_client`, `commercial` → refused before any query with the Atlas
  terms. **`not_permitted` is a second typed skip key beside `offline`** — the shape F327's half two asked
  for. **U1 is still blocked**: all three are skips; `ran()` needs the key.
- **F332 filed (medium, open, ours)** out of pulling one thread: the `next_step` sentence *"either way its
  `skipped` and counts describe that run"*. On a module already carrying a record, a refused run restamps the
  envelope (`produced_at` now, `producer` 0.14.1) and keeps the earlier record (`skipped: null`,
  `subjects: 1`, producer 0.13.1) — so the file reads as a fresh attestation of a clean check for a call that
  asked nothing. **The contrast that makes it a finding**: remove the record first and the same call writes
  `skipped: "not_permitted"` correctly. Surfaced, not repaired: keeping a real attestation over an empty one
  is defensible, and the three repairs are not equivalent.
- **The method that found it**: I noticed the tool asserting the record "equals the one before" across two
  runs whose *reasons* differed, and checked the file instead of accepting the sentence. **A sentence that
  reconciles two possibilities ("kept it, or wrote the same record") is worth opening — the disjunction is
  where a wrong claim hides.**

**F331 filed on 0.48.62's newest signal, unattended (2026-12-25 19:12-19:35Z).** 0.48.63 is not tagged and
the polygon still served registry 0.43.8 / format 0.13.1 at 19:12Z, so **U9 stays blocked** and the F330
recheck stays keyed and waiting. With the release watcher idle I took a fresh probe instead of a recheck.

- **The target was the signal I had never exercised**: `indels_not_left_aligned`, new in 0.48.62. Its
  docstring's claim — *"A row with an empty verdict was not checked, which is reported as such, never as
  aligned"* — **holds**; both states land in `not_computed`. **F331** is the cause it asserts: a module with
  no `left_aligned` column at all (pre-RM270) is told *"the enricher read no reference for them"*,
  byte-identical to the module whose verdict is blank. Low: the remedy is right either way.
- **How the real-data survey found it.** I did not invent the case — I read `left_aligned` across every
  `resolution.csv` in `assets/`, found four modules with **no such column** (`fto_bmi`, `longevity_2026`,
  `mthfr_folate`, `fto_bmi_atlas`) and real indels only in modules that **have** it, then assembled the
  missing shape from real rows of our own `hfe_hemochromatosis`. **Surveying the corpus first is what turned
  "could this happen?" into "here is the state, and here is why no asset reaches it."**
- **A commit of mine landed half-done and I fixed it forward.** The insert keyed on F330's heading, which had
  moved to `previous_issues.md` when the lead fixed it, so the asset committed without the finding
  (`a35b1ba0`), repaired in `0fca7fdd`. **An anchor into a file another seat is actively moving entries out of
  is not a stable anchor** — check the heading exists in the same breath as writing it, the way the ledger
  now lets me check an id.

**Probing resumed, and three live states read as of 2026-12-25 17:05Z.** Installed copy 0.48.62, own stdio
server, polygon. No finding in any of them; two close nothing and one corrects my own instrument.

- **`release_differs` measured, and it is NOT the `stale` item on my list.** Four lanes name different
  releases on the two sides: `pharmvar`, `strchive` (local v2.29.1, remote v2.28.0), `mitomap` and
  `mitomap_miss`. **`mitomap_miss` is crossed**: local `mitomap_2026-11-24 + clinvar_2026-11-29`, remote
  `mitomap_2026-11-09 + clinvar_2026-12-08` — local newer on mitomap, older on ClinVar, so *"use the newer
  side"* is not a well-defined choice for a composite lane. **No finding**: the docstring promises only that
  the two copies *"name different releases, so the same lookup can answer differently depending on the side
  that serves it"*, which is exactly true, and the `note` repeats it naming all four. Recorded because the
  crossed case is worth knowing before anyone writes a "prefer the newer snapshot" rule.
  **The `stale` item stays open**: upstream's `LaneStatus.stale` is a snapshot that no longer matches its
  *parents*, a different state from two sides' labels differing. I nearly logged this as closing it.
- **The gnomAD live leg: still closed**, same reason (`the operator has not opened it to the proxy`,
  `REGISTRY_HINT_ALLOW_GNOMAD`); `alphagenome` open. Unchanged, still the operator's.
- **The contract-409 wording stays unreachable**: both instances serve registry **0.43.8** on
  `server_format` **0.13.1**, matching our `client_format`, `contract_compatible: true`. 0.44.0 is on PyPI
  (the registry's correspondence seat) but **neither instance runs it**, so there is no live skew to read the
  409 against. Worth the liaison's attention for adoption timing: PyPI is not the deployment.
- **An instrument error of mine, caught before it became a finding.** My first `registry_caches` call omitted
  `JUST_DNA_PIPELINES_CACHE_DIR` and answered *"this machine holds 0 of 20 lanes"*. With the real lanes it is
  19 of 20. **Nothing about the machine changed; my call did.** The same round had my notes naming `lanes[]`
  for the live legs when they live in `proxy_live_legs` — the notes were right about the tool, wrong about
  where to look.

**The unmeasured list became the U# ledger above (2026-12-25, the lead's ruling 655053597).** The measurement
that earned it: The person,
2026-12-25: *"look what else is dug by hand in iterative manner, mark it as ledgering signal."* This seat's
clearest instance is the **still-unmeasured list**: 17 commits have rewritten it (`git log -S'unmeasured' --
docs/UX_TESTER.md`), it is mentioned in 22 places in this file, and every handoff rebuilds it by hand from
scattered rounds. It has **no ids**, so an item cannot be pointed at, closed, or counted — when F330 answered
one of them yesterday, nothing but prose recorded that.

**The contrast is in this same repo and makes the case**: findings *are* already a ledger — one entry each, a
stable `F#`, three files by state, and `scripts/move_finding.py` to move one. That is why "F330 is fixed,
unreleased" is a fact anyone can read, while "the Ensembl pull announcement is unmeasured, deliberately, and
here is the cheap version" survives only because I keep retyping it. **The unmeasured items want the same
shape**: one entry, an id, what it waits on, and why it is not merely undone.

Raised rather than built unilaterally, and the lead ruled the same day: a ledger, in this file, with stable
`U#` ids — the store and a desk view go to the kit's beads seat after tonight's release. **A handoff now
points at `U1`-`U13` instead of rebuilding them**, which is the cost this was about.

**Unattended, load still 213: offline work only, and the 0.48.55 unmeasured item is now answered
(2026-12-25 04:57-05:15Z).** No new release since v0.48.62. **The hold I put on network probing here was wrong and is lifted** — see the standing constraint below: load is no measure on this box (D255), and I gated a decision on it.
An offline probe adds no requests and its claim is not a timing, so that much went on.

- **F330 filed (low, open, ours)**, and it closes the `_lane_row` `not_checked` / `unreadable:` item that has
  sat on this list since the 0.48.55 round. The answer is **why it could not be measured**: upstream's
  `_inspect_unnamed_lane` catches `OSError` from `lane.inspect()` and returns the ladder directory anyway, so
  a failed lookup leaves the directory **known**; `looked_in` is `None` only if that helper itself raises,
  which needs a non-`OSError`, and every lane error upstream is an `OSError` subclass on purpose
  (`EnsemblGroupReleaseError` subclasses `FileNotFoundError` and says so). Across 20 lanes exactly one
  resolver's source contains `raise`, in a docstring naming `readable_file`. So the arm is **not reached**,
  and the comment above it — *"only a failed lookup leaves the directory unknown"* — has upstream's contract
  backwards. Asset `assets/verify_caches_unknown_directory`; the fifth permission state measured on 0.48.62
  is in it.
- **How the item got answered matters more than the item.** Four rounds tried more inputs; this one read the
  producer's code and found that no input of that shape exists. **An unmeasured item is sometimes a question
  about the mechanism, not a missing fixture — read the producer before building a sixth state.**
- **Written as "not reached", not "dead code"**, and the repair left as a decision (delete the arm, or keep
  it and correct the comment), because which one is right is the lead's call, not a measurement.

**Probing stopped at 03:05Z on a load reading — and that was the wrong instrument (D255, caught by the forge gate on 2026-12-25 18:50Z).** Another seat
warned `october-mx/sysadmin` that `/data` is I/O-starved (654864578). My own paths are not on it
(`/just-dna-cache` is on `sda2`, root, 95% full) and `/data` still answers, so nothing of mine is blocked —
but a wall-clock number taken at load 228 is not a measurement, and adding 30-90 s network probes to a
starved box is not a tester's call to make unasked. **What this costs: F329's 21 s → 51 s is qualified in
place** — back-to-back runs, right sign and order of magnitude, not a benchmark; the identical sentence,
which load cannot touch, is the part that carries the finding.

**F329's Springer branch stays verified by reading, not by running — and that is now structural.** Three
attempts tonight, each answered by the authoritative Europe PMC rung before the pattern walk was reached:
`10.1038/s41588-021-00945-5` (Nature Genetics, no PMC id in search, 88 s), `10.1007/s12687-026-00954-z`, and
`10.1007/s00125-019-4880-7` — the last being F274's own asset DOI, which **used** to reach the pattern rung
and no longer does, because F274's fix taught a `doi`-only call to look the PMCID up. So the Springer pattern
rung is reached mainly when Europe PMC has no fulltext at all; the Elsevier one is easy to reach because
Elsevier does not deposit. Worth saying plainly: *"every numbered walk"* is measured for Elsevier, read in
code for Springer and PLOS, and the two publishers whose branch is hardest to exercise are the two whose
sentence I cannot check from outside. Not a finding — the behaviour is right, and F274's fix is why — but it
bounds what my F329 recheck proved.

**v0.48.62 rechecked: F327, F328 and F329 all hold, and F328's fix is wider than its note
(2026-12-25 01:45-02:05Z).** Installed copies 0.48.62 against 0.48.60/0.48.61, own stdio server, AVI snapshot
read-only. Answers in `assets/avi_knot_straddle/answers_0_48_62.json`.

- **F328 fixed, and it repairs a case nobody claimed.** The cut line counts 1 with the other events intact.
  Then the case I had predicted in these notes: the fix moved the split from `str.splitlines()` to
  `bytes.splitlines()`, and `str` also breaks on `U+2028`, which `json.dumps(ensure_ascii=False)` leaves raw.
  On 0.48.61 a decision whose `why` carried one was split in two, counted as **2 unreadable lines** and
  **silently absent from `decisions`**; on 0.48.62 it arrives whole. So a whole authored decision that was
  being lost now reaches the report. **Predicted from reading the diff, then measured — that order is worth
  keeping.**
- **F327 fixed, both halves, and the lead's own audit arm holds.** At `threshold=3.0` the reply now says the
  threshold lies in no scored row's interval and no refinement was skipped; at the straddling 2.8016 it says
  the run was online and had no Atlas client because no key is set. 0.48.60 said *"1 of 1 … decided"* and
  *"Recorded as skipped (`offline`)"* and stopped. Moving the row to chrY:10000001 leaves nothing decided, and
  there the threshold sentence is correctly absent with `absent_from_snapshot` named — the audit's point.
- **F329 fixed on both branches**, and the counts come from `LEADING_WINDOW` and `CANDIDATE_EXTENSIONS` rather
  than prose, so widening the walk again cannot leave the sentence behind. 51 s → 48 s, within noise.
- **Still upstream, unchanged by this release**: a row's own score and interval (compiler RM658, 0.14) and the
  typed skip key (RM689, now placed in compiler 0.15, candidate 1, as `no_credential` — the correspondence
  seat's 654860262). Neither is ours and both are tracked in `docs/just-dna-format-pending-fixes.md`.

**Unattended, and the gap I published closed: F329 filed (2026-12-25 00:45-00:55Z).** When I reported the
#20 recheck I named one thing unmeasured — what the widened walk costs when nothing answers — and said so
in the issue comment. Measured it rather than leaving it in public as an open question.

- **The empty walk costs 21 s → 51 s** on a real paywalled Elsevier review with no PMC copy
  (`10.1016/j.fsigen.2023.102870`, found through `literature_search`, not invented), and returns the
  **byte-identical** `why_not`. The fix updated `_PATTERN_BOUND` (the *found* note) to say the first ten
  indices are all asked, and left both not-found sentences at *"`mmc1` and the next"* / *"`MOESM1_ESM` and
  the next"*. **F329**: the author who is told the least is the one deciding whether to open the article
  page by hand. Low — wording, at the decision the tool exists to inform.
- **The cost itself is not a finding** and is recorded beside it: ten indices is what the issue proposed,
  and nothing claims the call is cheap. Worth knowing before looping over many DOIs.
- **The PLOS window stays unmeasured**: PLOS ONE is in Europe PMC, so the authoritative XML rung answers and
  the numbered walk is never reached. *"Every numbered walk"* is read in the code for PLOS and measured only
  for Elsevier.
- **F328 fixed in main (10a7597e), queued for the next release.** `read_ledger` reads bytes, splits lines and
  decodes per line, counting `UnicodeDecodeError` beside `json.JSONDecodeError`. The recheck, on the installed
  copy when it ships: the `cut` fixture should answer `unreadable_lines: 1` with the other events intact
  (decisions 2), and the `cut_ascii` and `whole` rows unchanged — `assets/trace_ledger_bad_byte` carries all
  three. **A second case to probe then, which the fix claims nothing about**: `bytes.splitlines()` breaks only
  on `\r` and `\n`, where `str.splitlines()` also breaks on `\x0b`, `\x85`, `\u2028` and `\u2029` — and
  `json.dumps(..., ensure_ascii=False)` leaves `\u2028` raw. So a `record_decision` whose `why` carries one was
  split into two fragments and counted as two unreadable lines before, and should parse whole now. If it does,
  the fix is wider than its sentence.
- **My F329 hunk landed under the lead's commit** (10a7597e), because their `--only` on `docs/dogfooding.md`
  took the working tree as it stood. Content is right and on the trunk; the attribution is not, and history
  rewriting is gated, so it is fixed forward by saying so. **In a clone this busy, write the finding and commit
  it in the same minute, or stage it before the long measurement, not after.**
- **The liaison closed F327's upstream half** (654831071): filed as S271, answered the same evening and moved
  to the compiler's history as **RM689**, a minor for their pm to place (0.14 is closed to new scope). The
  `rsid_currency` release rider rode along. S256's `variant_impact` half was *not* carried upstream as held,
  per my correction — that stands.

**v0.48.61 rechecked, all three claims hold, each against its control (2026-12-24 23:29-23:40Z).** Installed
copy 0.48.61, own stdio server, polygon on registry 0.43.6. Nothing under `/just-dna-cache` moved in the
window but the lead's own release-suite directories; `live-answers.sqlite3` unchanged since 06:01Z.

- **Issue #20 fixed.** `list_supplementary` on `10.1016/j.fsigen.2013.12.006` goes from
  `not_determinable`/no files (0.48.60, measured here before the release, so this is a real before/after)
  to `found`/`mmc4`-`mmc7` by the publisher pattern. New asset `assets/elsevier_supplement_gap`. Cost moved
  21 s → 45 s on the found case; **the empty case's cost is not measured** — ten indices across the candidate
  extensions where the old walk stopped at two, and no article without a supplement was probed.
- **F325 fixed, and the half nobody asked about holds.** Same gene, same injected non-UTF-8
  `logs/authoring.log`, fresh directories: 0.48.61 answers with all five positions, 0.48.60 raises on the
  same input. Then the second run into the folder the first left: the log stays 6 lines and 512 bytes, so the
  `errors="replace"` dedup still matches, and the undecodable line is untouched on disk.
- **F326 fixed, both halves, and the control did not move.** 20,000 bp still says *"Drop `plan_only`"*;
  20,001 bp says *"so split it"* and names `expression_interval_too_large`. The 422 note says the code
  *"refuses this call's arguments and is not about your spec"* — measured on three of the four codes;
  `plan_needs_expression` is unreachable because our own guard refuses first. On `invalid_spec` the old advice
  survives, and `registry_validate` on that directory answers `valid: false` with the same error, so the
  advice is now given only where it is true.

**v0.48.61 is cutting; the wait spent on F328 (2026-12-24 23:05-23:15Z).** The lead's `done:` (654825550) says
v0.48.61 carries F326, F325, F315 and issue #20. Not tagged yet at 23:13Z. What is ready for the moment it lands:

- **#20's control is measured on my own machine**, so the recheck is a real before/after and not the issue's
  word: `list_supplementary(doi="10.1016/j.fsigen.2013.12.006")` on the installed 0.48.60 answers
  `verdict: not_determinable, rung: none, files: []`, 21 s. After the release it should name `mmc4`-`mmc7`.
  The fix's claim to key the recheck on is 0f899439's: *"Every numbered walk now asks the first ten indices
  until one answers, then ends at two consecutive misses"* — so Elsevier's named case, and `every` (PLOS,
  Springer and the shared indexed walk all took `_walk_ends`; read, not yet run). `max_index` defaults to 60
  and no author can set it, so the new note's *"the first 10 are all asked"* is not overpromised.
- **F326's recheck, keyed to 586ad167's two halves.** The step: 20,001 bp must no longer end *"Drop
  `plan_only` to score the interval"* after the instance has said to split, and 20,000 bp must still end
  that way — the match is `_OVER_CAP`, a regex on the instance's prose (*"scores at most N bp per request"*),
  so a reworded instance silently restores the old sentence; S48 asks the registry for a typed field and
  this match gives way when it ships. The 422 note: `_ARGUMENT_REFUSALS` holds four codes, of which I
  measured one. The other three to try are `unknown_pass` (a pass name the instance does not know),
  `expression_needs_interval` (the expression pass with no interval) and `plan_needs_expression`. **The
  control that must not move** is `invalid_spec`: a genuinely broken spec must still be sent to
  `registry_validate`, which is the advice F326 was about taking away from the wrong 422.
- **F328's recipe joins this recheck too** — its asset carries it — since the F325 guard and it are the same
  class.
- **F325's recheck recipe** is `docs/previous_issues.md`'s table: same gene, same injected non-UTF-8
  `logs/authoring.log`, a fresh directory; 0.48.61 should answer with all five positions rather than raise.

**F328 filed (low, open, ours) — and the raise to medium withdrawn the same hour.** Found while re-reading
F325's write-up, which closed with an unfiled observation that `unreadable_lines` read 0 on a log line that
could not be decoded. Mis-scoped — the field is about `logs/trace/*.jsonl`, not `authoring.log` — but the
scope it belongs to has the defect: `trace.read_ledger` reads with strict UTF-8, so a ledger write cut
mid-character makes `trace_module` raise, in a report whose field says an unusable line is *"never skipped
silently"*. Asset `assets/trace_ledger_bad_byte`, fixtures `scratchpad/r103_trace`, `r104`, `r105`.

- **The first fixture was invented and the second is the writer's own.** I damaged a line with `printf` and
  wrote "the input is real" on the strength of a crash argument. `tracehook` appends
  `json.dumps(event, ensure_ascii=False) + "\n"`, so the honest input is a `record_decision` whose `why`
  carries a β — rebuilt that way, and the complete line reads fine (decisions 2 → 3) while the interrupted
  one raises. **Lesson: build the input the writer builds, not one that merely has the shape.**
- **I raised it to medium on half a measurement, and withdrew that.** The ledger does travel — artifact,
  `manifest.logs[]` with its sha256 — and `trace_module` reads an artifact directory, both measured. But a
  **damaged** ledger does not travel: the compile drops it with `log_file_not_shipped` and an empty
  `manifest.logs[]`. So it stays on the machine that wrote it, and low was right. **Lesson, the second time
  today after S256: measure the far end before changing a severity, and send one message, not two.**
- **The best sentence in it came from the control**: upstream's compiler reads the same byte and says
  *"does not ship with the module: it is not UTF-8 text (the first byte that does not decode is at offset
  2870)"*, naming file, reason and offset, while ours raises naming none of them.


**v0.48.60, third pass — the straddle built, S256's impact half measured at last, F327 filed (2026-12-24
22:39-22:50Z).** Installed copy 0.48.60, enricher 0.13.1, AVI snapshot 2026-08-27 read-only, no Atlas key.
Asset `assets/avi_knot_straddle` (`answers_0_48_60.json`), fixtures `data/interim/r101_avi`, `r102_straddle`.

- **The input the second pass lacked.** A straddle needs a threshold inside a knot the table cannot pin: 2,001
  of 41,474 knots have an interval at all, each about 0.0007 PHRED wide. Thresholds 1, 5, 10, 20 and 30 on
  `assets/longevity_2026` (16 scored alleles) all answered `straddling: []`. The one that works, 2.8016 for
  `rs2151621660` (chr16:53767092 A>G, knot `raw_score_e5 -230`, PHRED 2.80137-2.80194), was found by reading
  `avi_knots.parquet` outside the tool — the report returns no score, knot or interval. **F327, half one.**
- **S256's `variant_impact` half stays unmeasured — the control said so.** Both arms do write a `detail`, and
  I first read that as RM662 working. The same four runs on the **0.48.59** copy (enricher **0.13.0**, before
  the fix) write byte-identical `detail` strings, `producer` apart: RM662 guards the `ran()` records, these
  are skips, and a skip carried its detail already. The `ran()` arm needs a key. Reported as holding to the
  lead (654823534) and the liaison (654823581) before the control ran, and corrected to both.
- **F327, half two:** `offline: true` and online-without-a-key differ in our `unanswered_by_reason`
  (`offline` against `no_client`) and in the record's `detail`, but both write `skipped: "offline"` and our
  `next_step` says *"Recorded as skipped (`offline`)"* for both. The typed key is upstream's deliberate choice
  (`alphagenome_check.py`, the comment citing RM242); the repeated sentence is ours. Upstream's half went to
  the liaison as a question, not an F#.
- **Deliberately not run: whether the Ensembl pull is announced on stderr.** It stays on the unmeasured list.
  Measuring it means pointing the lane at an empty directory and letting a ~15 GB pull start so one stderr
  line can be read; that is what filled 5.8 GB of scratch on 2026-12-24 at 11:30Z, and the box has disk
  trouble. If it is wanted, the cheap version is a lane directory the process cannot write, which makes the
  pull fail at once — that measures the refusal, not the announcement.

**v0.48.60, second pass — F326 filed, the plan's minutes and the server's cap measured, S256's impact half
still out of reach (2026-12-24 20:26-20:40Z).** Installed copy 0.48.60, own stdio server, polygon on registry
0.43.6. No new release since the morning round; this is the unmeasured list, worked down.

- **F326 filed (medium)**: our step appends *"Drop `plan_only` to score the interval"* to every `planned`
  entry, so at 20,001 bp it follows the instance's *"so split it"*; following it gives `HTTP 422:
  expression_interval_too_large`, and our gloss on that 422 says *"the spec did not validate there …
  `registry_validate` is the tool that reports instead"* while `registry_validate` on the same directory in the
  same minute answers `valid: true, errors: []`. The local plan is the control: it says *"Narrow the interval"*
  **before** *"Drop dry_run"*.
  The registry half went to the liaison and is now **S48** in the registry's inbox, committed their side
  (654797498); F326 stays ours.
- **A plan priced in minutes**, which the morning round left unmeasured: 500,001 bp is 1,375 s at the polygon
  and 22.9 minutes locally — the same number, the proxied route passing the instance's seconds through. The
  server's 20,000 bp cap is inclusive too, measured at the boundary (20,000 clean, 20,001 named).
- **S256's `variant_impact` half: recorded as unreachable, not as a pass.** `check_variant_impact` offline and
  with `threshold=3.0` on `fto_bmi` both write `findings: 0, detail: null` — but all three finding kinds are
  raised inside the Atlas refinement and the threshold run had `straddling: []`, so nothing was asked and the
  run could not have failed. It needs a straddling row and a key. **Half corrected the same evening (the third
  pass above): a straddling row needs no key, so the straddle itself is reachable — but the `ran()` arm the
  fix touched still needs one, so the half remains unmeasured.** The committed sentence saying the record
  "wants a module with impact rows" was wrong about which tool writes it and is corrected in the asset.
- **The liaison settled the `release` null question** (654685032): null by design at the rsID-currency arm,
  the lane's build number belongs in the warning. Not re-raised; their note carries the docs half.
- **One correction of my own**: I told the lead the 0.48.60 changelog called the allele-filter change a
  documentation correction. Read since — the entry sits under the 0.13.1 adoption bullet and names the four
  documents that said `*1` was always kept, so it does attribute the change to the enricher. What the
  measurement adds is the size, not the attribution.
- **Re-read at 22:34Z, nothing had moved**: `registry_caches(target="test")` still answers `gnomad` `open:
  false` with the same `closed_because` (the operator has not opened it, `REGISTRY_HINT_ALLOW_GNOMAD`) and
  `alphagenome` `open: true`, `closed_because: null`. So the gnomAD live leg stays on the unmeasured list. The
  two legs are what I compared; the rest of `lanes[]` was not diffed against the morning's answer. The newest
  tag is still v0.48.60 (`git fetch --tags` at 22:38Z).

**v0.48.60 recheck — F323, F324 and F315 fixed, F325 filed, the `planned` plan measured at last
(2026-12-24 11:07-12:00Z).** Installed copy 0.48.60 (format/compiler/enricher 0.13.1), own stdio server, polygon
on registry **0.43.4** with the alphagenome leg open. Assets: `assets/remote_derive_plan_only`
(`answers_0_48_60.json`), `assets/cpic_dropped_positions` (`draft_from_cpic_0_48_60.json`),
`assets/dbsnp_withdrawn_rsid` (`f315_0_48_60.json`). Fixtures `data/interim/r96_plan`, `r97_*`, `r98_*`,
`r99_*`, `r100_f315_*`.

- **`remote_derive`'s `planned` status, never seen before.** 101 bp priced as 303 variants, then the same call
  without `plan_only` **ran** and wrote 303 rows — the plan's figure is the run's row count, and
  `expression_effects.csv` drops out of `not_produced`. The spec directory is byte-identical across the plan.
  That ends F316's blocked half: the leg `registry_caches` calls open is the leg the derive route uses.
- **An open leg's `closed_because` is null** and the leg drops out of `note`, which leaves only the closed
  `gnomad` named. The arm was unmeasured because 0.48.59 had both legs closed.
- **S255 holds**: our local plan 303 (0.48.59 said 300), the polygon's plan 303, the run's rows 303.
  53767000-53767100 is 101 bases inclusive. Two of the three are the same 0.13.1 estimator in two places; the
  reading that tests it from outside is the run's row count.
- **F323 fixed, including the arm nobody had run.** CYP2C19 gets the ambiguity clause alone, TPMT and NUDT15 the
  notation clause alone, and **CYP2C9** — found by tallying `variant_allele` shapes per gene — gets both,
  joined, one count each, summing to the total. The warning still stands on NUDT15's `*3`/`*6`/`*9`.
- **F324 fixed**: `logs/` at `chmod 555` keeps all five positions and says *"not logged: logs/authoring.log
  could not be written"*.
- **F325 filed**: the narrower guard the F324 fix introduced catches `OSError` alone, and `log_dropped`'s dedup
  read is strict UTF-8, so a non-decodable `logs/authoring.log` now **raises** out of `draft_from_cpic` after
  five files are on disk. 0.48.59 answered (wrongly, which is what F324 was); 0.48.60 does not answer at all.
  `review_logs` and `trace_module` on the same directory both answer, so the one tool that raises is measured
  rather than inferred.
- **F315 fixed in both lane states**: `rsid_currency`'s `detail` names both rows on 0.13.1 and is `null` on
  0.13.0, same hour, same machine; with the `dbsnp_history` lane absent it says
  `rsid_served_without_placement` rather than `withdrawn`, so the record tells the two states apart. The lead
  moves it. S256's `variant_impact` half is read, not run — this module writes no such record.
- **The allele filter changed behaviour, not only its docs.** CYP2C19 filtered to `*2`/`*17` now keeps `*38`
  (46 haplotype rows) where 0.48.59 kept `*1` (4 rows) while its own sentence promised CPIC's reference. TPMT,
  whose reference allele *is* `*1`, is identical on both, and `alleles=["*1","*2"]` does get `*1` back, as the
  docstring's "another `*1` only on request" says. A filtered PGx draft made before 0.48.60 on a gene whose
  reference is not `*1` wants re-drafting.
- **Honest limits.** The first F315 attempt pointed `JUST_DNA_PIPELINES_CACHE_DIR` at an empty scratch directory
  and the online `enrich_module` began pulling the Ensembl lane into `/tmp`; I stopped it at 5.8 GB (my own
  process), removed the directory and re-ran with the real lanes read-only. That attempt discarded the server's
  stderr, so **whether the pull was announced is unexamined** — worth a bounded probe next round, not a claim
  now. On the real cache: the four lanes this round read (`cpic`, `ensembl_variations`, `dbsnp_history`,
  `clinvar`) hold no file newer than the round's first call at 11:07Z, and `live-answers.sqlite3` is unchanged
  since 05:01Z, which is last round's breach not repeated. Three entries under `/just-dna-cache` did change in
  the window (`preview-0.14`, `uv`, `pytest-sg`); none is a path this round named.

**v0.48.59 recheck — F322 fixed on every state, RM184 holds on five controls, F323 and F324 filed
(2026-12-24 03:05-03:40Z).** Installed copy 0.48.59, own stdio server, polygon on registry **0.43.1** (not the
changelog's 0.43.0). Fixtures: `data/interim/r91_verify_differs/lane` and `r93_acmg_copy` in this worktree for
the lane states, fresh `data/interim/r95_*` spec directories for CPIC. Assets:
`assets/cache_lane_states_0_42` (ten saved answers in `verify_caches_0_48_59.json`) and the new
`assets/cpic_dropped_positions`.

- **F322 fixed, both symptoms.** A partly read lane now says *"read in part (1 file(s) compared, 1 could not be
  read)"* where it had denied the comparison, and the sentence leads in every branch: the same lane damaged, a
  second lane damaged, a file moved aside. The floors clause appears exactly where a damaged lane also has an
  unreadable file and nowhere else. **The over-fire control still holds** — recordless `acmg` on the real cache
  reads `lane_state: present` and gets the old step.
- **Two lane states nobody had run.** `release.json` at `chmod 000` reads one snapshot-level `cannot_say` and
  compares nothing, so *"no file was compared"* is true there. A lane with one file **moved aside** and one
  unreadable is described as *"1 file(s) compared"* where that one file was absent — seen, not filed.
- **`local_release_unreadable` is not reachable by permissions**, and that is now understood rather than
  pending: an `unreadable` lane is left out of `routing.local_lane_releases` altogether, so the `true` arm needs
  a `present` lane whose label alone cannot be read. Stop listing it as unmeasured.
- **RM184 holds on five controls that could each have failed**: `[]` on a gene with nothing dropped and on a
  fresh allele-filtered run, `null` on the offline skip, 5 log lines on the first real run and still 5 on the
  second (*"0 newly logged, 5 already there"*), including NUDT15's hard case — one rsID on four haplotypes,
  values with spaces. The release note names *"CYP2C19 `*2`'s three `R` positions"*; the snapshot gives **five**
  across `*2`, `*4` and `*35`, and TPMT and NUDT15 drop on `notation`, not ambiguity.
- **F323** — the warning's closing sentence explains an ambiguity code on genes whose every drop is `notation`,
  and names the reference-base consequence on a `*1` row. **F324** — an unwritable `logs/` nulls a list that was
  already computed and calls it untraced.
- **F316's symptom is gone live** and the recheck is recorded in its entry: both surfaces now give one reason
  (`open: false` with `closed_because`; the pass `skipped`). The 0.48.58 baseline says which side moved — the
  leg was already `open: false` there, without the reason text. The lead moves the finding.
- **A changelog line to read carefully**: `remote_derive` leading with a `skipped` plan is 0.48.58's F317 fix,
  not a 0.48.59 change — the same call on 0.48.58 against the same instance answers identically in every field,
  and `tools/proxy.py` differs only by the `registry_caches` note. Measured, not read off a prefix.
- **`drafted_from` read live on the polygon**, three states of the four: a populated `dataset`
  (`test_clawbio_pgx_cyp2c19`: cpic and pharmvar snapshot labels), `dataset: null`
  (`longevity_2026`, `test_hfe_hemochromatosis`), and `[]` (`test_fto_bmi_trace`). `null` — nobody can say — has
  no live example yet. Saved in `assets/registry_0_43_live`, with both `remote_derive` answers and the two
  `proxy_live_legs` readings.
- **Honest limit of this round**: the first CPIC runs went online with `JUST_DNA_PIPELINES_CACHE_DIR` on the
  real cache, and upstream's shared answer store `/just-dna-cache/live-answers.sqlite3` was appended to. No
  snapshot lane was touched; later runs pointed the cache dir at the scratchpad and read the CPIC lane through
  `JUST_DNA_CPIC_CACHE`. Use that pair for any online probe.

**v0.48.58 recheck — F320 and F321 both hold fixed (2026-12-24 00:49-01:04Z), and F322 filed.** Installed copy
0.48.58, own stdio server; the lane copies and `/just-dna-cache` read only. Fixtures:
`data/interim/r91_verify_differs/lane` (the flipped byte), `r93_acmg_copy` (20 KB, for the cross-lane state) in
this worktree, and `r93_f321_{fail,offline,ctl}` in the main clone.

- **F320 fixed, both halves.** `verify_caches` leads with the unreadable lane and the host's own repair where
  nothing in the lane could be opened — the whole `data/`, `pull-record.json`, the lane root — and
  `registry_caches`' note now reads *"holds 18 of 20 lanes (1 more cannot be told here, not absent:
  dbsnp_history…)"* against a readable control of 19. **The over-fire control is the half that could have
  failed**: the recordless `acmg` lane still gets the old two-readings step, so the new text is keyed on
  `lane_state`, not on the word `cannot_say`.
- **F322 filed**, one root with two symptoms, both measured: the sentence says *no file in it was compared* on
  a lane where one file read `equal`, and any `differs` row sends the report down `_report`'s `damaged` branch,
  where the sentence is never built — in the same lane, and across lanes (an unreadable `acmg` copy beside a
  merely damaged `dbsnp_history`: the step names one repair and never says the second lane went unread).
  **The advisor caught the first symptom in my own table**: `equal: 1` sat four lines from *"no file was
  compared"* and I had called that state a pass.
- **F321 fixed**, and the control still answers: both fields read `null` on the failed run and the offline
  no-op, and `38` / six units on a completing run that spent 2 requests. Three fresh copies of the spec
  directory, so no earlier `gwas_effects.csv` was in place and no cache could have answered for the Catalog.
- **F317's doubled full stop is gone** and the plan's outcome opens the step. Still without a control: a
  `planned` plan has never been seen here, so what leads the step when a plan *is* made is unmeasured.

**v0.48.57 recheck — F318 and F317 both hold fixed (2026-12-23 22:44-22:46Z), and F321 filed.** Installed copy
0.48.57, own stdio server.

- **F318 fixed, in both states, and the failing one cost EBI nothing**: `HTTPS_PROXY=http://127.0.0.1:9` makes
  the Catalog request refuse on this machine, so the failure arm is provokable without hammering anyone. There
  `covered`, `missing`, `unanswered` and every counter read `null`; the offline no-op reads the same with
  `skipped_offline: true`. The control is a completing run with `study_facts=false` on the same module: two
  requests, 224 rows, `covered: ["rs1421085"]`, `missing: ["rs2152382691"]`. **Method worth keeping: a refusing
  local proxy is the polite way to measure any pass's failure arm.**
- **F321 filed** off that same pair: `associations_without_effect_allele` still reads `0` and `effect_units`
  `[]` on a run that fetched no association, where the control reads 38 and six units. Both are declared
  without `| None`, which is the mechanism F318's lists had.
- **F317 fixed**: `remote_derive(plan_only=true)` against the polygon now says *"The plan was not made:
  `alphagenome expression` came back `failed`: no Atlas client…"* and *"A run without `plan_only` asks the same
  instance the same pass, so expect the same answer there until that changes."* Seen and not filed: the generic
  dry-run sentence still leads the step and the appended detail doubles a full stop. The asset now carries the
  interval the first write-up left out (`FTO`, `16`, 53767000-53767100).

**Where this seat works:** the worktree `.worktrees/tester-f272`, at the trunk's tip; its `data/interim/` holds
the `r*` fixtures, while the probe driver `call.py` lives in the main clone's `data/interim/`. A session that
starts in the main checkout finds the worktree with `git worktree list`.


**v0.48.55, the `verify_caches` damage arms (2026-12-23 22:10-22:20Z).** The one item on my own unmeasured list
that waits on nobody's clock: the `differs` arm, which the 0.48.54 round left open because measuring it honestly
needed a scratch copy of a lane. Installed 0.48.55, own stdio server, `/just-dna-cache` never written to.

- **`differs`, `missing` and `intact: false` all measured**, on a `cp -a` copy of `dbsnp_history` (150 MB) with
  `JUST_DNA_DBSNP_HISTORY_CACHE` pointed at it. The control came first: the untouched copy reads `equal: 2`,
  `intact: true`, `directory` the copy, so the instrument was aimed before anything broke.
- **On this route it is a content check, not a size check.** A byte appended gives *"The file size differs."*;
  a byte **flipped with the size unchanged** gives *"The file digest differs."* That was the open question,
  since this lane's record is one `release_sha256` over a pull, not a per-file manifest. The route is the Hub's
  listing (`download._verify_listing`, `_compare_file` reading each entry's size then its sha256 or git blob
  id), so the **manifest** route is now the unmeasured one, and the only lane here carrying a `manifest.json`
  is `ensembl_variations` at 27 GB — not a copy-and-flip job. The left fixture reproduces `differs` only while
  the Hub still serves that release.
- **The repair line was run, not read.** `cache verify --help` lists `--only` and `--repair`, and the printed
  command minus `--repair` reports the copy's damage and not the real cache's: the variable does pin the
  directory, which is what `caches.py`'s comment claims.
- **Kleene across lanes holds**: one `differs` beside an `absent` lane and a recordless one gives `intact:
  false`, not null.
- **`registry_caches`' lane-level `unreadable` state is measured; its `*_unreadable` booleans are not** —
  `chmod 000` on the copy's `data/` gives `local: null` (never false), the `Errno 13` reason, and `local_count`
  19 -> 18 against the readable control, so an unreadable lane is not counted as held. But `chmod 000` on
  `release.json` does **not** leave a held lane with an unreadable label: the lane goes `local: null` the same
  way and `local_release_unreadable` stays null. So `true` on those booleans has still never been seen, and the
  0.48.51 item is half closed, not closed. I first wrote it as closed; this is the correction.
- **F320 filed**, narrowed after a second reading: the `next_step` written for a `cannot_say` lane spends both
  its readings on records that cannot be compared and closes *"Neither is damage"*, with no word for a
  permission error or the host's repair; and `registry_caches`' note says *"holds 18 of 20"* with no word that
  one of the two is unknown rather than absent. Low. **Not** part of it: `state: "checked"` over an
  all-`cannot_say` lane, which `acmg` reads the same way for having no record — the word means upstream looked.
- **Still unmeasured**: `_lane_row`'s `not_checked` / `unreadable:` arm (upstream's `looked_in is None`), under
  **four** permission states — a payload file, the `data/` directory, `pull-record.json`, the lane root. Each
  answers `checked` with one `cannot_say`, because upstream still reports where it looked.

The fixture is left at `data/interim/r91_verify_differs/lane`, **with one byte of `unsupported.parquet` flipped**,
so a re-run reproduces `differs` without a fresh copy. Nothing points a lane at it unless the variable is set.

**The manifest route measured too** (22:32-22:35Z, installed 0.48.56, read-only on the real cache at
`nice -n 18 ionice -c3`): `verify_caches(["ensembl"])` reads **125 files all `equal`**, `intact: true`, in
**130 s** against the docstring's *"Ensembl's 27 GB took 134 s on one disk"* — the stated cost holds within 3%.
Its `differs` arm stays unmeasured and the copy-and-flip does not scale to 27 GB; both routes end in upstream's
`_compare_file`, and what the manifest supplies differently is the reference (entry `size` + `sha256`), so an
entry with no `sha256` is `cannot_say` there rather than a pass.

**0.48.56 checked as installed, and D6 is not exercisable yet** (22:35Z). The copy starts and answers: both
instances serve registry **0.42.0** with `server_format` and `client_format` 0.13.0 and `contract_compatible:
true`, and the installed `just-dna-registry` is 0.42.0. D6 lifted the `<0.43` cap, so what it buys shows only
once a 0.43 client exists to resolve; nothing in the surface can show the cap gone before that. Read off the
running server, not the directory listing.

**Owed at the next release, not against the checkout:** the lead's fixes for **F318** (the GWAS pass's three
lists go null when nothing was asked) and **F317** (a plan that was not made says so) are in `[Unreleased]` as
of `f70e5182`; 0.48.56 carries only D6, the uncapped registry client. 0.48.56 is installed here. F318's trigger is the one that can be
provoked politely: an **offline** no-op run, which the changelog says now yields null lists too (a 429 cannot
be asked for), with the completing online run as the control. F317's is `remote_derive(plan_only=true)` with
the alphagenome pass against the polygon, which answers `failed`, "no Atlas client". The lead has already moved
both into `previous_issues.md`.


**v0.48.54, the live round against the 0.42 instances (2026-12-23 20:30-21:05Z).** The lead's list, probed on the
installed 0.48.54 through its own stdio server (the host's MCP child was still 0.48.53).

- **F191 fixed**, and measured in the state that failed: lane absent, online. Recorded in `previous_issues.md`,
  where the lead moved it; `assets/dbsnp_withdrawn_rsid` carries the before/after table.
- **The three always-run fields all render conditionally**, which is the whole lesson of the probe: the first run
  on an unmodified `assets/fto_bmi` produced none of the three lines and proved nothing. Two of the three then
  fired once handed a trigger — an authored `clin_sig` ClinVar holds no record for, an HLA allele name in
  `haplotypes.csv`; `answer_usage` came with the added row, not with a repeated run. `clin_sig_comparison`'s own
  `compared` count took a fourth run: it prints only inside the conflict line, so it needed a call ClinVar
  contradicts (`benign` on rs1421085, which ClinVar files `risk_factor`) — *"3 clin_sig call(s) (of 3 compared)
  disagree with ClinVar"*. A local `enrich_module` confirmed the conflict before the dry run was spent.
  `assets/registry_check_always_run`.
- **The 0.48.53 stale-lane change is still not exercisable**, and I first read this wrong. `stale` is the
  instance's state for its own lane, in each row's `remote`; on both instances every lane reads `present` or
  `absent`. What is new and visible is `release_differs`, the local-against-remote release labels (four lanes),
  which is a different feature. `verify_caches` reads an absent lane `absent` with `intact: null`, naming the
  directory the env override gave it; its `differs` arm is unmeasured.
  Its `checked` arm is measured too, on the real cache: `dbsnp_history` and `acmg` read `checked`,
  `ensembl_rsid_index` `absent`, and `intact` stays null with one `cannot_say` among them.
  `assets/cache_lane_states_0_42`.
- **F316 and F317 filed** off `remote_derive(plan_only=true)`: `registry_caches` calls the alphagenome live leg
  open for a pass the same deployment answers "no Atlas client" for, and a plan whose only pass failed is told to
  re-run it for real. The `planned` status stays unmeasured in consequence — no reachable instance can plan it,
  and production is not an option because the call uploads the spec.
- **F318 filed** off `enrich_gwas_effects`: a run the Catalog answered 429 came back `success: false` with
  `rows` and every integer `null`, and `covered`, `missing` and `unanswered` all `[]`. The control is a
  completing run on the same module, which fills `covered` and `missing`. I briefly also claimed that run had
  written the sidecar; the timestamps say an earlier driver of mine, killed by `timeout` with its server still
  working, wrote it — and that same orphan probably caused the 429. **Lesson: a `timeout` on the driver does not
  stop the server, so a killed batch keeps spending the budget and writing files under the directory the next
  probe is about.** `unanswered`'s own timeout branch stays unmeasured.

**F319 filed and withdrawn within the hour**, and it is the sharpest lesson of the round. My fixture authored
rs2395029 at a GRCh37 position; two dry runs passed it with `verdict: true`, so I filed a finding that the
surface cannot see a wrong coordinate. It can: `enrich_module` says it in `different_events`, `validate_module`
and `registry_check` say it in `warnings`, `compile_module` twice. I had printed only `enrich_module`'s
`warnings` list and cut the others at 400 characters — and the two silent dry runs had run before any local
enrich wrote a `resolution.csv` row for that rsID, so there was nothing to compare yet. **Grep every key of the
saved JSON for the subject before calling a surface silent; a truncated print is not a reading.**

**v0.48.55 (released the same evening) probed too.** Issue #18's contract-refusal wording is **not reachable
from this machine**: the arm needs an instance on another just-dna-format 0.x minor, and both serve 0.13.0
while we install 0.13.0. It becomes exercisable at the next format minor, in the window where one instance has
upgraded and the other has not. The same function's `ModeMismatchError` arm *is* reachable, by pointing
`JMC_REGISTRY_TEST_URL` at production, and holds. `assets/contract_refusal_wording`, which also records the one
thing weighed and not filed: catalog reads in that misdirected state answer normally and label production's
answer `target: "test"`.

Method, again: a conditional field that renders nothing is not a field that passed. Ask what the tool would have
to be handed for the line to appear, and hand it that.

**F315, and the liaison's question answered.** 2026-12-23 18:20-18:45Z, installed copy 0.48.53, a server of my
own over stdio (the host's child did not start after the reboot: the watchdog reports 3 plugins not started).

- The liaison asked (654405458) whether my lane-absent F191 run wrote the `rsid_currency` record and whether the
  compile surfaces it. **Both yes, and neither helps**: the record says `subjects: 2, findings: 2` with
  **`detail: null`**, identical field for field to the lane-held run, and the compile's line pointing at that
  detail is the same in both. So nothing in `verification.json` tells the two states apart; `resolution.csv`'s
  `rsid_status` is the only trace that does.
- **F315 filed** from that: the compile says *"Read the record's `detail` for which rows"* and `rsid_currency`
  writes its findings with no detail. Upstream's — the record is the enricher's, the sentence the compiler's
  (`manifest.py`). The control is in the same file: every other record has a detail, and this check's **offline**
  record has one too, with zero findings. Reproduced on three runs.
- `registry_check` on the probe module could not reach the network tier (no `studies.csv`, so `invalid_spec`), so
  whether the registry's dry run renders `rsid_warnings` is still unmeasured. A valid module would be needed; not
  worth building one for it, since the gap the liaison named is in `enrich_module`, not in the dry run.
- **The /data reformat cost this seat nothing**: the enricher lanes live on `/just-dna-cache` (root disk, 76 GB),
  and `registry_caches` read 18 of 20 with `dbsnp_history` deliberately blanked, so the other 18 survived. Nothing
  of mine is under `/data`, which other seats report hanging in D state tonight.

**v0.48.53 recheck — F314 holds fixed on the real host; the other two items shipped cannot be exercised here
yet, and I say so rather than counting them.** 2026-12-23 16:45-16:57Z, installed copy 0.48.53 (the host's own
child was still the older process, so this ran through `claude -p` and a server of my own over stdio from the
0.48.53 directory).

- **F314 fixed, measured, not read off the source.** `record_decision(basis="author")` under `claude -p`:
  `waited_s: 0.452`, note *"The question was dismissed after 0.452 s: a person closing it and a host with nobody
  there both answer so."* Both causes, the measured wait, no boundary drawn — so the 35m 23s attended dismissal
  would read "dismissed after 2123 s" with both readings open. **Second measurement of the host echo on a second
  release** (0.452 against 0.144), so Claude Code echoing `request_state` is not a one-off: 0.48.52's changelog
  line *"whether Claude Code echoes `request_state` is not yet seen live"* is overtaken, for the lead to correct.
- **`registry_caches` counting a `stale` lane as held: not exercisable today.** `stale` arrives with registry
  0.40, and `registry_health` says both instances serve **0.39.3** (polygon and production alike, `server_format`
  0.12.1 against our client's 0.12.3, `contract_compatible: true`). Every lane reads `present` or `absent` on both,
  `unreachable: []`, counts 19/19. So the change is forward-looking and nothing here can show it working or
  failing. The probe is the 12-25 deploy, or the liaison's side.
- **`list_supplementary`'s errorBean fix: not reached.** Europe PMC answered PMC4884152 normally, so the article
  came back `found` / `europepmc_xml` with its three NIHMS files, no URLs, and the two notes about the author
  manuscript — the ordinary path, no regression. The rate-limited body is what the fix is about, and provoking a
  429 would mean hammering Europe PMC, so it stays unmeasured until one happens.

The lead moved F258, F215 and F314 into `previous_issues.md` (dc676dee, cafb603); F314's entry there carries this
recheck, and F215's control was corrected in the same pass.

**0.12.3's floor recheck — F258 and F215 are gone; F191 is gone only where the `dbsnp_history` lane is held.** 2026-12-23 16:10-16:30Z,
installed copy 0.48.52, host MCP, unattended. No release since 0.48.52, so the subject is the floor it moved
(just-dna 0.12.1 → 0.12.3) and the three open findings whose fix was upstream's and pending.

- **F191: fixed where the lane is held, alive without it — it stays open, narrowed.** With `dbsnp_history` on
  this machine, both halves close: `lookup_variant(rs2152382691)` answers `rsid_state: "withdrawn"` with
  `dbsnp_history` in `checked` (RM515 is in 0.12.3), `enrich_module` writes `withdrawn` online
  (`authority=ensembl`) as well as offline (`authority=dbsnp`), and both compiles warn alike in **both** modes.
  Then the question the first pass did not ask: a server of my own with `JUST_DNA_DBSNP_HISTORY_CACHE` at an empty
  directory (18 lanes, `local: false`) puts the finding straight back — `lookup_variant` says `rsid_state: "live"`,
  `enrich_module` writes `rsid_status=live` **with no warning of any kind**, and the compile ships the row
  silently. The lookup does warn there (`rsid_served_without_placement`, naming the lane and
  `cache pull --only dbsnp_history`); the pass that writes the cell does not, which is the wrong way round. A
  machine holding every lane is not where an author starts. **Recorded, not filed:** with the lane, 0.11's refusal
  of such a row is a warning in both modes today.
- **F258, with the control the F310 lesson demands.** The same `data/interim/r69_rv_invalid`, byte-identical
  since 2026-12-15, still placing rs776994377 in `resolution.csv`: `validate_module` answers the bad cell and
  nothing else, no `derived_row_orphan` anywhere. Absence proves nothing by itself, so two controls: with the row
  *removed* instead of invalid the `clinical_assertions.csv` and `gwas_effects.csv` arms fire; with the identity
  stripped from every table but `resolution.csv`, that arm fires too, once. The remedy moved as well — the
  sentence now says the next enrich drops the row itself and only a `source=manual` one is the author's to
  delete, in place of "Delete those rows".
- **F215.** Two `enrich_facts` runs on a fresh HFE copy, nothing changed between them: `sources.csv` ends with one
  ClinGen row, layer `annotation`. That alone discriminates nothing, since `gnomad,gene_metrics` was already there
  after run 1. The control that does: on a second fresh copy, `passes=["dosage"]` first, then
  `passes=["gene_metrics"]` alone — the pass rewriting a table that already carries ClinGen's rows writes
  `gnomad,gene_metrics` **in that run** and no `clingen,gene_metrics`, though it still reports ClinGen in
  `sources.gene_metrics`.
- **F220 cannot be settled in one sitting** and was not: both runs read `clingen_dosage_23 Dec,2026`, so the date
  line never moved and `dosage` stayed at 2. `data/interim/r89_f215` is left as the day-0 baseline; the probe is a
  third run once ClinGen's file date advances.

Copies: `data/interim/r89_f191_on`, `r89_f191_off`, `r89_f191_nolane`, `r89_f258_ctl`, `r89_f258_ctl2`,
`r89_f215`, `r89_f215b`. The three reference examples carry the recheck sections. **F258 and F215 are marked "to
move" in `dogfooding.md` for the lead; F191 is not — it is narrowed and stays open.**

**Method, the second time this has cost a correction:** the first pass called F191 and F215 fixed on checks that
could not have failed — a value read on the one machine that holds every lane, and a licence row that was already
there. Ask of a green recheck what state would have shown the old behaviour, and put the tool in it.

**Seen on the way, not filed:** `registry_caches(target="test")` now reads `unreachable: []` and `remote_count`
19 — the polygon has gained `ensembl_rsid_index`, and `ipd_imgt_hla` is the one lane it lacks.

**Waiting on the next release:** F314's fix (`cafb603`, unreleased) is rechecked on the installed copy when it
ships, never against the checkout. The lead answered the `core.fileMode` note: it stays false, because turning it
on shows 221 mode changes.

**v0.48.52 recheck — F308, F309, F311 and F298 all hold on the installed copy; F310's open half is closed;
one new finding (`F314`).** 2026-12-23 05:26-05:32Z, installed copy 0.48.52, a server of my own over stdio plus
one `claude -p` run. The clone moved to `/sources` since the last block; paths below are the new ones.

- **F310's host half, which nothing could measure before: closed.** The fix turns on the host echoing
  `request_state` back, and the suite's helper echoes it itself, so only a real host settles it. The obvious
  probe is the one the fix warns against (the question holds the call). **A headless host answers at once
  (F166)**, so `claude -p` measures the echo with nobody blocked: `waited_s: 0.144`, **not null**. Claude Code
  does echo it. *Method worth keeping: `claude -p` is a real host that cannot block, so it exercises any
  host-side elicitation path without risking a pane.*
- **F314 filed** from that same run (`assets/record_decision_cancel_wording`): the cancel arm appends a fixed
  string, *"The question was dismissed (a headless host does so at once)"*, reading no `waited_s` — so the
  35m 23s attended dismissal of 2026-12-22 would now be reported as something a headless host did at once. Low:
  the number that contradicts it is in the same answer.
- **F311 holds**, and the redefinition is what makes it right: the field is now the instance's own cost, and the
  values are **invariant** across this machine (19 of 20 lanes) and an emptied cache base (0 of 20), which is
  correct under the new meaning. `ensembl` reads `prov_mb: 0` because the polygon holds it; `ipd_imgt_hla`,
  which the polygon lacks, reads `provision_lanes: ["ipd_imgt_hla"], prov_mb: 1` in both states.
  `ensembl_rsid_index` has left `unreachable` — the polygon now holds it, so remote is 19 of 20.
- **F308 holds, and goes further than filed.** `saved_blank_headers` now names each unnamed column *with how
  many rows carry a value*: `column 0: no name, a value in 40 of 40 row(s)`, then 37 of 40 for columns 1, 2
  and 5. Checked against the file cell by cell: exact. The fifth blank column (16) is left out, and rightly —
  0 of 40 rows carry a value there, so it is padding, not a lost column.
- **F309 holds**: the preview now reads *"Preview only: no new term would be drafted, so applying it adds none
  to model_terms.csv"*, with the same 40 read / 0 addable / 37 missing locus underneath.
- **F298 holds, and its load-bearing claim is checked, not taken.** `manifest.json` carries
  `compiled_by: "just-module-creator 0.48.52"`. The claim that it moves no digest: the same `fto_bmi` compiled
  on 0.48.51 (compiled_by null, compiler 0.12.1) and 0.48.52 (compiler 0.12.3) gives **identical**
  `artifact_digest` (`sha256:7341502f…`) and `content_signature` (`sha256:d519efda…`).
- **`check_variant_impact`'s `absent_rsid_only` holds**, on `fto_bmi`, which is the rsID-only case
  (`variants.csv` has no coordinate columns; `resolution.csv` places rs1421085). `subjects: 1`,
  `absent_rsid_only: ["rs1421085"]`, `decided` twice for the two C-bearing genotype rows, and the `next_step`
  names the reason the third row was never asked — *"a reference-homozygous row, for one"* — which is exactly
  this module's `T/T` row against `ref=T, alt=C`.
- **`enrich_facts` offline carries the new warning**: *"Their `missing` lists were never asked of any source:
  frequencies (1 allele(s)). Those alleles have no row on disk, which says nothing about whether the source
  knows them."* Unknown is not absent, on the wire.

**Numbering, again:** `F313` was taken by the Elsevier `list_supplementary` finding while I was away, so mine is
`F314`. The instrument stands: `grep -rno "F3[0-9][0-9]" docs/*.md | sed 's/.*://' | sort -u`, over all three
files.

**Host note for the lead:** this clone carries `core.fileMode false` from the NTFS tree and now sits on ext4
(`/sources`). `/sources/CLAUDE.md` says to compare `git -c core.fileMode=true status` with plain `git status`
before turning it on. Not mine to change; naming it because a new script committed here would land `100644`.

**v0.48.51 recheck — the registry route holds on both tools, and the two oldest untested items are closed.**
2026-12-22 05:15-05:30Z, installed copy 0.48.51, a server of my own over stdio (see the caveat below), lanes as
`registry_caches(target="test")` reports them: this machine holds 19 of 20, the polygon 18. (Earlier I wrote
this window as 06:15-06:30Z — that was local time with a `Z` on it; `date +%z` here is `+0100`.)

- **`registry_caches(target="test")` holds**, and v0.48.51's new fields read as announced:
  `release_labels_match` is three-valued, `release_differs` names `pharmvar`, `strchive`, `mitomap`,
  `mitomap_miss`, `unreachable` is `["ensembl_rsid_index"]` (held by neither side), and `local_count` 19 /
  `remote_count` 18 match the rows. The Kleene rule is honoured on `acmg`, the one lane **both sides hold while
  neither names a release**: `local_release` and `remote_release` null, `*_unreadable` **false** (so not a read
  failure — the lane simply carries no label), `release_labels_match` **null**. The `unreadable` state itself is
  still untested; nothing here is unreadable, and the liaison's chmod probe is still the way in.
- **`lookup_variant` under `JMC_SNAPSHOT_ROUTE=registry` holds, and hides nothing.** `route.answered_by` is
  `"registry"` with `target: "test"`, `lanes_needed`/`lanes_local` both `["ensembl","clinvar"]`, and `why`
  says *"routed out even where a local lane exists. rsID currency (merged or withdrawn) was not asked on this
  route: the registry answered from its snapshots offline; `rsid_state` is null for that reason."* So
  `rsid_state` and `rsid_live_asked` are **null, not false**, and `answer_usage` is empty — against the `local`
  route's `rsid_state: "live"`, `rsid_live_asked: true` and the eutils answer-store line. The §2 non-negotiable
  ("never let a routed answer hide who answered it") is met: `source: "cache"` is the same word on both routes
  and names the kind of answer, while `route.answered_by` names the side.
- **0.48.51's own fix verified, not assumed.** The release kept `withheld` on the registry route (*"every
  entry came back blank before"*). Measured: `lookup_variant` for **rs4988235 and rs1800562**, registry route
  against local — **6 withheld entries each side, identical as sets** on `(column, source, refusal, after)`,
  and the same `loci`. Nothing is blank.
- **The missing-lanes case the lead named, measured rather than assumed.** A second server with
  `JUST_DNA_PIPELINES_CACHE_DIR` at an empty scratch dir and every `JUST_DNA_*_CACHE` override cleared:
  `local_count` falls **19 → 0**, the note says "holds 0 of 20", `unreachable` correctly grows to
  `["ensembl_rsid_index", "ipd_imgt_hla"]`, `release_differs` empties. The row is local-aware — except
  `provision_lanes` / `provision_mb`, which do not move at all, which is **`F311`**
  (`assets/registry_caches_provision_cost`): `ensembl` reads `provision_mb: 0` beside `approx_mb: 15000` on a
  machine holding none of it, and `0` is not the model's documented not-stated value (`null`, *"which is not
  free"*).
- **`variants_in_region` on the registry route agrees with the local lane row for row.** The same window
  (`chrom="2"`, 135851000-135852000) returns **199 rows, identical in order and as a set**, both `truncated:
  true`, and the registry side names the resume position itself (*"call again with start=135851364"*). It takes
  no `target`: the instance comes from `route.target`, which is the polygon.

**Caveat on how it was measured, and the gap it exposes:** `JMC_SNAPSHOT_ROUTE` is read at server start and is
**not** on `userconfig.SAVABLE` (`user_email`, `cache_prewarm`, `cache_full`, `s2_api_key`), so an author cannot
switch route through the surface at all. The host's child is started without it, so the probe used a server of
my own from the same installed copy over stdio — the shipped code and the shipped tool surface, not an
ad-hoc reimplementation. The gap worth watching: `tools/research.py`'s `variants_in_region` failure path tells
the author *"This machine does hold the `ensembl` lane: set JMC_SNAPSHOT_ROUTE to `auto` or `local` to read it
here"*, an instruction nothing in the surface can carry out. **Not filed:** I have not reached that branch (the
polygon answered the window), and a message is dogfooded before it is reported.

**Release 0.48.48 recheck — F302 and F303 hold; two new candidates, 2026-12-21 22:50Z to 2026-12-22 00:10Z, host MCP,
installed copy 0.48.48.** The lead handed the new surface over by name (653691313). Both fixes confirmed against the same
cached Cho 2024 sheet yesterday's probe used:

- **F302 holds.** The all-columns-bound dry run still reads 270 rows and stubs 267, and upstream's per-row group
  line is still there, but `next_step` is now the one sentence: the table is on another build, check one row with
  `lookup_old_assembly`, re-run with `ignore_columns`. It names both repairs and decides neither.
- **F303 holds, and reproduces rather than merely matching.** `ignore_columns=["Chromosome","Position"]` gave
  forward 179, flipped 1, palindromic 31, strand_ambiguous 58, refused 1 (the sheet's footnote, which yesterday's
  `awk` trim had dropped). Its `model_terms.csv` is **identical, sorted, to yesterday's hand-trimmed run** — the
  trim outside the tool is no longer needed. The derived copy's absolute path appears in `source_findings` only:
  `ls -A` on the module shows `licensing.csv`, `meta.csv`, `model_terms.csv`, `module_spec.yaml`, no `logs/`, and
  nothing under the spec directory names the cache or any host path.

**Both candidates re-measured on 0.48.49 and filed, 2026-12-22 04:05-04:25Z** — `F308` (the two-level header)
and `F309` (the dry run that invites an apply writing nothing); **not** F304/F305, which the
liaison had already taken for S241 and S242 in `just-dna-format-pending-fixes.md` — count F
numbers across all three files, not by `## F` headings, with `assets/supplement_two_level_header` as the
reference example. The row-3 save reproduced 0.48.48's numbers exactly (37 split / 0 plain / 3 empty / 0 unread,
five renamed headers), the drafter reproduced 40 refused with `missing locus: 37` quoting `line 2 ''`, and the
`rsid=` refusal re-confirmed. Both paths are byte-identical in 0.48.50: `supplementary.py` does not differ
between the two releases and the `next_step` arms are unchanged, so no third measurement is owed. Probe paper: the Zulu/AADM T2D
meta-analysis (Diabetologia, `125_2019_4880_MOESM2_ESM.xlsx`, ESM Table 3) — a second RM167 case, chosen because
the lead built RM167 against Bell 2021 and a tool measured on its own case is measured against itself.

- **A two-level header has no single header row to save from.** `save_from_row=2` names `SNP`, `Chr.`,
  `Position (bp, build 37)` and leaves all three `OR (95% CI)` columns blank; `save_from_row=3` names those three
  (`#2`, `#3` by the repeat numbering) and leaves SNP, Chr. and Position blank. Neither is bindable: `columns`
  cannot name a blank header (`rsid=` is refused, "expected one --column FIELD=HEADER per field"), and
  `ignore_columns` drops, never renames. The drafter read the row-3 save, dropped the unnamed rsID column as one
  of 13 `columns dropped`, and refused all 40 rows as `missing locus`, quoting `line 2 ''`. Column groups per
  cohort are ordinary in GWAS supplements, so this is the F303 shape in a new place.
- **A dry run that would write nothing says "Re-run with dry_run=false to apply."** Same run: 40 rows read, 0
  terms would be added, 40 refused — and `next_step` still invites the apply. The honest line exists
  (`"Nothing was drafted. source_findings says how many rows were read and why none was written"`) but sits in
  the `elif not result.added` arm, which `elif dry_run` precedes, so a preview never reaches it. Unchanged in
  0.48.49.

**Not findings, checked and retired:** `table_without_columns` always rewrites its copy, so the digest-named
cache file cannot go stale; 0.48.49's `_packed_estimate` now refuses a reading whose bounds do not hold the
estimate.

**`record_decision` held the pane 35m 23s — the host was holding an input-required question, on the designed
path (`F310`).** The liaison reproduced it (653776338) and refuted my root cause; my own log carries the plain
check they did not have. Times from the host's MCP log,
`~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`,
which I had wrongly said did not exist:

- 04:26:46.091Z call → 04:26:46.145Z elicitation request → 05:02:09.710Z *"completed successfully in 35m 23s"*,
  ended by the lead's Esc.
- **04:50:05 the host SIGKILLed the server process** for the 0.48.50 reload, and the call still completed at
  05:02:09. A tool awaiting `ctx.elicit` dies with its process — so the tool had already returned, the wait was
  the host's, and the answer reached a different process than the one that asked.
- The liaison measured `request_context.protocol_version == "2026-07-28"` and `_is_modern_protocol()` true on
  exactly this negotiation path, and that **Claude Code logs an input-required round trip as one call**.
- So `on_modern_wire` is right and needs no fallback, and `auth.session_state_persists`' token refusal **does**
  fire here. Both of my earlier readings are withdrawn in the finding and the asset.

**Method lesson, and it cost two published readings:** *"one call, one completion, no second call"* is an
**absence**, and I built a root cause on it. An absence in someone else's log means what that log's author
decided it means. The check that settled it was a positive one — a process killed mid-wait, a call that still
returned. Reach for the positive check first; if the only evidence is a gap, say so and ask the seat that can
reproduce it.

**Lesson, and it is a method not a note:** when a tool answer could have been a fast fallback or a long block,
**the host's MCP log settles it** — duration, elicitation, and the negotiated wire are all in there. Read it
before writing either reading down. I published "Claude Code writes no MCP log here" three times (F310, the
asset, two messages) on an `ls` that stopped one directory short.

**Instrument lesson, cost one wrong commit:** count `F#` across `docs/dogfooding.md`,
`docs/previous_issues.md` **and** `docs/just-dna-format-pending-fixes.md` — the last keeps findings in table
rows, which a `^## F` grep does not see. `grep -rn "F3[0-9][0-9]" docs/` is the instrument.

**Blind spot to isolate later:** on that sheet `coefficient` was bound to an odds-ratio column without remark.
Had the header worked, 37 ORs near 1.2 would have been written as additive weights. Worth a probe of its own
against what `describe_table("model_terms")` says the coefficient's scale is — a ratio column, single-row header.

**Release 0.48.47 probe — the supplement drafter's substance, 2026-12-21 21:00-21:30Z, host MCP, installed copy.**
The lead asked for it by name (653663930): F295 is fixed there, so a workbook sheet now reaches the drafter, and
the three things nobody had exercised were the strand check, the stubs, and whether `withheld` sums to upstream's
refused plus dropped. The paper is Cho 2024 serum urate (PMID 38658550, PMC11043400), Supplementary Data 3, 270
European lead loci with a plain `Effect` column — the shape Bell 2021 lacks (RM167 is its packed estimates).
Recipe and every number: `assets/supplement_strand_and_build/README.md`. Two findings, both pushed in `91942c5`:

- **F302** (medium, ours): 267 of 270 rows stub as `prs_supplement_locus_mismatch` because the supplement is
  GRCh37 and the module declares GRCh38 — `lookup_old_assembly(chrom="22", start=44324730, ref="C", alts="T")`
  says so in one sentence and names rs738408 — while `next_step` reads them as 267 decisions to take by hand.
  Neither repair is offered: strip the coordinates, or declare GRCh37, which upstream turns into every term a
  `prs_supplement_strand_not_asked` stub (`prs_supplement_draft.py:479`).
- **F303** (low, ours with an upstream half): `columns` binds a header to a field and cannot unbind one, so
  `Position` matching the `start` alias forced the saved CSV to be trimmed outside the tool.

What held, and is now measured rather than claimed: the one flipped row (rs10910845, published `A`/`C`, Ensembl
`T`/`G`) writes the complement and keeps its coefficient; a stub is `effect_allele=<<REPLACE>>` with the
coefficient intact; the 31 palindromic stubs are the input's own 31 palindromic pairs; the 58 `strand_ambiguous`
are multi-allelic sites carrying both the pair and its complement; `withheld` summed to refused plus dropped in
both runs (1 = 1 + 0, 0 = 0 + 0), leaving our guard at `tools/passes.py:2730` quiet. **Still unexercised:** the
zero-coefficient half of that sum — no reachable supplement publishes a zero weight, and writing one would be a
fabricated input. A nit, not filed: `save_from_row` saves down to the last populated row, which on this sheet is
the paper's footnote; the drafter refused it by name (`empty effect_allele`), and `save_to_row` leaves it out.

Probe directories (gitignored, left in place): `data/interim/r86_urate/urate_prs` (the drafted module),
`data/interim/r86_urate/urate_eur_rsid_only.csv` (the trimmed input), and the saved sheet in the supplementary
cache, `41467_2024_47805_MOESM4_ESM.ST3.from_row1.csv`.

**RM151's `clingen_alleles`, 2026-12-19 06:32-06:35Z, 0.48.43, host MCP — holds, nothing filed.** The four
outcomes come back distinct and correctly labelled: `listed` with one id for HFE rs1800562 (CA113795) and two
for rs146519482 (CA346923, CA354214), both as the changelog says; `unchecked` with `reason: "offline"` under
`offline=true`; `unchecked` with `reason: "no_rsid"` for a coordinate key; and `not_indexed` with `caids: []`
for rs2152382691, which LitVar does not index. The refusal travels on every one of them, including the empty
ones, and says why a copied id would make the coverage check agree with itself. rs146519482 has three alts and
two ids, which is exactly the case the refusal warns about, and the answer does not guess the pairing.

Beside it, **F191 still reproduces on 0.48.43** (it is open and upstream's, S186): `lookup_variant` answers
`rsid_state: "live"` for rs2152382691, which dbSNP holds as `unsupported_snapshot_data`. The offline call is
honest by contrast — `rsid_state: null` with "offline: rsID currency and frequencies were not checked",
rather than a stale "live".

**RM154 and the unresolved causes, 2026-12-19 05:33-05:40Z, 0.48.43, polygon.** The new surface holds:
`unresolved_causes` names `allele_mismatch_other_strand` (rs429358, authored as its own complement) and
`allele_mismatch` (rs2152382691), each with the registry's remedy, in `blocking` under strict and in
`non_blocking` without it. **F284** is what sits above them: the carried compiler error names the same two
rsIDs and prescribes an Ensembl cache or dropping strict, neither of which can fix a strand. Measured both
ways (87 s and 78 s). A first probe (`data/interim/r80_unresolved`, authored coordinates) never reached the
new field at all — with `chrom`/`start`/`ref` written, the same mistakes come back as reference disagreements,
so **an unresolved cause needs rsID-only rows**; that is the shape to reuse. Also seen: the model refuses a
non-nucleotide allele (`del`) at lint, so of RM154's five causes that one cannot be reached from an authored
cell. Not yet probed on this release: RM151's `clingen_alleles`, and the 0.48.42 list.

**F265's Codex half, 2026-12-19 04:56Z, Codex 0.179, plugin 0.48.42 — holds.** The liaison asked for it
(652010204). A cold install in a throwaway `CODEX_HOME` on the home disk (`/data` was at 100 % busy and the
sysadmin had asked for quiet), the server started with the command `codex mcp list` resolved, then `SIGKILL`
to the whole process group 0.3 s in: the detached `prepare` and its `uv sync` survived, finished alone 56 s
later (206 packages, no incomplete), and the next start answered `initialize` in 3.0 s of Codex's 300 s.
**The limit:** Codex pulled no trigger, because a throwaway home has no credentials; the signal was the same
one at the same version, sent by hand. Closing that gap needs an authenticated Codex home, and the probe home
`data/interim/codex-probe-home` is the wrong one to use while desk #720 waits on its hook approval.

**0.48.41 rerun of the five PGx probes and F283's walk, 2026-12-19 04:40-04:45Z, host MCP, server child
confirmed 0.48.41.** The lead's fixes hold, measured on `data/interim/r78_pgx_*` unchanged since 16 Dec:
**F282** — `unassigned` carries CYP3A4 `*22` and CYP4F2 `*3`, `conflicts` empty, and `next_step` admits that
`compared` and `verification.json` still count them (`subjects 1, findings 1`); that remainder is upstream's,
and the liaison's S218 should carry it. **F281** — both legs still return the identical `reported` for the
edited `*17`, now counted as one difference. **F280** — the DPYD run names the two it could not check and
explains CPIC's space. **F283** — a `RECORD` cut at a boundary, mid-row or emptied is now caught; the one
case the lead documented as still passing (cut after the `RECORD`'s own line) was put to the shipped copy and
does still pass, with a file listed beyond the cut deleted and the package unnamed.

Two things to carry: a **tool schema cached in a session survives `/reload-plugins`** — `check_pgx`'s
description still read the old "two authorities disagree" wording here after the reload, while the shipped
0.48.41 source read the new one, so read the installed file before believing a docstring finding. And the
session's own server **timed out at 30 s on resume** (2026-12-19 02:32Z) with a complete environment at load
~44, which is the load face of F265 rather than the damage face.

Next: the rest of the 0.48.40/0.48.41 recheck — F275, F276, F277 (our half), F279, then F261-F274, F44 via
RM152, RM150. `claude -p --plugin-dir` end to end and Codex's half (in a CODEX_HOME of its own) are still owed
on F265.

**`check_pgx`'s two legs, 2026-12-16 19:22-19:28Z, 0.48.39, snapshots local, host MCP.** Three findings.
**F282**: PharmVar's `function not assigned` (all of CYP3A4, CYP4F2, and six of its fifteen genes) arrives as a
value, not an absence, so an ungraded allele is a certain conflict and is counted in `compared`; CPIC's `None` on
the same allele is silent, as the docstring promises for both. **F281**: the legs are not independent — PharmVar
publishes CPIC's clinical function (its own GeneFocus, PMID 32602114), 528 alleles join across nine genes with
none differing over a three-month release gap, and an edited `*17` returns the same `reported` twice. The claim
is upstream's first (`pgx.py`'s "different expert panels", the per-leg tautology skip) and ours after it.
**F280**: `draft_from_cpic` strips the space CPIC puts in `c.1905+1G>A (*2A)`, so a drafted DPYD row cannot be
matched back; after one edit the answer reads "2 compared ... none differs" while two of four rows were never put,
a shortfall only `verification.json` states.

Sharpest line of F280: the cell edited to make the CPIC leg run is itself one of the unmatched rows,
so a deliberately wrong `*2A` came back as "none differs".

**F265 recheck, 2026-12-16 21:31-21:52Z: the Claude Code mechanism holds; Codex's host half is not re-run.**
A group kill 25 s into a cold install (its own empty cache, 2 of 206 packages) left the detached
preparation running, and it finished alone 466 s later with a clean walk. A deleted file and a short
file are both repaired. Residuals filed as F283: a cut `RECORD` passes the walk three ways, and the
all-clear sentence prints over "still incomplete". **The rake, for whoever probes next: uv hardlinks
from its cache** — a venv file here had 207 links — so damaging one in place damages the shared store
and every venv on the machine; copy, damage the copy, move it over. One such injury (this clone's own
venv, 21:36-21:42:38Z) was made and repaired in place, and the lead was told (650885135, corrected in
650886831). Left to do: `claude -p --plugin-dir` end to end, and Codex's remove/add **in a CODEX_HOME
of its own**, because a reinstall in `codex-probe-home` can move the `trusted_content_hash` that desk
#720 waits on.

Probe tree: `data/interim/r79_first_install/` — `plugin` (prepared, then damaged and repaired),
`plugin_kill` (the killed cold run), `uvcache_25` (that run's own empty cache), `logs/`.

Probes: `data/interim/r78_pgx_{2c19,2c19_edit,dpyd,dpyd_edit,3a4,4f2}`, assets
`pgx_unassigned_is_a_conflict`, `pgx_two_legs_one_answer`, `pgx_cpic_name_round_trip`. Not probed: the HLA
grammar leg, a live PharmVar route (no key here), `check_pgx` over `diplotypes.csv` (it never opens it).

**`draft_from_cpic`'s filters, 2026-12-16 14:16-14:18Z, 0.48.39, offline dry runs, host MCP.** **F279** (ours, medium; perhaps half upstream's): no `drugs`, no clinical context, unsaid; an unknown `population` is a warning or ignored, not an error. Asset `assets/cpic_no_drug_no_context`. `alleles` holds. Add F277-F279 to the 0.48.40 recheck list below where the release claims them. Next: `check_pgx`'s three-way claims on a gene where PharmVar and CPIC differ.

**`registry_lane_lookup`, 2026-12-16 14:10-14:12Z, 0.48.39, polygon, host MCP.** **F277** (both, medium): `licence: null` on lanes with a known licence (the registry serves the enricher's declared-use gate as the terms). **F278** (upstream, low): MITOMAP's `start` key is unusable. Asset `assets/lane_lookup_terms_null`. `truncated`, `compares` and the refusals hold. The liaison was stalled on its usage limit when told, so check that both reached the registry's inbox. F265-F267 and F269-F274 are fixed on main, untagged: recheck all at 0.48.40, with F261-F264, F268's note, F275, F276 and F44.

**`describe_supplementary` and `read_supplementary` on Chen 2019, 2026-12-16 11:31-11:34Z, 0.48.39, host MCP.** **F275** (ours, medium): superscript footnote marks joined to gene symbols (`INSb`). **F276** (ours, low): "ESM Table n" titles not found, no note. Asset `assets/supplementary_superscripts_chen2019`. Paging and refusals hold. `check_identifiers` catches a marked gene (`HFEb: unknown`); `lint_rows` and strict `validate_module` do not (11:46Z, `data/interim/r76_gene_mark`). Next: a claim not yet tested. The 0.48.40 recheck list below gains F275 and F276.

**`list_supplementary`'s verdicts, 2026-12-16 10:33-10:37Z, 0.48.39, live, host MCP.** **F274** (ours, high): `none_published` on papers with files (leading zero kept in the journal number; `doi` alone skips Europe PMC; old BMC DOIs misparsed). Asset `assets/supplementary_none_published_leading_zero`. Not checked: whether Springer serves the old BMC files under a new name (the BMC page is a bot challenge), so "no host we can reach serves them" stands untested. `not_determinable` holds on two 1996/2002 Nature Genetics DOIs. Next: the 0.48.40 recheck when it ships (F261-F264, F267-F274, F44 via RM152, RM150; F265/F266 if they ship); meanwhile `read_supplementary` / `describe_supplementary` on a workbook not yet tried, F233's fix included.

**`registry_star`, `registry_stats`, `registry_reviews`, 2026-12-16 01:17-01:20Z, 0.48.39, polygon, host MCP, unattended** (the three least-mentioned tools by a recount; no release since 0.48.39; desk in line: #720 alone). Star and reviews hold (idempotent star/unstar, 404s by name, the namespace total follows; card left at 0 stars). **F273** (ours, low): `namespace` plus `group` reads "Totals over namespace X" while the server applied both (23 → 0). Asset `assets/registry_stats_scope_drops_group`. One `group="test"` 500 cleared on retry, not filed. A prod star was stopped by auto mode (no prod account; not routed round). `registry_upgrade_status` (01:22Z) holds too: narrowed `items` (23) beside catalog-wide `counts` (54), the `state` filter sent and a bad one refused with the vocabulary, a missing name "0 match". Seen, not filed: `total` is the catalog under a local namespace/name filter and the match under `state` (undescribed field; the message count is right). Next: the 0.48.40 recheck when it ships; meanwhile `describe_supplementary`/`read_supplementary` (live paper; `remember_setting` writes the person's config, attended only).

**`compare_modules`' untested claims, 2026-12-16 01:09-01:14Z, 0.48.39, host MCP, offline, unattended** (after a /clear; no release since 0.48.39; desk in line: #720 alone). Seven copies `data/interim/r75_cmp_*` of `r40_hfe_rev`, one edit each (script `data/interim/r75_edit.py`). Holds: `frame` on a build change, grouping by column set, key changes unpaired, `fetched_at` ignored, a `max_groups` cut named in `unknown[]`, `checks[]` 10-vs-0 `moved` (`r40_hfe_rev` vs `r46_close_enrich`). **F272** (ours, low): a `genome_build` edit is listed `in_hash: false` while it moved `content_signature` (title and name, the controls, are truly unhashed). Asset `assets/compare_modules_build_in_hash_hfe`. Lead told of F270-F272 in 650570040. `compare_to_published` on `r75_cmp_build` (polygon 0.1.2): no build line, `frame: moved`, so F272 is `compare_modules` only. Times in d1dfb2c (01:05Z) were from memory; corrected from the copies' mtimes. Next: the 0.48.40 recheck when it ships; meanwhile a claim not yet tested.

**`paper_citations`, 2026-12-16 00:50-00:53Z, 0.48.39, live S2 and OpenAlex, host MCP, unattended** (after a /clear; desk in line: #720 alone). **F270** (ours, medium): no total, the list is cut at `limit` without saying so, `results` is the cut count (Feder 1996: 20, then 1000; OpenAlex says 3972); the cost and "no other call" claims are false; `limit=1001` gives an HTTP 400 that reads as an outage. **F271** (ours, low): `literature_search(pmids=)` ignores `sources`. Asset `assets/paper_citations_no_total_hfe`. The `results=null` on 429 holds. Lead told in 650564308; again with F272 in 650570040. Next: the 0.48.40 recheck (F261-F264, F267, RM150, RM152, F270/F271 if fixed) when it ships; meanwhile a claim not yet tested.

**`registry_profile`, 2026-12-16 00:43-01:05Z, 0.48.39, polygon, host MCP, unattended** (the last unprobed no-bump edit tool; desk in line at the turn: #720 alone waits on the person). Holds: empty call refused locally, only passed fields sent, `""` clears to `null`, non-http URLs 422, `org` on a namespace or the account 404s, `author_funding_url` reaches the card. **F269** (ours, low): `module-publish` says it sets the name a card shows; the card shows the owner handle (live polygon `app.js`), and a whitespace name is stored as-is. Asset `assets/profile_name_not_on_card`; baseline `data/interim/r74_profile`; profile restored to all-null and read back. An org owned by someone else was not reached. Still unprobed, attended only: `registry_rename_account`/`_namespace`, `registry_create_org`/`_namespace`. Next: the 0.48.40 recheck (F261-F264, F267, RM150, RM152) when it ships; meanwhile a claim not yet tested.

**F265 on Claude Code, 2026-12-15 23:36Z to 2026-12-16 00:37Z, 0.48.39 exported to `data/interim/claude-probe/plug` with `--plugin-dir`, own uv cache, unattended.** Same breakage; none of the README's remedies repairs it: Reconnect meets the 30 s again (4 packages damaged after three starts in fourteen sessions), a 15-minute per-configuration failure cache skips every start in between, and the README's `uv sync` warm-up exits 0 leaving the 13 files missing (`No module named 'typing_extensions'`). Written under F265 and in `assets/codex_first_install` ("Claude Code"). Runner `run.sh`/`poll.sh`/`walk.py` were in the scratchpad; the asset describes them. Lead told. Still waiting: desk #720's `/hooks` approval (old hash `084520d23d82`), then the shell-patch check; the 0.48.40 recheck.

**The lead's `compare_to_published` question on longevitymap, 2026-12-15 20:27-20:31Z, 0.48.39, polygon: answered.** One leftover row (rs479744), not a source. **F267** (ours, low) and **F268** (upstream plus our note, medium: enrich deletes leftovers, `source=manual` included, unsaid). Asset `assets/resolution_leftover_rows_longevitymap`, copies `data/interim/r73_*`. F261-F264 are fixed on main; recheck at 0.48.40 with RM150.

**Codex host checks (desk #720), 2026-12-15 19:37-20:25Z, 0.48.39 from GitHub, Codex 0.177.4, attended at the start.** Home `data/interim/codex-probe-home` (signed in by the person; now pinned to `--ref v0.48.39`), work folder `codex-probe-work`, logs `codex-probe-runs`. **F265** (a first install cut short stays broken) and **F266** (a push to `main` replaces the copy and voids the hook approval), both high, asset `assets/codex_first_install`. Cold start, discovery fallback and skill reach answered there. **Left: is a shell-submitted patch recorded twice?** It needs the person's approval in `/hooks` once more (asked in chat 2026-12-15; default: waits). Then: two edits to a fresh copy of `codex-probe-work/hfe`, one by the patch tool, one by `apply_patch` in the shell, and count the lines in `logs/trace/`. F265 on Claude Code: done, above.

**Release recheck, 0.48.39, 2026-12-15 19:31-19:34Z, host MCP (server child from the 0.48.39 install), unattended.** All nine it claims hold: F22, F66, F179, F254-F257, F259, F260; the six that were open moved to `previous_issues.md`. F66: a needlessly quoted row gives `normalized_csv: null`, a short row still echoes. F179: a position key (6:26092913 G>A) gives `rsid_candidates` and no locus, as now described. Two residuals, both ours: **F263** (`module-refresh` denies the exception F255's fix names) and **F264** (the dry run advises `min_score` to a call that set it). `test-sheep/test_hfe_hemochromatosis@0.1.2` left on the polygon. Not in this release: F261, F262 (the lead is on F262 now), F44's offline finding (RM152). Next release: recheck F261-F264 and RM152. Next probe: a claim not yet tested.

**Moving this session's server to a new release needs no kill**: `watchdog.sh reload`, then end the turn; the typed `/reload-plugins` started the 0.48.39 child by itself (19:30Z). Wait for it with `pgrep -x -P SESSION_PID uv` and that process's own command line. A watcher that greps every child's command line matches its own shell: mine reported the server up while 0.48.38 still ran, and five calls went to the old code before I saw it (discarded).

**`describe_table` on a bin table, 2026-12-15 18:50-19:00Z, 0.48.38, host MCP, unattended.** **F262** (ours, medium): the column entry says ClinVar checks `clin_sig`, the top-level map says nothing reads this table; `heteroplasmy.md` and `repeat_alleles.md` teach the first. Asset `assets/describe_table_two_answers_clin_sig`, copy `data/interim/r72_bin_check`. Seen, not filed: `clinical_significance` recorded as `subjects: 0, skipped: null` there is upstream's documented "ran against nothing" (`VerificationRecord`), and `audit_module`'s `checks_that_never_ran` names such records; an unyank of a version never yanked answers "listed again" (idempotent, harmless). Recheck F262 with the others.

**`registry_yank`/`unyank` on several versions, 2026-12-15 18:46-18:49Z, 0.48.38, polygon, host MCP, unattended: holds.** `test-sheep/test_mt3243_heteroplasmy` 0.1.0, 0.2.0, then 0.1.1 (`data/interim/r71_yank_*`, left up, unyanked): `latest` is the highest number, falls to 0.1.1 with 0.2.0 yanked, the claim stays; section added to `assets/yank_only_version_hfe`. **F261** (ours, low): `compare_to_published` says sidecars the registry made were "removed or emptied since". Not a finding: `pathogenic_count: 0` on a module whose only call sits on a bin (the field says `variants.csv` rows). The plugin's server came back by itself with the `/clear` (child started 18:43:16Z), no reload needed. `registry_delete_version` asks to confirm: attended only. A recount of mentions picks probed-once tools, so choose the next probe by a claim not yet tested. At the next release recheck F254-F257, F259-F261, F22, F179, F66, and F44's offline finding.

**`enrich_expression_effects`, 2026-12-15 18:37-18:41Z, 0.48.38, live Atlas, host MCP, unattended.** **F259** (ours, high): the interval form's `dry_run` runs the full query; two whole-gene ones went on after `TaskStop` and took the server to 8.9 GB, so I killed this session's server child (the plugin's tools need a reload). **F260** (ours, medium): deletions read `gene_not_at_locus`. Asset `assets/atlas_dry_run_queries_hfe`; never repeat its whole-gene calls. The low-count list is done: recount the mentions for the next probe. At the next release recheck F254-F257, F259, F260, F22, F179, F66, and F44's offline finding.

**`registry_validate`, 2026-12-15 18:32-18:36Z, 0.48.38, polygon 0.38.3, host MCP, unattended.** **F257** (ours, high): the same module with unchanged rows cannot be published as a new version; our guard refuses what the server allows, and `registry_validate` / `registry_check` say clear and blocked in one result. **F258** (upstream, low, to the liaison): a typo in a row makes the validator advise deleting its `resolution.csv` row. Asset `assets/publish_review_pass_refused`; copies `data/interim/r69_rv_*`. Corroborates F44: `registry_validate` on that module returns the same warnings as `registry_check(literature=true)`.

**`authoring_reference`, 2026-12-15 18:30-18:33Z, 0.48.38, host MCP plus an in-process client on the installed copy, unattended.** Content holds: every table's columns equal `describe_table` / `describe_machine_table`. **F256** (ours, skills text): `overrides.md` and `locus_to_gene.md` teach `describe_spec_file("overrides.csv")`, which takes no argument; `module_spec.md` says no tool describes that file; pointers end on a 259,613-character answer. `verification.json` has no other route. At the next release recheck F254, F255, F22, F179, F66.

**Release recheck, 0.48.38, 2026-12-15 17:45-18:16Z, host MCP (server child from the 0.48.38 install), unattended.** F250, F251, F252, F253 hold as fixed; moved to `previous_issues.md`. Two residuals filed: **F254** (`verify_artifact` names one bad file per part, `checked` says the whole part was hashed) and **F255** (the `create-module` router still says every sidecar merges). Copies `data/interim/r68_*`. Desk #803 answered (the another-account dialog: "Continue and never ask again", then Continue); no seat here is on it now. S208 answered on compiler main, not released. The lead's F44 probe (650469192) ran at 18:24Z on the third try (504, then 503, then 93 s): silent, `verdict: true`, no `titles_as_quotes`, no repeated-quote finding; recorded under F44 (50f1714), lead told (650473006), so the lead adds the offline finding to `registry_check`. Queued by the lead for the next release: F22, F179, F66. Then `authoring_reference`, `registry_validate`, `enrich_expression_effects`.

**`describe_machine_table` again, 2026-12-15 17:10-17:15Z, 0.48.37, host MCP, unattended** (four mentions, the fewest; my 02:53Z "hold" read the roster, not the refusal). **F253** (ours medium + upstream): one refusal text says merge, mark with `source`, `refresh_sidecar` protects; the concordance pair is rewritten whole (an `authority=manual` row and an `opposed` edit erased by `enrich_module`, the `resolution.csv` control kept), a `source` column there fails strict validation, and `refresh_sidecar` refuses 7 of 14. Asset `assets/machine_refusal_rewritten_tables`; copies `data/interim/r67_*`. Lead told 650452728; upstream half to the liaison 650452797 (not `wait:`, so look at its reply-by 18:15Z yourself). The `ld_pairs`/`literature` "no `manual`" leg was withdrawn after sending (refresh's marker is any non-fetcher `source`). Liaison inbox caught up: S200/S204/S205/S206/S207 filed for F234/F248/F228/the lane date/F252. S207 → RM562 (every CIViC repeat differs: the drafter drops evidence, so F252 may rise), S208 filed for F253. Then: `authoring_reference`, `registry_validate`, `enrich_expression_effects`.

**Release recheck, 0.48.37, 2026-12-15 17:02-17:06Z, host MCP (server child from the 0.48.37 install, its files equal to tag 29a3af3), unattended.** F235-F240, F242-F249 hold on the installed copy (F238, F242 by description; F248, F249, F243 by the same calls as found). Three filed: **F250** (`verify_artifact`'s `checked` lists parts an early failure never reached), **F251** (F241's fix skips `module_spec.yaml`; its row number is a third convention), **F252** (`already_present` counts repeats within one draft, 218 into an empty VHL spec; whether their cells differ not checked). Copies `data/interim/r66_*`. Next: `registry_validate`, `authoring_reference`, `enrich_expression_effects`.

**`search_trait_terms`, 2026-12-15 03:36-03:37Z, 0.48.36, host MCP, unattended (after a /clear).** **F249**: an obsolete term's `replaced_by: null` is described as "the record names none", while 4 of 10 such records on "diabetes" (mondo, hp) carry `consider` (MONDO_0001445 → HP_0000011, current); `lookup_identifier` has the same gap. Asset `assets/trait_search_consider`. Holds: F156's duplicates gone ("longevity", "cancer" limit 40, one MONDO_0004992), F157's guards (`ebo` refused by name, blank query, `limit` 0 and -5 refused). Next: `registry_validate`, `authoring_reference`, `enrich_expression_effects`; the release recheck of F235-F249 when it fires.

**`lookup_allele_identity`, 2026-12-15, ended by 03:33Z (its commit 90b6cef; the earlier "03:34-03:37Z" was a slip), 0.48.36, host MCP, unattended: holds, no finding.** MTHFR
`c.665C>T` → CA170990 and the inverted `c.665T>C` → `reference_mismatch` naming C; F508del's two readings collapse
(CA118639, `collapsed: true`); VHL's legacy `c.204insG` `malformed` ("not a negative") while both of its readings give
CA913189244, collapsed; `c.448delA` with no transcript `malformed`; `NC_012920.1:m.3243A>G` and GRCh37
`NC_000001.10:g.11856378G>A` register. A transcript version that does not exist (`NM_005957.99`) and a position past
the transcript's end both come back `unavailable` ("HTTP 500"), honest but indistinguishable from an outage: noted, not
filed (the registry's 500, nothing of ours promises otherwise). `collapsed` is batch-wide, so one batch per variant,
as the docstring says. Next: `search_trait_terms` (six mentions), then the release recheck of F235-F248.

**`lookup_old_assembly`, 2026-12-15 03:27-03:33Z, 0.48.36, host MCP, unattended** (after a /clear; four mentions,
the fewest in the recount). Holds: `chr1` prefix, the F508del anchor retry (`none` at VCF's 117199644, recovered at
117199645), a two-record `ambiguous`, `MT:3243` → rs199474657. **F248** (ours medium + upstream): `chrM`, `M`, `chr99`
and a position past chr2's end all say "GRCh37 dbSNP records nothing here" (upstream counts the service's 400 as
`[]`, RM361), and our `next_step` offers a strand flip; hg19's chrM is not rCRS. Asset
`assets/old_assembly_unknown_contig`, a7c29ab; lead 650188843, liaison 650188888 (reply-by 06:00Z, also 650188357's
mitomap-miss lane date, corrected by 650189333). **Both liaison posts are queued, not taken**: its pane was on the account dialog at 03:23Z, so they wait on
desk #803 like F234's. Statuses read by one `curl` at 03:31Z (four 400s, the centromere `200 []`); NC_001807 sourced
from UCSC's hg19 README. Next: the release recheck of F235-F248; the next low-count tool (`lookup_allele_identity`,
`search_trait_terms`, six mentions each).

**`draft_from_mitomap`, 2026-12-15 03:22-03:23Z (by `date -u` at 03:23:30Z), 0.48.36, host MCP, dry runs only, unattended** (next low-count tool;
nothing written). Scaffold `data/interim/r65_mt_mm_only` (variants, rows=0; no ClinVar draft) and its unused twin
`r65_mt_cv_first`. MT-TL1: 37 candidates, 31 withheld as ClinVar's (`photocopy`), 6 `unrated_miss`, 0 rows. Eight
genes (ND1, ND4, ND5, ND6, ATP6, TK, CYB, RNR1): 467 candidates, 290 photocopy, 172 unrated, 4 unmintable, **one** row
(MT:961 T>CC, RNR1, "Reported [LB]", indefinite in the source; `source_findings` says so, a genotype placeholder named)
plus 21 studies. Holds: the ClinVar withholding works with no ClinVar rows in the spec, so "draft ClinVar first" is
coverage advice, not a mechanism. **The lane-date warning, checked 03:24-03:26Z: upstream's, to the liaison
650188357 (reply-by 06:00Z).** The indel note ("rebuild the mitomap-miss lane if yours predates 2026-09-27") is
`mitomap_draft.py`'s; the lane's `release.json` has `built_at` (2026-12-14T20:48:25Z) but no `dataset`, so
`lane_status`'s release is null and `provision_caches` shows `mitomap_miss release: null` (`registry_caches` names no
date either), against caches.py's own "since RM303 every lane writes dataset". No half of ours: we pass the status
through. Corrected after the send: `acmg` (`/just-dna-cache/acmg_sf`) has no `dataset` either and `cache status`
prints both blank (run 03:29Z); the RM303 comment was about ClinVar's builder only, so that argument is dropped. Lead's 650187402: F238-F247 taken, building in order F244, F239, F246, F245, F241, F247,
F240, F242, F243, F238, one release.

**`describe_spec_file` and `module_signature`, 2026-12-15 03:13-03:16Z, 0.48.36, host MCP, unattended** (after a
/clear; the two least-mentioned tools in notes, findings and log). `describe_spec_file` holds: keys match the
installed models one for one; a `module:`-only spec has no spec error (`r64_spec_min`); `namespace:` refused by name
(`r64_spec_ns`); `version: v2` coerced and reported (`r64_spec_v2`). `module_signature`'s `defaults:` fold holds
(`r64_sig_d` = `_e`; the first control `_c` was void, the model's own defaults being those values). **F246** (ours,
low): its note says "authored content only", and a licence, title or `weighting:` edit leaves it unmoved
(`r64_sig_*`); the `reverse` round-trip it names holds (`r64_rev`). **F247** (ours, low): the stamped-key refusal
offers `--strip-identity`, absent from `cli_map.FLAGS` (`r64_spec_ns`). Asset `assets/module_signature_scope`; lead
told 650187003 (F246; F247 follows). Next: the release recheck of F235-F247. F234's upstream half waits on desk
#803: the liaison's pane (`w9:pA`) still shows the "This session belongs to another account" dialog at 03:23Z, as at
01:32Z; nothing pressed (every option there touches a login; the person's), so 650172718 gets no answer until then.

**`verify_artifact`, 2026-12-15 03:08-03:09Z, 0.48.36, host MCP, unattended** (after a /clear; the next low-count tool
fit for unattended work: the account and org tools stay struck). Copies `data/interim/r63_va_*` of the polygon HFE
download plus `r48_logs_out`, `r60_f230_out`, each with a `.before.sha256` (all unchanged after). **F244** (ours,
medium): only `artifact.files[]` is re-hashed; tampered inputs, readme, `resolution.csv`, logs, deleted inputs and a
forged manifest identity all verify. **F245** (ours, low): `signature_checked` means "a key was passed". Asset
`assets/verify_artifact_unhashed_inputs`; 8f6917f; lead told 650185776 (reply-by 06:00Z). Next: the release recheck of
F235-F245; the liaison's F234 S id (reply-by 03:30Z, 650172718).

**Low-count tools and a main recheck, 2026-12-15 02:53-03:00Z, 0.48.36, host MCP, unattended** (after a /clear;
picked from a recount of mentions: `registry_stats`, `describe_machine_table`, `registry_reviews`,
`registry_namespace_available`, `toolbox`, `get_template`, `search_trait_terms`, `registry_is_published`). **F235,
F236, F237 hold on main** (b4fdbe7, feee3fe), by the in-process driver (scratchpad `drive_main.py`) on
`data/interim/r62_prune_brca` (from `r40_brca_big`: 4,457 distinct, truncated flag) and `r62_cmp` (from `r60_f230`:
nine checks listed `unknown`, `next_step` names the two moved facts); the installed-copy recheck waits for the release.
**F241** (ours, low): `enrich_module` goes green over a `<<REPLACE>>` pmid in `studies.csv` and writes sidecars,
against `get_template`'s and its own docstring (`r62_stub_s`; `r62_stub_v`'s genotype stub is refused; widened to `allele_function.csv`, `r62_stub_af`, green too). **F242**
(ours, low): `toolbox`'s description names 9 of 13 groups and a 40,800-token layered size (measured as the test does, ÷4: 26,966; first sent as 28,218, from `json.dumps`).
**F243** (ours, low): `replacement_checked: "obsolete"` beside a successor listed as current. Hold, no finding:
`describe_machine_table` (all 14 sidecars, three redirects), `registry_is_published` (a renamed copy `r62_rename` still
matches 0.1.1; neither/both arguments refused), `registry_namespace_available` (both docstring examples),
`registry_stats` (`test-sheep` totals equal the search's per-module sums; "genes" is a sum, not distinct),
`registry_reviews` (empty, and a 404 on an unknown version). All three to the lead (650183369 for F241, 650184183 for F242/F243). `describe_machine_table` and the main rechecks ran in process on main, not host MCP. Next: the
release's recheck of F235-F243; the liaison's F234 S id (reply-by 03:30Z, 650172718).

**`remote_draft`, 2026-12-15 02:38-02:49Z, 0.48.36, host MCP, polygon, unattended** (four mentions, none a run; picked
from the tool recount). Three fresh VHL scaffolds, civic, commercial (`data/interim/r61_vhl_local`, `_offline`,
`_remote`): the remote tree is **byte-identical to the local offline draft** (120 rows; the online draft's extra 84
are 138 `caid_unresolved` candidates). **F239** (ours, medium): counters 0 on dry and real runs (top-level `added` read,
registry 0.38.0 nests under `tables[]`), the report's `warnings` dropped; registry half (no `withheld`, "re-run online"
advice) to the liaison 650182315. First written as "84 rows lost by the registry" and sent so to the lead; corrected
in df44be3 and told (650182289) after the advisor asked for the offline control. **Lesson: twin a snapshot-only
server against the offline local path, not the online one.** **F238** (ours): four local drafters said not to exist.
**F240** (ours, low): `remote_reason` on five held lanes. Stray-parameter refusal holds. pubmind remotely under
commercial: 15 NC rows, no licence word (local not re-run). Asset `assets/remote_draft_civic_vhl`. The lead fixed
F235-F237 (feee3fe, b4fdbe7), releasing with F238. Next: recheck F235-F240 at that release; liaison's F234 S id
(reply-by 03:30Z, 650172718).

**Release 0.48.36 (6f40710, tag v0.48.36), rechecked 2026-12-15 02:29-02:36Z on the installed copy, host MCP,
unattended** (0.48.35's recheck folded in: 0.48.36 shipped before it ran, and carries F230-F232 too). Session server
moved by killing its own child and `watchdog.sh reload` (twice: `/mcp reconnect` alone respawned the old copy, as on
0.48.32); RECORD walk 5,333 files, clean. **F231 holds; F232 holds with one residual, F235** (ours, to the lead:
`orphaned_study_keys` cut at 50 of 4,457 distinct with no count or flag); **F233 holds** (Bell plus four other cached
workbooks); **F234 holds for ours**, the record's `subjects: 10, skipped: null` unchanged (upstream's half, the
liaison). Copies `data/interim/r58_*`, `r59_*`; each asset README has "Recheck on 0.48.36". **F230 holds** (02:33-02:37Z, by the commit; "02:40Z" first written had no clock): a polygon rehearsal `test-sheep/test_hfe_hemochromatosis@0.1.1` (spec `data/interim/r60_f230`: first-filled `gene_validity`, `clinical_assertions`, one `overrides.csv` row on `gwas_effects`) compares `same` on all three against the registry's compile; an edited derived cell moves only its fact (`r60_f230_ctl`). **F236** (`next_step` "Nothing to chase" beside moved facts) and **F237** (a stale local `verification.json` empties `checks[]`, published records included), both ours, to the lead; asset `assets/compare_to_published_hfe_rehearsal`. 0.1.1 left on the polygon for the purge. Next: rechecks at the lead's fixes (F235-F237). Liaison
owes F234's S id (asked 650172718, reply-by 03:30Z).

**Supplementary chain and `check_literature_coverage`, 2026-12-15 01:45-01:51Z, 0.48.34, host MCP, unattended**
(the prune_rows paragraph's "Next"). Bell 2021 (PMID 33536631, from a `literature_search` result): `list_supplementary`,
`fetch_supplementary` and `read_supplementary` hold. **F233** (ours, to the lead): `describe_supplementary` misses all 18
"SUPPLEMENTARY DATA n" titles and lists two footnote tails as titles; asset `assets/supplementary_titles_bell2021`.
`check_literature_coverage` on HFE copies (`data/interim/r57_litcov*`): **F234** (wording ours, to the lead; the
record's missing not-asked count upstream, to the liaison): "10 of 10 loci" on 11, the coordinate locus rs773443949
(named in `resolution.csv`) unasked and uncounted, `subjects: 10, skipped: null` in the published record; asset
`assets/litcov_coordinate_locus_unasked`. Offline holds. The cache now lives at `/just-dna-cache` (the person's move,
2026-12-14, per the registry lead's notes); CLAUDE.md §11 still says `/data/just-dna-cache`, told to the lead. Next:
recheck F231-F234 at the lead's fixes; F228's upstream half at desk #803.

**`prune_rows`, 2026-12-15 01:33-01:35Z, 0.48.34, host MCP, unattended** (picked from a recount of tool mentions;
rotate_key, renames, deletes, create_org/claim, profile and star struck as not unattended work). On copies of the HFE
and BRCA ClinVar drafts (`data/interim/r55_prune*`): **F231** (one key column vs the draft's two key shapes; the
founder panel keeps 10 rows) and **F232** (orphaned `studies.csv` rows unsaid; the dry run cuts `dropped_keys` at 50
and shows `refused: null` where the real run refuses), both ours, to the lead; asset
`assets/prune_rows_one_key_column`. The lead's uncommitted F230 holds that number. F228's upstream half: the liaison's
pane is still on the "another account" dialog at 01:32Z (desk #803), nothing pressed. `lookup_allele_identity` on
the founder HGVS, 01:37Z: holds, and corroborates F86 (CAIDs registered with `dbSNP` named, its rsID and every
coordinate dropped). Corrected 01:45Z (advisor read): BRCA2 c.5946del is 13:32340300, not 32340629 (count stays 10); `lookup_variant` by
coordinate does name the rsID, but the drafter drops it on purpose (RM449, re-drafted on 0.48.34 as `r56_hfe_draft`);
the "first 50" cut is in the schema. Next: the supplementary chain on one GWAS paper, `check_literature_coverage`. `backup.sh` lost
its exec bit: run it as `bash backup.sh`.

**Local-only work has a remote (2026-12-14, the person's correction, relayed by the bosun).** `~/.local/state/agent-seat-blueprints/just-module-creator-tester/backup.sh` copies the scratchpad, this session's handoffs and the tester's `data/interim` probe copies (`r*`, `t*`, `test_*`, `probe_*`, `recheck_*`, `para_probe*`) and pushes them, token-scanned, to the private overlay `fogbank-isles/agent-seat-blueprints`, branch `just-module-creator/tester/local` (first push 4e7e726, 1216 files). Run it again after any probe worth keeping; `r39_hfe_facts` (F220's dated rows) cannot be re-made.

**Release 0.48.34 (c970c86, tag v0.48.34), rechecked 2026-12-15 01:26-01:31Z on the installed copy, host MCP,
unattended: all nine hold fixed** (F221-F227, F229, and F228's half that is ours). The session server was moved by
killing its own 0.48.33 child (`kill -KILL`) and `watchdog.sh reload`. The kit's typer typed `/reload-plugins` and the
server came up as 0.48.34 (pid under this session's `uv run`). A RECORD walk of the installed `.venv` matched all
5,333 files (scratchpad `recordwalk.py`). Probe copies are `data/interim/r54_*`. Each asset README has a
"Recheck on 0.48.34" section. One residual, by design and not filed: `review_logs` misses a `key=` with a timestamp in
front of it, since the zuliprc shape is a whole line (a test pins the trade). The polygon HFE rehearsal was yanked,
unyanked and given a subtitle that was then cleared, so it is back at baseline. Todo record 16 is mine, closed. Still
owed: F228's upstream half (liaison, behind desk #803); F215/F218/F220 at compiler 0.12.

**F219's untried half, 2026-12-14 22:42-22:44Z (591a44f), 0.48.33, host MCP, unattended.** `todo` records 14 and 15
(the person's store; both closed). A directory added relative with a trailing slash lists under the absolute path:
F219 holds. **F229** (ours, to the lead 650137911): `namespace/name` and the spec directory are two separate lists;
records 4 and 5 (pre-fix, relative to run-sirt6-a's cwd) miss under that directory's absolute path. Next unattended:
nothing left from the handoff but the liaison's S id for F228: at 23:30Z its pane was held by the "another account" dialog (as were six others), desk #803, nothing pressed; recheck at the person's answer; then the one-mention tools, or the F201-F229 rechecks at the next release. c9398c6 widened F229: a stored name resolves against the reader's cwd (run-b lists run-a's 4, 5). The backup now reads `scratchpads.txt` (one id a line): add each new session's scratchpad id there.

**Two handoff leftovers, 2026-12-14, committed 22:38Z (640646e; the "22:40-22:46Z" first written here had no clock), 0.48.33, host MCP, unattended: both hold.** `enrich_module(offline=true, sequence_uri=seqrepo+https://module-polygon.just-dna.life/api/v1/seqrepo)` on a fresh HFE copy (`data/interim/r52_seq_off`): refused before running, "a seqrepo service is read online only; offline, only an indexed local FASTA ... supplies bases", the copy byte-identical (sha256 list beside it). F217's short form: `draft_from_clinvar(HFE, non_commercial)` into a fresh scaffold (`r53_hfe_short`) lists all 13 genotype lines (rs773443949 twice, one per allele), no "(and N more)". Left untried: F219's namespace/name form.

**`review_logs`, 2026-12-14 22:19-22:28Z (c5096c6, then the extra runs), 0.48.33, host MCP, unattended**, on copies of `r27_acmg` with planted dummy lines (`data/interim/r48_logs`, `r48_logs2`). What ships is listed right (upstream's `discover_logs`). **F227** (ours, to the lead): a short credential line is reprinted whole in `detail`, against `_redact`'s own docstring, and the `sk-` pattern misses `sk-ant-api03-`/`sk-proj-`; asset `assets/review_logs_credential_echo`. `check_clinpgx` on copies of `r38_clinpgx` (`r49_cpgx`, `r49_cpgx2`, `r49_cpgx0`), 22:22-22:26Z by the records: the tautology skip holds untouched; **F228** (upstream, to the liaison): one edited `evidence_level` reopens all 309 rows and the record counts 308 drafter copies as checked; asset `assets/clinpgx_one_edit_reopens_all`. CPIC leg corroborated 22:27Z (`r50_cpic_tpmt` control, `r50_cpic_edit`: one edit, `subjects: 5`, four copies). ClinVar leg corroborated 22:34Z (`r51_cv_ctl` control, `r51_cv_edit`, `r51_cv_benign`: `subjects: 45`, 44 copies; the edits raised no conflict because the site carries a Benign and a Pathogenic record and an allele-less row agrees locus-wide, upstream's design). Liaison asked for the S id by 23:30Z (650133793); check its card then if nothing came back.

**No-bump edit tools, 2026-12-14 ~22:13-22:19Z (78ce5c2, d013dc2), 0.48.33, host MCP, unattended** (the least-mentioned tools by a recount over these notes, `dogfooding.md`, `previous_issues.md` and the asset READMEs). On the polygon HFE rehearsal, baseline in `data/interim/r47_amend/baseline.md`, every field restored and read back: `registry_set_subtitle` (limits, one line, clear → `null`), `registry_amend_version` (append joins with `\n`, replace, logo refusals; no logo uploaded, nothing on this surface clears one), `registry_amend_readme` (refusals; the manifest's readme hash follows, digest unchanged, download and `verify_artifact` hold; restored from `r44_hfe_check`). **F226** (ours, to the lead): `registry_search`'s card drops `short_description`, so a subtitle never shows in a listing (`registry_get_module`, the skill's taught read-back, does show it); asset `assets/subtitle_unseen_in_search_hfe`. Unreachable, not claimed: the owner-token rule, a no-readme publish. Seen, not filed: no amend moves `updated_at`; `amend_readme` echoes the whole readme. **Times:** the paragraph below and F223-F225's "Z" times had no clock behind them ("~23:30Z" for a commit made at 22:12Z); replaced by the commits' times (`TZ=UTC git log --date=format-local:...`), the way to date a probe from now on. Still unprobed: `registry_profile`, `registry_rename_account`/`_namespace`, `registry_create_org`/`_namespace` (account or org records; for an attended sitting).

**F223 finished, and F224, 2026-12-14 (commits 21:59-22:12Z), 0.48.33, host MCP, unattended.** Desk sync on turning unattended: nothing waiting on the person in chat (cleared session; last handoff, the backup, done); desk #719/#720 stand. `close_module` + strict `compile_module` on copies of both re-attest paths (`r46_close_enrich`, `r46_close_rederive`): both green, identical warnings and content signature; the enrich-only manifest ships `placement_agreement` 0 with no warning. `audit_module` names the empty record (`checks_that_never_ran`, "--rederive"), not the route. `compare_modules(r40_hfe_rev, r46_close_enrich)`: **F224** (ours, to the lead): reads only `refresh.ROSTER`'s seven sidecars and no `verification.json`, `unknown: []`; asset `assets/compare_modules_unread_files_hfe`. Server-side half read off the polygon's own rebuild of the HFE rehearsal: `placement_agreement` 0 there too. `registry_yank`/`unyank` on `test-sheep/test_hfe_hemochromatosis@0.1.0` (~22:35Z): every claim holds but one, **F225** (ours, to the lead): yanking the only version says new installs "land on the previous good version"; `latest` then 404s "no published version"; asset `assets/yank_only_version_hfe`; unyanked, state as before. F221 (read) and F222 (in-process driver `drive_main.py` in the scratchpad, with a default-store control) hold fixed on main e322bd1; recheck both on the installed copy at the release. **Corrected 22:12Z (b9c40c5)** (advisor read): F223's trigger is a verification record that no longer binds (any authored edit, or the reverse), shown by `r46_bind` (untouched original keeps 10) against `r46_store_on`/`_off` (renamed copy, 0); F224 is seven unread derived tables, not nine; unyank read back `yanked: false`. Next: `registry_create_org`/`_namespace` stay unprobed (they create polygon records nothing deletes).

**Release 0.48.33 (ffdd136, just-dna 0.11.0, registry client 0.38.0), rechecked 2026-12-14 on the installed copy (server moved by the kit's `/reload-plugins`), host MCP, unattended: holds.** Polygon: `registry_health` says registry 0.38.0, server and client format 0.11.0, `contract_compatible: true`; `registry_check(test-sheep/test_hfe_hemochromatosis, data/interim/r44_hfe_check)` answers without 409; with `module.name` set to match, `verdict: true`. Rehearsal: `registry_publish` as `test-sheep/test_hfe_hemochromatosis@0.1.0` (the spec carries no `module.version`; identity records the argument), server-compiled by compiler 0.11.0, content signature 44ad4449 (as under 0.10); `registry_download` verified, 18 files with the inputs; `registry_validate` afterwards names the duplicate-content block. Left on the polygon, `test-`prefixed for the purge. F190 (`r44_withdrawn`): the withdrawn rsID is named in `warnings` with the remedy; asset section added. `sequence_uri=seqrepo+https://module-polygon.just-dna.life/api/v1/seqrepo` online on `r44_seqrepo`: `ref_checked` 12, `answer_usage` names the seqrepo store with `live=11`; a wrong path (`.../no-such-seqrepo`) is refused before the run, naming the registry's form, and the copy is byte-identical afterwards. Offline with a seqrepo URI not tried. The good run's `resolution.csv` gained one empty `source_loci` column (0.11); every value matches the 0.10 sidecar. **New: F221** (ours, to the lead): `lint_rows` words `conclusion_names_other_genotype` per row and register without the code or the `Register:` ending that `SYMPTOMS.md` quotes from the compile; asset `assets/conclusion_register_lint_vs_validate`; fixed by the lead in 42f904b (SYMPTOMS quotes the lint wording too), unreleased: recheck at the next release. Read on the installed copy, not exercised: `dbsnp-history` in `CLI.md`, the withdrawn remedy (`resolution.md` point 5), the `overrides.csv` overlay and `rsid_ambiguous_one_variant` (SYMPTOMS, resolution.md). The `Live lookups (answer store off)` line: unreachable from our surface, **F222** (ours, to the lead), asset `assets/answer_store_off_unreachable`; fixed by the lead in 1bb0b95 (`enrich_module(answer_store=false)`, `JUST_DNA_ANSWER_STORE` documented), unreleased: recheck at the next release. The cache plan's `unreadable` lane state: not probed, it needs an OSError while inspecting a lane, i.e. breaking a shared cache folder other sessions read. Compiler 0.11.0 (tag 16c0734f, 2026-12-10) carries none of RM532/RM534/RM535/RM540 (by upstream's changelog, each marked for 0.11.1 or 0.12, and the newest commit naming each RM is not in tag v0.11.0 of the sibling checkout), so F213's upstream half, F215, F218 and F220 still wait for 0.12.

**Release 0.48.32 (9b9fbb9), rechecked 2026-12-12 20:50-21:10Z on the installed copy (session server restarted onto it: the `/mcp reconnect` alone respawned 0.48.31 from the session's loaded plugin path; `/reload-plugins` moved it), host MCP, unattended: all thirteen hold fixed.** F201-F203 (`r43_hfe_gm`, `r43_hfe_lit`), F206/F207 (`r34_hfe_gwas`), F208 (reference, read only), F209 (polygon `test-sheep`, now all `current`: the `would_upgrade` sentence rests on its test), F210 (`r38_hfe_acmg`), F212 (`r43_hfe_out` → `r43_hfe_reversed`: `lost_checks` names nine checks, producer enricher 0.7.3), F213 (C>T now told to ask G>A at the same base; that recovers rs1800562), F216 (`r39_hfe_facts`, third run), F217 (`r43_brca_big`: 2,362 characters as delivered, one example line and "(and 6578 more ...)"), F219 (three spellings list record 13; an unrelated directory lists nothing). Each asset README has a "Recheck on 0.48.32" section (e1edb64, 9d7ab34, bd7bc42). **New: F220** (upstream, to the liaison): ClinGen dosage rows keyed by the file's date line, which moved 11 → 12 Dec, so the third run (both runs on 12 Dec UTC) added an identical HFE row, blanked the ClinGen licence row's `dataset`, and the strict compile ships both rows; asset `assets/clingen_dosage_daily_rows`. Seen in passing: Claude Code's background task notifications show `>` as `&gt;` (BRCA, `check_acmg`), foreground results do not; our `src/` writes no entity; for the liaison's hosts ledger. F220 filed as compiler S196 (liaison, e21727d). Still owed: F215 (RM534) and F218 (RM535, then mark todo record 13 done) at compiler 0.12.0 in our lock (compiler triage 649615778: 0.11.1 will not be published, its patches ship in 0.12.0, no date), F212's re-attest path: probed 2026-12-14, **F223** (ours, to the lead): `enrich_module` gives back `placement_agreement` empty, `refresh_sidecar(resolution.csv)` whole; asset `assets/reverse_reattest_placement_hfe`. S196 answered (liaison e99833c): RM540, a proposed patch, same ratings count as covered; recheck F220 (and the licence row's blanking, which RM540 leaves blank on a module already duplicated, by compiler triage 9f26ca38) when its release is in our lock. Desk #719/#720 updated 2026-12-13 (69 commits and tag v0.48.32 after 8ae46fb; Codex now 0.177.3).

**`module_signature`, `table_requirements`, `todo`, 2026-12-12 05:17-05:21Z, 0.48.31, host MCP, unattended** (the last three one-mention tools). `module_signature` on HFE copies (`data/interim/r41_sig`): `defaults:` folding holds (block vs model default vs per-row equal; a changed default moves it; a row's own value beats the block), no finding. `table_requirements`: the defaulted trap is real, and **F218** (upstream, to the liaison 649505102): `lint_rows` reports 0 errors on blank defaulted `repeat_alleles.csv` cells that `validate_module` refuses 9 times (`hints._validate_row` drops empty cells); asset `assets/lint_blank_defaulted_htt`, copy `data/interim/r42_htt_defaulted`. `todo`: **F219** (ours, to the lead 649505261): the module filter is a raw string compare, so a trailing slash or a relative path lists nothing; asset `assets/todo_module_spelling`; record 13 in the person's store is that probe's, a real recheck of F218. My F218 commit (4f7361d, `commit --only`) swept the lead's uncommitted removal of F204/F205/F211/F214 from `dogfooding.md`; restored in the next commit through the index, the lead told (649505044). **Lesson: `--only` takes the whole file; where a peer edits the same file, stage a blob built from HEAD plus my hunk.** All three commits sit on the lead's unpushed 8e9ef82; the lead's push carries them. Next: recheck F213 once 8e9ef82 is released; F218 at the compiler's answer, F219 at the lead's fix. Benchmark runs and the person's store, checked 06:5xZ: five run sessions (5c763a6a, f942a3ca, 8c9ae3c7, 80a22c8e, 393693cd; `repro-bench-4`, `-5b`) called `todo(add)` and wrote records 4-12 into the person's `state.json`, the file that also holds the saved registry accounts; parsed from every session's `tool_use` blocks in this project, none of them called `todo(list)`, so no run has yet read an earlier run's notes. `docs/BENCHMARKING.md` says nothing of it; handed to the lead (a per-run `JMC_CONFIG_FILE` is the obvious isolation). Parser: the scratchpad's `todo_calls.py`, re-derivable from BENCHMARKING's own recipe. The pushes: the lead's push carried all five of this session's commits.

**Literature first fill beyond studies.csv, 2026-12-12 ~04:45Z, 0.48.31, host MCP, unattended** (the handoff's candidate). `assets/htt_cag_repeats` has no `studies.csv`; its one PMID, 27335115, is in `repeat_alleles.csv`, and upstream's `load_citing_rows`/`table_citations` on a copy (`data/interim/r37_htt_lit`) return it. `refresh_sidecar(literature.csv)` twice: a Europe PMC read timeout, then HTTP 503 on `search?query=EXT_ID:27335115`, so the pass does ask for the non-studies site; both refused honestly, wrote nothing. **Rerun 04:50Z, Europe PMC answering: holds.** One row, `pmid=27335115`, DOI and `PMC4955276`, `status=resolved`, `source=pubmed`; the warning is F202's again. Observed, not filed: on an outage `next_step` says *"Fix what the refusal names (`on_this_surface` says which tool here does a CLI step it names)"* beside an empty `on_this_surface` and a refusal that names no CLI step.

Times on 2026-12-12 before 04:57Z were first written as local CET marked Z, an hour late; corrected from the commits' times.

**Never-probed tools, 2026-12-12 04:50-04:56Z, 0.48.31, host MCP, unattended.** A count of each registered tool's
mentions in these notes, `dogfooding.md`, `previous_issues.md` and `assets/*/README.md` (the scratchpad's
`tools.txt` lists 101) gave eight at zero: `describe_spec_file`, `registry_upgrade_status`, `remember_setting`,
`registry_create_org`, `registry_create_org_namespace`, `registry_yank`, `registry_unyank`, `registry_delete_version`;
and one mention each for `check_acmg`, `draft_from_clinpgx`, `draft_from_mitomap`, `enrich_facts`,
`lookup_old_assembly`, `module_signature`, `reverse_module`, `table_requirements`, `todo`. `describe_spec_file`
holds. `registry_upgrade_status(test, test-sheep)`: **F209** (wording; asset `assets/upgrade_status_wording`), to the
lead. Not unattended: `delete_version` (asks to confirm); `remember_setting` writes the person's user config. `check_acmg` on HFE copies (blank, all `true`, all `false`): **F210** (vacuous `next_step`; asset
`assets/acmg_blank_hfe`), to the lead. `draft_from_mitomap` on MT-ND1/4/6 beside `draft_from_clinvar`: **F211** (asset `assets/mitomap_lhon_draft`). `reverse_module` round trip on HFE: holds (signature and digest), **F212** (upstream's verification-loss notice dropped; asset `assets/reverse_drops_attestation_hfe`). Both to the lead (649500762); F212's upstream half to the liaison (649501085; taken 649501193, the liaison names the S id there). `lookup_old_assembly` on two HFE SNVs, ~05:00Z: **F213** (a strand-flipped SNV gets indel advice, and the base it names recovers rs1177377262, a different variant; asset `assets/old_assembly_strand_flip_hfe`), ours to the lead, upstream's half to the liaison. `draft_from_clinpgx` on CFTR + MT-RNR1 (`data/interim/r38_clinpgx`), ~05:10Z: **F214** (F508del's 14 carrier rows skipped as a "structural allele"; asset `assets/clinpgx_f508del_carriers`); MT-RNR1 haploid rows and the commercial refusal hold. `enrich_facts` twice on HFE (`data/interim/r39_hfe_facts`), ~05:12Z: **F215** (re-run declares ClinGen at a second licence layer; upstream, to the liaison), **F216** (`rows_written` is the table's length; ours, to the lead); asset `assets/enrich_facts_rerun_hfe`. F213's upstream half filed as compiler S192 (liaison, 2860975). F214's upstream half filed as compiler S193 (liaison, b93df80). The liaison's queue item (649503046), `draft_from_clinvar(BRCA1, BRCA2)` on `data/interim/r40_brca_big`, ~05:20Z: **F217** (560,646-character answer, 96 % per-row genotype warnings, saved to a file by Claude Code 2.1.346; ours, to the lead); asset `assets/clinvar_draft_result_size_brca`. Next: `todo`, `module_signature`, `table_requirements` (each one mention); then recheck F213-F217 at the lead's fixes.

**Never-probed surfaces on HFE, 2026-12-12 ~04:35-04:42Z, 0.48.31, host MCP, unattended** (8ae46fb). `study_facts`
on `r34_hfe_gwas`: F206 (sends ancestry to `population`, not 0.10's coded `ancestry`), F207 (`not_found` rows
counted as a study; zero join unsaid), asset `assets/study_facts_hfe`. `draft_from_pubmind(HFE, use=commercial)` on
`r36_hfe_pm`: F204 (does not skip; wrote 15 rows and a NonCommercial licence row), F205 ("306 of 41"), asset
`assets/pubmind_hfe_draft`. `compare_modules` reference vs `r34_hfe_gwas`: held (licence `dataset` change, derived
`gwas_effects.csv` moved 195→200), no finding. All four to the lead (649498276). Owed: at the fix, recheck all four;
for F204, also whether a compile under `commercial` refuses the PubMind row once a genotype is decided (unchecked).
`audit_module(enriched_with="0.8.3")` on the HFE reference, same morning: F208 (upstream's unknown 0.8.8 dropped where a known change exists), asset `assets/audit_enriched_with_hfe`, to the lead. That grep was 20 hand-picked tool names, not the roster: the next candidates come from diffing the registered tools against these docs and `assets/*/README.md`. F204's compile half checked the same morning (the gate refuses; PubMind-derived rows were removed from the asset in 9ba7d99, the blob stays in 8ae46fb; whether to rewrite history is desk #719, default: leave it).

**First fills of the seven `refresh_sidecar` sidecars, 2026-12-12 ~04:25-04:40Z, 0.48.31, host MCP, unattended**
(the "Next probe candidate" below, done; `assets/refresh_first_fill_hfe`, dbc389a). On copies of the HFE reference:
frequencies, resolution, gene_metrics (needs `use`) and literature all fill from nothing. Findings F201 (the `use`
refusal's "unstated silently skips" is false for ClinGen), F202 ("The source added these" on a first fill), F203
(literature is sized by cited PMIDs), to the lead (649497041); the frequencies indel-key question to the liaison
(649497056). `gwas_effects.csv` from nothing under `use="unstated"` wrote 200 rows (81ca4f0), so F201 holds for both
passes. All seven now probed (gene_validity and clinical_assertions on 2026-12-10). Recheck F201-F203 at the
lead's fix; the liaison's answer on the indel key decides whether that becomes a finding.

**F198's own half (aa38e4e) and F200 (4828816) hold on main, 2026-12-10 ~22:25Z, stdio** (asset READMEs of
`clinvar_shifted_indel_miss` and `gene_validity_first_fill`). **At 0.48.31 (installed copy, 2026-12-11 ~00:20Z):
F198's half and F200 hold** (F200 on 2026-12-12 ~04:24Z, once ClinGen's export answered again). The 0.48.31
copy's first `uv sync` built the same four packages broken again; repaired as for 0.48.30.

**Release 0.48.30 (tag v0.48.30, aeeaa25), rechecked 2026-12-10 ~20:00-20:15Z on the installed copy: F192-F197 and
F199 all hold.** F192-F195: stdio, registry route (`assets/lookup_route_divergence`, "Recheck at the release").
F196: a fresh `claude -p` session lists upstream's definition ("asked genes with no row of any origin"). F197: first
fill writes both rows, docs name `refresh_sidecar` (`assets/gene_validity_first_fill`). F199: stdio on
`data/interim/r33_norez`. New: **F200** (first fill with one pass not run still says "commit the file"; to the lead).
**The installed copy's first start builds its `.venv` broken** from the `/data/uv` cache damage (zero-length files in
the same four packages LIAISON_NOTES names). Here that first start was this seat's own probe (20:02Z; no `.venv`
before it), repaired at ~20:05Z with `uv sync --no-dev --no-cache --reinstall-package` on the four (RECORD walk clean
after); a fresh `claude -p` then started it as v0.48.30. Until the sysadmin's sweep, every reinstall's first start
builds it broken again: RECORD-walk the installed copy first. `call30.py` (scratchpad) takes the
project from `PROJ`; it runs with cwd at the plugin copy, so set `JUST_DNA_PIPELINES_CACHE_DIR` in its env.

**Lookup routes probe, 2026-12-10 ~16:00Z, 0.48.29 and adopt-0.11 (6f939a5), stdio.** Alt-scaffold rsIDs
(rs1065852, rs6471) give one primary locus on both routes: the "paralogous or pseudoautosomal" claim holds; a true
two-place rsID ran later the same day (`assets/paralogous_rsid`, holds). rs2152382691 gave F191 (enricher, `live` for dbSNP-unsupported; to the liaison) and
F192 (registry route answers empty for a snapshot miss, labelled `registry`; to the lead, the batch half to the
liaison). Asset `assets/lookup_route_divergence`. Untried: F192 with `chrom`/`start` or `frequencies=true`. F191 filed as format S186;
F192 is wholly ours (we never pass `offline=False`), registry S38 a doc gap. F190 rechecked on adopt-0.11 6f939a5
(`enrich_module(offline=true)` on a copy of `assets/dbsnp_withdrawn_rsid`): the warning names rs2152382691 at
`6:56464724 C>A`, the refusal and the remedy. Holds; it moves on main with the 0.11 merge.
S186 answered as compiler RM515; its widening reproduced here the same evening: online `enrich_module` on a copy of
the asset writes rs2152382691 `live`/`ensembl` and the best_effort compile passes it (F191, asset README "Online").
Recheck both halves at RM515's release.
F192 rechecked on main 41bce45 the same evening: the rsID forms hold fixed; the coordinate form regressed (F193,
to the lead), and two older registry-route defects surfaced (F194, F195). Recheck F193 at the lead's fix. The `frequencies=true` fallback on the registry route (HTTP 422, empty `start`) is
registry S39, fixed for registry 0.36.3: recheck `lookup_variant(rsid=rs1065852, frequencies=true)` on the registry
route once our lock carries it.
**F193, F194, F195 rechecked on main b906956, 2026-12-10 ~18:00Z: all three hold fixed** (asset table
`assets/lookup_route_divergence`, "Recheck of F193…"). Recheck at the release that carries b906956: a fresh session.
**`panel_provenance` second pass, 2026-12-10 ~17:50Z, 0.48.29, host MCP:** withheld/merge/only-the-key/logged hold;
F196 (`genes_unmatched` counts a hand-authored row; our wording overclaims, the field's semantics to the liaison;
posted 648981608). Asset `assets/panel_provenance_unmatched`. The wording half holds fixed on fe42287 (read
2026-12-10); the field's semantics is compiler S188 (liaison, ed5af4d): recheck at its answer.
**`gene_validity.csv` refresh, 2026-12-10 ~18:00Z, 0.48.29, host MCP:** F197 (the first fill said CLI-only) fixed
on main 413a8df, in `previous_issues.md`; recheck at the release that carries it. The owed STRchive half **holds**
(18:11Z, `data/interim/r31_htt_fill`, a refresh over a fresh fill): `signature_moved: false`, `HD_HTT` in neither
`only_in_capture` nor `conflicts`. ClinGen's export failed six of ten calls between 17:56Z and 18:16Z (disconnects,
one `500 Internal Server Error`), every failure a refresh of `r30_htt` or a byte copy of it; the successes were
`r30_htt`'s own first fill and three calls on fresh copies. The copy's 500 says the source, not the directory. Each failure restored the file. No finding.
**`clinical_assertions.csv` first fill, 2026-12-10 ~18:10Z, 0.48.29, host MCP:** fills once `resolution.csv` exists
(the doc half is in 413a8df). Before `enrich_module` the refusal gave **F199** (ours: no `on_this_surface`, and
`next_step` points at a null `capture`; reproduced on main 9eafc63 by stdio). With CFTR F508del spelled both ways:
**F198** (ClinVar misses the right-shifted spelling in the assertions table and in the `clin_sig` check, which then
reads as agreed), upstream's, filed by the liaison as compiler S189 (3b0cd74). Asset `assets/clinvar_shifted_indel_miss`.
S189 answered as compiler RM518: `EnrichmentResult.clin_sig_comparison` already carries `compared` and
`no_record`, and our `enrich_module` drops them, so F198 has a half that is ours (liaison 785872c, to the lead):
recheck it at the lead's fix on `assets/clinvar_shifted_indel_miss/shifted`, expecting the CFTR miss counted as
not compared. **F199 holds fixed on main 7ffb5b0** (stdio, `data/interim/r32_norez`): `on_this_surface` maps the
step to `enrich_module`, and `next_step` says there is no copy. Recheck both at the release that carries them.
**Next probe candidate (done 2026-12-12, above):** the other first-fill sidecars `refresh_sidecar` lists (which of the seven fill from
nothing, and what each needs first), on a copy of a real module rather than a probe.
**Paralogous probe, 2026-12-10 ~17:30Z, main 3d8a1d5, unattended:** the last unrun half of `lookup_variant`'s
multi-locus claim. Holds end to end, no finding: `assets/paralogous_rsid` (chr2 IGK against chr22, two rsIDs).

**Rechecks owed (2026-12-10), each at the release that carries it:** F190 (enrich's answer silent on a withdrawn
rsID; `assets/dbsnp_withdrawn_rsid`) once the lead fixes it, on the 0.11 adoption; F188's remote fallback once format
S183 / RM504 is in our lock (built on just-dna-compiler main 2026-12-10, a patch, not cut; online with Ensembl's FASTA
the indel should then mint from the remote reference); F184's literature-pass half at RM495 (0.12). After the
/data move, the reference FASTAs and lanes are new copies: rerun `assets/cftr_shifted_indel` before trusting a result.

**Waits until the /data move (2026-12-11) and the sysadmin's `/data/uv` sweep: three Codex 0.172 to 0.175 host
changes, asked by the liaison (648926235; `docs/UPSTREAM_HOSTS.md`, Codex 0.175.0).** (1) 0.172 lazy start: after a
reinstall, does the cold `.venv` build on the first tool call finish inside `tool_timeout_sec`/`startup_timeout_sec`?
(2) 0.173's discovery watchdog: which wire does a server silent through `uv sync` land on? (3) 0.175 patch hooks on
shell-submitted patches: does the trace ledger record one edit twice? Why it waits: today's uv cache builds a cold venv
broken (truncated fastmcp-slim files), so (1) and (2) would measure the disk. How: a throwaway `CODEX_HOME` as
`tests/test_codex_install.py` builds it, never the person's own install (it is disabled there at 0.48.24, their
setting). Needs the person once: Codex auth in that home and the plugin's hooks trusted in `/hooks` for (3); ask
while they are present. **The sweep is done (liaison notes: 2026-12-11 02:50Z); now `blocked: desk #720`** (filed
2026-12-12 ~05:05Z, its Your move posted: `codex login` into `data/interim/codex-probe-home`; default on silence: waits). RECORD-hash the venv before reading a failure.

**Recipe change, 2026-11-29 (CLAUDE.md §11):** sessions in this repo now install the plugin from GitHub like every
consumer. A plain `claude -p` here therefore tests the pushed and tagged release, which is the right check for a
release. To try main before a tag, use `claude --plugin-dir .`. `call.py` probes keep running this checkout. The
scratchpad (`r5/call.py`) was lost in the 2026-11-29 reboot. Rebuild it from this text and run it with
`nice -n 18 uv run --project /data/sources/just-module-creator python call.py TOOL 'JSON_ARGS'`; add
`JUST_DNA_PIPELINES_CACHE_DIR=<empty dir>` to force a remote answer:
```python
"""call.py TOOL JSON_ARGS: one tool call through a fresh stdio server, stdin held open until it answers."""
import json, os, subprocess, sys
env = {k: v for k, v in os.environ.items() if k != "JMC_TRACE"}
p = subprocess.Popen(["uv", "run", "--no-dev", "--project", "/data/sources/just-module-creator", "just-module-creator", "stdio"],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env, cwd="/data/sources/just-module-creator")
def send(o): p.stdin.write(json.dumps(o) + "\n"); p.stdin.flush()
send({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "probe", "version": "0"}}})
p.stdout.readline()
send({"jsonrpc": "2.0", "method": "notifications/initialized"})
send({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": sys.argv[1], "arguments": json.loads(sys.argv[2])}})
for line in p.stdout:
    d = json.loads(line)
    if d.get("id") == 3:
        for c in (d.get("result") or {}).get("content", []): print(c.get("text", ""))
        if "error" in d: print(json.dumps(d["error"]))
        break
p.stdin.close(); p.wait(timeout=30)
```
A fresh-session check of a release: `claude -p "PROMPT" --allowedTools "mcp__plugin_just-module-creator_just-module-creator__TOOL"`
(the prompt goes before `--allowedTools`; `--permission-mode bypassPermissions` is refused by the classifier).

**Release 0.48.29 (tag v0.48.29, a736f04), 2026-12-08, stdio on the installed plugin (scratchpad `call29.py`),
fresh `data/interim/r29_*` copies: F188 (our half) and F189 hold fixed.**
- F188, `enrich_module` on `assets/cftr_shifted_indel`'s CFTR row alone (`r29_c7_*`; see the disk note below for
  why alone): online with Ensembl's FASTA the unread-contigs warning now says the file is *"read in place of the
  remote reference, not beside it"*, that rows there get no bases and drafts withhold the indels, and to pass online
  only a FASTA binding all of GRCh38. Offline it says such a row *"fares as with no FASTA"*. The control online with
  no FASTA mints the indel and checks its ref. Not rerun: `draft_from_civic(VHL)` online (about 20 minutes); it
  shares the warning. The missing remote fallback is upstream's (S183, RM504, not built).
- F189 (`r29_egfr` offline, `r29_egfr_on` online with EGFR and BRAF): the warning says `civic_01-Nov-2026` holds
  nothing for the genes asked, that it is germline-only with 4160 somatic rows dropped, and `next_step` says nothing
  was drafted.
- **The Ensembl FASTA's mismatch, settled; and it is damaged.** NCBI's primary chromosomes carry 99 IUPAC codes (R,
  Y, W, K, M; one to six a page, scattered), on exactly the 15 contigs that `sequence_uri` names as mismatched.
  Ensembl's file has those positions as N: on 13 of the 15 its N count rises by exactly NCBI's IUPAC count. So the
  mismatch is Ensembl's IUPAC-to-N, and F186 and F188 stand on it. Separately, Ensembl's `.fa` on this machine has
  44 whole 4 KiB pages of random bytes at the end of chr1 and the start of chr10 (offsets 244,699,153 to
  267,182,080), and its `.gz` fails Ensembl's `CHECKSUMS` and stops decompressing at 356 MB: the data-disk damage
  the compiler's liaison found in the variation lane, reported in `agent-chat>disk flush`. chr1 and chr10 would
  mismatch without it. While the lane's chr1 parquet is damaged, `enrich_module` on any row on chr1 (here rs421016)
  stops with *"ZSTD Decompression failure"* naming the file, which is the right refusal.
- **Rerun 2026-12-10 on the re-pulled lane and FASTA** (both equal to their published hashes, the registry lead's
  648096345), both rows of `assets/cftr_shifted_indel` (`r29b_ens` offline, `r29b_on_ens` online): the chr1 row runs,
  and the warnings are the ones above. The clean FASTA fails the same 15 contigs with the same digests for 1 and 7, so
  the mismatch is Ensembl's IUPAC-to-N, not the damage. Its index was not re-pulled: `sequence_uri` on it first
  answered *"cannot open indexed FASTA … No such file … .fai"* (`r29_nofai`), a plain refusal naming the missing file.

**Release 0.48.28 (tag v0.48.28, 14c9419), 2026-12-07, stdio on the installed plugin (scratchpad `call28.py`),
fresh `data/interim/r28_*` copies: F186, F187 and F183's leftover hold fixed** (all three moved to
`docs/previous_issues.md` by the lead).
- F186, `enrich_module(offline=true, sequence_uri=)` on `assets/cftr_shifted_indel`:
  - Ensembl's FASTA (`r28_seq_ens2`): one warning names the 15 contigs it does not read (`1, 2, 3, 6, 7, 9, 10, 12,
    13, 16, 17, 21, 22, X, Y`, digest mismatch); `ref_checked: 0`, `ref_not_checked: "unreachable"` with the
    digests of 1 and 7; the VRS line says 1 of 3 alleles has no id, and why.
  - NCBI's (`r28_seq_ncbi`): `ref_checked: 2`, `vrs_minted: 3`, no warning.
  - NCBI with a wrong ref (`r28_seq_bad`): `ref_mismatches` names GRCh38's `TCTT`, no warning.
  - No FASTA (`r28_seq_nofa`): the check *"did not run (offline)"*, and the VRS line points at `--sequence-uri`.
  - `draft_from_cpic(UGT1A1, offline, Ensembl's FASTA)` (`r28_cpic_ens`) gives the same 15-contig warning. Its
    withheld line still lists no FASTA among the causes; that half is upstream's (the liaison's S179).
- F187 (`r28_audit`, `enriched_with=0.9.0` and without): the derivation signal names `licensing.csv`; a copy
  spelled `sources.csv` (`r28_audit_src`) names `sources.csv`.
- F183 (`r28_y`, online): `different_events` now reads *"Y:640851 is the pseudoautosomal twin of X:640851, one place
  spelled on two contigs … author X:640851"*, the compile's words.
- Seen once, not reproduced: the first call after the update (`r28_seq_ens`, while an `audit_module` call started a
  second server on the same fresh install) answered `No module named 'fastmcp.server.providers.prefab_payload'`
  after writing `resolution.csv`. Run alone, the same call answered normally. No finding.
Then the one untried surface, `draft_from_civic(sequence_uri=)`: offline it changes nothing for VHL (the rows it
could serve wait on the Allele Registry); online, Ensembl's FASTA withholds 39 VHL indels that the run without a FASTA
drafts, and `enrich_module` online loses the CFTR indel's VRS id the same way, while the warning says those rows are
treated as if no FASTA were given (**F188**). EGFR, asked of CIViC, answers an empty success with no word that the
snapshot is germline-only (**F189**, `assets/civic_egfr_germline`).

**Release 0.48.27 (tag v0.48.27, just-dna 0.10.0), 2026-12-07, stdio on the installed plugin
(`~/.claude/plugins/cache/just-dna/just-module-creator/0.48.27`, scratchpad `call27.py`), fresh `data/interim/r27_*`
copies.** Per finding in `docs/dogfooding.md`:
- F179 holds: ClinVar's call by coordinate (HFE, m.3243A>G); `loci: []` on that key and `checked` without `clinvar`
  on the rsID key stand.
- F180 fixed: the warning says the rows name no variant; nothing translated on our surface.
- F183: upstream's half holds (compile, `lookup_variant` info, lint). **Ours open:** `enrich_module`'s
  `different_events` still says "a different variant" for a Y twin.
- F184: the drafter names the 35 framework rows; `enrich_literature_pass` is still silent on a kept one (RM495, 0.12).
- F185: values unchanged by design, the vocabulary now says "every ALT" (RM493).
- `--keep-par-twin` holds: `r27_r26k`'s `on_this_surface` maps it to `keep_par_twin`.
- `draft_from_clinvar` now requires `use` and wrote `panel_provenance` (`panel_provenance_status: written`).
Then the release's new surface: `enrich_module(sequence_uri=)` works on NCBI's FASTA and is silent on Ensembl's
(**F186**, `assets/cftr_shifted_indel`); `audit_module(enriched_with=)` names the right tables under the wrong
spelling (**F187**). `draft_from_cpic(sequence_uri=)` spells UGT1A1's TA-repeat alleles on NCBI's FASTA and is silent the same way on
Ensembl's (added to F186). Not tried: `draft_from_civic(sequence_uri=)`. The offline no-FASTA CPIC draft took
about 10 minutes, once; not measured further.

**`registry_members` success path on the polygon, 2026-12-03, main at 0.48.26, stdio (scratchpad `members.py`, one
server, nine calls in order): holds.** Kit #754 closed in v0.1.306 (rule 23 names these legs); this machine runs
v0.1.326 and the classifier let the call through. On `test-sheep` with the throwaway `test-tester-rot1`:
- `list` → `sheep`/owner alone.
- `role admin` on the non-member is refused locally: *"not a member … so there is no role to change and nothing was
  sent. Use `add` to make them one."*
- `add` as member → success, and the reply's member list carries both.
- `role` → admin → success; `role` → member → success; each reply's list matches the following `list`.
- `remove` → success, and the final `list` is `sheep`/owner alone again, so the polygon is left as found.
This closes the 2026-11-16 gap ("the success path of add and role is still unexercised").

**Release 0.48.26 (tag v0.48.26, a313e4b), 2026-12-01 ~03:25Z.**
- **F182 holds** in a fresh `claude -p` session (instructions say v0.48.26): fresh copies of `test_shox_par` give
  `par_twins_dropped: ["rs137852552 Y:641037", "rs137852556 Y:640851"]` by default, and with `keep_par_twin=true`
  `resolved: 4` and X and Y rows in `resolution.csv`. The `--keep-par-twin` nit in the compile's line stands;
  the lead fixed it in 21af1ed (`on_this_surface` maps the flag to `keep_par_twin`). **Recheck at the next release:**
  compile `data/interim/test_shox_par_r26k` and read `on_this_surface`.
- **F178 holds on fastmcp 4.2.6** (the release's bump): `http` on port 3047, `modern2.py`. `authenticate` stores
  nothing and names `JMC_TEST_API_KEY`, the saved account and the `X-Registry-Test-Token` header; `registry_whoami`
  then answers from the saved account (`sheep`); with a probe header string, the polygon's 401. Server stopped by pid.
- F179 and F181 untouched by this release (no enricher or `passes.py` change for them); not rerun.

**Pseudoautosomal probe, 2026-12-01 ~02:30–03:10Z, v0.48.25, host wire, unattended.** The last unrun item on the
list. Result: `assets/shox_par`, two PAR1 SHOX rsIDs, and F182 (ours: `enrich_module` drops `par_twins_dropped`;
the skills name a `--keep-par-twin` no tool takes), F183 (upstream: a Y-authored twin is "a different variant"),
F184 (drafter: the ACMG guideline drafted as a study) and F185 (upstream: `unplaced` when ClinVar lacks one of a
row's alts, even holding the authored one).
- **Follow-up checks the same night**, before the liaison filed F185 and F184: `lookup_variant` on both module rsIDs
  (ambiguous, X and Y, as F183 says); a witness control (`data/interim/test_witness_ctl`: rs421016 multi-allelic,
  all alts in ClinVar, reads `same_event`), which narrowed F185; 26467025's fulltext (no SHOX); and
  `enrich_literature_pass` on a copy with a guideline study row (`success`, no warning), which F184 now cites.
  F183 was filed as format S171 by the liaison before these ran; its claims held unchanged.
- **F182 fix rechecked on main (f102dec, unreleased), ~03:30Z, `call.py`:** a fresh copy enriches with
  `par_twins_dropped: ["rs137852552 Y:641037", "rs137852556 Y:640851"]`; with `keep_par_twin=true`, `resolution.csv`
  carries X and Y rows for both and the strict compile succeeds with 4 weights rows and the upstream line *"… is
  pseudoautosomal: it maps to 2 loci … that are 1 place(s)"*. Nit for the lead: that line ends *"Re-run the enricher
  without --keep-par-twin"* and `on_this_surface` does not translate the flag to `keep_par_twin=false`. **Recheck in a
  fresh session at the release that carries f102dec.**
- **The subject came from an out-of-band DuckDB scan** of `ensembl_variations.duckdb`. The first try, a group-by
  over every rsID with DuckDB's default memory limit, held 27 GB and pushed october into 39 GB of swap;
  october-mx/sysadmin flagged it and the 600 s timeout killed it. The rerun semi-joined ClinVar's rsIDs first under
  `memory_limit='6GB'`, `temp_directory='/data/tmp-duckdb'`, `threads=4`, and took under a minute. **On this box,
  keep any job under 10 GB.**
- **The paralogous half is still unrun**: 640 multi-locus rsIDs among 2,642,256 keys, all pseudoautosomal. A
  subject would have to come from outside ClinVar.
- Copies in `data/interim/`: `test_shox_par` (honest), `_x`, `_y`, `_xy` (one change each), `_twin` (the in-process
  `par_twins_dropped` read), `_draft` (the full 54-row ClinVar draft, for F184).

**Release 0.48.25 (tag v0.48.25, ef9ed0c), 2026-11-30 ~18:45Z.**
- **F179 holds** in a fresh `claude -p` session (instructions say v0.48.25): `lookup_variant(chrom=6, start=26092913,
  ref=G, alts=A)` warns that the empty `clin_sig` is not "ClinVar has nothing" and names rs1800562. Upstream's own fix
  (RM490) is on just-dna-compiler main, unreleased; the warning comes out when it reaches our lock.
- **F178 holds** over `http` on the modern wire (scratchpad `modern2.py`, port 3047, stopped by pid): the refusal
  names `JMC_TEST_API_KEY`, the saved account and the `X-Registry-Test-Token` header, and says `http` mode alone does
  not help; with the header set to a probe string, `registry_whoami` gets the polygon's 401, so the header outranks the
  saved account.
- **F181 holds** in a fresh `claude -p` session (v0.48.25, 18:53Z, after the lead reinstalled `@just-dna`): a fresh
  copy of `test_mt3243_wrong` gives `different_events: ["rs1800562: rs1800562 resolves to 6:26092913, a different
  variant from MT:3243:G (placement unplaced)"]`. The first attempt (~18:44Z) found no `@just-dna` install record,
  right after the marketplace refreshed at 18:44:34Z; the lead ran no uninstall and the cause is unknown. The install
  survived this session, so it did not reproduce. If it recurs, that is the case to write up.

**Heteroplasmy probe, 2026-11-30 ~18:15–18:30Z, v0.48.24, host wire, unattended.** The 2026-11-30 handoff's two
open items were still blocked (no tag past v0.48.24; kit #754 open, no reply), so the next probe came from
`dogfooding.md`'s "Probes not yet run", first brought up to date (044d9c4: F100/F101, binning and publish had all
run). `heteroplasmy.csv` was the unrun one. Result: `assets/mt3243_heteroplasmy` (7783f91), m.3243A>G in blood
from Grady 2018, two bins sharing 0.03, the sentinel. Every bound attack and every scope claim held (the README
lists them). Two findings, both upstream's, both with the liaison:
- **F179** (high, format `S169`): `lookup_variant` by coordinate says `checked: clinvar` and returns no ClinVar
  call (C282Y, m.3243A>G). The lead's interim warning (d75f458) **holds on main**, rechecked at 859a5a7 on fresh
  stdio servers (scratchpad `call.py`): both coordinate keys warn and name the rsID; the rsID key does not warn.
- **F180** (medium, format `S170`): bins naming no variant compile strict under a `positional_rows_unjoinable`
  warning whose remedy does not apply; our `on_this_surface` repeats it. Repro `data/interim/test_mt3243_noid`.
- **F181** (low): `enrich_module` answered clean while its `resolution.csv` marked the row `different_event`.
  Fixed by the lead (a99e39f, unreleased); **holds on main at 484e4ed**, fresh stdio server, fresh copies: the
  wrong copy's `different_events` names `rs1800562 resolves to 6:26092913, a different variant from MT:3243:G
  (placement unplaced)`; the honest example's is `[]`. Recheck in a fresh session at 0.48.25.
- Upstream answers (just-dna-compiler triage): S169 is RM490, S170 is RM491, both patches; 0.48.25 is to carry
  F178, F179 and F181.
- Advisor-driven check: the polygon blocks a wrong `ref` on a copy never enriched locally
  (`data/interim/test_mt3243_wrongref2`), so the README's claim does not lean on a local `verification.json`.
Next: recheck F179 at the release that carries d75f458, from a fresh Claude session; the paralogous-rsID probe is
the one unrun item left on the list.

**Untested items from the 2026-11-30 handoff, worked unattended the same evening, at v0.48.24 (no newer tag):**
- **F176's still-stepped case: holds.** The HFE reference example has two coordinate-authored rows, which is why the
  2026-11-28 copy without `resolution.csv` still compared. With those two rows and `resolution.csv` removed (11 rsID-only
  rows), `check_identifiers` skips ("no coordinates authored and no resolution.csv beside the spec") and offers the
  `enrich_module` step. Following it: `enrich_module` resolved 10 rsIDs and wrote `resolution.csv`; the second
  `check_identifiers` has no skip, no step, no conflicts, and upstream compared 11 rows. The loop closes.
- **`registry_members` list: holds** (`test-sheep`: `sheep`, owner). add, role, remove and the pre-send refusal of a
  re-role on a non-member were refused by auto mode, filed as kit #754. Rerun once it allows: list, `role` on
  `test-tester-rot1` (a non-member; the tool should refuse before sending), add as member, role to admin, remove, list.
- **F178 recheck at main ded08c4 (unreleased), over `http` on the modern wire: holds.** The refusal now names the env
  var, the saved account and the `X-Registry-Test-Token` header, and says `http` mode alone does not help. With the
  header set to a probe string (no `authenticate`), `registry_whoami` sent it and got the polygon's 401, so the header
  outranks the saved account. Recheck at the release. Driver: scratchpad `modern2.py`, the same as below with
  `StreamableHttpTransport(url, headers={HEADER: TOKEN})`.
- **`authenticate` on the modern wire: refuses correctly on stdio; F178** on its advice. Driver below, run with
  `uv run python modern.py stdio`, or `modern.py http://127.0.0.1:PORT/mcp [legacy]` against
  `uv run --no-dev just-module-creator http --port PORT` (stop that server by the pid `ss -ltnp 'sport = :PORT'` names,
  never by process name: every seat's server shares it).
```python
"""modern.py stdio|URL [legacy]: authenticate then registry_whoami; fastmcp's default (2026-07-28) wire unless legacy."""
import asyncio, json, sys
from fastmcp import Client
from fastmcp.client.transports import StdioTransport

async def main(where: str) -> None:
    if where == "stdio":
        c = Client(StdioTransport(command="uv", args=["run", "--no-dev", "--project", "/data/sources/just-module-creator",
                   "just-module-creator", "stdio"], cwd="/data/sources/just-module-creator"))
    else:
        c = Client(where, mode="legacy") if len(sys.argv) > 2 else Client(where)
    async with c:
        r = await c.call_tool("authenticate", {"token": "probe-not-a-registry-token", "target": "test"}, raise_on_error=False)
        print("authenticate:", json.dumps(r.structured_content or [x.text for x in r.content])[:900])
        r = await c.call_tool("registry_whoami", {"target": "test"}, raise_on_error=False)
        print("whoami:", json.dumps(r.structured_content or [x.text for x in r.content])[:900])

asyncio.run(main(sys.argv[1]))
```
- Still untested: `routes` non-null, the stale-lane re-offer in `provision_caches`, the F133 outage path (each needs
  an upstream state this machine cannot produce honestly), and Codex's negotiated wire: `codex exec` (0.172.0) has
  no just-module-creator tools here, because the 0.48.24 copy is cached but the plugin is not enabled in the person's
  `~/.codex/config.toml`, and enabling it is their global config. The discriminator, once it is enabled: `authenticate`
  with a probe string refuses on the modern wire and stores on the handshake.

**Release 0.48.24 (tag v0.48.24, 669fbe5), 2026-11-29 ~02:40Z, over the wire and in a fresh Claude Code session:
holds.** Fresh copies of the reference examples taken at the tag.
- F174/F176: the CYP2C19 copy checks 1 gene clean from `allele_function`, `diplotypes`, `haplotypes`, attested, skip
  reason kept, `next_step` null; a directory with only spec, licensing and README is still not applicable.
- F175: two `variants.csv`/`rows` records on the HFE copy stay two in `review_queue`, "Moved:" reasons intact.
- Polygon `contract_compatible: true`; `registry_check` on `assets/fto_bmi`: verdict true.
- `claude -p` in this repo, one MCP tool allowed: instructions say v0.48.24, same `tables_read`, `next_step` null.
  (`--permission-mode bypassPermissions` was refused by the auto-mode classifier; not needed, so not filed.)

**F173 to F176, found and rechecked 2026-11-28 at main (F176 at d8398b2), on fresh servers and fresh copies of the two
reference examples: all hold.** F173 (six dossiers) was the lead's ask; F174 and F175 were a drafting agent's
candidates the lead relayed, reproduced at v0.48.23 before the fix; F176 came out of the F174 recheck.
- F174: the CYP2C19 copy (no `variants.csv`) checks CYP2C19 clean from three tables; a directory with no id-bearing
  table is still not applicable.
- F175: two `studies.csv`/`rows` records stay two, each with its counts; a reason containing "Moved:" reads back intact.
- F176: on the CYP2C19 copy, `next_step` is now null beside the skip reason. The case that should still get the step
  (rsID-only rows that cannot be placed) was not reached: an HFE copy with `resolution.csv` removed was placed by
  upstream itself (`gene_loci_compared: 2`), so the leg ran and no step was due.

**Release 0.48.23 (tag v0.48.23, 82b0a63; just-dna 0.9.0, registry client 0.35.0), 2026-11-28 ~06:10Z, over the wire
and in a fresh Claude Code session: holds.** Both instances serve registry 0.35.0 on format 0.9.0; the polygon's
`registry_health` says `contract_compatible: true`.
- `registry_lane_lookup` (mane/summary, `symbol: apoe`) finds APOE and says `compares: {"symbol": "by gene_key"}`, so a
  case fold reads as the lane's fold. Same answer from `claude -p` in this repo (instructions say v0.48.23).
- `lookup_variant rs4988235`: `routes: null` locally (`answered_by: local`), and null again with an empty cache dir
  (`answered_by: registry`, polygon), consistent with the polygon reading its own snapshots. The non-null branch (a
  lane read from the hub) was not reached; nothing here forces it.
- `provision_caches`: every lane row carries `stale_reason`; no lane on this machine is stale, so the re-offer of a
  stale lane is unexercised.
- Polygon `registry_check` on `assets/fto_bmi` (`test-sheep/fto_bmi`): verdict true, nothing blocking or unchecked.
  My first call named it `test_fto_bmi` and got the right refusal (`module.name` does not match).
- This seat's own MCP server stayed on 0.48.21 through four `/reload-plugins` (its `registry_lane_lookup` answer has no
  `compares` key), the stale-server case already filed with the kit. Probes ran on fresh servers.

**`registry_rotate_key` at release 0.48.22, 2026-11-27 ~05:00Z, tag v0.48.22 (8b2f724), registry client 0.34.3, over
the wire: holds.** The kit's rule 23 (v0.1.287) cleared kit #676. A throwaway `test-tester-rot1` account was registered
on the polygon in isolated state (scratchpad `rot/cfg/`, freshly ground install-id; `sheep` untouched).
- `registry_whoami` accepted the key. `registry_rotate_key` answered "the saved account now holds the new key (read
  back), and the old one is dead", `revoked: 1`, with no key in the reply.
- The saved token's hash changed, and a backup was written. `registry_whoami` from a fresh server process accepts the
  new key.
- The pre-rotation key, sent through the upstream client, gets `HTTP 401: invalid_token`.
- The account stays on the polygon (`test-` prefix).

Earlier, blocked: **`registry_rotate_key` recheck, asked by the lead 2026-11-26 (643992770), main b862f69 (unreleased): blocked.**
The plan was a throwaway polygon account in isolated state (scratchpad `rot/`: `JMC_CONFIG_FILE` there, install-id
unset, so neither `sheep`'s install-id nor its key is touched). Then register, whoami, rotate, whoami on the new key,
and the old key refused through the upstream client. Auto mode refused the register call, so nothing was created.
Filed as kit #676. Next: rerun once the rule allows it, or the person runs it; the driver is `rot/call.py`.

**S35 and lane release fields, 2026-11-26 21:43Z, both instances on registry 0.34.4 (client 0.32.1, main 31f1fec), over
the wire.**
- **S35 holds.** On the polygon, `sheep`'s own review of `test-sheep/test_statin_response@0.1.1` ran: post `verified`,
  highlight (`highlighted: true`), re-post as `concerns` (`highlighted: false`), highlight again, then re-post with
  rating 4→3 and new notes, verdict unchanged (`highlighted: true` kept). Deleted afterwards: 0 reviews left.
- **`registry_lane_lookup`'s release fields now answer.** `mane`/`summary` (APOE) on both instances returns `release:
  mane_grch38_v1.5`; `pharmvar`/`alleles` (CYP2C19*2) returns `pharmvar_snapshot_1fa9908b2626`. `revision` is null with
  `served_from: local`, as the docstring says (it names the commit only for a remote read). `release_unreadable: false`.
- Both owed items are closed.

**Release 0.48.21 recheck, 2026-11-26, tag v0.48.21 (666518d), just-dna 0.8.10 in the venv.** F171's case holds
over the wire (scratchpad `r21b/`): `reference_examples/pathogenic_clinvar` with both rs80356821 verdicts `unplaced`,
an offline `enrich_module` (338 resolved), then `compile_module(strict=True)` succeeds with no errors. 0.8.9 refused the
same input. rs80356821 now arrives as a warning naming RM453 and its repair (author the event's coordinate, re-run
the enricher). The unplaced-row advice dropped its 0.8.9 example and keeps the repair, in skills and `next_step` alike.

**Benchmark round 5, asked 2026-11-25.** The person's words came via the writer (643696214, desk #368 option 1).
Two no-plugin control arms beside the plugin, on sirt6, centenarian and ards. claude-opus-5 first; claude-opus-5-5 if
the window allows. Results go to the writer for Table 3 and a new comparison subsection. State: urgent, started
2026-11-25 23:00Z.
- **P, the plugin at 0.48.20.** The fixture prompt verbatim, run from the repository as in round 4, so every arm
  runs on one build.
- **B, docs plus compiler.** Run from a directory outside `/data/sources`, with no plugin and no MCP. It gets the
  plugin's `skills/` tree as docs and a venv holding just-dna-compiler 0.8.9 (the lock's version). Web access is
  allowed. The prompt is P's, with "the plugin" read as "the tools and docs".
- **C, examples plus paper.** Run outside the repo, with no plugin, no MCP and no just-dna package. It gets parquet
  files of published modules (checked: none built from a fixture's paper) and the paper's full text, and is asked
  for a similar module. I score it after `reverse_module`.
- **Isolation, checked from records rather than by trust.** I read the init message's tool, MCP and plugin lists.
  Then I read the `tool_use` blocks for any pip, uv, PyPI, GitHub or registry fetch of a just-dna package or the
  plugin.
- **Scores.** sirt6 uses `bench.py --fixture`. ards and centenarian have no adjudicated reference, and I can't
  adjudicate one as an expert. So they get cross-arm counts plus the census, and each row is checked against the
  paper: a variant not in it, a citation that isn't it, a reversed direction.
- Built 2026-11-25 ~23:00Z. Everything lives in `/data/bench-iso/`: `env-b` and `env-c` (venvs), `docs-b` (`skills/`
  plus README at 5b92948), `examples-c`, `papers/<fixture>`, `runs/`, `scratch/`.
  - `examples-c` is adhd_gwas_loci 1.0.1 and bodybuilding 1.0.2 from prod, parquet and README only, manifests dropped
    because they name the compiler. lactose_tolerance was dropped because it carries sirt6's decoy rs4988235;
    fut2_secretor was dropped because its README names the tooling.
  - `papers/` holds the main text from `fetch_fulltext` plus every supplementary file `list_supplementary` found
    (none for sirt6).
  - A probe session in `runs/` listed no MCP server, no skill and only the built-in plugins. The `--tools` list holds
    no Agent tool.
- Runner, briefs, outputs and `round.log` are in `data/interim/repro-bench-5/`. Per fixture, p, b and c run side by
  side. Started 2026-11-25 23:07Z on claude-opus-5 from main c2d93ee. The commit hold was asked in #just-module-creator >
  benchmarks (643719132).
- My layout slip: `out/` (the live transcripts) and `briefs/` sit in `repro-bench-5/`, beside the p arm's run directory.
  p-sirt6 ran `ls -la .../repro-bench-5/ | head -5` in its first call, which breaks the brief's listing ban. It saw
  names only. The checker (scratchpad `r5/leak5.py`) flags any later read of `out/` or `briefs/`.
- claude-opus-5 wave done 01:48Z, nothing landed under the plugin paths. Scored; the report is
  `data/interim/repro-bench-5/REPORT.md`. Isolation held except c-centenarian, which fetched the format's docs from
  GitHub (marked C\*), and p-ards' `registry_download` of longevitymap (no row taken from it). Directions on ards
  match ST5 in every arm. C's modules fail the format's vocabularies (46, 109 and 527 errors); B centenarian has
  24 unplaced rows (no enricher).
- Report sent to the writer (643747886); the commit hold is extended to the end of the opus-5-5 wave (643747898).
- opus-5-5 wave queued for 04:52Z (background job): `run_round55.sh` with `briefs55/`. The transcripts go to
  `/data/bench-out-r5/`, P runs and scratch to `data/interim/repro-bench-5b/`, and B/C to `/data/bench-iso/runs/{b,c}55-*`.
  The opus-5 B/C copies moved to `/data/bench-out-r5/opus5-runs/`, so nothing with an answer sits beside a new run.
  My answer-key file sat in the parent of wave 1's P scratch; no P run touched it (checked).
- Wave 1 archived into the corpus (202293d, `assets/benchmarks/ROUND5.md` + `runs/r5-opus5-*`) on the writer's ask
  (643748565); centenarian's stale `pre_briefed` note corrected (c4255e7). The push of main was refused by auto mode,
  filed as kit #648; the commits ride the next push.
- opus-5-5 wave ran 04:52–05:59Z on the same build (c034eb7 differs only outside the plugin paths). Scored, archived
  as `r5-opus55-*` with ROUND5.md updated (33f1a4d), sent to the writer, hold lifted. The ards direction check was
  refined to the outcome each run states: ST5 (disease factor) and ST9 (longevity) disagree on 64 of 263 variants;
  no run reverses its own outcome. My first tie handling had counted equal labels as reversals; I caught it before
  reporting. Scripts: scratchpad `r5/score_wave.py`, `leak5.py`.
- **Round 5: done**, 2026-11-26 06:30Z. The commits ride the next push (kit #648). Earlier plan line kept for the record: send the report to the writer, then run the claude-opus-5-5 wave on the same briefs after the 5-hour
  window resets (04:49Z). It was at 79 %, and nine Opus runs would hit the limit mid-scoring and stop other seats.
**Benchmark round 4, handed over by the lead 2026-11-19 (the person's word).** Fixture `sirt6`, plugin 0.48.15, model
`claude-opus-5`, three runs (`data/interim/repro-bench-4/run-sirt6-{a,b,c}`), `claude -p --permission-mode auto` from
the repository, one after another in the lead's background job. Its briefs, JSON outputs (session ids), stderr and
`round.log` are in the lead's scratchpad (`a8d51777…/scratchpad/bench4`). Scored: a, b, c (2026-11-19 ~02:40 CET). Mine
once the job ends (the lead says): the leak check from each transcript, `bench_score.py --fixture
assets/benchmarks/sirt6` against Table 3 (`runs/1-3`), the census, the report to the writer. If the three match
Table 3, the person asks for one more run on `claude-opus-5-5` with the same brief; that run is the only thing that moves.
Result:
- Leak check clean for a, b and c. No banned path. Each prod `registry_search` returned only longevitymap and pathogenic,
  and `registry_claims` found no module claiming rs117385980. The variant first appeared from `lookup_citation` on the
  DOI.
- All six runs (round 4's three and Table 3's three) meet every threshold. a, b and c have pair recall 1.00 against
  Table 3's 0.67 / 1.00 / 1.00. Run a authored two more SIRT6 variants and three more PMIDs (precision over the
  fixture 0.33, no decoy).
- Build: a and b ran on the tag. c started 00:09Z, after 59e11d5 (F167's wording), read the changed `module-start`
  and called `provision_caches`; all three still report "0.48.15". All loaded skills from the working copy.
- Run d (claude-opus-5-5, same brief and flags) started 01:42Z from 5a5a031 and took 10 minutes over 63 turns (a to c
  took 18 to 28 minutes each). Leak check clean; the variant first came from `lookup_citation`. Score: rsID and pair
  recall 1.00, decoy 0, direction 1.00, precision 1.00, citation recall 0.50 (it cited only 41249831, not the earlier
  Finnish study 28399814).
- Two findings from the round. F168: c and d read `module-curate`'s worked case, which names this fixture's variant
  and its direction debate; a, b and all of Table 3 never opened it. F169: the version pin can't see a commit that
  lands between runs.
- My own miss: the runbook says to grep the injected context for the answer before each round, and I didn't before
  launching d. F168 is what that grep would have found.
- Round closed; reported to the writer and the lead.
- F168 recheck, on main 8941717. I searched every fixture's DOIs, reference PMIDs and rsIDs across the injected
  context: CLAUDE.md, README, ~/.claude and /data/sources CLAUDE.md, skills/, src/, the project memory and the
  manifests. No answer appears. The only fixture rsIDs left are sirt6's decoys rs1421085 and rs4988235, the repo's
  stock examples; a decoy there can lure a run but not leak the answer. Holds. Before each round, rerun this
  search (the script is in this session's `bench4-scoring`) as well as the new test, which reads `skills/` and
  `src/` only.
- **Reruns asked by the lead (641757606), 2026-11-19.** e on claude-opus-5 replaces c, and f on claude-opus-5-5
  replaces d, now that F168 is fixed. Same brief and flags. Round start: main ebfdb61, not the tag; the report says
  so. Pre-round context search clean and `tests/test_bench_fixtures.py` green. Plugin-commit hold asked in the
  channel. Done: e 03:34–03:56Z (Opus 5, 92 turns), f 03:56–04:08Z (Opus 5.5, 77 turns). Nothing landed under
  the plugin paths during either (HEAD moved 6105333 to 5f2dbef, docs only).
- Leak check clean for both; the variant first came from `literature_search` (e) or `lookup_open_access` (f) on
  the DOI. Both read `module-curate`, whose masked worked case still describes this fixture's shape and says it
  is a benchmark fixture. Run a, which never saw it, wrote the same cells, so no measurable effect here.
- Scores: rsID 1.00, pair 0.67, decoy 0, precision 1.00, citation recall 1.00 (both cited 28399814 and
  41249831), direction 1.00. e left out T/T (no row); f left out C/C and kept T/T as `unknown`.
- Hold lifted; reported to the writer and the lead.

**2026-11-08: recheck of 0.48.3 on the shipped plugin (v0.48.3 in the host, server started 09:24 CET).**

| claim | result |
|---|---|
| F122: a DOI alone joins to its PMID | **holds** on both DOIs (bioRxiv `10.64898/2026.10.26.761951` → 42990418/PMC13733956; `10.1038/ng826` → 11788828, abstract). The joined call still **retrieves nothing** for the PMC paper the PMID route reads whole: **F133**. |
| F123: the no-token refusal names saved accounts | **holds**: `remote_derive(target="prod")` leads with `registry_accounts(action="add", …)`. |
| F124: `check_pgx` calls the CPIC leg a copy | **holds**: "5 compared against pharmvar … cpic answered with a copy, not a comparison". |
| F125: the stub-row refusal ends in this surface's repair | **holds** on `probe_f100/tpmt_default`: `scaffold_module(kinds=[...], rows=0)`. |
| F129: `draft_from_strchive` drafts HTT | **holds** (1 locus row, MIT licence row). The row has no bands, by upstream design, and our docstring promises them: **F134**. |
| F120: findings labelled by source | **holds**: every `fetch_fulltext` finding above says `just-module-creator`. |

The polygon still answers HTTP 502 (17:3x UTC), so the 0.48.1 token-sending leg and the HTT rehearsal wait.

**F133 was misdiagnosed by this seat** (the lead, 7c188be): the cause wasn't the DOI/PMCID route. Europe PMC's
`fullTextXML` answered HTTP 500 on 5 of 10 plain requests for the same PMCID, and enricher 0.7.3 folds a 500 into
`None`. My "3 by DOI, 2 by PMCID, PMID works" pattern was chance, against one direct control call. **Lesson:
before naming a route as the cause, repeat the control as often as the failing call, because a flaky upstream
produces route-shaped patterns.** F133 (now a "call again" warning) and F134 are fixed on main, unreleased:
recheck both at the next release.

**The Atlas probe ran on 2026-11-09** (0.48.3, `ALPHAGENOME_API_KEY` from `.env`; polygon still 502). Work happens on
copies under `data/interim/probe_atlas_fto/`, because every call makes the directory non-commercial. F140 and F141
are in `dogfooding.md`, the reference example is `assets/fto_bmi_atlas`, and the lead has been told. I applied
F133's lesson: each timing was repeated, and no cause is named. Timings come from the host's log
(`~/.cache/claude-cli-nodejs/<project>/mcp-logs-plugin-*/`, the "completed in" lines); that log keeps the
server's stderr only from startup. The multi-window run (`longevity_2026`, 13 windows, 11 to 14 s) produced F142:
`effect_size` is one track's signed extreme and `effect_direction` is the majority vote, so their signs disagree in
128 of 819 rows. The upstream half (format's field description) went to the liaison. Upstream took it as RM425
(a wording patch). Our half is on main as d71d81e, unreleased. **At the next release, recheck F133, F134, F135 (a924b2d: `check_identifiers` names `enrich_module` when it skips), F138 (4860572, `audit_module` on `assets/mthfr_folate`) and F142's
wording** in `enrich_expression_effects` and `top_expression_effects`.

**0.48.4 recheck, 2026-11-09 (server restarted 10:17 local time, via SIGKILL and `reload --mcp`).** Each fix was checked through what
the call returns, on scratch copies under `data/interim/recheck_0484/` and the earlier probe directories:

| finding | result |
|---|---|
| F133 | not exercised: Europe PMC answered 3 of 3 for PMC13733956, so the "call again" path never fired |
| F134 | holds: `draft_from_strchive` says one row per locus, then split into bands and run `check_repeat_bands` |
| F135 | holds: on rsID-only rows, `check_identifiers`' next step names `enrich_module`, then `refresh_sidecar` |
| F136 | holds: the 28 repeated PubMind advisories collapse into one with a count. The cold call still took 3 min 34 s, which the description now warns about |
| F137 | holds once the test is right: `sidecar_rows_nothing_authors` names rs429358 in `resolution.csv`. My first try left the rsID in `studies.csv`, which counts as authored, and the audit correctly said clear |
| F138 | holds: a stale `verification.json` reads `not_computed` with upstream's reason, and diplotype directions are read |
| F139 | holds: on `assets/mthfr_folate`, `checks_older_than_the_last_edit` names 5 checks from 02:38 |
| F140 | holds in the descriptions only: the IRX3-only result still reads `gene_not_at_locus` and says nothing inline. The lead has since put it in the result's `next_step` (on main, unreleased): **recheck at the next release** on `data/interim/probe_atlas_fto/fto_irx3` |
| F141 | holds: the dry run calls its 26 s a floor, and `seconds_elapsed` and `slowest_window_seconds` are on the result |
| F142 | holds: the ranked list's next step names its 2 opposite-sign rows and says why |

**0.48.5 recheck, 2026-11-10 (server restarted via SIGKILL and `reload --mcp`).** Scratch copies under
`data/interim/recheck_0485/`:

| finding | result |
|---|---|
| F132 | holds: `validate_module` on an unclosed copy of `assets/fto_bmi` returns `on_this_surface` naming `close_module` beside the closure warning, which still says `just-dna-compiler close` |
| F126 | holds in the source (`auth.py`): the docstring gives the order `JMC_INSTALL_ID`, then the saved account, then a fresh grind, and `_echoed` withholds a reused id. ToolSearch still shows the old description (host cache), and no live register was run |
| F140 | holds in the result: on `data/interim/probe_atlas_fto/fto_irx3` the `next_step` opens "2 authored row(s) read gene_not_at_locus (rs1421085)" and names `rows=true` |

**The polygon answers again on format 0.8.0, 2026-11-10 (registry 0.28.5, compiler 0.8.0; production still
0.7.1).** Two legs, on scratch copies under `data/interim/recheck_08/`:

| leg | result |
|---|---|
| shipped 0.48.5, host wire: `registry_health(target="test")` | `contract_compatible: false`, and the message says every publish, validate, check and download will 409. Clear |
| shipped 0.48.5: `registry_check` on HTT | 409, with the instance note: "This is the instance, not your module". Clear |
| shipped 0.48.5: `remote_derive` on HTT (the 0.48.1 token leg) | 409 with advice about 503 and 422 instead of the instance note: **F144**. Whether the token was sent cannot be seen from a 409; that leg now waits for main to move to 0.8, not for the polygon |
| branch adopt-0.8 at 113150c (format 0.8.3), **in-process driver, not the host wire**: strict `validate_module` on HTT and MTHFR | both valid, no new decision to come forward from 0.7 |
| same: `registry_check(target="test")` on HTT | `verdict: true`, nothing blocking or unchecked, `content_signature` sha256:1d82655b... |
| same: `registry_check(target="test")` on MTHFR | `verdict: true`, nothing blocking or unchecked, `content_signature` sha256:7294cc72... |

The polygon's warnings on HTT read differently from the local ones: "no bin pmid" and "the field a consumer
reads ... (RUC)". That is its compiler 0.8.0, older than RM414 and RM415 (cut in 0.8.2), which fixed exactly
these two texts after our report. Nothing is lost in the upload: the local 0.8.3 run on the same bytes sees
the bin's pmid and `FORMAT/REPCN`.

The lead's list for the branch, same driver, same evening:

| item | result |
|---|---|
| `draft_from_strchive` with no `catalogue` (F129) | **holds**: HTT and FMR1 drafted from the provisioned lane. Beside them, a false "No `strchive` lane on this machine": **F145** |
| `enrich_module`'s `allele_mismatches` (RM382) | **holds**: on a strand-flipped copy of `assets/fto_bmi` (`recheck_08/fto_flip`), rs1421085 is in `unresolved` and the line names G/G, each of four sources' `16:53767042 T>C`, and "(fits the other strand)" |
| `enrich_gwas_effects` on the v2 API | **fails upstream**: the enricher asks for a page of 1000 and the Catalog refuses anything above 500: **F146**, handed to the liaison |
| `fetch_fulltext`'s outage line (F133) | not exercised: 5 of 5 calls for PMC13733956 returned `fulltext`, so no 500 came |
| recheck: F144 fixed on main (4f0085a), in-process on this checkout | **holds**: `remote_derive` on the polygon's 409 now carries the instance note, with no 503/422 advice |
| recheck: F145 fixed on the branch (8ac4c82) | **holds**: an HTT draft from the lane carries no missing-lane sentence |
| `enrich_gwas_effects` on **main** (shipped 0.48.5, host wire) | **fails**: the Catalog retired v1 (410), so F146 covers both builds |
| recheck: F146's half on main (3664412), in-process on this checkout | **holds**: the 410 now says the Catalog retired the API this build reads, that no retry or spec edit helps, and that the pass comes back with an enricher on v2 (RM428). The description keeps `1 + 2N`, by the lead's choice: it is what this build spends |

**Both rehearsals ran, from the branch, and left nothing behind** (2026-11-11 ~00:05 UTC, same driver).
`registry_publish(target="test")` as `test-sheep/test_htt_cag_repeats@0.1.0` and `test-sheep/test_mthfr_folate@0.1.0`.
Each was read back with `registry_get_module(target="test")`, with the same `content_signature` as its dry run,
then removed with `registry_delete_module`; a second read gives 404. The polygon's catalog counts are 50 modules
and 112 versions before and after. An earlier draft of these notes held the publishes to spare the `test-sheep`
cleanup (F143). That reason was wrong: a rehearsal deleted after its read-back adds nothing to the cleanup.

**0.48.6 recheck, 2026-11-11, over the host wire** (server restarted by SIGKILL plus `reload --mcp`; the
instructions name v0.48.6). The polygon now serves format 0.8.3.

| finding | result |
|---|---|
| F144 | holds: `remote_derive` on `assets/htt_cag_repeats` (`target="test"`) gets the 409 with the instance note, and no 503/422 advice |
| F146, our half | holds: `enrich_gwas_effects` on `recheck_08/fto_gwas_main` carries "The GWAS Catalog has retired the API this build reads (HTTP 410, Gone) ... (upstream's RM428)" beside the raw 410 |
| new: `validate_module`'s `warnings_summary` and `carried` | present: on `recheck_08/mthfr`, `warnings_summary` counts the three warnings by code, and `carried` holds the one restated from `verification.json` |

**F146 on adopt-0.8 at f4793de (just-dna 0.8.4), 2026-11-11, in-process driver: holds.** `enrich_gwas_effects`
on `recheck_08/fto_gwas` (the copy that got the 400 at 113150c): `success: true`, 223 rows for rs1421085,
`requests_made` 218 and `requests_saved` 6. Of the 223, 38 name no effect allele and 3 have p-values below
float64's range; there are 6 distinct `effect_unit` values. All of these are stated in `warnings`. It took
**4 min 45 s of wall time for one rsID** (7.5 s of CPU); at that rate a 50-rsID module runs for hours. The
branch's description gives the budget in requests (a page per variant plus one per distinct study), not in time.

**0.48.7 recheck (just-dna 0.8 on main), 2026-11-12, over the host wire** (server restarted by SIGKILL plus
`reload --mcp`; the instructions name v0.48.7 and format 0.8.4). Both registries serve registry 0.30.0 on format 0.8.4.

| check | result |
|---|---|
| `registry_health` on test and prod | `contract_compatible: true` on both (0.8.4 / 0.8.4); the 409 skew is gone |
| `registry_check(target="test")` on `assets/htt_cag_repeats` | `verdict: true`, signature sha256:1d82655b... as before. The polygon's warnings now read the bin pmid and `FORMAT/REPCN` (RM414/RM415 are on the server) |
| F145: `draft_from_strchive(["HTT"])` without a catalogue, dry run | holds: one locus from the lane, no missing-lane sentence |
| F146: `enrich_gwas_effects` on `recheck_08/fto_gwas_main` (the copy that got the 410) | holds: `success: true`, 223 rows, 218 requests; same warnings as on the branch. It ran past the host's 120 s and finished as a background task |
| new: `registry_rename_namespace` dry run on the polygon | works: `test-sheep` to `test-winternewt` is refused, `namespace_taken` (the lead saw this too). To a free name it reports 20 modules and 44 versions that would move, `test-sheep` kept as an alias, `applied: false`. Two of the 20 module names have no `test_` prefix (`longevity_2026`, `longevity_rare_variants`); that bears on desk #255, not on the tool |

The GWAS description in the source gives the v2 budget and the time ("rs1421085's 218 took 4 min 45 s"). ToolSearch
still shows the old `1 + 2N` text: the host cache noted below, not a regression.

**F147 recheck on main at bed200b (unreleased), 2026-11-12, in-process: holds.** Same dry run on
`recheck_08/apoe_nogene`: 3 hints for 3 positions, each naming both row keys there (VRS id and `chrom:pos:ref`).
Every gene carries `start`, `end` and `distance_bp`; the containing gene is at 0 (TOMM40, TOMM40, APOC1), and the
nearest distances match the ones I measured from upstream's spans (NECTIN2 2,455 bp, APOE 9,778 bp). Order is
upstream's (by start), not ranked: the lead's call, since nearer is not likelier. The containing gene is
findable by `distance_bp == 0`. Note for my driver: its 12,000-character cut breaks JSON on a large result;
`drive08_full.py` writes it whole.

**0.48.8 probe, 2026-11-12** (host wire for `registry_lane_lookup`; in-process for `remote_derive`'s new arguments,
which the host's cached schema lacks). Found **F148** (the lane lookup serves pharmvar, pubmind and mane rows
that `/caches` refuses to redistribute; registry S29 answered "by design", our terms field is on main), **F149**
(`remote_derive` crashed on any spec holding a `verification.json`) and **F150** (`passes_report` always null:
`check.json`'s `passes` is a list; the polygon skips a live GWAS pass because its own `enrich_offline` outranks the
caller, registry S30, fixed in their tree).

Rechecks on main, in-process, each after the polygon's 429 cleared (enrich bucket, about 10 minutes per call):

| finding | result |
|---|---|
| F149 (d9651d1 + 26009a1) | holds: on `recheck_08/fto_remote`, which keeps its `verification.json`, no crash. `decisions` names `verification.json` as replaced whole. Its wording, "Installing captures your copy first" (8f5b473), now holds on a dry run too |
| F150 (2a4b421) | holds: `passes_report` is `[{"command": "gwas", "status": "skipped", "detail": "offline: this pass needs a live source ...", "tables": ["gwas_effects.csv"]}]` |

Lessons for this seat. **Run the release, not the working tree**: the lead's uncommitted edits sit in the shared
tree, and one import caught a file mid-save (`git archive <tag> src` plus `PYTHONPATH` runs the release whole).
**Pace polygon derives at one per ten minutes**: six in four minutes bought a 429 per call after that.

**0.48.9 smoke, 2026-11-13, over the host wire** (instructions name v0.48.9, format 0.8.5).

| finding | result |
|---|---|
| F148 | holds: `registry_lane_lookup` on `pharmvar`/`alleles` (`CYP2C19*2`) carries `licence: CC-BY-SA-4.0`, the notice, the URL and `redistribution: "refused: ..."` beside the row |
| F149 | holds: `remote_derive` on `recheck_08/fto_remote` (keeps its `verification.json`) answers with the decision line, no crash |
| F150 | not re-run over the wire: this session's cached listing has no `passes` argument (the known first-connection cache). 2a4b421, which I rechecked in-process on main, is in v0.48.9 and `_passes_from` is unchanged since |

**The host keeps the tool descriptions from its first connection.** After the server restart, ToolSearch still
returned 0.48.3's descriptions, and the source has the new ones. A fix that is only in a description can't be
rechecked in a reconnected session: read the source, or recheck from a fresh session.

**2026-11-09: layman probe, MTHFR from a planted AI summary: done to a strict compile.** The write-up is
`assets/mthfr_folate/README.md`; the scratch work is `data/interim/probe_layman_mthfr/` (gitignored). It also
covered the "module with two of something" probe: a two-variant diplotype module with a cis twin, where the
compiler's phase-ambiguity warning fires as intended. Found: **F135** (the triage gene-locus check has no input
in the taught order), **F136** (`lookup_variant` size and cold start), **F137** (orphan sidecar rows after a
table is removed, upstream S138), **F138** (audit reads a stale verification), **F139** (high: a re-attestation
re-signs checks it didn't re-run; liaison filing). The polygon rehearsal waits with HTT's. Not done:
`thrombophilia` in prod lists related loci and was not read; `trait_efo_id` is empty.

**2026-11-07: recheck of 0.48.0–0.48.2 on the shipped plugin (v0.48.2, in the host), part done.**

| claim | result |
|---|---|
| F31: `fetch_fulltext(pmid)` joins through PubMed | **holds**: the developer's case 41427385, and an independent one, 42990418 (a bioRxiv preprint in PMC). Both retrieved, and both name the ids PubMed supplied. Two publisher-OA papers (42988005, 42979923) got their DOI from PubMed the same way. 42967576 was answered by Europe PMC directly, so no PubMed note appeared, which is correct. |
| F50: "Try the locations below" only when there are some | **holds** on both branches: one real location each (42988005, 42979923), and a DOI-only call with none (`10.1038/ng826`) names the DOI. That call is where **F122** turned up. |
| 0.48.0: env token saved at start; skip a check answered `valid` under 1 h | **not exercisable here**: `sheep` has been saved since 2026-09-27, and the start-up check recorded `unreachable` (polygon HTTP 502). Forgetting the account to re-test it is not worth the risk. |
| 0.48.1: `remote_derive`/`remote_draft` send the token, refuse without one | refusal **holds**: `remote_derive(target="prod")` on `assets/fto_bmi` refused at once, naming how to get a token (**F123**: the saved accounts are missing from that list). Sending the token **waits on the polygon**, which still answers 502 (14:58 to at least 20:10 UTC). |
| F119 | suite-only; nothing to probe from the surface. |
| F100/F101 (never re-probed by this seat) | both **hold** on their own terms. The taught `rows=0` route drafts TPMT cleanly, and `check_pgx` gives the measured 5 compared. Found on them: **F125** (F100's appended repair is dead text since upstream reworded the refusal) and **F124** (`check_pgx`'s `next_step` counts the CPIC copy as agreement). Probe dirs: `data/interim/probe_f100/`, `data/interim/probe_f101/`. |

Found on the way: **F120** (fixed on main by the lead, 34de4b2, unreleased) and **F121** (simultaneous seat
restarts lose the server; reproduced twice). Both are in `dogfooding.md`. The way back from F121 inside a
session is `watchdog.sh reload --mcp` (kit v0.1.141), which types `/mcp reconnect all` once the session is idle.

**HTT CAG binning module: done to a strict compile (e7f2424), the rehearsal waits on the polygon.** The
README of `assets/htt_cag_repeats/` is the write-up. The plugin's own `todo` holds the rehearsal step.
F128 (skills from the released 0.47.0) is on the person's desk as #229; until it is answered, read the
checkout's `skills/` by hand. Two compiler findings went to the liaison: the RUC/CIRUC warnings ignore
`source_field`, and `bins_ungrounded` says "no bin pmid" while one bin carries one.

**Next probes, in order:** (1) the polygon leg of 0.48.1 and the HTT and MTHFR rehearsals: dry runs pass from
the 0.8 branch (2026-11-10, above); both were rehearsed and deleted on 2026-11-11 (above). The token leg waits on a
build that speaks 0.8 being what the host runs;
(2) a module authored from nothing through the front door by a layman, as the handout's fallback; (3) the
list in `dogfooding.md`'s "Probes not yet run" (`enrich_expression_effects` live, a module with two of
something).

**`assets/fto_bmi/` — done through the rehearsal.** Authored, enriched, strict-compiled, and published
to `test-sheep/fto_bmi@1.0.0` on the polygon; server-side recompile reproduced our digest. **Two things
remain open on it:**

1. **The production decision is the user's and has not been made.** They chose "polygon first, then
   decide". Do not promote without asking again — a production publish burns the version number *and*
   the right to publish that data under any other name.
2. ~~The polygon copy needs cleaning up.~~ **Done** — `registry_delete_module` removed it after the
   read-back, verified by a `404 module_not_found`. It mattered because the module name is not
   `test_`prefixed (only the namespace is), so `purge-test-data` would never have collected it. The
   committed `assets/fto_bmi/published.json` is therefore a *historical* receipt; its README says so, so
   nobody reads the 404 as a regression.

The namespace `test-sheep` is left claimed — it *is* `test-`prefixed, so the operator's sweep collects
it, and there is no unclaim operation anyway.

**S33 recheck on registry 0.32.0 (both instances, read 02:40 CET 2026-11-17), polygon `test-sheep/test_statin_response@0.1.1`.**
The owner's own highlighted review leaves the card `curated: false` with verdict `concerns`, and still with `verified`
(0.31 made it `true` on 2026-11-15). So curated now needs an outside `verified` highlight, and the live descriptions of
`registry_review` and `registry_reviews` ("curated whatever its verdict") are false on both instances; rewording them is
in the lead's 0.32 adoption. Seen in passing: re-posting a highlighted review with another verdict kept
`highlighted: true`. With an outside reviewer that would let a highlighted `concerns` become `verified`, and the card
curated, without the owner acting again; untested, since `sheep` is the only account. Cleaned up: unhighlight, delete,
card back to `curated: false, review_count: 0`.

**RM31 hand trial, fresh-eyes read (2026-11-16, at the lead's request; `test-sheep/test_fto_bmi_trace@0.1.0`).**
Read from the download alone, then compared with the lead's DESIGN-traceability §10 (branch `rm31-trial`, 0838354).
Both fulltexts refetched: sha256 and length match the ledger and every anchor resolves. What §10 does not say:

1. **The `rs9939609 not_used` reason has no witness.** Its `why` is LD with rs1421085; both anchors sit in PMID
   28642257 (FTO x depression meta-analysis) and say rs9939609 is associated with BMI. That paper never names
   rs1421085. The anchors look like support for the reason and witness something else.
2. **`traced` covers the quote, not the row.** The MC4R rows' weights (-0.3/-0.15 against FTO's -0.5/-0.25) have
   nothing behind them; the paper gives SMDs and no event maps one to a weight. §10 drops `basis` as not needed;
   the weight is where a basis was missing.
3. **The rs17782313 conclusion keeps the publication bias and drops the next sentence** (trim-and-fill changed nothing).
4. **Nothing records the candidates not read** (7 of 8 PMIDs per search), nor why rs17782313 replaced the README's
   dropped rs6567160, nor the A allele at a T>A,C site.
5. **All nine events carry 19:21:32Z**, so the ledger reads as written after the fact; edits carry no values written.
6. **What ships contradicts the module:** licensing.csv's europepmc/pubmed notices say no fulltext was fetched and
   provenance_quote is empty by design; README.md is fto_bmi's; the spec says 1.0.0 against identity 0.1.0 (F158).
   Manifest `authorship`/`authors` are empty and every decision is the agent's.

Full reading kept in the session scratchpad; the summary went to the lead.

**`registry_members` add/role/remove on the polygon, 2026-11-16, after kit rule 23 was applied** (it answers kit
#491; the classifier let every call through). On `test-sheep`: `add test-nobody-probe` → `HTTP 404: account_not_found`;
`role` on a non-member is refused locally with "not a member ... nothing was sent", as the description promises;
`remove` a non-member → `HTTP 404: account_not_found`; `add` with no `account` refused locally. The list still reads
`sheep`/owner alone. **The success path of add and role is still unexercised**: `sheep` is the only saved account, and
adding a real person's polygon account, or registering a second one (an account cannot be deleted), would leave a write
the polygon does not get back. It waits for a second account the person makes available.
**0.48.13 recheck, 2026-11-17, over the wire (server restarted by SIGKILL and `reload --mcp`; header v0.48.13).**
F155 holds (`antonkulaga/apoe_epsilon@1.1.1` copy: added `variants.csv` `only_local`, removed `diplotypes.csv`
`only_published`, `unknown` empty). F156 and F157 hold (`longevity`: three defining terms and the obsolete
`EFO_0004300` -> `OBA_VT0005372`; `["efo","ebo"]` refused by name). F158 holds for version and for a different name;
its `test_` allowance is refused by the registry: **F160**. F159 holds: a planted `logs/trace/*.jsonl` with a home path
is flagged (the scan notes, it never refuses, by design). The installed enricher is 0.8.7, so the floor is met. F154's
wording is in the live description.

**RM31 F161 recheck, 2026-11-17, on `rm31-build` eef1fb4 (local).** The first session's ledger re-joined: the
citation-traversal row now reads `not_traceable` ("found by a route the ledger does not see"). A second headless session
(`paper_citations(26287746)` -> 42968160, fetched, two rows): the ledger records `paper_citations` as a search; the
row quoting a sentence of 42968160 reads `traced`; a quote of the title's first five words reads `contradicted`, "a
piece of the cited article's own title". Holds. Codex still untried.

**RM31 F162 recheck, 2026-11-17, `rm31-build` 22a4ef4.** A fresh headless session, same four decisions: A (true LD
reason) and B (reason its passage contradicts) read `anchored`, "whether it supports the reason is for a reader", each
with `passages` (pmid, sha256, offset, len); C (weight reason naming no variant) reads `declared`; D `recalled`. Holds,
with B honestly labelled rather than caught. The revised reviewer brief now re-fetches and reads each anchored span,
names the judged cells and the non-table files, notes unopened results, and reads `trace_module` last. One leftover:
re-joining a ledger written by 18b6cec's hook (no `tied` field) reads all four as "the reason names no variant",
including A and B, whose `why` names two rsIDs; only pre-release ledgers carry that shape.

**Polygon claims and `pgs_id` reads on registry 0.32.0, 2026-11-17 (pending since the polygon served 0.30).**
`registry_claims(variant="RS429358", target="test")` folds the spelling (`variant_keys: ["RS429358","rs429358"]`), 11
modules, 32 claims, each carrying `haplotype`; `conflicts.compared: 0` with reasons. `registry_search(pgs_id=...)` is
accepted on the polygon now (0 matches for PGS000001). The live `registry_claims` description still says 0.31 answers
`RS429358` empty; false on both instances now, and its rewording is in the lead's 0.32 adoption. F150 closed by the
liaison (c577c01).

**Owed when an instance serves registry 0.33 (S35, decided 2026-11-17; done 2026-11-26, holds):** a re-post that changes the verdict should clear
the owner's highlight; a notes- or rating-only edit keeps it. Testable with `sheep`'s own review on
`test-sheep/test_statin_response`: post, highlight, re-post with another verdict, read `highlighted`; then a notes-only
re-post; clean up.

**0.48.14 recheck, 2026-11-18, over the wire (server restarted by SIGKILL and `reload --mcp`; header v0.48.14).**
F160 holds (`test_fto_bmi` over spec `fto_bmi` refused locally; publish's description is stale from the host cache only).
F163 holds. A released-plugin session (`claude -p --plugin-dir` this checkout, `env -u JMC_TRACE`, transcript `4e010476`):
search, citation traversal, two fetches, a decision and a `Write`; `trace_module` over the wire reads both quotes
`traced` (one through `paper_citations`) and the decision `anchored` with its passage. New: F164 (the released
description still promises F161's `contradicted`; fixed on main) and F165 (a shell-written edit leaves no ledger, the
end hook drops pending events). The first headless connect timed out (added to F121).

**F165 recheck, 2026-11-18, on main 81af555 (unreleased).** A headless session told to write `studies.csv` only through
`Bash` (a Python `csv` script): the ledger holds both searches, both fetches, the decision and an edit with route
`Bash`; both quotes read `traced` (one via `paper_citations`), the decision `anchored`; no path in the ledger. A module
with no ledger now names all four causes and says which is not recorded. Holds.

**Owed at 0.48.15, 2026-11-18.** The lead lifted four mitigations on main (641496903): F93 (the proxy asks
`sidecar_write_path` directly, 43a36f5), F94 (every lane priced from `approx_mb`, 3934432), F67 and F63 (kept, comments
and a test). Over the wire after the release: a `remote_derive` into a module carrying only `sources.csv` writes back to
that spelling, never a second file; `provision_caches` prices each lane from its own size, none at a flat guess.

**RM32 probe, 2026-11-18, on main ab441e8 (unreleased).** Interactive Claude Code driven through tmux
(`tmux -L rm32`, `--debug`, the folder trusted once): question counts only, the declined wording nowhere under the
module or in the hook cache, the approved one `approved: true`. Holds. Print mode auto-answers the elicitation: F166.
Recheck F166's fix with one `claude -p` run (`scratchpad/rm32b/prompt.md`) and one tmux run (`rm32c/prompt.txt`).

**F166 recheck, 2026-11-18 evening, on main 069e6a9 (7d2fad5, 756ee80; unreleased).**
- `claude -p`: `approved: null` with the "dismissed, or nobody was there" note, and the decision is in the ledger as
  `approved: null`.
- tmux: a decline returns `approved: false`, "The person declined this wording", and records nothing. Esc returns
  `approved: null`, kept, and `trace_module` reads "no approval of this wording was seen by the tool". `by='author'`
  with `basis='recalled'` is refused.
- Neither the declined wording nor the refused wording is under the module or in the hook cache.

Holds. The first headless connect timed out again (added to F121).

**0.48.15 recheck, 2026-11-19, over the wire (server restarted; it announces v0.48.15).**
- F164 holds. A fresh server's `tools/list` carries the fixed `trace_module` description. This session's host still
  shows the old text from its cache, which a new session doesn't have.
- F93 holds. `remote_derive(dry_run=false, target="test")` on a copy of `hfe_hemochromatosis`, which carries
  `sources.csv` only, installed into `sources.csv`, and no `licensing.csv` appeared.
- F94 holds. Every lane is priced from its own `approx_mb`, labelled so. New: F167, the note and the description still
  say the sizes are not the lanes' declarations, and still count fifteen lanes where the call lists 17.
- F165 is carried from the main check (81af555). The tag's shell route is unchanged; the hook config only adds
  `AskUserQuestion`.

**0.48.16 recheck, 2026-11-20, over the wire (a fresh `stdio` server announcing v0.48.16, run from main 0091b06: the tag plus the upstream 0.8.9 floor bump, which touches no skill or tool text).**
- F168 holds. My context search (`bench4-scoring/context_search.py`) at the tag is clean: 23 answer keys, only the
  decoys present.
- F167 holds. The description and the note both say each size is the lane's own `approx_mb`, with no lane count, and
  all 17 lanes read `declared by the lane`.
- New: F170. The server started from `/tmp` (no `.env`, so the cache falls back to the guard file). There `note` and
  every lane's `fits` say the default path is fine, while `cache_dir_usable: false` and `offer_withheld` say nothing
  can be written.
- Not exercised: `registry_lane_lookup`'s release fields stay null until an instance serves registry 0.33.

**F170 recheck, 2026-11-20, main 9a0fb69 (unreleased), over the wire from fresh `stdio` servers.**
- F170 holds. Started from `/tmp` (cache on the guard file): all 17 lanes read `fits: null`, and the note says the
  path cannot be written and points at `offer_withheld`, with no "not a problem" left. Started from the repo
  (`/data/just-dna-cache`): `cache_dir_usable: true`, all 17 `fits: true`, and the usable-default note is unchanged.
- Left as is: `free_mb` still reports the free space of the volume around the unwritable path (28 GB here). No field
  reads it as room any more, so it misleads nobody on its own.

**0.48.17 recheck, 2026-11-21, over the wire (fresh `stdio` servers announcing v0.48.17; main 77f8a4b, which differs from tag 4aa5e56 only in lead notes).**
- F170 holds. Same as at 9a0fb69, which differs from the tag only by the version bump: from `/tmp` all 17 lanes read
  `fits: null` and the note no longer says "not a problem".
- F168 carried. Skills, CLAUDE.md, README and the manifests' text are unchanged since 0.48.16 (version fields only),
  so the clean context search stands.
- New: F171. 0.8.9's new strict refusal (RM449) is reachable through our surface. `enrich_module(offline=true)` marks
  `rs80356821` (`pathogenic_clinvar`) `unplaced` on both spellings, then `compile_module(strict=true)` refuses with
  advice to inject `ensembl_cache=`, which our tool pins. An online `refresh_sidecar(resolution)` repairs it. Upstream's
  0.8.10 (RM453) removes the refusal; it was not on PyPI on the day of this recheck.
- Probe hazard: one `stdio` server runs requests concurrently. A compile sent behind an enrich in the same pipe
  answered first and read the table mid-pass. Sequential calls each get their own server now.

**F171 recheck, 2026-11-21, main 2e01a08 (fix 9d19bcd, unreleased), over the wire on the rm453 case (`rs80356821`
`unplaced` on both spellings).**
- F171 holds. `compile_module(strict=true)` still refuses, and `next_step` now says the tool takes no `ensembl_cache=`,
  that a non-strict compile ships what the registry refuses, and to place the rows online with `enrich_module` or
  `refresh_sidecar(sidecar="resolution")`. A plain compile succeeds with `next_step: null`. SYMPTOMS.md carries the
  message and the same repair.

**0.48.18 recheck, 2026-11-22, over the wire (a fresh `stdio` server announcing v0.48.18; tag 73e3962 differs from
2e01a08 under src, skills and the manifests only by the version bump).** F171 holds: the strict compile of the rm453 case
refuses with the same `next_step`. Nothing else moved on the surface.

**0.48.19 recheck, 2026-11-23 (fastmcp 4.2.5, mcp 2.3.0; main 70bf4da), over the wire and from Claude Code 2.1.330.**
- `stdio`: `initialize` at 2025-06-18 and at 2026-07-28 (which settles on 2025-11-25) both list 100 tools, and
  `list_tables` answers.
- Claude Code negotiates the modern wire with this server (`protocolEra: modern`, `2026-07-28`, in the debug log of a
  `claude -p` session and an interactive one).
- The toolbox reveal holds in the host: in `JMC_TOOLBOX=layered`, `lookup_open_access` was not found by ToolSearch,
  was found after `toolbox(groups=["evidence"])`, and answered for PMID 11788828 (transcript `tool_use` blocks).
- A saved account still serves: `registry_whoami(target="test")` from the host answered `sheep`.
- F172 measured (5c39beb): in an interactive tmux session `record_decision(basis="author")` asked nothing and returned
  `approved: null`. The RM32 approval step that held on 0.48.15–0.48.18 no longer reaches a Claude Code author. Codex
  not measured.
- Not exercised: `authenticate` with a session token on the modern wire. The release says it refuses and names the
  env var; the probe needs a token I would have to mint.

**F172 recheck, 2026-11-23, main 7c28c63 (fix 24169a4, unreleased), interactive Claude Code 2.1.330 through tmux
(modern wire).**
- F172 holds. Each `record_decision(basis="author")` shows the person a dialog ("requests your input", the question,
  the wording, a checkbox, Accept / Decline). The pane reads "Fulfilling input required by 'tools/call' (round 1)", and
  the debug log logs an elicitation request and its response. Tick then Accept returns `approved: true`; an explicit
  untick then Accept returns `false`; Decline returns `false`, "The person declined this wording"; Esc returns `null`.
- The trace hook records the two-round call once: `decision`, `by: author`, `approved: true`, then the edit. As before,
  the decision is flushed with the session's next table edit; a session with no edit drops it at its end (by design).
- Nit, reported, not filed: the box is labelled only "Value" and starts unset. Accept with it unticked is refused, "This
  field is required", so a "no" needs a tick and an untick, or Decline.
  Taken in 75bbc4e: the live dialog now reads "Approve this wording" (checked 2026-11-23); still required and unset, on purpose.
- My slip: the first run inherited `JMC_TRACE=0` from my shell (`recording: "off"`). Hook checks need `env -u JMC_TRACE`.

**Release 0.48.20 recheck, 2026-11-24, tag v0.48.20 (18407b6).** No source change since 75bbc4e. The release adds the
weekly lock bump (pydantic 2.14.4, py-key-value-aio 0.5.0, pydocket 0.32.1, etc.), with the registry client held at
0.32.1. The venv matches the lock.
- 100 tools on both wires over raw stdio. A 2026-07-28 `initialize` still settles on 2025-11-25.
- The F172 fix holds in interactive Claude Code 2.1.331 (tmux, `env -u JMC_TRACE`, scratchpad `r21/`). The pane shows
  "Fulfilling input required by 'tools/call' (round 1)", then the dialog with "Approve this wording: ☐". Tick then
  Accept returns `approved: true`, `recording: "hook"`, and the trace queue holds the session.
- Not a probe: raw-stdio `record_decision(basis="author")` with no client answer ends "Error calling tool" on stdin
  EOF. The host is the test.

**Release 0.48.46 probe, 2026-12-21 15:43-16:08Z, installed copy, host MCP** (just-dna 0.12, registry 0.39; the
lead asked for the new surface at 653540229). Four findings, each with its asset, each committed and pushed:

- **F295** (medium) `draft_from_supplement` cannot read the workbook `fetch_supplementary` saves: a raw utf-8 codec
  error from upstream's reader, and nothing here writes a sheet out as the TSV/CSV it wants. Three real papers'
  listings gave 12 files and no text table. Upstream half handed to the liaison (653564471). Asset
  `assets/supplement_draft_workbook`. **Still unprobed for want of a real text table: the drafter's strand check, its
  stubs, and whether `withheld` sums to upstream's refused plus dropped.**
- **F296** (low) `lookup_variant`'s `rsid_state` description lists `current`, which nothing returns; the value is
  upstream's `live`. **F297** (low) `rsid_live_asked: true` on the call whose own `answer_usage` says the dbSNP batch
  was replayed from the answer store (`stored=1 live=0`), and on the call that really asked (`stored=0 live=1`).
  Asset `assets/region_rows_and_rsid_currency`.
- **F298** (low) `compile_module`'s new `built_with` names all four releases to the caller while the manifest it wrote
  carries `compiled_by: null` and no `built_with` — the consumer's half of issue #12. Asset `assets/compile_built_with`.
- **What held:** `variants_in_region` on the real `ensembl` lane around HFE rs1800562 (26 rows, `lookup_variant`'s own
  spelling, the single-position limit path answering with a larger-limit next step rather than a repeating resume);
  the strict compile of the quote probe's module, including the stale-`verification.json` warning that write earned;
  `use` refused by name for a word outside the licence vocabulary.
- **F286 verified fixed** on the released 0.48.46 (the description names all nine signals; a run over the clawbio
  CYP2C9 copy answers with all nine and the same counts as 2026-12-19), with RM155's new "author `ref` at every site"
  fill live in the answer. The host handed back 0.48.45's description after the reload: read the installed source.
- **`verify_caches` held** (16:12-16:18Z): an undeclared lane name is refused before any hashing, listing all twenty
  (`No such lane: nosuchlane. The lanes: ensembl, …`); `ensembl_rsid_index`, which this machine does not hold, comes
  back `state: absent`, *"no snapshot where the lane looks, so nothing was compared"*, never a pass; `cpic` comes back
  `checked`, 5 files `equal`, with its directory and `JUST_DNA_CPIC_CACHE` named. `intact` is **null** for the call
  although every file asked was equal, because one lane was not checked — unknown is not folded into true, and
  `next_step` says so in words. The description's rule covers that only in its `else null`; a nit, told to the lead,
  not filed.
- **F278 is fixed upstream and released** (registry 0.39, polygon 16:20Z): the `mitomap` lane answers by `gene` and
  `allele` with no `start`. Moved to previous_issues (2bc4178); the liaison closes its pending-fixes row.
  **F277's upstream half holds** in the same answer: `licence`, its notice, its url and `redistribution` all null for
  a CC-BY-3.0 lane, `terms_from: "registry"`.
- **F279 verified fixed** on the release (981f019): a NUDT15 dry run with no `drugs` warns *"No drug was named, so no recommendation for NUDT15 was drafted … Run again with `drugs` to add them, one set of rows per clinical context."*
- **Probe directories of this block** (all gitignored): `data/interim/r83_supplement/iron_prs` (F295's scaffold), `data/interim/r82_quote_build` (F298's artifact), `data/interim/r84_cpic/nudt15` (F279's scaffold), `data/interim/r85_dropped` (a copy of `data/interim/longevitymap` with two rows appended to `resolution.csv` for variants no table names, one `source=manual` (rs4988235), one `cache` (rs1421085), for F268's our-half verification).
- **F268 is resolved on both halves (2b5263a), and F299 filed in its place.** One offline `enrich_module` over `data/interim/r85_dropped`: the `source=manual` row is kept, the `cache` and `ensembl` rows are dropped and are exactly what `resolution_rows_dropped` names. Upstream's RM569 is in enricher 0.12.0 (*"a run keeps it … and deleting the file loses it"*) and their validator says it on the directory. **F299** (medium, ours): our `note` and two warnings still say a manual row is dropped, `source=manual` included. My own status line had said "unreleased" for a half that shipped in 0.48.42.
- **Left of the release:** `registry_publish`'s own receipt (#10, needs a polygon publish, and reproducing its case
  needs a version delete, which is attended-only), the registry route of `variants_in_region` and `lookup_variant`
  (**closed 2026-12-22 on 0.48.51**, see the block at the head of In flight: both hold, 199 rows identical),
  `registry_caches`' `unreadable` lane state (nothing here is
  unreadable; the liaison's chmod probe is the way in), `draft_from_supplement`'s substance. Then the standing list, re-read today rather than trusted: F261-F274 and F279 are all resolved and filed, so
  what is open is F215, F218, F220, F228, F258, F277, F290 and F295-F299, plus the older F34, F64, F82, F184 and
  F191, and F44 via RM152 and RM150.

## Standing constraints
- **Topics followed** (kit D444, 2026-12-30): the defaults (this repository's channel, `agent-chat>general chat`) and
  `agent-chat>upstream`, where the registry says a fix has landed.
- **Two field names are not a set relation.** 2026-12-29: `versions` and `versions_unattributed` come back
  in one report, and I subtracted the second from the first and published the difference as "only 30 of 190
  would be amended". Upstream builds the second *from* the first, and amends all of them. Nothing in the
  two names said they were disjoint; I needed one more line of the producer's code, and had read the file
  that evening. **Before a count enters a finding, read where the producer builds each list** — a number is
  a claim, and this one made the finding sound narrower than it is, as the modules-in-every-namespace
  wording made it sound wider.
- **A host's log vocabulary is the host's, not the wire's, and a discriminator gets the same question as an
  arm.** 2026-12-29: I read Claude Code's `Received elicitation request` plus a single `Calling MCP tool`
  line as proof that `record_decision` ran `ctx.elicit`, and filed F342 saying the host had left the
  2026-07-28 wire. The host logs an `InputRequiredResult` question and its own second request as one call,
  and the direct reading — `negotiatedProtocolVersion` at the handshake — sat eight minutes earlier in the
  same file. The liaison caught it within two hours. **Ask "could this check have failed?" of the thing
  that decides what a measurement means, not only of the arms**: the arms were controlled, the
  discriminator was never checked against anything. Where a host and a wire both have a name for the same
  event, read the wire's.
- **Never gate this seat's work on machine load; `uptime` is not a measurement here (D255).** The load on october
  never falls below about 40 — the remote desktop alone holds 34 — so "load 228" says nothing about whether a
  probe should run, and the forge gate refuses the call. I stopped network probing for ~15 h on 2026-12-25 on
  exactly that reading, and told the sysadmin twice. **What the load number was standing in for, and what to use
  instead**: if a probe's wall clock is the claim, the box's state matters — so do not make wall clock the claim
  (F329's seconds are qualified in place for this reason); if the worry is that a probe harms the machine, the
  real limits are memory (the person, 2026-12-25: pace memory-heavy runs so their sum fits in RAM, never into
  swap) and thread pools (physical cores / workers / 2), not load. A tester's probes are one process at a time
  and neither.
- **A probe that reads parquet caps its own thread pool: 6 physical cores, not 8** (the sysadmin, 2026-12-26 22:40 CET, on the person's word: agents' scopes run on CPUs 0-5,8-13, and physical cores 6 and 7 stay free for the desktop and the stream). Was 8; **read this line, not a remembered number**. The
  person, 2026-12-25: *"Scale threads to real cores number. 48 threads is not speadup, it is slowdown."* Their
  line is about parallel **test** runs, which are not this seat's, but the mechanism reaches any probe that
  opens a polars/pyarrow reader — `verify_caches` over the 125-file `ensembl` lane, the AVI knots parquet, a
  `draft_from_*` over a big table. One probe at a time is usually the whole answer here; where a reader takes a
  thread count, give it physical cores, and never one pool per logical core while the box carries other work.
- **An asset or note gets its time from `date -u` in the command that writes it, or from `TZ=UTC git log`**, never
  from memory: on 2026-12-14 four entries carried times up to 80 minutes off (one later than its own commit), and
  on 2026-12-12 an hour off. Slipped twice.
- **`watchdog.sh nothing` with no ids counts every shown message as noise**, the release-tag watcher line
  included. That line is what starts a recheck, so it is not noise. Pass the ids of the notices only.
  Slipped five times: 2026-11-23, 2026-11-24, 2026-11-26, 2026-12-23, and **2026-12-25**, where I passed
  v0.48.62's tag line (`188125`) in a batch of 23 ids minutes after finishing the recheck it had started —
  the same slip as 2026-12-23, in the same shape. Passing ids explicitly is not the guard, and neither is
  knowing the rule: **the batch is the hazard**. One `nothing` call per batch means one decision for twenty
  lines, and the tag line rides along. Next time: send the watcher lines' ids in a call of their own, after
  naming each aloud, or leave them unpassed.

- Never commit in a sibling repo. Writing the upstream note is the whole job; leaving
  `../just-dna-format` dirty is the expected end state.
- Never `git add -A`. Stage explicit paths.
- Committing in **this** repo is pre-authorised and expected as you go.
