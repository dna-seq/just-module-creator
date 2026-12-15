# `lookup_old_assembly` on a contig GRCh37 does not have (F248)

Probe by the tester seat, 2026-12-15 03:27-03:33Z, plugin 0.48.36 (just-dna-enricher 0.11.0), host MCP, unattended.
No spec directory: the tool writes nothing, so the calls and their answers are the whole fixture.

## What holds

| Call | Outcome |
|---|---|
| `chrom=2, start=136608646` | `recovered` rs4988235, "matched on position alone" |
| `chrom=chr1, start=11856378, ref=G, alts=A` | `recovered` rs1801133 (a `chr` prefix is accepted) |
| `chrom=7, start=117199644, ref=ATCT, alts=A` (VCF's F508del) | `none`, overlap counted, `next_step` says retry one base right |
| `chrom=7, start=117199645, ref=TCTT, alts=T` (that retry) | `recovered` rs113993960 |
| `chrom=7, start=117199645` (no alleles) | `ambiguous`: rs113993960, rs869189980, neither picked |
| `chrom=MT, start=3243` and `ref=A, alts=G` | `recovered` rs199474657 (m.3243A>G; `lookup_variant` agrees) |

## What broke (F248)

| Call | Outcome | Message |
|---|---|---|
| `chrom=chrM, start=3243, ref=A, alts=G` | `none` | "GRCh37 dbSNP records nothing here"; `next_step`: ask again as T>C, the other strand |
| `chrom=chrM, start=3243` | `none` | "GRCh37 dbSNP records nothing here" |
| `chrom=M, start=3243` | `none` | same |
| `chrom=chr99, start=3243` | `none` | same |
| `chrom=2, start=999999999` (past chr2's end) | `none` | same |
| `chrom=1, start=122000000` (chr1 centromere gap, a real empty position) | `none` | same |

The service's statuses, read once by `curl` on `https://grch37.rest.ensembl.org/overlap/region/human/<chrom>:<start>-<start>?feature=variation`
at 03:31Z: `chr99`, `chrM`, `M` → `400 {"error":"No slice found for location ..."}`; `2:999999999` → `400 {"error":"Cannot
request a slice whose start (999999999) is greater than 243199373 for 2."}`; `1:122000000` → `200 []`; `MT:3243` →
`200` with rs199474657. So the first five rows are the service refusing the question and the sixth is a real empty
answer, and the tool's text is the same for all six. Upstream's `grch37.Grch37Client.variants_at` counts a 400 as an empty answer on purpose (its docstring,
RM361). The result carries nothing that tells it apart from a real empty position. The tool's docstring says "GRCh37
(hg19)", and `chrM` is hg19's spelling: UCSC hg19's chrM is NC_001807 (16,571 bp), not GRCh37's MT (the rCRS, NC_012920, 16,569 bp; UCSC's
`goldenPath/hg19/bigZips/README.txt`, which also names the 2020 `chrMT` addition), so neither
"records nothing" nor a silent fold to `MT` is the right answer for it.

## To recheck

Re-run the six rows above. Fixed means each says the question named no place on GRCh37 (or, for `chrM`/`M`, names the
hg19-versus-rCRS difference) instead of "records nothing here", and our `next_step` stops offering a strand flip for
it; the six holding rows still hold.
