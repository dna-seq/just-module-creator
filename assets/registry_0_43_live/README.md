# Registry 0.43 read live from the polygon, and what 0.48.59 actually changed on these calls

Run 2026-12-24 03:11-03:40Z by the tester on the installed **0.48.59** and **0.48.58**, own stdio server,
against the polygon. `registry_health(target="test")` first: version **0.43.1** (the changelog's line says
0.43.0), `mode: "test"`, `mode_matches_target: true`, `contract_compatible: true`,
`server_format`/`client_format` 0.13.0. Every answer quoted here is in `answers_0_48_59.json`, trimmed to the
fields cited.

## `drafted_from`: three of its four states have a live example

The changelog says production answered 502 during its deploy, so it was never read live. Read on the polygon,
four `test-sheep` modules (03:26-03:28Z):

| module | `drafted_from` |
|---|---|
| `test_clawbio_pgx_cyp2c19` | `[{"source": "cpic", "dataset": "cpic_snapshot_b0ffd4c6f010"}, {"source": "pharmvar", "dataset": "pharmvar_snapshot_56d4125c2ce4"}]` |
| `longevity_2026` | `[{"source": "clinvar", "dataset": null}]` |
| `test_hfe_hemochromatosis` | `[{"source": "clinvar", "dataset": null}]` |
| `test_fto_bmi_trace` | `[]` |

So a populated `dataset`, `dataset: null` (*"the release went unrecorded"*) and `[]` (*"the ledger names no
source"*) are all seen. **`drafted_from: null`** — nobody can say — has no live example here; a 404 does not
count as one (`test_fto_plan_probe` is a draft upload, never published, and answers
`Registry error: HTTP 404: module_not_found`).

## `remote_derive`'s `skipped` plan: the behaviour is 0.48.58's, the instance's word is 0.43's

The same call on both installed copies against the same 0.43.1 instance
(`namespace="test-sheep"`, `name="test_fto_plan_probe"`, `plan_only=true`, `live=true`,
`passes=["alphagenome expression"]`, `gene="FTO"`, `chrom="16"`, `start=53767000`, `end=53767100`;
0.48.58 at 03:25Z, 0.48.59 at 03:40Z):

**Every field of the two answers is equal**, `passes_report` and the whole 847-character `next_step` included.
`diff -r` over the two installed trees shows `tools/proxy.py` — where `remote_derive` lives — differs only by
the `registry_caches` note's `closed_because` block. So F317's fix in 0.48.58 already leads the step with any
status that is not `planned`; what changed with 0.43 is the instance's word, `failed` → `skipped`, and its
fuller sentence.

## `closed_because` is the client's, the closed leg is the instance's

`registry_caches(target="test")` on 0.48.59 gives both live legs `open: false` **with** `closed_because`:

- `gnomad` — *"the operator has not opened it to the proxy (REGISTRY_HINT_ALLOW_GNOMAD)"*
- `alphagenome` — *"the operator opened it (REGISTRY_PROXY_ALPHAGENOME), but this server has no Atlas client:
  the enricher's `atlas` extra is not installed here"*

and the note ends *"Live leg(s) closed on this instance, so the passes that need them skip it: …"*. The same
call on **0.48.58** against the same instance reads `open: false` for both legs and carries **no**
`closed_because` — the 0.42 client drops the field. Both legs are closed here, so an **open** leg's
`closed_because` (null, or the empty string) is unmeasured.

The alphagenome sentence is word for word the one `remote_derive` gives for the skipped pass, which is what
closes F316's contradiction: one reason, both surfaces.
