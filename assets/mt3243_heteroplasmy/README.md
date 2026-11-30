# `test_mt3243_heteroplasmy`: blood heteroplasmy of m.3243A>G, and what authoring it found

A reference example from the tester seat's probe on 2026-11-30, plugin 0.48.24 on just-dna 0.9.0, through the
host's MCP wire. It is the first `heteroplasmy.csv` module authored here: one mtDNA variant (MT-TL1, m.3243A>G,
`NC_012920.1`), measured as an allele fraction in blood, two bins sharing a bound and the sentinel row. The name
is `test_`-prefixed so the registry's test-data sweep collects a rehearsal of it. It is a probe, not a catalog
candidate.

## The module

| blood allele fraction | direction | reading |
|---|---|---|
| 0 to 0.03 | unknown | below the study assay's detection; blood levels fall with age, so carrying it is not ruled out |
| 0.03 to 1 | risk | detected; a higher level tends to mean more disease burden, with a wide spread between people |
| not measured | unknown | the sentinel |

**Why only one bound.** The source, Grady et al. 2018 (PMID 29735722), measured 242 carriers and reports a
continuous relationship between level and disease burden, with no clinical cutoffs. The 0.03 bound is the
sensitivity the paper states for its pyrosequencing assay ("level of test sensitivity > 3% mutant mtDNA"), not a
clinical threshold. Reading a WGS `FORMAT/AF` against a pyrosequencing limit is an authoring choice, recorded in
`logs/authoring.log`. The two bins share 0.03 on a continuous axis, so a measurement of exactly 0.03 belongs to
the higher bin, as `describe_table` says. The `provenance_quote` in `studies.csv` was located verbatim in the
fulltext by the agent named in `curator`.

## What it found (findings in `docs/dogfooding.md`)

- **F179** (format `S169`): `lookup_variant` keyed by coordinate (MT:3243 A>G, and HFE C282Y at 6:26092913)
  lists `clinvar` under `checked` and returns no ClinVar call, while the rsID key returns pathogenic. The
  enricher's lookup, passed through unchanged.
- **F180** (format `S170`): bins that name no variant (no rsID, no coordinate) lint clean and compile strict.
  The one warning says the table "joins by rsID only" and to run enrich, and neither applies.
- **F181**: with an rsID from another chromosome on the rows, `enrich_module` answers a clean success while the
  `resolution.csv` it writes marks the row `different_event`; only the compile says so.

## What held

- **Bounds:** a shared bound on a continuous axis is clean, a real gap is warned (`no bin covers (0.02,
  0.03)`), an overlap is an error, bounds outside [0, 1] are errors, a missing sentinel is warned, and
  `quantised` on an allele fraction flags the off-grid bound and reports no interior gap, as documented.
- **Checks reach this table:** on rows keyed by coordinate alone, `enrich_module` reports a wrong `ref`
  (`authored ref 'C' disagrees with GRCh38 MT:3243, which is 'A'`), and the polygon's `registry_check` blocks it,
  also on a copy never enriched locally. `enrich_literature_pass` reports a nonexistent `pmid` on a bin. An rsID
  whose locus contradicts the row's coordinate is reported at compile, as a warning; `enrich_module` says nothing
  about it (F181).
- **Build:** strict validate and strict compile agree, with 3 positional rows, all placed. The polygon's
  `registry_check` (`test-sheep/test_mt3243_heteroplasmy`) gives `verdict: true` with the same
  `content_signature` as the local compile.
- **Drafters:** `draft_from_mitomap` drafts nothing for MT-TL1 (31 rows withheld as ClinVar's, 6 unrated), and
  `draft_from_clinvar` drafts 12 MT-TL1 variant rows with the note that a heteroplasmic level belongs here. The
  variant itself was not drafted into this module, because a bin table carries its own identity.

## Reproduce

`validate_module(spec_dir="assets/mt3243_heteroplasmy")`, then `compile_module` with `strict=True`. For F179:
`lookup_variant(chrom="MT", start=3243, ref="A", alts="G")` beside `lookup_variant(rsid="rs199474657")`. For F180:
empty `rsid`, `chrom`, `start`, `ref` and `alts` in `heteroplasmy.csv` and compile.
