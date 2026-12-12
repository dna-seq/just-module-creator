# `draft_from_pubmind` on a real module (HFE)

A tester probe of 2026-12-12, plugin 0.48.31 (just-dna 0.10.0), host MCP, run unattended. `draft_from_pubmind` had
never been probed. Its docstring: *"**Its licence is unknown, so today this always skips.** ... this returns
`skipped=true` and writes nothing whatever you pass."* Run on a copy of `assets/reference_examples/hfe_hemochromatosis`
(`data/interim/r36_hfe_pm`, not committed), `genes=["HFE"]`, `use="commercial"`, default `clin_sig` and
`min_confidence`.

## What it did

| Call | `skipped` | Result |
|---|---|---|
| `dry_run=true` | `false` | 55 candidates; 15 rows would be added; 7 withheld as contested, 33 outside `clin_sig` |
| `dry_run=false` | `false` | the same 15 rows written (not kept here: PubMind's table is CC-BY-NC-ND, so the rows stay in the uncommitted copy) and a `pubmind` licence row (`licensing_row.diff`): `CC-BY-NC-ND-4.0`, `commercial_use=false`, `declared_use=commercial` |

Each row carries `genotype=<<REPLACE>>` and a `clin_sig` PubMind's model extracted; the warnings name the 15 allele
pairs to decide. Upstream's warning in the same answer: *"PubMind states nothing at 265 of the 306 position(s) ClinVar
attributes to HFE."*

## What it broke on

- **F204.** It does not skip; it wrote 15 rows under a `commercial` declaration from a source whose terms forbid sale,
  said only in a warning. Our docstring and `skills/module-draft/GUIDE.md` still say it always skips. Upstream changed
  in `pubmind_draft.py` once WGLab stated the terms (2026-09-28): the terms are reported and the draft goes ahead.
- **F205.** `source_findings` says *"306 of 41 position(s) the corpus speaks about could be mapped to a coordinate;
  the rest name a variant this pass could not place."* `mapped_positions` (306) is ClinVar's HFE positions and
  `spoken_positions` (41) is where PubMind has a record; they are not a numerator and a denominator.

Not checked: that a compile under `commercial` refuses the PubMind licence row, as upstream says. The placeholder
genotypes stop any compile first.

## Reproduce

Copy the HFE reference example, `draft_from_pubmind(spec_dir=<copy>, genes=["HFE"], use="commercial")`.
