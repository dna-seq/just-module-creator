# `audit_module(enriched_with=…)` on a real module (HFE)

A tester probe of 2026-12-12, plugin 0.48.31 (just-dna-enricher 0.10.0), host MCP, run unattended. The derivation
signal (`derivations_changed_since`, upstream RM399/RM441) had never been probed. Module:
`assets/reference_examples/hfe_hemochromatosis`, read only.

## What it answered

| Call | `derivations_changed_since` |
|---|---|
| no `enriched_with` | `not_computed`, naming each table's newest declared change: gwas_effects.csv and the two clin_sig tables *"last changed by enricher 0.8.8"*, resolution.csv 0.8.9, sources.csv 0.10.0 |
| `enriched_with="0.8.3"` | `decide`: *"3 derived table(s) are derived differently by enricher 0.10.0 than by 0.8.3"*, gwas_effects.csv 0.8.4 (RM428), sources.csv six releases, resolution.csv 0.8.5 and 0.8.9; the two clin_sig tables *"cannot say, enricher 0.8.8 has no derivation record"* |

Upstream's record read directly (`just_dna_enricher.derivation_records`, installed 0.10.0):

| Table | `needs_rederive("0.8.3","0.10.0")` | changes | `unknown_releases` |
|---|---|---|---|
| gwas_effects.csv | True | 0.8.4 | 0.8.8 |
| clin_sig_authority_calls.csv | None | none | 0.8.8 |
| resolution.csv | True | 0.8.5, 0.8.9 | 0.8.8 |

## What it broke on

- **F208.** The 0.8.8 unknown is reported only for tables with no known change; for gwas_effects.csv and
  resolution.csv it is dropped. Without the argument, the same release is called the table's last change.

The rest held: the signal is `not_computed` without the argument and says why, the licence table's note names the
file on disk, and the verdict for each table matches upstream's.

## Recheck on 0.48.32 (2026-12-12 ~20:55-21:10Z, installed copy, host MCP, unattended)

`enriched_with="0.8.3"`: the known changes as before, and now also *"gwas_effects.csv: also enricher 0.8.8 has no
derivation record, so whether it changed this table is unknown"* (likewise sources.csv and resolution.csv). Without it:
`not_computed`, each table's *"newest enricher release that changed it or has no record to say otherwise"* (0.8.8,
0.8.8, 0.8.8, sources.csv 0.10.0, resolution.csv 0.8.9). **F208 holds fixed.**
