# What a lane's state reads as, once an instance serves registry 0.42

Run 2026-12-23 20:35-20:45Z by the tester on the installed 0.48.54, own stdio server, against the polygon
(registry 0.42.0). Two claims were waiting on this deployment. One is measured; the other is still out of reach,
and the first reading of this probe got that wrong.

## `registry_caches` counts a stale lane as held: STILL not exercisable, for a different reason

0.48.53 shipped that change against registry 0.40's `stale` state while both instances served 0.39.3, so no lane
could read `stale`. With 0.42 deployed the state is available, and **no lane uses it**:
`registry_caches(target="test")` answers `remote: "present"` for 19 of the 20 lanes and `remote: "absent"` for
`ipd_imgt_hla`, with `unreachable: []`. Nothing reads `stale`, so the arm that counts one as held is still
unmeasured. The instance decides that state over its own lanes, so there is nothing an author can do from here to
provoke it; it waits for a parent to move under one of the polygon's lanes.

What the same call *does* now show, and what I first mistook for it, is a different feature: the local-against-
remote release comparison.

```
local_count: 18, remote_count: 19, unreachable: []
release_differs: ["pharmvar", "strchive", "mitomap", "mitomap_miss"]
```

Each of the four reads `local: true` with `release_labels_match: false`, both labels named
(`strchive_v2.29.1` here against the instance's `strchive_v2.28.0`, `pharmvar_snapshot_9885ab99972d` against
`pharmvar_snapshot_1fa9908b2626`, and so on). The row names both releases rather than deciding which is newer,
which is the honest shape: `pharmvar`'s label is an opaque hash with no order at all, and `mitomap_miss`'s is a
join of three dates that moved in both directions.

`registry_caches` requires `target`, like every other catalog read; called without it the tool refuses with a
missing-argument error rather than guessing an instance. Not new in 0.48.54: the 0.48.53 copy's signature is the
same.

## `verify_caches` is upstream's `verify_lanes`, and an absent lane names where it looked

`verify_caches(lanes=["dbsnp_history"])`, with `JUST_DNA_DBSNP_HISTORY_CACHE` pointed at an empty directory:

```json
{"lane": "dbsnp_history", "state": "absent", "lane_state": "absent",
 "directory": "<the empty directory the variable named>",
 "env_var": "JUST_DNA_DBSNP_HISTORY_CACHE", "answers": {}, "problems": [], "cannot_say": {},
 "reason": "no snapshot where the lane looks, so nothing was compared"}
```

with `totals` all zero and **`intact: null`** — not `true`. That is the half worth pinning: zero files differing
is not a lane shown intact, and the next step says so (*"Nothing differs, but not everything was shown intact"*).
The `directory` is the one the env override names, which is the 0.48.54 claim (upstream now finds each lane where
`cache status` looks, `.env` included), and the env-var override is what makes the check able to fail: point it
somewhere real and the same call hashes files instead.

Not measured: a lane whose files are present but altered (`differs`), and the Hugging Face listing leg for a
pulled lane without a manifest. Neither was provoked on the real cache at `/just-dna-cache`, which this probe never
touched; measuring `differs` honestly means a truncated scratch copy of the 157 MB `dbsnp_history` lane and the
env override pointed at it. So what is shown here is the absent arm and the null `intact`, not the comparison
itself.

**Both were measured on 2026-12-23** (the section below): the altered file, and the Hub listing leg, which
is the route this lane takes.

### The control: a lane that is held, and one that is not, in the same call

`verify_caches(lanes=["dbsnp_history", "ensembl_rsid_index", "acmg"])` with no override, against the real cache:

| lane | `state` | `directory` | `answers` (a four-key counter, not a list) |
|---|---|---|---|
| `dbsnp_history` | `checked` | `/just-dna-cache/dbsnp_history` | `equal: 2`, everything else 0 |
| `acmg` | `checked` | `/just-dna-cache/acmg_sf` | `cannot_say: 1`, everything else 0, with the reason: *"There is no manifest sha256 and no pull record (built here or pulled before records existed)"* |
| `ensembl_rsid_index` | `absent` | `/just-dna-cache/ensembl_rsid_index` | `{}`; *"no snapshot where the lane looks, so nothing was compared"* |

