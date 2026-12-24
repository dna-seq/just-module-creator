# `remote_derive(plan_only=true)` against a 0.42 polygon: the refusal holds, the plan does not arrive

Run 2026-12-23 20:55-21:00Z by the tester on the installed 0.48.54, own stdio server, against the polygon
(registry 0.42.0). Subject: a copy of `assets/fto_bmi` with `module.name` renamed to the test-prefixed name it is
checked under, uploaded as `test-sheep/test_fto_plan_probe`.

## What holds

**Without the pass, `plan_only` is refused rather than ignored**, and refused here, before anything is uploaded:

> `plan_only` plans the `alphagenome expression` pass and nothing else: add it to `passes` with its interval
> (`gene`, `chrom`, `start`, `end`), or drop `plan_only`.

**With the pass but no interval**, the registry refuses with its own 422 and names what is missing
(`expression_needs_interval`: *"`alphagenome expression` scores one gene interval: give gene, chrom, start and
end"*).

**A plan writes nothing.** The spec directory was hashed before and after the complete call
(`find . -type f | sort | xargs sha256sum | sha256sum`): byte-identical. `next_step` opens *"Nothing was
written."*

## What does not arrive, and why it is not our bug

The claim being probed is that a plan comes back with status `planned` and the interval's cost. On the polygon it
comes back `failed`, from the instance's own enricher:

```json
{"command": "alphagenome expression", "status": "failed", "tables": ["expression_effects.csv"],
 "detail": "no Atlas client, so nothing was queried: the `[atlas]` extra is not installed, so there is no Atlas
            client. Install it with `pip install 'just-dna-enricher[atlas]'` …"}
```

`plan_only` was sent: the client appends it as a query parameter (`just_dna_registry/client.py`, *"sent only
when asked, so an older server is not handed a word it ignores"*), so what came back is the instance's answer to
a plan, not a flag dropped on our side. And the first run of this probe asked offline, which was my mistake —
`remote_derive` sends `offline = not live`, and `live` defaults to false, so the live leg the plan is about had
not been asked for. **Re-run with `live=true`, same interval: byte-identical answer**, `status: failed` with the
same sentence. So: no instance reachable from here can plan that pass today. Production was
not tried, because `remote_derive` uploads the authored spec and that would send a probe module to the production
instance.

Two things worth reading off this run beside the status:

1. `registry_caches(target="test")` on the same deployment, in the same session, lists the alphagenome live leg
   as **open** (`proxy_live_legs`: `{"upstream": "alphagenome", "open": true,
   "setting": "REGISTRY_PROXY_ALPHAGENOME", "passes": ["alphagenome expression"]}`) while the derive route for
   that same named pass cannot run at all. The field's own description is about the caching proxy's gated legs,
   not about the derive route, but it names the pass, and an author reading it has no way to tell the two apart.
   Filed as **F316**.
2. `next_step` on a `plan_only` run whose only pass failed is the generic dry-run step — *"Re-run with
   `dry_run=false` when you have decided"* — which on this instance would fail the same way. The plan's own
   outcome is in `passes_report` and nowhere in the step. Filed as **F317**.

---

## Recheck on 0.48.57 (2026-12-23 22:46Z): fixed

Installed copy 0.48.57, own stdio server, the same call against the polygon — `spec_dir` the probe module,
`namespace="test-sheep"`, `name="test_fto_plan_probe"`, `target="test"`, `plan_only=true`, `live=true`,
`passes=["alphagenome expression"]`, and the interval this asset failed to write down the first time:
`gene="FTO"`, `chrom="16"`, `start=53767000`, `end=53767100`, a 100-base window over rs1421085's GRCh38
placement.

The instance answers `failed` with the same `no Atlas client` detail, and `next_step` now carries it:

> The plan was not made: `alphagenome expression` came back `failed`: no Atlas client, so nothing was queried …
> A run without `plan_only` asks the same instance the same pass, so expect the same answer there until that
> changes.

**Seen, not filed.** The generic dry-run sentence (*"Re-run with `dry_run=false` when you have decided"*) still
comes first, and the new sentence qualifies it two clauses later; a reader of the whole step is not misled, and
splitting a step into per-arm orders is a bigger change than the reading is worth. The appended detail also ends
in a doubled full stop (`… anyway..`), because the instance's own detail is a sentence. Both are wording, and
neither changes what the step says is true.

---

## Recheck on 0.48.58 (2026-12-24 00:57Z): the failed plan leads the step, and the doubled stop is gone

Same call as the 0.48.57 recheck (`namespace="test-sheep"`, `name="test_fto_plan_probe"`, `target="test"`,
`plan_only=true`, `live=true`, `passes=["alphagenome expression"]`, `gene="FTO"`, `chrom="16"`,
`start=53767000`, `end=53767100`), polygon health read first: `contract_compatible: true`,
`server_format`/`client_format` 0.13.0, `mode_matches_target: true`.

`next_step` now **opens** with the plan's own outcome:

> The plan was not made: `alphagenome expression` came back `failed`: no Atlas client, so nothing was queried:
> the `[atlas]` extra is not installed … A run without `plan_only` asks the same instance the same pass, so
> expect the same answer there until that changes. Nothing was written. Read `decisions`: …

The generic dry-run sentences follow it, and the doubled full stop (`anyway..`) is gone — the instance's detail
is stripped of its trailing stop before our sentence closes.

**What has no control here:** a `planned` plan has never been seen from this deployment, so what leads the step
when the plan *is* made is unmeasured. The arm is still exercisable — this run's pass came back `failed` for the
same reason as before (F316's missing `[atlas]` extra), not because the instance moved.

---

## Recheck on 0.48.59 (2026-12-24 03:40Z): the instance now answers `skipped`, and 0.48.58 already led with it

Same call, same interval (`namespace="test-sheep"`, `name="test_fto_plan_probe"`, `target="test"`,
`plan_only=true`, `live=true`, `passes=["alphagenome expression"]`, `gene="FTO"`, `chrom="16"`,
`start=53767000`, `end=53767100`), polygon health read first: registry **0.43.1**, `contract_compatible: true`,
`server_format`/`client_format` 0.13.0, `mode_matches_target: true`.

The instance's answer changed with its own upgrade: the pass now comes back `status: "skipped"` (registry 0.43's
S46) instead of `failed`, with a fuller sentence — *"AlphaGenome's Atlas is closed here: the operator opened it
(REGISTRY_PROXY_ALPHAGENOME), but this server has no Atlas client"* — which matches, word for word, the
`closed_because` the same deployment gives `registry_caches` for that leg. `next_step` opens with it:

> The plan was not made: `alphagenome expression` came back `skipped`: AlphaGenome's Atlas is closed here …

**The control that says which release did it.** The same call on the installed **0.48.58** (03:25Z) against the
same 0.43.1 instance answers identically: every field equal, `passes_report` and the whole 847-character
`next_step` included. `diff -r` over the two installed trees shows `tools/proxy.py`, where `remote_derive`
lives, differing only by the `registry_caches` note's `closed_because` block. So F317's fix in 0.48.58 already
leads with any status that is not `planned`; 0.48.59 changed nothing on this call, and the changelog line naming
`skipped` records the instance's new word rather than a behaviour of ours. Both answers are in
`../registry_0_43_live/answers_0_48_59.json`.

Still no control for a plan that *was* made: `planned` has never been seen from this deployment.

---

## Recheck on 0.48.60 (2026-12-24 11:07-11:14Z): the plan arrives, and the pass it plans runs

The polygon's operator opened the alphagenome leg (registry 0.43.4; the liaison saw it at 08:49Z). Same call as
the 0.48.57 recheck, same interval, installed copy 0.48.60, own stdio server. Answers in
`answers_0_48_60.json`.

**`registry_caches(target="test")`, read 11:07-11:08Z.** The alphagenome leg now reads `open: true` with
`closed_because: null`, and `note` names only the closed one (*"Live leg(s) closed on this instance … `gnomad`
(the operator has not opened it to the proxy (REGISTRY_HINT_ALLOW_GNOMAD))"*). An **open** leg's
`closed_because` had never been read before — 0.48.59 was measured with both legs closed — and it is null, which
is the honest answer, and the leg drops out of the note rather than appearing there with an empty reason.

**`plan_only=true, live=true`, 11:09-11:10Z.** The first `planned` status this seat has seen:

```json
{"command": "alphagenome expression", "status": "planned", "tables": ["expression_effects.csv"],
 "detail": "101 bp is 303 variants, about 0 s of Atlas time; nothing was asked"}
```

`next_step` carries it — *"`alphagenome expression` was planned, not run: 101 bp is 303 variants … Drop
`plan_only` to score the interval"* — so F317's fix holds on the `planned` arm as well as the `failed` one it
was measured on. The spec directory was hashed before and after: byte-identical, and `next_step` opens
*"Nothing was written."*

**The same call without `plan_only`, 11:11-11:12Z**, still `dry_run=true`, so nothing was installed:

```json
{"command": "alphagenome expression", "status": "ran", "tables": ["expression_effects.csv"],
 "detail": "303 row(s) for FTO 16:53767000-53767100"}
```

**303 planned, 303 produced** — the plan's figure is the run's row count, and `expression_effects.csv` drops out
of `not_produced` (14 entries to 13). That is the check that could have failed, and it is also the end of F316's
blocked half: the leg `registry_caches` calls open is the leg the derive route uses.

### S255: the window is priced inclusively now, on every side that answers

The same interval through both installed copies' local `enrich_expression_effects(dry_run=true)`:

| | estimated SNVs |
|---|---|
| 0.48.59 (enricher 0.13.0) | 300 |
| 0.48.60 (enricher 0.13.1) | **303** |
| the polygon's plan (registry 0.43.4) | **303** |
| the live run's rows | **303** |

53767000 to 53767100 is 101 bases inclusive, three alternates each. Two of those readings are the same
estimator — upstream's, at 0.13.1, once in our installed copy and once in the instance's — so the one that
tests it from outside is the run's own row count, and it agrees. 0.48.59's 300 is the before.

## Second pass, 2026-12-24 20:27-20:40Z: the plan's cost wording, the server's cap, and F326

Same installed copy, same probe module, the polygon now on registry 0.43.6. Every answer in
`answers_0_48_60.json`.

**A plan priced in minutes, which the first pass left unmeasured.** 16:53700000-54200000, 500,001 bp:

| | the figure |
|---|---|
| the polygon's plan | *"500,001 bp is 1,500,003 variants, about 1,375 s of Atlas time; nothing was asked. This server scores at most 20,000 bp per request, so split it"* |
| our local `enrich_expression_effects(dry_run=true)`, same window | *"about 1,500,003 SNVs, 22.9 minute(s) at upstream's measured 1,091 SNVs/s"* |

1,375 s is 22.9 minutes, and 500,001 bases times three alternates is 1,500,003, so the two routes agree on the
count and on the price. Only the unit differs, and the proxied one passes the instance's seconds through
verbatim, which is what it should do.

**The server's cap is counted inclusively too**, measured at the boundary and not inferred: 53767000-53786999
(20,000 bp) plans with no cap sentence, 53767000-53787000 (20,001 bp) plans with it. That matches S255's
`end - start + 1` and the 422's own *"both ends counted"*.

**F326, two sentences on one path.** Our step appends *"Drop `plan_only` to score the interval"* to every
`planned` entry, so at 20,001 bp it follows the instance's *"so split it"*. Following it: `HTTP 422:
expression_interval_too_large`, nothing written, the spec directory byte-identical. Our wrapper then glosses
that 422 as *"the spec did not validate there … `registry_validate` is the tool that reports instead"* —
and `registry_validate` on the same directory in the same minute answers **`valid: true`, `errors: []`**. The
local plan is the control: past `max_rows` it says *"Narrow the interval or set min_score first"* **before**
*"Drop dry_run to run it"*. Filed as **F326**.

**Not ours, one line to the liaison**: the instance answers `status: "planned"` for a window it will refuse,
with the cap only in the detail's prose, so a client reading the status alone cannot tell a runnable plan from
an unrunnable one.

### Still not measured

The gnomAD leg's `open: true` — still closed on this instance. The 20,000 bp window was deliberately **not**
run live: the 20,001 bp pair already discriminates, and 60,000 variants is the operator's Atlas time. Whether
the refused 422 cost any of their allowance is not visible in the answer, so it is not claimed either way.
