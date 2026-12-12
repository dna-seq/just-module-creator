# A whole-gene `draft_from_clinvar` answer, measured against the host's result cap (BRCA1, BRCA2)

A tester probe of 2026-12-12 ~05:20Z, plugin 0.48.31 (just-dna-enricher 0.10.0), Claude Code 2.1.346, host MCP on
the 2026-07-28 wire (the draft runs as a background task), unattended. Asked by the liaison (649503046): Claude Code
2.1.346 saves a background MCP result over 50,000 characters to a file unless the tool declares
`anthropic/maxResultSizeChars`, and none of ours does. Module: a fresh `scaffold_module(kinds=["variants","studies"],
rows=0)` under `data/interim/r40_brca_big`, then `draft_from_clinvar(genes=["BRCA1","BRCA2"], use="unstated")` with the
defaults (`min_review_stars=2`, `max_citations=3`). Not committed: the drafted rows are ClinVar's and large.

## What it answered

`variants.csv` +6,579 rows, `studies.csv` +12,132. The answer was **560,646 characters**. Of that, `warnings` held
6,584 entries and 539,946 characters; 6,579 of the entries (one per drafted row) read
*"  genotype for rs80356996: ClinVar publishes A>G — an allele pair from {A, G}"*, the indented sub-list under the
count line *"6579 row(s) carry an unreplaced genotype placeholder ..."*.

The host saved it to a file and said so in the task notification, which still carried roughly 50,000 characters of
the warnings inline before the cut. The notification adds that the file's *"lines are too long for Read's
offset/limit — slice by character range via Bash"*: the whole answer is one line of JSON.

## What it broke on

- **F217.** `draft_from_clinvar` passes upstream's per-row genotype lines through as warnings. Our own rule is one
  line per reason with a count. Over a whole gene the answer is 96 % one sentence repeated, crosses the host's cap,
  and reaches the agent as a file only a shell command can read, with the fields that matter (`tables`, `next_step`,
  `panel_provenance_status`) at the end of it.

## Recheck on 0.48.32 (2026-12-12 ~20:55-21:10Z, installed copy, host MCP, unattended)

The same call on a fresh scaffold (`data/interim/r43_brca_big`): the same 6,579 + 12,132 rows, and an answer of
2,362 characters as the host delivered it (counted from the task notification in this session's transcript; 7
warnings, 1,390 characters). The genotype sub-list is one example line, *"genotype for rs397507254: ClinVar publishes
TG>T — an allele pair from {T, TG}"*, then *"(and 6578 more row(s) with this reason)"*, under the unchanged count
line; `tables`, `panel_provenance_status` and `next_step` came back inline. **F217 holds fixed** for the long list; the other half, a worklist of fifty lines or fewer passed
whole, was not probed live (its test covers it). The host's
task notification showed `>` as `&gt;` in this result and in `check_acmg`'s (the two background results tonight that carried one), where the
foreground results show `>`; our server writes no entity (checked: no `html.escape` in `src/`), so that is
the host's wrapping, not ours.