`totals` reads `equal: 2, differs: 0, missing: 0, cannot_say: 1`, and **`intact` is `null`** again — the right
answer with one lane absent and one file unanswerable, where `true` would have been the finding. The `checked`
arm therefore is measured, and so is the lane whose directory the env override moved; `differs` is still not,
and measuring it honestly means a truncated copy of a lane under `data/interim/`, never the real cache.

**Measured on 2026-12-23, exactly that way** — the section below.

---

# The `differs` arm, measured (2026-12-23 22:10–22:20Z)

Run by the tester on the installed **0.48.55**, own stdio server, lanes as `JUST_DNA_DBSNP_HISTORY_CACHE`
named them. The real cache at `/just-dna-cache` was never written to: every state below was provoked on a
`cp -a` copy of the 150 MB `dbsnp_history` lane under `data/interim/`, with the lane's own variable pointed at
the copy. Every answer is in `verify_caches_arms.json`, paths replaced by `<COPY>`.

The control first: the copy, untouched, reads exactly what the real lane reads — `equal: 2`, `intact: true`,
`directory` the copy. So the instrument was aimed at the copy before anything was broken.

| what was done to the copy | `answers` | `problems` | `intact` | `lane_state` |
|---|---|---|---|---|
| nothing (control) | `equal: 2` | — | `true` | `present` |
| a byte appended to one file, the other deleted | `differs: 1, missing: 1` | *"differs data/merged.parquet: The file size differs."*, *"missing data/unsupported.parquet: The recorded file is absent."* | `false` | `occupied` |
| **one byte flipped, size unchanged** | `differs: 1, equal: 1` | *"differs data/unsupported.parquet: The file digest differs."* | `false` | `present` |
| one file `chmod 000` | `cannot_say: 1, equal: 1` | — (the reason is in `cannot_say`) | `null` | `unreadable` |
| the whole `data/` directory `chmod 000` | `cannot_say: 2` | — | `null` | `unreadable` |

**The check could have failed, and on this route it is a content check, not a size check.** A one-byte flip
that leaves the size identical is caught, with upstream's own distinction between the two reasons (*the file
size differs* / *the file digest differs*). That was the open question: the lane carries a pull record with one
`release_sha256`, not a per-file manifest, so size-only comparison was the plausible way it could have been
hollow.

**Which route this is.** `dbsnp_history` is a pulled lane, so upstream's `download._verify_listing` asks the
Hugging Face Hub for the release's listing and `_compare_file` reads each entry's size and then its sha256 or
git blob id. So the Hub leg is what was measured, egress and all, and two consequences follow: the fixture
reproduces `differs` only while the Hub still serves that release, and the **manifest** route is now the
unmeasured one. The only lane on this machine carrying a `manifest.json` is `ensembl_variations`, 27 GB, so
measuring that one is not a copy-and-flip — it is hashing the snapshot set in place.

**Kleene holds across lanes.** `verify_caches(["dbsnp_history", "ensembl_rsid_index", "acmg"])` with the
damaged copy in place: `ensembl_rsid_index` `absent`, `acmg` one `cannot_say` (no manifest, no pull record),
`dbsnp_history` one `differs` — and `intact` is **false**, not null. One damaged file decides.

**The repair line is honest, and was checked rather than read.** The step prints
`JUST_DNA_DBSNP_HISTORY_CACHE=<COPY> just-dna-enricher cache verify --repair --only dbsnp_history`.
`just-dna-enricher cache verify --help` lists both `--only` and `--repair` with that meaning, and the command
run **without** `--repair`, with that variable, reports the copy's own damage
(`dbsnp_history: cannot_say=0 differs=1 equal=1 missing=0`), never the real cache's. So the variable does pin
the directory that was checked, which is what the comment in `caches.py` claims of it.

