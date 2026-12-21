# What the Ensembl snapshot records around HFE C282Y, and what the answer says about its own currency

The probe of `variants_in_region` (RM148, issue #7) and of 0.12's new currency fields on
`lookup_variant`, on the installed 0.48.46 from the host's MCP server, 2026-12-21 15:54-15:58Z, on
this machine's real `ensembl`, `clinvar`, `mane` and `dbsnp_history` lanes. It records `F296` and
`F297`; `variants_in_region`'s own claims held.

The window is the one an author would actually ask for while building an iron-overload module:
31 bases of HFE around rs1800562 (C282Y), `chrom="6", start=26092900, end=26092930`.

## What held

- **26 rows came back in 1 call, in position order, one ALT per row**, `route.answered_by: "local"`,
  `why: "every lane this needs is on this machine: ensembl."`, `truncated: false`.
- **The spelling is `lookup_variant`'s, as the description claims.** The window puts rs1800562 at
  `start: 26092913` with `ref: "G"` on two rows, `alt: "A"` and `alt: "T"`; `lookup_variant(rsid="rs1800562")`
  answers one locus, `{chrom: "6", start: 26092913, ref: "G", alts: "A,T"}`. Same position, same ref,
  the same two alts split one per row. Four more rsIDs in the window (rs1190990892, rs915273578,
  rs762322701, rs111033563, rs1406109123) likewise appear once per ALT.
- **A position fuller than the limit asks for a larger limit instead of a resume.** `limit=1` over the
  single position 26092908, which the lane records twice (T>A and T>C), returns one row,
  `truncated: true` and `next_step: "The first 1 records all sit at position 26092908; call again with
  a larger limit (at most 1000) to see past it."` — the one case the description says cannot be paged,
  answered in those terms rather than with a window that would repeat the row.
- **The rows are candidates, as it says.** rs1800562's own ClinVar call comes back only from
  `lookup_variant`, two stars, with twelve PubMind records disagreeing beneath it; the window says
  nothing but that the lane records the site.

## What did not: F296 and F297

Both are on the same answer, and both are about what the answer claims of itself.

- `rsid_state: "live"`, while the field's description lists `current | merged | withdrawn | absent`.
  `live` is upstream's word and is passed through untouched; `current` is returned by nothing (`F296`).
- `rsid_live_asked: true` for rs1800562, whose own `answer_usage` reads
  `Answer store … db=snp release=Build250306-1408.1 stored=1 live=0`: the batch was replayed from the
  store and nothing was asked of dbSNP. rs1061170, asked four minutes later, reads `stored=0 live=1`
  and carries the same `true` (`F297`).

`source: "cache"` is right on both and says which resolution link placed the variant, which is the
other half of what 0.12 added here.

## Not probed

The registry route (`JMC_SNAPSHOT_ROUTE=registry`, `lane_range`, RM156): this machine holds the
`ensembl` lane, so every call here was answered locally, and the lead checked the registry leg live on
the polygon when it shipped. A gene-sized window was not re-walked either — the lead measured MTHFR's
pages and seams on the same lane the day it shipped.
