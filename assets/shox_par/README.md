# `test_shox_par`: two pseudoautosomal SHOX rsIDs, and what one rsID at two loci does to a module

A reference example from the tester seat's probe on 2026-12-01, plugin 0.48.25 on just-dna 0.9.0, through the
host's MCP wire. It answers the dogfooding item "an rsID mapping to several loci, where a key that works for
one instance stops working", for the pseudoautosomal case. The name is `test_`-prefixed so the registry's
test-data sweep collects a rehearsal of it. It is a probe, not a catalog candidate.

## The module

Two SHOX variants ClinVar calls pathogenic (2★) for Leri-Weill dyschondrosteosis, each keyed by rsID alone,
one heterozygous genotype each:

| rsID | dbSNP places it at | `resolution.csv` places it at |
|---|---|---|
| rs137852556 | X:640851 and Y:640851 (PAR1) | X:640851 |
| rs137852552 | X:641037 and Y:641037 (PAR1) | X:641037 |

PAR1 is diploid in every karyotype, so a heterozygous genotype is valid for men too. The study rows are
ClinVar's own citations for each variant, titles read back with `literature_search`; neither fulltext could
be retrieved, so `provenance_quote` is empty rather than filled with anything unread (`logs/authoring.log`).

**How the subject was found.** Not through the plugin: a DuckDB scan of the local Ensembl snapshot
(`ensembl-variation-2026_07_13-vep116.0`) for rsIDs with more than one locus, over all 2,642,256 ClinVar
rsIDs plus those in `assets/pgx`. It found 640, and every one is pseudoautosomal (626 in PAR1 at one position
on X and Y, 14 in PAR2 at a different position on each). None at two genuinely distinct places, so the
paralogous half of the item stays open (`docs/dogfooding.md`).

## What it found (findings in `docs/dogfooding.md`)

- **F182**: `enrich_module` keeps the X spelling and answers `warnings: []`. Upstream reported the choice
  (`par_twins_dropped` names both Y loci) and our report drops it, while `SYMPTOMS.md` says the line is
  printed and both it and `module-enrich` name a `--keep-par-twin` no tool takes.
- **F183**: the same rsID authored at `Y,640851` is called *"a different variant"* by `enrich_module`
  (`authored_event: different_event`) and *"reference disagreement"* by the strict compile and the
  polygon's `registry_check`, which both refuse. Refusing is right (X is what a VCF carries); the reason is
  false, and nothing says to use the X spelling. Best-effort keeps the row at Y in `weights.parquet`.
- **F184**, found while drafting: `draft_from_clinvar` for SHOX wrote 60 study rows, 29 citing the ACMG 2015
  interpretation guideline (PMID 25741868) and 5 a variant-scoring methods paper (26467025), neither of which
  names a SHOX variant.
- **F185**, found reading `resolution.csv`: `placement_verdict` is `unplaced` on both rows, although ClinVar
  holds the authored C>T at each, because each row also lists an alt ClinVar lacks; a multi-allelic control
  whose alts ClinVar all holds (rs421016) reads `same_event`.

## What held

- `lookup_variant(..., ambiguity=true)` flags both rsIDs as ambiguous and lists X and Y.
- rsID-only and X-authored rows enrich clean and compile strict, both to X:640851 (the X-authored copy narrows `alts` to the authored T). The polygon's
  `registry_check` (`test-sheep/test_shox_par`) gives `verdict: true` with the local compile's
  `content_signature` (`sha256:9364b570…`).
- One row on X and one on Y for the same rsID and genotype is refused at lint as a duplicate key, which is
  right for one place.
- `check_identifiers` raises no `gene_locus_conflicts` for SHOX on a Y-authored row, with
  `gene_locus_check_skipped: null`: SHOX sits on both, so there is no conflict to report.

## Reproduce

`compile_module(spec_dir="assets/shox_par", output_dir=..., strict=True)` uses the committed `resolution.csv`.
For F182, copy the authored files without `resolution.csv` and run `enrich_module`; for F183, set
rs137852556's row to `Y,640851,C,T` and enrich, then compile.
