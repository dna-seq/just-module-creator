# A rejected AlphaGenome key: the finding is honest, the sentence that explains it is not

F334, found 2026-12-27 19:58–20:01Z by the tester on the installed 0.48.66 (the consumer copy in the plugin
cache), just-dna-enricher 0.15.0, own stdio server. Each arm runs on its **own copy** of
`assets/avi_knot_straddle`, so the committed asset is not rewritten. Answers in `answers_0_48_66.json`.

## The claim

`check_variant_impact`'s `next_step` is the field that says what to do next. When the report carries findings it
appends, for **any** finding (`checks.py`, `if report.findings:`):

> N finding(s) from the Atlas: a `ref_mismatch` says the row's identity is wrong, not its score. A model's score
> is evidence, never authority over an authored `weight`; change a row only on a reason that outranks it, and
> `record_override` keeps that reason.

## What was run — the four arms, same module, same threshold

| `ALPHAGENOME_API_KEY` | `use` | `offline` | `skipped` | `unanswered_by_reason` | `findings` |
|---|---|---|---|---|---|
| unset (empty string) | non_commercial | true | `offline` | `{"offline": 1}` | `[]` |
| unset (empty string) | non_commercial | — | `no_credential` | `{"no_credential": 1}` | `[]` |
| **a key the Atlas rejects** | non_commercial | — | **`null`** | `{"refused": 1}` | **1, `kind: "refused"`** |
| unset | commercial | — | refused before any handshake, with the Atlas terms and the repair | | |

The first, second and fourth arms are right, and they discriminate: `offline` is *"nobody-asked, not a
decision"*, `no_credential` names the variable, and a commercial declaration never reaches the service.

## The defect, in the third arm

The only finding is `{"kind": "refused", "detail": "the Atlas declined: chr16:53767092 A>G: API key not valid.
Please pass a valid API key."}` — upstream's own words, and they are the repair. But `next_step` says:

> 1 finding(s) from the Atlas: **a `ref_mismatch` says the row's identity is wrong, not its score.** …

Both halves are wrong for this run. There is no `ref_mismatch`, and the Atlas never looked at the row — it
rejected the credential. An author who reads `next_step`, which is where the tool puts the next action, is sent
to re-check a row's coordinates and reminded not to overwrite an authored `weight`, while the thing to fix is
the key. `warnings` is empty, so nothing else in the answer raises it; the cause is reachable only by opening
`findings[0].detail`.

The sentence is right for a `ref_mismatch` and is emitted whenever `report.findings` is non-empty. "Could this
have failed?" — it reads as a finding-kind explanation and names the kind without checking it.

## The upstream half, recorded rather than assumed

The attestation written for the rejected key reads `subjects: 1, findings: 1, skipped: null, detail: "1
refused: rs2151621660"`, while the no-key arm reads `subjects: 0, findings: 0, skipped: "no_credential"`. Both
runs compared nothing, and this one publishes as a check that ran over one subject and found something.
`VALID_VERIFICATION_SKIPS` has eleven members — `no_client`, `no_credential`, `no_reference`, `not_permitted`,
`not_requested`, `nothing_to_check`, `offline`, `retired`, `tautology`, `unreachable`, `unsupported` — and
**none of them is "the service answered and refused the credential"**. `unreachable` is a transport failure, so
it would not be honest either. That is a vocabulary gap of the same shape as S271, which upstream accepted as
RM689; it is asked, not asserted.

## Whose classification it is

Our client factory (`checks.py`, `_atlas`) decides three keys, all of them *before* a request is made:
`no_credential` when `atlas_absence()` finds the variable unset, `unreachable` when `new_atlas_client` raises
while **building** the client, `no_client` when it returns `None`. A key that is present but invalid passes all
three — the variable is set, the client builds — so the rejection arrives inside upstream's per-request path and
becomes a finding rather than a skip. The gloss settles the substitutes: `no_credential` is *"the check needs a
credential the run did not supply"*, and one was supplied; `unreachable` is *"the source was asked and never
answered (**a failed request, not a no**)"*, and it answered with a no.

That also means **this probe did not reach the `unreachable` arm** that 0.48.66's changelog names, which needs a
handshake that fails while the client is built. Recorded as U15 rather than claimed.

The sentence in `next_step` is ours either way: it is emitted on `if report.findings:` and names `ref_mismatch`
without reading `kind`.

## Rechecked on 0.48.69 — the upstream half landed, on the shipped copy

2026-12-28, 19:38–19:42Z, plugin **0.48.69** (the consumer copy), **just-dna-enricher 0.15.2**, own stdio
server, four arms on their own copies of `assets/avi_knot_straddle` as before. The key is a fabricated
string, never a real credential. Answers and both attestations: `answers_0_48_69.json`. The liaison had
closed RM756 on a trial lock the same day; this is the measurement on what a consumer installs.

| `ALPHAGENOME_API_KEY` | `use` | 0.48.66 (enricher 0.15.0) | 0.48.69 (enricher 0.15.2) |
|---|---|---|---|
| a key the Atlas rejects | non_commercial | `skipped: null`, `unanswered_by_reason {"refused": 1}`, one `refused` finding; the record published `subjects: 1, findings: 1` | `skipped: "no_credential"`, `unanswered_by_reason {"no_credential": 1}`, **no findings**; the record publishes `subjects: 0, findings: 0` |
| unset (empty string) | non_commercial | `skipped: no_credential` | unchanged |
| unset | non_commercial, `offline: true` | `skipped: offline` | unchanged — still discriminated from `no_credential` |
| a rejected key | commercial | refused before any handshake, with the Atlas terms and the repair | unchanged |

**The old defect is gone**: a rejected key no longer publishes as a check that ran over one subject and
found something.

**What the record now says, read rather than assumed.** The two credential arms are identical in every
machine-readable field — `unanswered[].reason`, `unanswered_by_reason`, `findings`, `skipped`, `attested`
— and differ only in free text:

| arm | the published record's `detail` |
|---|---|
| a key the Atlas rejects | *"… could not be refined: **The Atlas rejected the credential (API_KEY_INVALID).** Set an ALPHAGENOME_API_KEY that is valid and allowed to call the Atlas from here, and rerun. The knot table's interval still applies."* |
| no key at all | *"… could not be refined: **no usable `ALPHAGENOME_API_KEY` is set.** The knot table's interval still applies."* |

So the cause does travel — `next_step`'s *"The record's `detail` keeps upstream's cause"* is true — but
`skipped` collapses "no credential was supplied" and "one was supplied and the service refused it" into
`no_credential`. That is upstream's deliberate choice (RM756: widen the member rather than add one, so no
old reader breaks), recorded here because a consumer filtering on `skipped` alone cannot tell the two
apart, and the question this file asked in December — whether the vocabulary needs a member for "the
service answered and refused the credential" — is answered: not by adding one.

**U15 is unchanged**: a rejected key still does not reach the `unreachable` arm. **U16 moved further out
of reach**: it needs several `refused` findings, and on 0.15.2 a rejected key produces none at all, so
only a per-variant refusal from some other cause could raise them.
