# `verify_caches`' unknown-directory arm, and the contract its comment misreads — F330

What this breaks: nothing an author sees. It is the other kind of finding — **a guard that is never
reached, kept by a comment that reads upstream's contract backwards.**

`tools/caches.py` branches on `verified.looked_in is None` and returns
`state="not_checked"`, `reason="unreadable: …"`. Above it:

> Upstream's contract: only a failed lookup leaves the directory unknown, with one `cannot_say` row
> giving the failure.

Upstream's own docstring says the same of `LaneVerification`. **A failed lookup is precisely the case
that leaves the directory known.**

## Measured

Plugin 0.48.62 (installed copy), own stdio server, offline, 2026-12-25 04:59-05:10Z. A lane pointed
at a directory whose `data/` is `chmod 000` — a failed lookup by any reading:

| | |
|---|---|
| `state` | `checked` |
| `lane_state` | `unreadable` |
| `directory` | **named**, the override's path |
| `answers` | one `cannot_say` |

Our arm did not fire. Five states have now been tried across two rounds — a payload file, the `data/`
directory, `pull-record.json`, the lane root, and today's `chmod 000` — each answering `checked` with
the directory named.

## Why, in upstream's code

`caches.verify_lanes` sets `cache = None`, then:

```python
_, cache = _inspect_unnamed_lane(lane)      # first statement of the try
rows = verify_lane(lane, cache, repair=repair)
```

`_inspect_unnamed_lane` catches `OSError` from `lane.inspect()` itself and **returns the ladder
directory regardless** — that is its documented job ("Verify still needs the directory to check each
file independently"). Anything `verify_lane` raises afterwards arrives with `cache` already assigned.
So `looked_in` is `None` only if `_inspect_unnamed_lane` itself raises, which takes a **non-`OSError`**.

And no lane produces one. Every lane-resolution error is an `OSError` subclass on purpose:
`EnsemblGroupReleaseError`, which carries even the unreadable-`pull-record.json` refusal, subclasses
`FileNotFoundError`, and its docstring says why — *"A `FileNotFoundError`, as the lane's other
could-not-use errors are."* Across all **20** lanes, exactly one resolver's source even contains the
word `raise`, in a docstring naming `readable_file`, which raises `OSError`.

## What this does not settle

That the arm is unreachable *in principle*. A non-`OSError` from a lane's resolver or from
`_ladder_dir` would reach it. No input this seat could construct does, and the survey above says no
lane carries such a raise — so this is written as **not reached**, not as dead code. The comment is
wrong either way, which is the part that needs no further measurement.
