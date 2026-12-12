# `draft_from_clinpgx` on CFTR and MT-RNR1: F508del's carrier genotypes skipped

A tester probe of 2026-12-12 ~05:10Z, plugin 0.48.31 (just-dna-enricher 0.10.0), ClinPGx snapshot
`clinpgx_2026-08-05` (built 2026-09-03, `/data/just-dna-cache/clinpgx`), host MCP, run unattended. The module was a
fresh `scaffold_module(kinds=["pharm_variants"], rows=0)` under `data/interim/r38_clinpgx` (not committed: the rows
are ClinPGx's, CC-BY-SA-4.0 with a no-sale clause). The two genes are the ones the docstring names as repaired:
*"Below 0.6.3 ... `CTT/CTT` ... and the bare haploid spelling ClinPGx uses for mtDNA were declined, costing CFTR
F508del and every MT-RNR1 annotation (upstream S44)."*

## What it answered

- `use="commercial"`: refused before fetching, naming the no-sale clause. Holds. (Its remedy is spelled as a CLI flag,
  *"Use --use non-commercial"*, on the MCP surface.)
- `use="non-commercial"`: `added: 309` (CFTR 261, MT-RNR1 48), a `clinpgx` licence row with `declared_use=non_commercial`,
  and two warnings, one of them *"14 annotation(s) skipped: naming a structural allele (del/ins/dup) ... ClinPGx
  publishes none [no length] ... Add the length by hand if you know it."*
- MT-RNR1: haploid genotypes (`A`, `G`, `T`, and `CCCCCCC` for rs1556422499's 961delT+C(n)) drafted. Holds.
- rs113993960 (F508del): **7 rows, all `CTT/CTT`**, the genotype without the variant. The snapshot holds 21 for it:
  7 `CTT/CTT`, 7 `CTT/del`, 7 `del/del`. The 14 skipped as structural are exactly the carrier rows. The drafted
  `CTT/CTT` conclusions say *"as compared to patients with the CTT/del or del/del genotypes"*, rows the draft does
  not hold.

## What it broke on

- **F214.** The carrier genotypes of F508del are dropped as a structural allele of unknown length. The deleted
  allele is the record's own `CTT`, three bases, written in the same genotype string. The warning names no rsID, and
  the docstring says F508del is what the widening recovered.
