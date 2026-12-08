# `test_egfr_civic`: `draft_from_civic` on a gene the snapshot does not carry

A reference example from the tester seat's probe on 2026-12-07, plugin 0.48.28 on just-dna 0.10.0, stdio on the
installed plugin. Only `module_spec.yaml` is here: the probe is what the drafter writes into an empty spec, and for
this gene it writes nothing. The name is `test_`-prefixed; it is not a catalog candidate.

## What it found: F189 (`docs/dogfooding.md`)

`draft_from_civic(spec_dir=COPY, genes=["EGFR"], use="commercial")`, online or with `offline=true`, answers
`candidates: 0`, `tables: []`, no warning, `withheld: {"gene_not_requested": 507}`, and a `next_step` asking the
author to curate stubbed cells. The local CIViC snapshot (`civic_01-Nov-2026`) is germline-only: 507 records, 476
of them VHL, with 4160 somatic rows dropped (`release.json`, `non_germline_origin`). EGFR's evidence in CIViC is
somatic, so the snapshot has none, and nothing in the answer or the docstring says so.
**Fixed in 0.48.29**: the answer warns that `civic_01-Nov-2026` holds nothing for the genes asked and is
germline-only (4160 somatic rows dropped), and `next_step` says nothing was drafted.

## Control

The same call with `genes=["VHL"]` drafts 120 rows offline (138 more wait on the ClinGen Allele Registry, which
offline does not consult) and 204 online.

## Reproduce

Copy this directory and make the call above; compare with `genes=["VHL"]`.
