# `describe_supplementary` returns cross-references as titles when a workbook says "Supplementary Data"

A reference example from the tester seat, 2026-12-15 ~01:45Z (the workbook's mtime), plugin 0.48.34, installed copy,
host MCP, unattended. It was the next probe on the tester's list: the supplementary chain run on one real GWAS paper.
It found **F233** (`docs/dogfooding.md`).

No workbook is committed here. Each one is fetched again from the URL the inventory gives. The paper is CC-BY 4.0,
but the file is the publisher's, and the reproduction needs only the call.

## The paper

Bell S et al. 2021, *A genome-wide meta-analysis yields 46 new loci associating with biomarkers of iron homeostasis*,
Communications Biology. The PMID, 33536631, was taken from a `literature_search` result (query: iron-status GWAS,
gene HFE). Its Supplementary Data 2 holds the HFE C282Y (rs1800562) and H63D (rs1799945) rows, with a per-cohort
effect in SD for ferritin, iron, TIBC and TSAT.

## Calls, in order

| call | answer |
|---|---|
| `list_supplementary(pmid=33536631)` | `verdict: found`, `rung: europepmc_xml`, PMCID PMC7859200, five files with real extensions and sizes (MOESM1 peer review, MOESM2 SI PDF, MOESM3 description, **MOESM4 xlsx "Supplementary Data"**, MOESM5 reporting summary) |
| `fetch_supplementary(<MOESM4 url>)` | `retrieved: true`, 378,205 bytes, saved under the cache's `supplementary/` (since the person's 2026-12-14 move that is `/just-dna-cache/supplementary/`; the 17 older workbooks stayed under `/data/just-dna-cache/supplementary/`) |
| `describe_supplementary(<path>)` | 19 sheets (`Title and authors`, `Supplementary Data 1` … `18`); **`table_titles: ["Supplementary Table 1)", "Supplementary Table 2)"]`** |
| `read_supplementary(sheet="Supplementary Data 2", limit=6)` | row 0: "SUPPLEMENTARY DATA 2: Variants associated with ferritin, serum iron, iron binding capacity (TIBC) and/or transferrin saturation (TSAT) …"; row 5: "Predicted causal gene based on variant-to-gene mapping algorithm (see Methods and Supplementary Table 2)" |
| `read_supplementary(…, offset=6, limit=30)` and `(offset=60, limit=40)` | `width` 27, a two-level header (cohort row 7, column row 8), `last_populated_row` 96 of `total_rows` 99, ends `truncated: false`; the rs1800562 and rs1799945 rows read cell for cell |

The workbook's shared strings hold 18 distinct "SUPPLEMENTARY DATA *n*:" titles, one per data sheet (checked with
`unzip -p … xl/sharedStrings.xml | grep -o 'SUPPLEMENTARY DATA [0-9]*:' | sort -u | wc -l`). `table_titles` returns
none of them. The two strings it does return end in ")", the tails of footnote references to tables in the SI PDF.

## The same call on two workbooks already in the cache

- Kunkle 2019, `41588_2019_358_MOESM3_ESM.xlsx` (31 sheets named `Supplementary Table 1` … `31`): 53 strings. They
  include "Supplementary Table 14. Significant r" (cut at a rich-text run), "… (FPKM &gt; 10) …" and
  "… (q&lt;0.05) …" (entities left escaped), "Supplementary Table 8) are also reported but not included in the
  prioritization." (a cross-reference), and a text sort that puts 10 to 19 before 2.
- PLOS Genetics, `pgen.1006528.s006.xlsx` (one sheet, `TS1. Study Information`): `["Supplementary Table 1 - "]`.

## What it broke on the old behaviour

Nothing that ran before: this is the first probe of `describe_supplementary` on a workbook outside the
"Supplementary Table" naming. The claim it tests is the docstring's ("what they call themselves"), and the lead's fix
is checked against the Bell call above. The expected result is the 18 titles, with no footnote fragment listed as a
title.

## Recheck on 0.48.36

The tester, 2026-12-15 ~02:29Z, plugin 0.48.36 installed copy, host MCP, unattended. No fetch: the five workbooks were
already in the cache.

- **Bell 2021** (`/just-dna-cache/supplementary/42003_2020_1575_MOESM4_ESM.xlsx`): the 18 "SUPPLEMENTARY DATA *n*:"
  titles, in order 1 to 18, and no footnote tail. Three over 300 characters end in " …".
- **Kunkle 2019**: 51 titles (53 strings on 0.48.34), numbered order (2 after 1, 10 after 9), `>` and `<` decoded, Table 14's title whole
  across its rich-text runs, no "Supplementary Table 8) …" cross-reference. Most tables appear twice, once from the
  contents sheet and once from their own sheet.
- **PLOS Genetics `pgen.1006528.s006.xlsx`**: the whole title, not "Supplementary Table 1 - ".
- Two workbooks the fix was not written against: `11357_2025_2044_MOESM2_ESM.xlsx` (sheets `ST1`…`ST14`) gives both
  the contents-sheet and in-sheet "Supplementary Table S*n*" titles, S1 to S14 in order; `40246_2025_772_MOESM2`
  and `MOESM10` give "Supplementary File 2 – …" and "Supplementary File 10 – …".

**Holds fixed.** The 300-character cut and the contents-sheet duplicates are both stated in the field's description.
