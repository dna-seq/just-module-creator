# `check_acmg` on a real module whose `acmg_sf` is blank (HFE)

A tester probe of 2026-12-12 04:52Z (the attestation's `checked_at`), plugin 0.48.31 (just-dna-enricher 0.10.0, ACMG SF v3.3 from the `acmg` lane),
host MCP, run unattended. `check_acmg` had been probed only as part of a rule sweep. Module:
`assets/reference_examples/hfe_hemochromatosis` (13 `variants.csv` rows, `acmg_sf` blank on all), on three copies
under `data/interim/` that differ only in that column.

## What it answered

| `acmg_sf` on all 13 rows | `checked` | `clean` | `mismatches` | `notes` | `next_step` |
|---|---|---|---|---|---|
| blank (as authored) | 13 | true | none | HFE: *"is on ACMG SF v3.3 ... and acmg_sf is blank — blank means 'not stated', which is legitimate; set it to true if the module means to carry the flag"* | *"Every stated acmg_sf agrees with the list, and verification.json records it."* |
| `true` | 13 | true | none | none | the same sentence |
| `false` | 13 | false | HFE, rows 1-13 | none | *"1 gene(s) state an acmg_sf the list disagrees with ..."* |

`verification.json` on the blank copy gains an `acmg_secondary_findings` record with `subjects: 13, findings: 0` and
the detail *"13 row(s) leave acmg_sf blank for a listed gene, which is legitimate and is a note rather than a
finding"*: upstream's record says what happened.

## What it broke on

- **F210.** With nothing stated, our `next_step` says every stated value agrees, the same sentence a module that
  states `true` everywhere gets, and does not name the decision the note raises.

The rest held: the check fails on a stated `false` for a listed gene, and the attestation is honest. Observed, not a
finding: `true` on all 13 rows, including variants other than p.C282Y, is `clean`, because upstream treats the
column as gene-level list membership (its `false` message says so).

## Recheck on 0.48.32 (2026-12-12 ~20:55-21:10Z, installed copy, host MCP, unattended)

On the blank copy (`data/interim/r38_hfe_acmg`): `checked: 13`, `stated: 0`, and `next_step` *"No row states an
acmg_sf, so nothing was compared against the list ... Decide for HFE: on the list, and the cell is blank"*. **F210
holds fixed.**
