# Reference examples, copied from just-dna-format

`hfe_hemochromatosis/`, `cyp2c19_star_alleles/`, `metaprs_cad/` and `hirisplex/` are just-dna-format's own reference
examples, copied unchanged from its tag `v0.15.0` (2026-12-27, with the 0.15 adoption: of the four only
`cyp2c19_star_alleles/` moved since `v0.14.1`, its licensing sidecar and README, as RM723 re-drafted CPIC's examples
under 0.15's terms).

- `hfe_hemochromatosis/` and `cyp2c19_star_alleles/`: the suite measures `compare_modules`, the checks,
  `study_facts` and `record_override` on them.
- `metaprs_cad/`: the one reference example that binds a PGS Catalog score (PGS002262 in `pgs.csv`, its stored
  terms in `catalog_score_terms.csv`) beside a local model drafted from the paper's supplement. The suite measures
  compare's `catalog_terms_signature` on it: upstream's manifest builder against our replay, and one changed weight
  moving that fact and no other.
- `hirisplex/`: HIrisPlex's eye-colour model, a multinomial class model in `model_terms.csv` and `meta.csv` with no
  `variants.csv` and no `pgs.csv`. The suite runs it through `validate_module`, a strict `compile_module` and
  `reverse_module`, and reads the empty `scoring` block it compiles to.

They are copied rather than read from a sibling checkout because that checkout follows upstream's trunk:
on 2026-11-06 it re-derived these examples in the 0.8 format, and our installed 0.7 compiler refused the
new `resolution.csv` columns, failing five tests that had nothing to do with the change under test.

**When the `just-dna-format` floor in `pyproject.toml` moves to a new minor, copy them again** from the
tag of the release adopted:

    git -C ../just-dna-format archive vX.Y.Z reference_examples/hfe_hemochromatosis \
        reference_examples/cyp2c19_star_alleles reference_examples/metaprs_cad \
        reference_examples/hirisplex | tar -x -C assets/
