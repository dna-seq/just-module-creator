# 0.14 → 0.15: CPIC's licence table splits in two, and a module already drafted keeps its own row

Found while rechecking v0.48.66. Run 18:47–18:49Z on 2026-12-27 by the tester, on the installed 0.48.66 and the
0.48.65 copy still in the plugin cache, own stdio server, local CPIC snapshot `cpic_snapshot_b0ffd4c6f010`.
Answers in `answers_0_48_66.json`. **No finding: this is the upgrade path behaving as the counterstance says it
should.** Kept because it is the first real exercise of it, and because the diff is invisible from the row data.

## The same draft, on both floors

`draft_from_cpic(gene="CYP2C9", use="non-commercial", drugs=["celecoxib"])` into an empty directory, run once on
each plugin copy. **Every data table is byte-identical**: `diplotypes.csv` (5,700 rows — 2,850 with no drug, 2,850
celecoxib), `haplotypes.csv` (187), `allele_function.csv` (94), `haplotype_open_positions.csv` (1). The only file
that differs is `licensing.csv`:

| | rows | `cpic` | `cpic_definitions` |
|---|---|---|---|
| 0.48.65 (format 0.14.x) | 1 | CC-BY-SA-4.0, `share_alike` true, `commercial_use` **false** | — |
| 0.48.66 (format 0.15.0) | 2 | **CC0-1.0**, `share_alike` false, `commercial_use` **true** | CC-BY-SA-4.0, `share_alike` true, `commercial_use` false |

That is upstream's per-table terms (RM721) arriving: the lane's curation tables are CC0, and only the allele
definitions carry PharmVar's research-only, no-sale bar. Before, the strict terms covered the whole lane. The
0.14-era row is not wrong — it is conservative in the safe direction, forgoing commercial use the curation tables
would now allow.

## Re-drafting a 0.14-era module with 0.15 does not rewrite the author's licence row

The interesting half. Running the 0.48.66 draft **into the directory 0.48.65 had already written**:

- the old `cpic` row is **kept**, not replaced (still CC-BY-SA-4.0 / non-commercial);
- a `cpic_definitions` row is **added** beside it;
- and the run says so, in the decision's own words:

  > CYP2C9: kept the earlier CPIC restrictions. Review licensing.csv and the origin of both definition tables
  > before replacing the old row. A fresh draft separates CC0 curation.

A licence position is an authored cell, so the drafter surfaced the decision instead of conforming the row to what
the source now says — "a decision list, not a diff". The result is strictly conservative: both rows read
non-commercial until the author decides.

## The same split, read from the other end

`registry_caches(target="test")` reports it per table for the `cpic` lane: `remote_licence` carries both sources,
and `remote_table_terms` names the four CC0 tables (`alleles`, `diplotypes`, `genes`, `recommendations`). The
definitions table is **absent by design** — upstream's `terms_for_table` falls back to the lane's own, strictest
terms for any table not listed, and our field description states that rule ("A table not named is under
`remote_licence`"). 22 of 23 lanes answer `{}` (reported, nothing table-specific) and none answers `null` (not
reported), so the three-valued distinction holds. Checked with `JUST_DNA_PIPELINES_CACHE_DIR` set: 19 of 23 lanes
held locally.
