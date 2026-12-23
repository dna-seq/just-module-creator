# What a lane's state reads as, once an instance serves registry 0.42

Run 2026-12-23 20:35-20:45Z by the tester on the installed 0.48.54, own stdio server, against the polygon
(registry 0.42.0). Two claims were waiting on this deployment; both are now measured.

## `registry_caches` counts a stale lane as held (0.48.53's change, unexercisable until now)

0.48.53 shipped it against registry 0.40's new `stale` state while both instances still served 0.39.3, so it could
not be exercised: every lane read present or absent. With 0.42 deployed, `registry_caches(target="test")` answers
`local_count: 18`, `remote_count: 19`, `unreachable: []` and

```
release_differs: ["pharmvar", "strchive", "mitomap", "mitomap_miss"]
```

Each of the four reads `local: true` with `release_labels_match: false` — this machine's `strchive_v2.29.1`
against the instance's `strchive_v2.28.0`, and so on. That is the point of the change: a lane whose parent moved is
**held**, not missing, so nobody is sent to pull what they already have. Here three of the four are *newer* here
than on the instance, which the row says plainly by naming both releases rather than one verdict.

`registry_caches` also now requires `target`, like every other catalog read; called without it the tool refuses
with a missing-argument error rather than guessing an instance.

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
touched.
