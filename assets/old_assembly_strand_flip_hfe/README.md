# `lookup_old_assembly` on a strand-flipped SNV (HFE)

A tester probe of 2026-12-12 ~05:00Z, plugin 0.48.31 (just-dna-enricher 0.10.0, Ensembl GRCh37 REST, release 116),
host MCP, run unattended. `lookup_old_assembly` had been probed only on F508del, an indel (F152). This probe asks it
about two SNVs whose GRCh37 records are known, HFE p.C282Y (rs1800562, `6:26093141 G>A`) and p.H63D (rs1799945,
`6:26091179 C>G/T`), spelled as an old array or paper often spells them: on the other strand. No module is needed;
the tool writes nothing.

## What it answered

| Asked (GRCh37) | `outcome` | `rsids` | `next_step` |
|---|---|---|---|
| `6:26093141`, no alleles (the session's first call, over 120 s) | recovered | rs1800562, *"matched on position alone"* | null |
| `6:26093141 G>A` | recovered | rs1800562 | null |
| `6:26093141 C>T` (complement of G>A) | none | | *"for an indel, Ensembl anchors its padded record ... which can be 26093142 rather than a VCF's 26093141. Ask again one base right with the alleles padded from there."* |
| `6:26093141 G>T` (ref right, alt not on record) | none | | the same sentence |
| `6:26093142 C>T` (that advice, followed) | **recovered** | **rs1177377262** | null; message: *"author that rs-number instead of the coordinate"* |
| `chr6:26091179 C>G` | recovered | rs1799945 | null |
| `6:26091179 G>A` (complement of C>T) | none | | *"... which can be 26091180 rather than a VCF's 26091179. Ask again one base right ..."* |
| `6:26092913` (the GRCh38 position, no alleles) | none | | null; *"GRCh37 dbSNP records nothing here"* |

On each `none` with alleles, upstream's message says *"1 dbSNP record(s) overlap the position, none starting at it
with the alleles given. An indel is recorded at one anchor only: retry at a neighbouring anchor before reading this as
absence."* The overlapping record does start at the position; only its alleles differ, and the answer does not say
which they are.

## What it broke on

- **F213.** For an SNV whose alleles are the exact complement of the record's, both layers read the miss as an indel
  anchor problem. Ours names the base to ask next, and asking there recovers a different variant, which the tool then
  tells the author to author.

The rest held: the right spelling recovers the right rsID on both variants, `chr6` and `6` both work, and a GRCh38
position asked as GRCh37 comes back `none`, not a near neighbour.

## Recheck on 0.48.32 (2026-12-12 ~20:55-21:10Z, installed copy, host MCP, unattended)

`6:26093141 C>T` still answers `none` with upstream's indel sentence (compiler S192, RM532, not released), but our
`next_step` now says a substitution is not an indel, that a record at 26093140 or 26093142 is a different variant,
and to ask at 26093141 as `G>A`. Following it recovers `rs1800562`. Asked with `ref` only, the `next_step`
keeps the neighbour advice and says it is for an indel only and that both alleles tell which. **F213 (our half)
holds fixed.**
