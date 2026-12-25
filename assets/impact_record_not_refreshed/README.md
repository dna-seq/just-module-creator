# A refused impact run restamps the envelope and keeps the old record — F332

What this breaks: after a `check_variant_impact` run the new `use` gate **refuses**, the module's
`verification.json` carries an envelope stamped with **that run's** time and **that release's**
enricher, while its only `variant_impact_agreement` record is the **earlier** run's, saying the
check skipped nothing over one subject. The tool then says of it:

> verification.json's record equals the one before this call (2026-12-25T01:52:32Z): this call kept
> it, or wrote the same record within the same second; either way its `skipped` and counts describe
> that run.

The last clause is false here. The record describes the 01:52Z run, not this one.

## The gate itself works — that is the control

Plugin 0.48.63 (installed), enricher 0.14.1, AVI snapshot 2026-08-27, no `ALPHAGENOME_API_KEY`, the
straddling row `rs2151621660` at `threshold=2.8016`. Answers in `answers_0_48_63.json`.

| `use` | result |
|---|---|
| `unstated` | `unanswered_by_reason {not_permitted: 1}` |
| `non_commercial` | `unanswered_by_reason {no_client: 1}` |
| `commercial` | refused before any query, naming the AlphaGenome Output Terms |

Three distinct states, and **`not_permitted` is a second typed skip key beside `offline`** — the
shape F327's half two and upstream's RM689 asked for. On a module with **no** prior record, the
refused run writes one correctly: `skipped: "not_permitted"`, `subjects: 0`, with a detail naming the
licence and the remedy.

## What the file holds afterwards

On a module that already carries a record, the same refused run leaves this:

| | value |
|---|---|
| envelope `produced_at` | **2026-12-25T23:16:14Z** (this run) |
| envelope `producer` | **just-dna-enricher 0.14.1** (this release) |
| record `checked_at` | 2026-12-25T01:52:32Z (the earlier run) |
| record `skipped` / `subjects` | **`null` / 1** |
| record `producer` | just-dna-enricher 0.13.1 |

The file's bytes changed, so the call did write — the envelope, not the record. A reader sees a
freshly produced attestation whose only impact record reports a clean check.

## Why it matters, and why the repair is a decision

This is the *apparently verified* hazard: a row moves from honestly unattested to
apparently attested, and nothing downstream tells them apart. The envelope's freshness is what lends
the stale record its currency.

Keeping a real attestation rather than overwriting it with an empty one is **defensible** — which is
why this is surfaced rather than repaired here. At least three repairs exist and they are not
equivalent: stop restamping the envelope when no record was refreshed; drop the "describe that run"
clause; or write the refused run as its own record beside the kept one. Which is right is the lead's
call.

## Reproducing it

```sh
R=$(mktemp -d); cp -r assets/avi_knot_straddle "$R/spec"
# the committed asset already carries a variant_impact_agreement record
JUST_DNA_ALPHAGENOME_AVI_CACHE=/just-dna-cache/alphagenome_avi \
  check_variant_impact spec_dir="$R/spec" threshold=2.8016 use=unstated
# then read verification.json: envelope now, record then
```

Remove the record from the copy first and the same call writes `skipped: "not_permitted"` — that
contrast is the whole finding.