## `registry_caches` on an unreadable lane: the lane-level state, and the one it does not reach

With `data/` still `chmod 000`, `registry_caches(target="test")` reads that lane `local: **null**`, never
`false`, with `local_reason: "unreadable: could not inspect snapshot at <COPY>/data: [Errno 13] Permission
denied"`. `local_count` falls from 19 to 18 in the same breath (the control, lane readable, reads 19), so an
unreadable lane is not counted as held either. Unknown is not absent, in that row.

**`local_release_unreadable: true` is still never seen**, and this round says why rather than calling it
closed. `chmod 000` on the lane's `release.json` does not leave a held lane with an unreadable label: it makes
the whole lane unreadable, `local: null` with the same `unreadable:` reason naming `release.json`, and
`local_release_unreadable` stays **null**. The label is read from the file whose failure ends the inspection,
so an arm where the lane is held and only its label cannot be read may not be reachable from outside at all.
What has been open since 0.48.51 is half closed: the lane-level `unreadable` word is measured, the
`*_unreadable` booleans are not.

## What this round did not reach

`_lane_row`'s `not_checked` / `unreadable:` arm (upstream's `looked_in is None`) was produced by none of the
four permission states tried — one payload file, the whole `data/` directory, `pull-record.json`, and the lane
root itself. Each answers `state: "checked"` with one `cannot_say` carrying upstream's own sentence (*"The
cache could not be read (could not inspect snapshot at …)"*), because upstream still reports where it looked.
Only a lookup that fails before that would reach the arm, and none of those four is one.

## The manifest route, and the cost the docstring states (22:32-22:35Z)

`verify_caches(lanes=["ensembl"])` on the real cache, read-only, at `nice -n 18 ionice -c3`:
**125 files, every one `equal`**, `intact: true`, `directory` `/just-dna-cache/ensembl_variations`. It took
**130 s** wall, against the docstring's *"Ensembl's 27 GB took 134 s on one disk"* — so that cost claim is
within 3% here, and it is a claim an author pays, not a number read off a dump.

That is the manifest route's `equal` arm. Its `differs` arm is not measured and the copy-and-flip that measured
the other route does not scale to it: the lane is 27 GB. What can be said without measuring it is where the two
routes part: both end in upstream's `_compare_file`, which is the function that answered *"The file digest
differs."* above; what the manifest route supplies differently is the reference (a manifest entry's `size` and
`sha256`, where the pulled route supplies the Hub listing's). An entry with no `sha256` is `cannot_say` there,
not a pass.

The reading of a `cannot_say` caused by permissions is **F320**.

---

## Recheck on 0.48.58 (2026-12-24 00:49-01:04Z): F320's two halves hold, and the unreadable lane is read all-or-nothing

Installed copy 0.48.58, own stdio server, the same `cp -a` copy of `dbsnp_history` with one byte of
`data/unsupported.parquet` flipped, plus a 20 KB `cp -a` copy of `acmg_sf` for the cross-lane state.
`/just-dna-cache` was read, never written. Every answer below is in `verify_caches_0_48_58.json`.

The control came first again: the copy readable reads `differs: 1, equal: 1`, *"The file digest differs."*,
`lane_state: "present"` — so the Hub still serves that release and the flipped byte is still the damage the
instrument sees. Then the permission states, each restored after:

| state | `lane_state` | answers | step leads with |
|---|---|---|---|
| whole `data/` unreadable | `unreadable` | `cannot_say: 2` | **the unreadable lane and the host's repair** |
| `pull-record.json` unreadable | `unreadable` | `cannot_say: 1` | **the same** |
| the lane root unreadable | `unreadable` | `cannot_say: 1` | **the same** |
| the damaged file unreadable, the other compared | `unreadable` | `cannot_say: 1, **equal: 1**` | the same, saying *"no file in it was compared"* — one was |
| the undamaged file unreadable, the damaged one readable | `unreadable` | `cannot_say: 1, **differs: 1**` | the repair command, nothing about the unreadable file |
| a second lane unreadable, this one damaged | `unreadable` (acmg) | `cannot_say: 1` + `differs: 1` | the repair command; the word `unreadable` is not in the step |

