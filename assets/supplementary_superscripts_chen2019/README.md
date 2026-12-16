# `read_supplementary` joins a superscript footnote mark to the gene symbol; `describe_supplementary` finds no title in an "ESM Table" workbook

F275 and F276, found 2026-12-16 11:31Z-11:33Z by the tester, plugin 0.48.39, host MCP.

The workbook is Chen J et al. 2019, *Genome-wide association study of type 2 diabetes in Africa*, Diabetologia, PMID
31049640 (from a `literature_search` result): `125_2019_4880_MOESM2_ESM.xlsx`, 70,584 bytes, saved by
`fetch_supplementary` under the cache's `supplementary/`. It is not copied here.

## F275: superscripts

`read_supplementary`: *"Rows come back as the sheet has them."*

| Cell | The sheet shows | The tool returns |
|---|---|---|
| ESM Table 3, F6 | INS, superscript b | `INSb` |
| ESM Table 2, A17 and A55 | KCNQ1, superscript b | `KCNQ1b` |
| ESM Table 2, A36 | HMGA2, superscript b | `HMGA2b` |
| ESM Table 3, D3 | Alleles, superscript a | `Allelesa` |
| ESM Table 3, N5 | 1.8×10, superscript -7 | `1.8×10-7` |

ESM Table 3's own footnote (row 44) reads "b Nearest genes are MIR4686 and ASCL2": the mark qualifies the gene.

The formatting is in the file: `openpyxl.load_workbook(rich_text=True)` gives each run with
`font.vertAlign == "superscript"`. The tool loads without `rich_text`, which joins the runs. In this workbook 100
cells hold a superscript run; nine are short cells where it is not an exponent, and four of those are gene symbols.
Nine other cached workbooks were scanned the same way: one had superscripts (2 cells, none short), eight had none.

Expected: the mark stays distinguishable from the text (`INS^b`, `1.8×10^-7`), or the result lists the cells where a
superscript was joined. Dropping the mark would lose the footnote.

Checked afterwards (11:46Z, the copy's file times): `lint_rows` gives no finding on `INSb` in a `gene` cell; strict `validate_module` passes a copy of the HFE revision spec with one gene cell set to `HFEb`; `check_identifiers` on that copy reports `gene HFEb: unknown`. The network check is the only one that catches it.

## F276: titles

`describe_supplementary`: *"The sheets in a downloaded workbook, and what they call themselves."* It returns ten
sheets, `table_titles: []`, `note: null`. Cell A1 of every sheet is a title: "ESM Table 1: Sample characteristics of
the Zulu and AADM sam…" to "ESM Table 10: Posterior probabilities of the five hypotheses…". "ESM" (electronic
supplementary material) is not among the labels `supplementary._TITLE` accepts, which is F233's defect on another label.

Expected: the ten titles. Failing that, a note that no known label was found, since an empty list reads as untitled.

## What held

`width` 17 on every row; `last_populated_row` 44 with the last page `truncated: false`; an offset past the end gives
no rows and `truncated: false`; a negative offset and `limit=0` are refused; a sheet name in the wrong case is refused
with the real names.
