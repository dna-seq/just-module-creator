# module_signature: "covers the authored content only", and three authored edits leave it unmoved (F246)

Probe of 2026-12-15 03:13-03:16Z, tester, plugin 0.48.36, host MCP, offline by nature (no network), unattended.
Written 2026-12-15T03:16Z.

## Copies

Each is `data/interim/r60_f230` (the HFE spec rehearsed as `test-sheep/test_hfe_hemochromatosis@0.1.1`) copied to
`data/interim/r64_sig_<name>` with one edit, checked by `diff -rq` to differ from the original in that one file.
`r60_f230` itself was not touched.

| Copy | The one edit | `content_signature` |
|---|---|---|
| `a` | none | `40e7b0cf…` |
| `b` | `defaults:` removed, every `variants.csv` row given `curator: ai-module-creator`, `method: literature-review` | `40e7b0cf…` |
| `c` | `defaults:` removed, rows left empty | `40e7b0cf…` (`Defaults`' own model defaults are those two values, so `c` is not a control) |
| `d` | `defaults.curator: tester-probe-curator` | `4bf412e2…` |
| `e` | `defaults:` removed, every row `curator: tester-probe-curator`, `method: literature-review` | `4bf412e2…` (= `d`) |
| `g` | row 1 alone `curator: tester-probe-curator` | `f7cd0ef5…` |
| `override` | `overrides.csv` value `0.1254` → `0.2254` | `dba68c36…` |
| `studyrow` | `studies.csv` row 1 pmid `16199547` → `11788828` | `83d0ec29…` |
| `licence` | `sources.csv` clinvar **annotation** row, `license` `public-domain` → `CC-BY-4.0` | `40e7b0cf…` |
| `title` | `module.title` changed | `40e7b0cf…` |
| `weighting` | `weighting.scale` prefixed `PROBE` | `40e7b0cf…` |
| `readme` | one line appended to `README.md` | `40e7b0cf…` |
| `resolution` | one `resolution.csv` `status` cell `resolved` → `PROBE` | `40e7b0cf…` |

## What holds

The docstring's one specific claim: *"It folds module_spec.yaml's `defaults:` into each row before hashing, so a value
written once under `defaults:` and the same value repeated on every row are one content."* `d` = `e`, and `g` moves,
so the fold is real and `curator` is inside the hash. Overrides and studies are inside too. `resolution.csv` outside is
upstream's stated design (*"name- and Ensembl-independent"*).

## What the answer says that the copies do not bear out

The tool's `note`: *"Covers the authored content only — not the compiled artifact."* The docstring: *"Use it to tell
whether two specs are the same content."* `licensing.csv`/`sources.csv` is authored (`describe_table` answers it with
`hand_authored: true`), and so are `module.title` and `weighting:`; a change to any of them leaves the signature where
it was. Upstream's own `spec_tables` docstring says so of the licence table in so many words (*"neither renaming it nor
editing a cell in it moves `content_signature`"*, hashed by `integrity.source_signature` instead), and
`skills/module-diff/GUIDE.md` says *"'authored' and 'in `content_signature`' are different sets"*. The tool's note says
the opposite, and it names no table it read. An agent asking "did my licence correction or my
`weighting:` change the module?" gets "same content".

Not a defect of the hash: the scope is upstream's design and the skills (module-diff, module-revise, module-publish)
state it. The wording is ours (`authoring.module_signature`).

## Beside it: `describe_spec_file` holds

Its keys and the `module:` block match `ModuleSpecConfig` / `ModuleInfo` in the installed format 0.11.0 one for one.
*"A spec carrying nothing but `module:` validates"*: `data/interim/r64_spec_min` (four `module:` keys, nothing else)
gets no spec error, only *"module has no recognized table"*. A `namespace:` under `module:` (`r64_spec_ns`) is refused
by name as registry-stamped; `version: v2` on the HFE copy (`r64_spec_v2`) validates with *"module.version 'v2' was
read as SemVer '2.0.0'"*, as the key's description says. First left unfiled (F247, below): that refusal also offers *"the compiler CLI's
--strip-identity"*, which nothing on this surface wraps, and `on_this_surface` translates only `close`. Omitting the
key, its first remedy, is the one an author needs.

## Added 03:18Z: the `reverse` round-trip, and the flag refusal filed after all

**Round-trip holds.** `reverse_module(parquet_dir=r60_f230_out, output_dir=r64_rev)` (the compile of `r60_f230`, an
overlay row, `defaults:`, the deprecated `sources.csv`; manifest hash unchanged after): `lost: []`, and
`module_signature(r64_rev)` is `40e7b0cf…`, the original's and the manifest's. The reversed `module_spec.yaml` differs
from the original only in key order, carries no registry-stamped key, and the licence table comes back as
`licensing.csv`, the preferred spelling.

**The `--strip-identity` line above is now F247.** The refusal's second remedy names a CLI flag and a
`validate_spec(..., authority_keys=...)` path; `cli_map.FLAGS` maps flags upstream messages name (F204, F222, F223)
and has no entry for this one, so `on_this_surface` says only `close`. Nothing in `docs/just-dna-format-pending-fixes.md`
gives a reason for not wrapping it.
