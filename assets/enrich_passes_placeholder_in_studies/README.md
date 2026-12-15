# enrich_module goes green over a `<<REPLACE>>` in studies.csv (F241)

Probe of 2026-12-15 02:54-02:55Z (by the runs' timestamps and `date -u`), tester, plugin 0.48.36 (format and compiler 0.11.0), host MCP, unattended.
Written 2026-12-15T02:55Z.

## The claims

- `get_template`: *"That placeholder is rejected before type coercion by every loader — including enrich — so a
  half-filled table fails loudly on exactly the rows still to do"*.
- `enrich_module`: *"Curate first — a `<<REPLACE>>` anywhere makes this refuse, deliberately"*.

## Reproduce

Copy `assets/reference_examples/hfe_hemochromatosis` twice and change one cell in each, the cell
`get_template(stub=true)` marks for that table:

| Copy | Cell set to `<<REPLACE>>` | lint_rows | validate_module (strict) | enrich_module (offline) | compile_module |
|---|---|---|---|---|---|
| `r62_stub_v` | `variants.csv`, the first rs1800562 row's `genotype` (was `A/A`) | (not run) | refused, line 9 | **refused**, `success: false`, the placeholder named | (not run) |
| `r62_stub_s` | `studies.csv`, the first rs1800562 row's `pmid` (was 10381492) | error, "still a template stub" | refused, line 20 | **`success: true`**, `resolved: 12`, no word of the placeholder | refused (best-effort too), line 20 |

The green run wrote `resolution.csv`, `clin_sig_authority_calls.csv`, `clin_sig_concordance.csv`, the ClinVar
row of `sources.csv` (`dataset` clinvar_2026-06-27 → clinvar_2026-11-29) and `verification.json` over the
half-filled spec.

## What it means

Nothing wrong ships: lint, validate and compile all refuse the row. What breaks is the promise that enrich is one of
the gates, and the order the skills teach from it ("curate before you enrich"): a studies table started from
`get_template` with its PMIDs still to find enriches cleanly, and the author learns of the stub only at validate.
Only `studies.csv` was tried; which other tables enrich does not load is not measured here.

## Widened, 2026-12-15 03:02-03:04Z

A copy of `assets/reference_examples/cyp2c19_star_alleles` (`r62_stub_af`) with `allele_function.csv` line 3's
`allele` (`*10`) set to `<<REPLACE>>`, a cell `get_template(allele_function.csv, stub=true)` marks:
`validate_module` refuses it (line 3, `allele`); `enrich_module(offline=true)` answers `success: true`,
`resolved: 35`, no word of the stub. So the gap is not one table: of the three placements tried, only
`variants.csv` stops enrich. No upstream document was found making the promise (`../just-dna-format/docs`, the
enricher's `--help`): the claim is ours.

## Recheck on 0.48.37 (2026-12-15 17:02-17:05Z, host MCP, installed copy)

Fresh copies `r66_stub_s`, `r66_stub_v`, `r66_stub_af`: `enrich_module(offline=true)` refuses each, "Nothing was
written", and every file's hash is unchanged. F241 holds for the tables.

**F251, two residuals of the fix (`passes.placeholder_cells`):**

1. **`module_spec.yaml` is not scanned.** `r66_stub_title`, the HFE reference (30080cf) with `module.title` set to
   `'<<REPLACE>>'`, the stub `scaffold_module` itself writes: `enrich_module(offline=true)` answers `success: true`,
   `resolved: 12`, no word of the stub, and rewrites `resolution.csv`, both ClinVar sidecars, `sources.csv` and
   `verification.json` (5 of the copy's files changed by hash). `validate_module` refuses the same copy
   (*"unreplaced template placeholder '<<REPLACE>>' in module_spec.yaml: module.title"*). The description still says
   *"a `<<REPLACE>>` anywhere makes this refuse"*.
2. **Its row number is the third convention.** On `r66_stub_s` the refusal says `studies.csv:19:pmid`. Line 19 of
   the file is `rs1256311452,…,28492532`; the stub is on line 20, which `validate_module` names (*"studies.csv line
   20"*). `lint_rows` on the same two rows names it `row: 1, line: 3` (0-based row, 1-based line). The refusal says
   "`lint_rows` names each", and `table:N:column` reads as a file and line.

## Recheck on 0.48.38 (2026-12-15 17:45-18:16Z, host MCP, installed copy)

F251 holds as fixed. Fresh copies `r68_stub_title` and `r68_stub_s`: `enrich_module(offline=true)` refuses
*"unreplaced template placeholder '<<REPLACE>>' in module_spec.yaml: module.title"* and *"studies.csv line 20:
pmid"*, each with *"Nothing was written"*, and each directory's sha256 list equals the one taken before the call.
