# One `registry_check` answer, two opposite remedies for the same rsIDs

**F284**, found while probing RM154 on 0.48.43. The new `unresolved_causes` and `unresolved:` lines
work: put five rsID-only rows to the polygon and the registry's own causes come back, each with the
remedy that fits it. The trouble is the line above them.

`variants.csv` here is the probe: no `chrom`, `start`, `ref` or `alts` anywhere, so resolution rests
on the rsID and each genotype has to fit what the source offers. Two cannot:

- `rs429358` genotype `A/G` — the complement of the real `T>C`, so it fits only on the other strand;
- `rs2152382691` genotype `A/G` — alleles the source does not offer there (it offers `C>A`).

`registry_check(..., strict=true)` on the polygon, 0.48.43, 87 s:

```
errors:   "strict compile: 2 variant(s) have unresolved genomic positions after resolution:
           rs2152382691, rs429358. A partial artifact would not be byte-reproducible; inject a
           complete Ensembl reference (ensembl_cache=) or compile without strict."
blocking: "unresolved: 1 (rs429358 …): the source has the rsID, and the genotype fits only on the
           other strand. Write it on the reference's strand."
          "unresolved: 1 (rs2152382691 …): the source has the rsID, at alleles the authored
           genotype cannot sit on. Check the genotype against the alleles it offers."
```

**Both are about the same two rsIDs and they point opposite ways.** Neither remedy in `errors` can
work here: an Ensembl cache does not make `A/G` sit on a `T>C` site, and compiling without strict
only hides it — measured, by running the same module at `strict=false`: `verdict: true`, `errors`
empty, and the same two lines moved to `non_blocking` under the honest warning that the registry
compiles with strict and a real publish will refuse.

The misleading sentence is upstream's (`just_dna_compiler/compiler/resolution_step.py`), carried into
`errors` field-for-field, which is right as carriage. The accurate lines are ours
(`dryrun.py`). What an author reads first is `errors`.
