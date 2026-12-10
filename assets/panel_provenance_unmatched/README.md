# `panel_provenance` on a second pass: what holds, and what `genes_unmatched` counts

A tester probe of 2026-12-10, plugin 0.48.29 (just-dna 0.10.0; main at 692209d is the same code for this tool),
`draft_from_clinvar` through the host's MCP connection, the local ClinVar snapshot
(`sha256:8cc9d536…`, the pin in both blocks). It checks the 0.48.27 changelog's claims about the block this server
writes into `module_spec.yaml`, on two modules. Only the blocks and the log are kept: the drafted CSVs are
re-derivable, and each step below says how.

## What holds (HFE, three drafts into one scaffold)

`scaffold_module(kinds=[variants, studies], rows=0)`, then the header fields authored by hand with a full-line and an
inline YAML comment.

1. `genes=[HFE, OR4F5]`, default significance: 13 rows, block `written`, `genes_unmatched: [OR4F5]` (an olfactory
   receptor with no pathogenic row). `diff` before/after: only the `panel_provenance:` key was appended; both
   comments and the key order stayed. One line in `logs/authoring.log`, no absolute path.
2. `genes=[HFE], clin_sig=[benign]`: 3 benign rows **written**, the block `withheld` with the reason (the authored
   significance differs), `module_spec.yaml` byte-identical (`cmp`), no log line. The module now holds rows under
   two predicates while the block states one; `skills/module-draft/GUIDE.md` says to put that to the author. As
   designed.
3. `genes=[TFR2]`, default significance: 55 rows, block `written`, genes merged to `[HFE, OR4F5, TFR2]`, the
   only diff one added line (`- TFR2`), a second log line.

`hfe_block_after_three_drafts.yaml` is the end state, and `logs/authoring.log` held these two lines (the
withheld run wrote none):

```
2026-12-10T17:48:48Z spec module_spec.yaml panel_provenance written by draft_from_clinvar: genes=['HFE', 'OR4F5'] significance=['likely_pathogenic', 'pathogenic'] reference_sha256=sha256:8cc9d5366fb12f6674d56c06b103780dbb4caeac7d0eb067d82b03ecb066fe8d genes_unmatched=['OR4F5']
2026-12-10T17:50:00Z spec module_spec.yaml panel_provenance written by draft_from_clinvar: genes=['HFE', 'OR4F5', 'TFR2'] significance=['likely_pathogenic', 'pathogenic'] reference_sha256=sha256:8cc9d5366fb12f6674d56c06b103780dbb4caeac7d0eb067d82b03ecb066fe8d genes_unmatched=['OR4F5']
```

## What it broke on (F196): FTO, a gene with only an authored row

A copy of `assets/fto_bmi` (three hand-authored rs1421085 rows, gene FTO, no `clin_sig`), then
`draft_from_clinvar(genes=[FTO, MC4R], use=non_commercial)`. ClinVar gave 24 MC4R rows (22 pathogenic, 2 likely
pathogenic) and **no FTO row**. The block (`fto_block_after_draft.yaml`) says:

```yaml
genes: [FTO, MC4R]
genes_unmatched: []
significance: [likely_pathogenic, pathogenic]
```

The tool's description promises the block carries the *"genes that yielded no row"*, and the drafting guide says
that list *"is what tells a reader a gene came up empty from a gene nobody asked for"*. FTO came up empty and the
list does not say so: the GWAS row the author wrote by hand counts as a match. Upstream's contract is narrower and
the code keeps it: `PanelProvenance.genes_unmatched` is *"Requested genes with no row in variants.csv"*, and
`clinvar_draft._record_unmatched` counts every row naming the gene, whatever its significance or origin. Read by
someone who has the published manifest and nothing else, this block says FTO carries a pathogenic or likely
pathogenic ClinVar row under this snapshot. It does not. The benign rows of step 2 above would count the same way
for a gene with no pathogenic row.

**Reproduce:** copy `assets/fto_bmi` (drop `published.json`), run the call above, read the block.
