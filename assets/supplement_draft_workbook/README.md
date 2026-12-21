# The supplement a paper actually published, handed to `draft_from_supplement`

The probe of the eighth drafter, released in 0.48.46, run on the installed copy from the
host's MCP server on 2026-12-21 15:43-15:52Z. It records `F295`: the tool names
`fetch_supplementary` as what saves its input and cannot read what `fetch_supplementary` saves.

Nothing here is a fixture for the suite. The workbook lives in the cache
(`/just-dna-cache/supplementary/42003_2020_1575_MOESM4_ESM.xlsx`, 378 KB), not in `assets/`, and the
spec directory the probe scaffolded is `data/interim/r83_supplement/iron_prs`.

## The paper

Bell S et al., *A genome-wide meta-analysis yields 46 new loci associating with biomarkers of iron
homeostasis*, Communications Biology 2021 (PMID 33536631, DOI 10.1038/s42003-020-01575-z, PMC7859200),
read back from `lookup_citation(doi=…)` rather than from memory. Its Supplementary Data 2 is
*"Variants associated with ferritin, serum iron, iron binding capacity (TIBC) and/or transferrin
saturation (TSAT) in the Icelandic/UK/Danish meta-analysis. Effects are measured in standard
deviations (SD) and are always shown for the minor allele"* — 62 variants with an effect each, the
shape `model_terms.csv` wants, as `describe_supplementary` lists it.

## What was run, in order

1. `list_supplementary(pmid=30554720)` — Mavaddat 2019, the 313-SNP breast cancer PRS: five files,
   two PDFs and three xlsx. The weights (Table S7) are `mmc3.xlsx`, and every URL is null:
   *"5 of 5 file(s) are listed in the article but have no URL … fetch them from the article page by hand."*
2. `scaffold_module(kinds=["model_terms.csv"], rows=0)` — writes `module_spec.yaml` and
   `model_terms.csv` and no `meta.csv`, which is the lead's `F293`/S231, not this finding.
3. `draft_from_supplement(..., use="research")` — refused, correctly and by name:
   *"`use` must be one of commercial, non_commercial, unstated — got 'research'. Hyphens are accepted
   and folded to underscores; anything else is refused rather than guessed, because this is your
   licence position."* Not a finding; recorded because it is the first thing an author meets.
4. `draft_from_supplement(..., use="unstated", citation="pmid:33536631", dry_run=true)` on the cached
   workbook — the task failed with

   ```
   could not read supplement /just-dna-cache/supplementary/42003_2020_1575_MOESM4_ESM.xlsx:
   'utf-8' codec can't decode byte 0xa6 in position 14: invalid start byte
   ```

   Not a refusal the tool composed: upstream raises it (`just_dna_enricher/prs_supplement_draft.py:476`)
   after opening the path as utf-8 text and sniffing `,` or `\t`. The suffix is never looked at.
5. `list_supplementary(pmid=33536631)` and `(pmid=41266372)` — the denominator for how often the
   ladder yields a text table: four PDFs and one xlsx for Bell 2021, one PDF and one xlsx for
   Barnes 2025's ovarian PGS. With Mavaddat that is 12 files and no `.csv`, `.tsv`, `.txt` or `.gz`.
6. `list_supplementary(pmcid="PMC7859200")` with no PMID — `not_determinable`, *"No DOI, so the
   publisher pattern cannot be addressed"*, with Europe PMC's timeout named. Correct three-valued
   behaviour, recorded so the next reader does not take it for an outage.

## What it broke on the old behaviour

There is no old behaviour: `draft_from_supplement` ships in 0.48.46. What it breaks is the sentence in
its own description, and the route `module-start` sends an author down for *"a paper that publishes a
prediction model"*. The author's position after step 4 is the one `F68` recorded of four outside
drivers before `read_supplementary` existed: a sheet on disk, rows they can read in an answer, and no
tool that writes them to a file the next tool accepts.

Left unprobed, and said so in `F295`: the per-term strand check against Ensembl, the stubs for a term
that cannot be settled, and whether `withheld` sums to upstream's refused plus dropped. Each needs a
real paper's text table, and none of the three papers read today published one.
