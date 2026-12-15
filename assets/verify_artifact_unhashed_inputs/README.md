# verify_artifact: what it re-hashes, and what it calls a signature check (F244, F245)

Probe, 2026-12-15 03:08-03:09Z (times from `date -u`), plugin 0.48.36 installed copy, host MCP, unattended, tester
seat. No module is committed here: the subject is the polygon rehearsal `test-sheep/test_hfe_hemochromatosis@0.1.0`
(downloaded on 2026-12-14 with `registry_download(target="test")`), and a local compile with a `logs/` folder.

## Recipe

Copy the download once per change; record `sha256sum` of every file beside each copy; call
`verify_artifact(module_dir=COPY)`; check the copy's hashes again (all unchanged: the tool is read-only, as annotated).

| copy | change | `verified` | message |
|---|---|---|---|
| ctl | none | true | Digests verified |
| parquet | one byte of `weights.parquet` flipped | **false** | artifact hash mismatch for weights.parquet |
| input | `variants.csv` row 1: `risk` → `protective`, conclusion rewritten | true | Digests verified |
| readme | `README.md` + "clinically validated for diagnosis" | true | Digests verified |
| derived | `resolution.csv`, one byte | true | Digests verified |
| noinput | `module_spec.yaml`, `variants.csv`, `studies.csv` deleted | true | Digests verified |
| extra | an unlisted `weights_extra.parquet` added | true | Digests verified (not filed: not part of the artifact) |
| manifest | identity → `dna-seq/hfe_official@0.1.0`, new `curator`; `require_marketplace=true` | true | returns the forged `canonical_id` |
| logs (local compile) | `logs/run.log` + one line | true | Digests verified |
| local compile, `require_marketplace=true` | none | false | compiled_by is None — untrusted (as upstream documents) |

Signature legs (F245): on ctl with any `public_key`, or `""`: `verified: false, signature_checked: true`,
"public_key pinned but manifest carries no signature". On the parquet copy with a key: `signature_checked: true`
beside the hash mismatch, which upstream raises before reaching the signature step.

A first manifest edit with a malformed `authorship` entry came back as a raw pydantic error from the tool (two
validation errors for `ModuleManifest`); not filed, a manifest that does not parse is refused either way.

## What it broke on the old behaviour

On 0.48.36: everything in the table marked true beyond ctl and extra. The tool's description says "Re-hash every file
in a compiled artifact"; only `artifact.files[]` (the parquets) is re-hashed. Upstream's `verify_manifest` has
`check_inputs`, `check_logs`, `check_derived`, `check_readme`, `check_logo` and `check_provenance`; the wrapper sets none.
Recheck at the lead's fix on fresh copies of the same download, expecting the input, readme, derived, noinput and logs
rows to fail (or the description to say what is not checked), and `signature_checked` to be false where no signature
was compared.
