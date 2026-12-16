# `registry_lane_lookup` says no licence is stated for lanes whose licence is known; two MITOMAP tables advertise a key that cannot be used

F277 and F278, found 2026-12-16 14:10-14:12Z by the tester, plugin 0.48.39, polygon, host MCP. Where marked, the same
call was made through the installed registry client (`client_for("test", …).lane_rows`) to keep the output small.

## F277: the terms

The description: *"The lane's `licence`, its notice and its `redistribution` status come with every answer."* The field:
*"Null means none is stated for this lane, which is not permission."*

| Lane asked | `licence` returned, `terms_from: registry` | The installed enricher's `licensing.py` |
|---|---|---|
| `clinvar` (HFE C282Y, rs1800562) | null | `CLINVAR_TERMS`: public-domain |
| `mitomap` (PMID 2102678) | null | `MITOMAP_TERMS`: CC-BY-3.0, "Attribution is the one condition" |
| `civic`, `constraint` (wire) | null | CC0-1.0 for both |
| `strchive` (wire, gene HTT) | null | `STRCHIVE_TERMS`: MIT |
| `cpic`, `clinpgx`, `pubmind`, `dbsnp_history` (wire) | stated | same |

Production answers `terms: null` for `mitomap` too.

**Cause.** The registry serves the enricher's `CacheLane.terms` verbatim (its S29). The enricher's comment on the
MITOMAP lane says what that field is: *"this column is the declared-use **gate**, not the licence"*, and it is `None`
where the licence refuses no declared use, "ClinVar and STRchive … for the same reason". So null mostly means
"nothing to refuse", and this tool renames it `licence` and reads it as "none is stated". The fallback for an older
registry reads the same field. For `mane` and `acmg` nothing is stated, so one null carries two meanings.

Expected: the lane's licence from its terms constant, attribution included, and null only where none is known.

## F278: the key

`registry_lane_lookup(lane="mitomap")` lists `gene`, `allele` and `start` as keys of `mitomap-mmutation` and
`mitomap-rtmutation`. On both tables:

| `keys` | Answer |
|---|---|
| `{"start": [3243]}` | 422 `position_needs_both`: "a position key is chrom and start together" |
| `{"gene": ["MT-TL1"], "start": [3243]}` | the same 422 |
| `{"chrom": ["MT"], "start": [3243]}` | 422 `unknown_key`: no column `chrom` |

They are the only tables with `start` and no `chrom` among the ten lanes scanned. The way round is `gene`:
`mitomap-rtmutation` with `MT-TL1` gives 37 rows.

Expected: `start` alone answers on a table with one contig, or it is not listed as a key.

## What held

`truncated` (BRCA2 on `clinvar`: 1,000 rows, `true`); `chr6` and `6` give the same row and `compares` says so; `table`
without `keys` is refused; an unknown column is refused by name; `release` is filled. A symbol that matches nothing
beside one that does (`NOTAGENE1` with `APOE`) is not named. The description's coordinate example
(`22`, `17000001`) matches nothing on `clinvar`, and the description does not say which lane it is for.
