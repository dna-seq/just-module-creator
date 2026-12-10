# `test_cftr_shifted_indel`: what `enrich_module(sequence_uri=)` does offline

A reference example from the tester seat's probe on 2026-12-07, plugin 0.48.27 on just-dna 0.10.0, stdio on the
installed plugin. It exercises the release's new `sequence_uri` argument, which reads reference bases from an
indexed GRCh38 FASTA on this host, so an offline enrich can normalise an indel. It is a probe, not a catalog
candidate: no studies, and it is enriched, not compiled. The name is `test_`-prefixed for that reason.

## The rows

| row | authored as | why |
|---|---|---|
| rs421016 (GBA1) | rsID alone | an SNV control; its VRS id is minted with or without a FASTA |
| CFTR F508del | `7,117559591,TCTT,T`, no rsID | the right-shifted spelling of `7:117559590 ATCT>A` (rs113993960): deleting CTT at 117,559,592–594 leaves the same sequence as deleting TCT at 591–593 |

## What it found (F186, now in `docs/previous_issues.md`)

- **F186**: with a FASTA whose chromosomes 1 and 7 do not match GRCh38's digests (Ensembl's
  `Homo_sapiens.GRCh38.dna.primary_assembly.fa` on this host), the answer is a plain success. No contig is named as
  not read, and the indel silently goes without a VRS id. `resolution.csv` is byte-identical to a run without the
  argument, while upstream's CLI prints the digest mismatches. With a matching FASTA, the answer still says the
  reference-allele check *"did not run at all"*, though the same setup catches a wrong `ref`.
  **Fixed in 0.48.28**, rechecked on fresh copies: on Ensembl's file the answer names the 15 contigs it does not
  read, says the check did not run (`ref_not_checked: "unreachable"`, with the digests) and why one allele has no
  VRS id; on NCBI's it reports `ref_checked: 2` and no warning.

## What held

- With NCBI's `GCF_000001405.40_GRCh38.p14_genomic.fna` (every contig bound), the offline run mints 3 VRS ids where
  it minted 2 without the FASTA, and the shifted spelling gets `left_aligned=false`.
- The shifted and the left-aligned spelling get the same VRS id, `ga4gh:VA.1XMYiWeH-zAzuRLwPcJGQaQ1MHV5Sf0n`. Only
  the left-aligned row is matched to rs113993960 offline.
- A wrong `ref` (`GCTT`) is caught offline: `ref_mismatches` names GRCh38's `TCTT`.

## Reproduce

Copy this directory, then
`enrich_module(spec_dir=COPY, offline=true, sequence_uri="/path/to/indexed/GRCh38.fna")`; compare with the same
call without `sequence_uri`. Delete `resolution.csv` between runs: the sidecar is merged, never clobbered. The
first use of a FASTA digests it and writes `<fasta>.refget.json` beside it.

## Online (0.48.28): F188

Enriched online, the same rows show F188 in `docs/dogfooding.md`. With no `sequence_uri` the indel gets its VRS id
from the remote reference (`vrs_minted: 3`, `ref_checked: 2`). With Ensembl's FASTA it does not
(`vrs_minted: 2`, `ref_not_checked: "unreachable"`, *"local FASTA: 7 digest mismatch"*), while the warning says rows on
unread contigs are treated as if no FASTA were given.
**Fixed in 0.48.29** (our wording): online the warning now says the FASTA is read in place of the remote reference
and to pass only one that binds all of GRCh38. The missing remote fallback is upstream's (format S183).
Rerun on 0.48.29 on 2026-12-10 with a fresh, checksum-verified copy of Ensembl's FASTA: the same 15 contigs and
digests, offline and online, so the mismatch is not the 2026-12-08 disk damage.
