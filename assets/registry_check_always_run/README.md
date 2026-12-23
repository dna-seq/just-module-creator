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
| `clin_sig_comparison`, its `no_record` arm | an authored `clin_sig` on a row ClinVar holds no record for — here `pathogenic` on rs2152382691 | `unchecked`: *"1 authored clin_sig value(s) were put to ClinVar, which holds no record at their coordinates: nothing was compared for them, so no conflict is not agreement."* |
| `clin_sig_comparison.compared`, the count the release note names | a call ClinVar contradicts: author `benign` on rs1421085, which ClinVar files `risk_factor`. It prints **only** inside the conflict line, so a module ClinVar contradicts nowhere never sees it | `non_blocking`: *"3 clin_sig call(s) (of 3 compared) disagree with ClinVar — never blocking, and worth reading: the compiler leaves your row alone."* A local `enrich_module` first confirmed `clin_sig_compared: 3`, `clin_sig_conflicts: 3`, so the dry run was spent on a run that could show the line |
| `hla_assignment` | an HLA allele name in `haplotypes.csv` — here `HLA-B` `*57:01` | `unchecked`: *"the HLA allele-name check compared none of 1 name(s) (no_reference). Only the instance's operator can build the allele lists. Names read from haplotypes.csv."* plus upstream's *"could not ask IPD-IMGT/HLA about 1 allele name(s) (B*57:01): no local snapshot"* |
| `answer_usage` | some subject the instance answers from its own store rather than live — here the added rs2152382691 row, not a repeated run | `non_blocking`: *"some subjects were answered from the registry's stored answers rather than asked live (https://rest.ensembl.org ensembl_116: 1 stored, 0 live); a stored answer is as old as its release."* |

Each could have failed, and the run without these two files is the control for all three: it produced none of the
three lines. `hla_assignment` is the one whose null arm is the interesting one — `findings: null` with
`skipped: no_reference` reads as *compared nothing*, never *none found*, which is what the field was added for.

One thing this does **not** measure.

- **The populated arm of `hla_assignment`** (a name the lists do know) cannot be reached while no instance
  operator has built the IPD-IMGT/HLA lists. A mixed `stored`/`live` `answer_usage` line is likewise unseen:
  every run here read `1 stored, 0 live`.

Beside them, the same runs carried the F191 fix from the registry's side (`non_blocking`: *"1 rsID(s) drew a
currency warning that does not refuse: rs2152382691 (withdrawn): dbSNP retracted rs2152382691 (fetched_at
2026-12-23, dbsnp_history_release dbsnp_157)"*), and the expected *"verification.json is stale"* warning, since
`variants.csv` here is edited after the attestation was written.

## The fixture's own wrong coordinate: no finding, and why I briefly thought there was one

`haplotypes.csv` here first carried `6,31431780,T` for rs2395029, authored from memory; `lookup_variant` places
it at **6:31464003 T>G** on GRCh38, and the file now says so. Two dry runs passed over the wrong value with
`valid: true`, `verdict: true` and no line about it, which looked like a surface that cannot see a wrong
coordinate. It is not. Those two runs were made on a module whose `resolution.csv` came from `assets/fto_bmi`
and held no row for rs2395029 at all, so there was nothing to compare the authored pair against — the honest
answer, not a silence.

Once a local `enrich_module` has written that row, every surface says it:

- `enrich_module` → `different_events`: *"rs2395029: rs2395029 resolves to 6:31464003, a different variant from
  6:31431780:T (placement same_event)"*
- `validate_module(strict=true)` and `registry_check(identifiers=true)` → `warnings`: *"haplotypes.csv: 1 row(s)
  authored an identity the resolution table disagrees with… rs2395029: authored start=31431780 contradicts the
  resolution table's start=31464003, so the rest of that row's coordinate is left unfilled"*
- `compile_module` → the same sentence, plus the verification record's count

Filed as F319 and **withdrawn the same evening**: the first reading came from printing only `enrich_module`'s
`warnings` list and cutting the others' at 400 characters. Kept here because the fixture is the evidence, and
because the real lesson is about the reader, not the tool.

Rate limit: the polygon's `enrich` bucket refused the fourth dry run of this round with HTTP 429 (*"retry after
21s"*), with the instance's own sentence. Run these one at a time.
