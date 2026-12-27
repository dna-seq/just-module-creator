# A phenytoin draft that says "no adjustments needed" and never mentions HLA-B — F333

What this breaks: `draft_from_cpic(gene="CYP2C9", drugs=["phenytoin"])` writes **5,700 phenytoin
rows**, six of which conclude *"Normal phenytoin metabolism No adjustments needed from typical
dosing strategies"* at `recommendation_strength: **strong**` — and **no row, in any table, carries
CPIC's contraindication of phenytoin for HLA-B\*15:02 carriers.**

The draft looks like "phenytoin, covered". For the commonest diplotype it says, strongly, that
nothing needs adjusting.

## Measured

Plugin 0.48.64 (installed copy, enricher 0.14.1), own stdio server, local CPIC snapshot, offline,
2026-12-27 16:53-17:05Z. Answers in `answers_0_48_64.json`.

| | |
|---|---|
| diplotype rows | 8,550 |
| of them phenytoin | 5,700 |
| genes present | `CYP2C9` only |
| rows naming an HLA gene | **0** |
| `"No adjustments needed"` rows | 6, all `strong` |

The six are `*1/*1` and `*1/*9`, in contexts `PHT naive` and `PHT use >3mos`.

## Where the fault is, and what is ours

**Upstream's** (compiler **RM754**, high): a CPIC draft counts genes from `phenotypes`, which omits
HLA genes, so the contraindication is dropped at the source; the published `cpic` snapshot carries
the same hole. Upstream's ask until 0.15.1 is to draft and publish **no phenytoin or fosphenytoin
rows** from CPIC. Filed there already by the liaison, not by this seat.

**Ours** is the silence. Our surface reaches it and says nothing: `module-draft`'s guide tells an
author that HLA-A and HLA-B draft as `allele_function.csv` rows, which is true **when those genes are
drafted**, and gives no hint that one drug's guidance can span genes — so a gene-scoped draft that
omits half a guideline looks complete. This is the signature CLAUDE.md names: *the surface names a
thing it cannot do*, invisible from inside the code.

## Reproducing it

```sh
mkdir -p /tmp/phen && draft_from_cpic spec_dir=/tmp/phen gene=CYP2C9 \
  use=non-commercial drugs='["phenytoin"]'
grep -c phenytoin /tmp/phen/diplotypes.csv            # 5700
grep -i hla /tmp/phen/*.csv                           # nothing
grep -c 'No adjustments needed' /tmp/phen/diplotypes.csv   # 6
```

## What it does not settle

Which other drugs span genes this way. Phenytoin is the case upstream found; fosphenytoin is named
beside it, and no sweep of the snapshot for the same shape has been run here.
