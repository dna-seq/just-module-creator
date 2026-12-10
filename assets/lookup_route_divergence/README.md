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
