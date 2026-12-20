# CYP2C9 sites with no reference base (issue #9)

The CYP2C9 half of a CPIC-drafted statin module of ours, enriched on 2026-12-20 with enricher 0.11.0 from an
empty `resolution.csv`. It is the case behind issue #9, RM155 and upstream compiler S221 (our F285).

**What it broke on 0.11.0, before 0.48.45.** Ten `resolution.csv` rows come back `status=resolved` with empty
`ref` and `alts`. Four are sites authored by coordinate (`10:94938788`, `10:94947907`, `10:94949163`,
`10:94972123`). Six are live rsIDs whose rows came back `source=cache` with no base: rs2031306438, rs2493007059,
rs1589405327, rs2492591664, rs2032054912 and rs147665916. The compiler's team says its Ensembl lane does carry
a REF for these six, so the empty `ref` is not the lane lacking a record (their RM592 to RM595, S221's answer). `enrich_module` said `unresolved: []`, and
`compile_module(strict=true)` and `registry_check(offline=true)` both read green. In the compiled
`haplotypes.parquet`, 12 of 88 sites have a null `ref`. The two besides those ten are indels authored at a start
the resolution table spells differently: rs1304490498 (94942213 against 94942205) and rs9332131 (94949283 against
94949281). They go null at the compiler's join.

A haplotype carries `ref` at any site of its gene that it does not list (the format's rule for `haplotypes.csv`,
upstream S118). Read that way over the compiled tables, 1 of 93 alleles is placeable (`*1`), and 1 of 2,850
distinct pairs is reachable (`*1/*1`). The count is a reading of the rule, not a consumer's caller.

**What holds now.** `audit_module`'s `haplotype_sites_without_ref` names the ten sites, the 90 defined haplotypes
they leave unplaceable and the 2,844 pairs naming one. `enrich_module` carries the same line. The two indel sites
are out of its scope, and the signal says so.

Files: `haplotypes.csv`, `diplotypes.csv` and `allele_function.csv` are the module's CYP2C9 rows. `resolution.csv`
holds the rows for the sites those name, as the run wrote them. `licensing.csv` is the module's own.
`module_spec.yaml` is cut down and `test_`-prefixed so it is never mistaken for a module to publish.
