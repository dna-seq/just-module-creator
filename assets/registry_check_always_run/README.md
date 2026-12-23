# registry_check's three always-run fields, measured against a live 0.42 instance

What it is for: 0.48.54 reads registry 0.40's three always-run fields (`clin_sig_comparison`, `hla_assignment`,
`answer_usage`), and its changelog line says *"Tested on the registry's models, not yet against a live 0.42
instance."* This is that test, run 2026-12-23 20:50-21:00Z by the tester on the installed 0.48.54 through its own
stdio server, against the polygon (`registry_health`: registry 0.42.0, format 0.13.0, `contract_compatible: true`;
production answers the same versions).

All three render **conditionally**, so a module that triggers none of them proves nothing. That is what the first
run showed: `assets/fto_bmi` unchanged (one rsID, no authored `clin_sig`, no HLA name) came back `verdict: true`
with no line from any of the three, which is correct silence and not a measurement. The two files here are what
makes each condition fire; drop them into a copy of `assets/fto_bmi` (renaming `module.name` to match the name you
check under) and run:

```
registry_check(namespace="test-sheep", name="<test-prefixed name>", spec_dir=…, target="test",
               strict=false, identifiers=true, pgx=true)
```

| field | what makes it fire | what the polygon answered |
|---|---|---|
| `clin_sig_comparison` (its `no_record` arm) | an authored `clin_sig` on a row ClinVar holds no record for — here `pathogenic` on rs2152382691 | `unchecked`: *"1 authored clin_sig value(s) were put to ClinVar, which holds no record at their coordinates: nothing was compared for them, so no conflict is not agreement."* |
| `hla_assignment` | an HLA allele name in `haplotypes.csv` — here `HLA-B` `*57:01` | `unchecked`: *"the HLA allele-name check compared none of 1 name(s) (no_reference). Only the instance's operator can build the allele lists. Names read from haplotypes.csv."* plus upstream's *"could not ask IPD-IMGT/HLA about 1 allele name(s) (B*57:01): no local snapshot"* |
| `answer_usage` | some subject the instance answers from its own store rather than live — here the added rs2152382691 row, not a repeated run | `non_blocking`: *"some subjects were answered from the registry's stored answers rather than asked live (https://rest.ensembl.org ensembl_116: 1 stored, 0 live); a stored answer is as old as its release."* |

Each could have failed, and the run without these two files is the control for all three: it produced none of the
three lines. `hla_assignment` is the one whose null arm is the interesting one — `findings: null` with
`skipped: no_reference` reads as *compared nothing*, never *none found*, which is what the field was added for.

Three things this does **not** measure.

- **`clin_sig_comparison.compared`**, the sub-field the release note names, never rendered, and that is a
  property of the line rather than of the run. The count appears only inside the conflict line (*"N clin_sig
  call(s) (of M compared) disagree with ClinVar"*), so a module with no conflict never shows it. A third run
  authoring `pathogenic` on rs1421085 produced no conflict, and a local `enrich_module` on that same copy says
  why: `clin_sig_compared: 3`, `clin_sig_conflicts: []`, `clin_sig_no_record: 1`. Three values were compared and
  ClinVar contradicted none of them. So the comparison does happen and is counted; what waits for a module whose
  authored call ClinVar contradicts is the line that prints the count.
- **The populated arm of `hla_assignment`** (a name the lists do know) cannot be reached while no instance
  operator has built the IPD-IMGT/HLA lists.
- **A mixed `stored`/`live` `answer_usage` line**: every run here read `1 stored, 0 live`.

Beside them, the same runs carried the F191 fix from the registry's side (`non_blocking`: *"1 rsID(s) drew a
currency warning that does not refuse: rs2152382691 (withdrawn): dbSNP retracted rs2152382691 (fetched_at
2026-12-23, dbsnp_history_release dbsnp_157)"*), and the expected *"verification.json is stale"* warning, since
`variants.csv` here is edited after the attestation was written.

One thing to fix in this fixture, kept visible because the dry run did not catch it: `haplotypes.csv`'s
`chrom,start,ref` for rs2395029 was authored from memory as `6,31431780,T`, and `lookup_variant(rsid="rs2395029")`
places it at **6:31464003 T>G** on GRCh38. The file here carries the measured coordinate. `registry_check` with
`identifiers=true` answered `valid: true`, `verdict: true` over the wrong one and said nothing about it — whether
the registry's rsID-against-coordinate check reads `haplotypes.csv` at all is not established here, and is worth
a probe of its own before anyone calls it a defect.

Rate limit: the polygon's `enrich` bucket refused the fourth dry run of this round with HTTP 429 (*"retry after
21s"*), with the instance's own sentence. Run these one at a time.
