# What a compile says about who compiled it

The probe of `compile_module`'s `built_with`, issue
[#12](https://github.com/dna-seq/just-module-creator/issues/12)'s fix, released in 0.48.46, run on the
installed copy from the host's MCP server on 2026-12-21 16:00-16:01Z. It records `F298`.

The module is `data/interim/r82_quote`, the copy of `assets/fto_bmi` that the RM149 probe wrote a
`provenance_quote` and a `curator` into (`assets/quote_write_checked`), compiled strict into
`data/interim/r82_quote_build`. Nothing in `assets/` holds the artifact: it is three parquet files and
a manifest, rebuilt in seconds from the spec.

## What held

- `success: true`, three weight rows, `fully_resolved: true` over `resolution_subjects: 3`,
  `resolution_mode: strict`, no errors.
- **`built_with` names four releases**, and they are the ones the release notice named:
  `just-module-creator 0.48.46`, `just-dna-format 0.12.1`, `just-dna-compiler 0.12.0`,
  `just-dna-enricher 0.12.0`. `toolchain` still names only `polars 1.44.2` and `python 3.14.8`, as its
  own description says.
- The two warnings are the honest ones and both are `actionable`: the `verification.json` written
  before the quote landed is stale (the attestation's bytes differ from the compiled bytes, so the
  manifest records no verification rather than claiming a pass), and the module records no closure.
  Writing a cell invalidated an attestation and the compile said so without being asked.

## What did not: F298

`manifest.json` — the file a consumer downloads — carries `compiler_version` and `toolchain` and
`compiled_by: null`, and the string `built_with` appears nowhere in it. Upstream's compile takes
`compiled_by` as a *"Provenance tag for the manifest"*; `_shared.compile_pinned` passes
`resolve_with_ensembl`, `ensembl_cache` and `strict`, and nothing else. So the session's author now
learns which cached plugin copy served the compile, and the artifact still does not say.
