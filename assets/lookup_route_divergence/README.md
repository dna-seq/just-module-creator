# lookup_route_divergence: one rsID, two routes, two answers

A tester probe of 2026-12-10 (F191, F192 in `docs/dogfooding.md`). No module here: the subject is one call,
`lookup_variant(rsid="rs2152382691")`, the rsID that `assets/dbsnp_withdrawn_rsid` carries. dbSNP's own record
(`api.ncbi.nlm.nih.gov/variation/v0/refsnp/2152382691`, read the same day) holds it as `unsupported_snapshot_data`,
last updated in build 157, alleles `NC_000006.12` position 56464723 (0-based) `C>A`.

The four answers, each through a fresh stdio server (the `call.py` recipe in `docs/UX_TESTER.md`):

| File | Server | Route |
|---|---|---|
| `local_0.10.json` | main, plugin 0.48.29, just-dna 0.10.0 | local snapshots, online |
| `registry_0.10.json` | the same | `JUST_DNA_PIPELINES_CACHE_DIR` an empty directory, so the registry (polygon) answers |
| `local_0.11.json` | `adopt-0.11` at 6f939a5, just-dna 0.11.0 | local, online |
| `registry_0.11.json` | the same | registry, as above (byte-identical to the 0.10 one) |
| `registry_hit_rs1065852_0.10.json` | main, 0.48.29 | registry, `rsid="rs1065852", ambiguity=true`: a snapshot hit, still `rsid_state: null` with the `offline:` line (the local route answers `live`) |

What each shows:

- **F191.** Every local answer says `rsid_state: "live"`, from a live dbSNP eutils call, for an rsID dbSNP classifies
  unsupported. On 0.11 the same server's `enrich_module` writes `rsid_status=withdrawn` for it (F190's run), so one
  install gives two answers on one rsID depending on which tool the agent asked.
- **F192.** The registry answer has no locus (`loci: []`, "position remains unset"), carries the enricher's
  `offline: rsID currency and frequencies were not checked` on a call made with `offline: false`, and is labelled
  `route.answered_by: "registry"`. The local answer places it at `6:56464724 C>A` from live Ensembl REST. The tool's
  description says `local_online_after_registry_miss` means no snapshot served it; here none did, and the label
  says the registry answered.

The control: rs1065852 (CYP2D6\*10) and rs6471 (CYP21A2), which Ensembl maps to chr22 or chr6 plus five or four alt
scaffolds each, came back with one primary locus and `ambiguous: false` on both routes, so the description's
"more than one locus means paralogous or pseudoautosomal" holds for alt-scaffold mappings: they never arrive.

## Recheck of F192 on main 41bce45 (unreleased), 2026-12-10

| File | Call (registry route, empty cache dir) | Answer |
|---|---|---|
| `registry_miss_41bce45.json` | `rsid="rs2152382691"` | `local_online_after_registry_miss`, placed at `6:56464724 C>A`: F192 fixed (F195: its `why` opens with the old claim) |
| `registry_hit_rs1065852_41bce45.json` | `rsid="rs1065852", ambiguity=true` | `registry`, one locus, `why` says currency was not asked: fixed |
| `registry_coord_bf565ae.json` | `chrom="22", start=42130692, ref="G", alts="A"`, code before the fix | `registry`, `loci: []`, ClinVar `drug_response` |
| `registry_coord_41bce45.json` | the same, after the fix | a "miss", live fallback, `clin_sig: []` (F193) |
| `local_coord_41bce45.json` | the same, local route | `local`, `loci: []`, ClinVar `drug_response`, PubMind conflict as a `warning` (F194: `info` on the registry route) |

`frequencies=true` on the registry route falls back live for a hit too (`HTTP 422` on an empty `start`), which the
lead handed to the liaison as the registry's. The pre-fix run used `git archive bf565ae src` on `PYTHONPATH` over
main's venv.

## Recheck of F193, F194, F195 on main b906956 (unreleased), 2026-12-10

| File | Call (registry route, empty cache dir) | Answer |
|---|---|---|
| `registry_coord_b906956.json` | `chrom="22", start=42130692, ref="G", alts="A"` | `registry`, `loci: []`, ClinVar `drug_response` (2 stars) kept, as before 41bce45: F193 fixed. The PubMind conflict is a `warning` with `column: clin_sig`, as on the local route: F194 fixed |
| `registry_coord6_b906956.json` | `chrom="6", start=56464724, ref="C", alts="A"` | `registry`, no miss, ClinVar's empty answer said as such: F193's second case fixed |
| `registry_miss_b906956.json` | `rsid="rs2152382691"` | `local_online_after_registry_miss`; `why` says the snapshots *were asked*, then that the registry could not serve it: F195 fixed |

`rsid="rs1065852"` (the hit control) answered as at 41bce45, with the finding's level and column now kept.

## Recheck at the release, plugin 0.48.30 (tag v0.48.30), 2026-12-10

The installed plugin copy, through a fresh stdio server (`call.py` with `--project` at the installed copy), the same
four calls on the registry route. Each answers as on b906956: F192, F193, F194 and F195 hold in the release.

| File | Call | Answer |
|---|---|---|
| `registry_coord_0.48.30.json` | `chrom="22", start=42130692, ref="G", alts="A"` | `registry`, ClinVar `drug_response` kept, PubMind conflict a `warning` on `clin_sig` |
| `registry_coord6_0.48.30.json` | `chrom="6", start=56464724, ref="C", alts="A"` | `registry`, ClinVar's empty answer said as such, no miss |
| `registry_miss_0.48.30.json` | `rsid="rs2152382691"` | `local_online_after_registry_miss`, placed at `6:56464724 C>A`; `why` says the snapshots were asked |
| `registry_hit_rs1065852_0.48.30.json` | `rsid="rs1065852", ambiguity=true` | `registry`, one locus, currency not asked said in `why` |
