# A threshold that actually straddles a knot, and what the two arms of `check_variant_impact` record

A tester-seat probe, 2026-12-24 22:39–22:50Z, plugin **0.48.60** (installed copy, just-dna-enricher 0.13.1),
AVI snapshot `2026-08-27` read from `/just-dna-cache/alphagenome_avi` read-only. Answers in
`answers_0_48_60.json`.

It exists because the morning round recorded S256's `variant_impact` half as **unreachable**: every
`check_variant_impact` run we had made answered `straddling: []`, so the three finding kinds — all raised inside
the Atlas refinement — could not have been reported, and the `findings: 0` beside them was a check that could
not have failed. This probe builds the missing input.

## The module

One row, `rs2151621660` (chr16:53767092 A>G, GRCh38), placed by `enrich_module` from the local `ensembl` lane
(`resolution.csv`, `source=cache`, `authority=ensembl`). It is an intronic FTO site with no published
association; the conclusion says so, `weight` is 0 and the state is neutral. `studies.csv` is a header alone:
the row makes no literature claim, and `licensing.csv` keeps only the two resolution-layer sources the enrich
actually used. **Not a module to publish** — a fixture for one check.

## Why a round threshold never straddles

The AVI snapshot stores raw scores, not PHRED (`release.json`: `phred_stored: false`), and
`avi_knots.parquet` maps a raw score to the PHRED range it could occupy. Read on this snapshot:

| | |
|---|---|
| knots | 41,474 |
| knots whose `phred_lo` < `phred_hi` (a score the table cannot pin) | 2,001 |
| widest such interval | about 0.0007 PHRED |

Every other knot is a point, and a point cannot span a threshold. So a straddle needs a threshold inside one of
2,001 intervals each seven ten-thousandths of a PHRED wide. Measured beside it: thresholds 1, 5, 10, 20 and 30
on a real 19-variant module (`assets/longevity_2026`, 16 scored alleles) all answered `straddling: []`.

The threshold here was found by reading `avi_knots.parquet` **outside the tool surface**: the knot at
`raw_score_e5 = -230` spans PHRED 2.80137–2.80194 (675,384 variants share that raw score), and
`threshold = 2.8016` falls inside it. Nothing `check_variant_impact` returns — not `decided`, not the knot, not
a score — would have let an author find that number. That half is filed as **F327**.

## What the two arms record

Both runs straddle (`straddling: ["rs2151621660"]`), so this is the first measurement of the refinement arm.

| | `offline: true` | `offline` unset, no `ALPHAGENOME_API_KEY` |
|---|---|---|
| `unanswered_by_reason` | `{"offline": 1}` | `{"no_client": 1}` |
| record `skipped` | `offline` | **`offline`** |
| record `detail` | "… were not refined: --offline. That is nobody-asked, not a decision …" | "… could not be refined: no Atlas client was supplied. Pass an `ALPHAGENOME_API_KEY` …" |
| our `next_step` ends | "Recorded as skipped (`offline`)." | "Recorded as skipped (`offline`)." |

**S256's `variant_impact` half is still unmeasured, and this probe does not measure it.** Both arms write a
`detail`, but the control says that is not RM662: the same four runs on the **0.48.59** copy (enricher
**0.13.0**, before the fix) produce byte-identical `detail` strings, differing only in `producer`. RM662 is a
guard on the `ran()` records; both arms here are skips, and a skip has carried its detail all along. The
`ran()` arm needs an `ALPHAGENOME_API_KEY` and so stays out of reach. Read this directory for what the skip
records say, not as evidence about 0.13.1.

**The `no_client` arm is "no key" here, and is wider than that.** `net.new_atlas_client` returns `None` when
`ALPHAGENOME_API_KEY` is unset *or* the Atlas bindings are missing, and raises `ExpressionUnavailable` only
when a handshake fails — that one adds a sentence to `warnings`, and none appeared in these runs. The bindings
are present in the 0.48.60 copy (`ATLAS_CLIENT_AVAILABLE` is true), so what was measured is a missing key.

**The typed key does not distinguish the two.** `VALID_VERIFICATION_SKIPS` spells `offline` as *"the check
needs egress and the run had none"*, and the second run had egress and no credential. Upstream chose this
deliberately: `just_dna_enricher/alphagenome_check.py` carries a comment citing RM242 — *"Both this branch and
the `--offline` one above are the check needs egress and the run had none"*. The same vocabulary's
`not_permitted` exists because folding a licence refusal into `offline` *"would send a reader looking for a
network problem that does not exist"*, which is the reading this record invites. That is upstream's call to
revisit, not ours; the liaison holds it. Ours is the sentence: our `next_step` repeats the typed key while our
own `unanswered_by_reason` in the same answer says `no_client`.

## 2026-12-27, 0.48.66: the table above is the 0.13/0.14 era, and the committed `verification.json` has moved

Upstream's S271 was accepted as RM689 and shipped in just-dna 0.15.0, which is in our lock from plugin 0.48.66.
The "no key" column above says the record's `skipped` was **`offline`** and `unanswered_by_reason` said
`no_client`; both are now wrong as a description of the current release, and are kept because they are what the
finding was filed against.

Measured 18:43Z on the installed 0.48.66 (`answers_0_48_66.json`), `ALPHAGENOME_API_KEY` set to the empty string,
`use="non_commercial"`, threshold 2.8016:

| | then (0.13.1) | now (0.15.0) |
|---|---|---|
| `unanswered_by_reason` | `{"no_client": 1}` | `{"no_credential": 1}` |
| record `skipped` | `offline` | **`no_credential`** |
| record `detail` | "… no Atlas client was supplied. Pass an `ALPHAGENOME_API_KEY` …" | "… no usable `ALPHAGENOME_API_KEY` is set. The knot table's interval still applies." |

This asset's committed `verification.json` carries the new record, because the probe ran against the asset
itself; the probes after it each ran on a copy. The `offline` arm was re-measured the same evening and still
records `offline` — *"nobody-asked, not a decision"* — so the new member is an addition, not a rename.

**A third cause has no member at all**, and it is F334: a key the Atlas *rejects* is not a skip but a per-row
finding (`kind: "refused"`), with `skipped: null`. See `assets/avi_refused_key`.