The new sentence reads: *"dbsnp_history could not be read (`lane_state: unreadable`; each `cannot_say` reason
names the error, a permission one for instance), so no file in it was compared: not damage, not absent,
unknown. Fix the access on the host and run `verify_caches` again; a re-pull does not change it."* It then keeps
the two older readings, which is right: they are what a `cannot_say` means when it is not a permission error.

In the three states where nothing in the lane could be opened, that sentence is exactly true and is what the
reader needs. **It does not over-fire**: the recordless `acmg` lane on the real cache still reads
`lane_state: "present"`, `cannot_say: 1` (*"There is no manifest sha256 and no pull record"*) and gets the old
two-readings step with no permissions wording, so the text is keyed on the lane state and not on the word
`cannot_say`.

**The last three rows are one root, filed as F322**: `lane_state: "unreadable"` is read as a statement about
the whole lane, and the sentence carrying it lives only in `_report`'s `else` arm.

- Where some files *were* compared (`equal: 1` beside the one `cannot_say`), *"no file in it was compared"* is
  wrong by that file, and `equal: 1` sits in the same answer.
- Where anything in the call is damaged, the `damaged` branch wins and the sentence is never built. Measured
  twice: in one lane (`cannot_say: 1, differs: 1`), and **across lanes** — the `acmg` copy unreadable while
  `dbsnp_history` is merely damaged, where the step names only `dbsnp_history`'s repair and never says a second
  lane was not read at all.

In every one of those the facts are on the wire (`lane_state`, the `Errno 13` reason, the `cannot_say` count),
as they were before the fix; it is the step that reads them at half width.

## `registry_caches`' note on an unreadable lane (0.48.58)

Control first, the lane readable: *"This machine holds 19 of 20 lanes and the polygon … holds 19."*
With the copy's `data/` `chmod 000`, the same call reads:

