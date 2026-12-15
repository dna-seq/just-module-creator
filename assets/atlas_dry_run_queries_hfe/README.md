# `enrich_expression_effects`: a dry run that queries, and two deletions read as "other genes only"

A reference example from the tester seat, 2026-12-15 18:37-18:41Z, plugin 0.48.38 installed copy, host MCP, live
AlphaGenome Atlas, unattended. It found **F259** and **F260** (`docs/dogfooding.md`). Specs: `data/interim/r70_ee`, a
copy of `r60_f230` (HFE, 13 rows, two of them deletions), and `r60_f230` itself, unchanged afterwards.

| call | answer |
|---|---|
| `rows=true, dry_run=true` | a plan: 6 windows, "at best about 12 s"; nothing asked (right) |
| `rows=true` | 6 windows in 8 s, 990 rows, all gene HFE, all single-base; `scored` 11, `gene_not_at_locus` 2 (rs765804978 ACC>A, rs1199530060 GGCACTACGTCTTA>G) |
| `gene=HFE, chrom=6, start=26092903, end=26092923, dry_run=true` | `candidates: 63`, `written: 63`, `rows: null`, "Cost only; nothing was written."; no cost in the answer, no file on disk |
| the same with `start` above `end`, `dry_run=true` | "the Atlas refused the query", and `dry_run: false` |
| `gene=HFE, dry_run=true` | still running after 2 min; stopped |
| `gene=HFE, chrom=6, start=26092900`, no `end`, `dry_run=true` | still running after 2 min; stopped |
| `use="commercial"` | refused before any fetch (right) |

After both `TaskStop`s (18:39:15Z, 18:39:31Z) the server went on: resident memory 5.3 GB at 18:39:31, 6.1 GB 20 s
later, 7.4 GB at 18:40:27, 8.9 GB at about 18:41:05. SIGTERM did not end it within 6 s; SIGKILL did, and took every
tool of the plugin out of the session. **Do not repeat the whole-gene calls to recheck**: the 21 bp dry run shows the
same fault, and a fixed one returns a cost and no `candidates`.

## Recheck on 0.48.39 (2026-12-15 19:31-19:34Z, host MCP, installed copy)

**F259 and F260 hold as fixed.** Same spec, `data/interim/r70_ee`.

| call | answer |
|---|---|
| the 21 bp window, `dry_run=true` | `estimated_snvs: 63`, `estimated_minutes: 0`; `candidates`, `written`, `rows` null; "Plan only, nothing asked" |
| `gene=HFE, dry_run=true` | 6:25575429-26610343, 3,104,745 SNVs, 47.4 minutes, "over max_rows (50,000)". Safe to repeat now |
| `chrom` and `start`, no `end`, `dry_run=true` | refused: "Only chrom and start given" |
| `rows=true` (live) | 6 windows in 4.8 s, `scored` 11, `allele_not_scored` 2, nothing new written |
| `gene=HFE, min_score=0.4, dry_run=true` | the same text as without it, "set min_score first" included: **F264** |

Not re-run: `start` above `end`, `use="commercial"`. A sent query still cannot be stopped (S210).