> This machine holds 18 of 20 lanes **(1 more cannot be told here, not absent: dbsnp_history; each row's reason
> says why)** and the polygon (https://module-polygon.just-dna.life) holds 19.

The row itself is unchanged and was already right: `local: null`, never `false`, `local_reason` naming
`[Errno 13]`. `local_release_unreadable` is still `null` — that boolean's `true` arm stays unreached, for the
reason the 0.42 section above gives.

---

# Recheck on 0.48.59 (2026-12-24 03:28-03:30Z): F322 fixed on every state, and two that had never been run

Run by the tester on the **installed 0.48.59** (`~/.claude/plugins/cache/just-dna/just-module-creator/0.48.59`),
own stdio server, the same fixtures: the `cp -a` copy of `dbsnp_history` with one byte of
`data/unsupported.parquet` flipped, and the 20 KB copy of `acmg_sf`. The real cache at `/just-dna-cache` was read
for the over-fire control and never written. Every answer below is in `verify_caches_0_48_59.json`, machine paths
replaced by `<COPY>` and `<ACMG_COPY>`; modes were restored after each state and checked at the end.

| what was done | `answers` | `lane_state` | `intact` | how the step opens |
|---|---|---|---|---|
| nothing (control) | `differs: 1, equal: 1` | `present` | `false` | the damaged branch, no unreadable sentence |
| the damaged file `chmod 000` | `cannot_say: 1, equal: 1` | `unreadable` | `null` | *"read in part (1 file(s) compared, 1 could not be read)"* |
| the **other** file `chmod 000`, damaged one readable | `cannot_say: 1, differs: 1` | `unreadable` | `false` | the same sentence, then the damaged branch, then the floors clause |
| one file moved aside, the other `chmod 000` | `cannot_say: 1, missing: 1` | `unreadable` | `false` | the same, with the floors clause |
| the whole `data/` `chmod 000` | `cannot_say: 2` | `unreadable` | `null` | *"could not be read, so no file in it was compared"* |
| `pull-record.json` `chmod 000` | `cannot_say: 1` | `unreadable` | `null` | the same |
| the lane root `chmod 000` | `cannot_say: 1` | `unreadable` | `null` | the same |
| `release.json` `chmod 000` | `cannot_say: 1` | `unreadable` | `null` | the same |
| `acmg` copy `chmod 000`, `dbsnp_history` merely damaged | `acmg cannot_say: 1`; `dbsnp_history differs: 1, equal: 1` | `unreadable` / `present` | `false` | `acmg`'s sentence first, then `dbsnp_history`'s repair |

**Both of F322's symptoms are gone.** The state I had wrongly called a pass in the 0.48.58 round now counts what
was compared instead of denying it, and a `differs` row no longer deletes the sentence — in the same lane or
across lanes. The floors clause (*"its `differs` and `missing` are floors: fix the access first, or the repair
runs over files it cannot open"*) appears exactly where a damaged lane also has a file nobody could read, and
nowhere else: the cross-lane state, whose damaged lane is readable, does not carry it.

**The over-fire control still holds.** The recordless `acmg` lane on the real cache reads `lane_state: present`
with `cannot_say: 1` (*"There is no manifest sha256 and no pull record"*) and gets the old two-readings step with
no permissions wording. So the new text is keyed on `lane_state`, not on the word `cannot_say`, and the control
could have failed.

**Two states nobody had run before.** `release.json` at `chmod 000` was the one top-level file never touched: it
reads one `cannot_say` at the snapshot level (*"could not inspect snapshot at `<COPY>/release.json`"*) and
compares nothing, so *"no file in it was compared"* is literally true there. And a lane with one file **moved
aside** and one unreadable reads `missing: 1, cannot_say: 1` and is described as *"1 file(s) compared"* — the one
file counted as compared is the one that was absent. Seen, not filed: `compared` sums the three answers that are
not `cannot_say`, `missing` is one of upstream's four answers to the comparison, and the row's own counter is
beside the sentence.

## `registry_caches`: F320's half holds, and `local_release_unreadable` is not reachable this way

Read 03:12-03:13Z against the polygon on **registry 0.43.1** (not 0.43.0; `registry_health(target="test")` was read first:
`contract_compatible: true`, `server_format`/`client_format` 0.13.0, `mode_matches_target: true`).

Control, with `JUST_DNA_PIPELINES_CACHE_DIR=/just-dna-cache` and the lane variable on the readable copy: *"This
machine holds 19 of 20 lanes"*. With `release.json` at `chmod 000`: *"This machine holds 18 of 20 lanes (1 more
cannot be told here, not absent: dbsnp_history; each row's reason says why)"*, the row reading `local: null` with
`local_reason` naming the `[Errno 13]`.

**`local_release_unreadable` stays `null` in the one state its name describes, and that is right.** The lane's
release label is read through the enricher's `lane_status`, and a lane it calls `unreadable` is left out of the
mapping altogether rather than given `(None, False)` — not held is not "names no release". So the `true` arm
needs a lane that is `present` while its label alone is unreadable, which a permission on `release.json` does not
produce: it makes the whole lane unreadable. Recorded as not reachable by permissions, not as unmeasured.

**Registry 0.43's `closed_because` is ours, the closed leg is the instance's.** The same call on the installed
**0.48.58** against the same 0.43.1 instance already reads `open: false` for both live legs but carries no
`closed_because` — the 0.42 client drops the field. So the reason text is what 0.48.59 added; the leg being
honestly closed came from the instance's upgrade. Both legs are closed here, so an **open** leg's
`closed_because` is unmeasured.
