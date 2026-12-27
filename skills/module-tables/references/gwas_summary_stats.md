# gwas_summary_stats.csv: what a named study tested at each of this module's variants, null results included

> **Written 2026-12-25 against the compiler's `0.14` branch at `e4e45ba6`** (format, compiler and
> enricher, preview; this repo's `rm185-species` worktree). Every column, type and requirement is
> generated upstream at <https://just-dna.life/just-dna-compiler/tables/gwas_summary_stats/>, and live
> in a session from `describe_machine_table("gwas_summary_stats.csv")`. This file keeps what a model
> cannot state: who writes which cell, what an edit moves, and the symptom when the table lies. Where
> the two disagree, the generated page and the tool are right and this file is the bug.

## What it is

One row per **(study, module variant, allele pair)**: the harmonised test a GWAS Catalog study
published for that variant, read from the study's own summary-statistics file. A row may be a
**null result**. That is its reason to exist beside [`gwas_effects.csv`](gwas_effects.md): a curated
association exists only for a significant hit, so this is the one table that can say *tested, and
nothing was found*.

The two tables stay apart on purpose (upstream refused to fill `gwas_effects.csv`'s standard error
from here). A consumer joins them by study and variant, checking both alleles in order.

## When a module needs it

When the author names studies whose tests of the module's variants matter, including the ones where
nothing reached significance: a replication, a null in another ancestry, a large biobank scan. It is
never a lead table and never required. A human module on GRCh38 only: the files are human and
GRCh38, and a module stating another species is declined before anything is read.

## Who writes which cell

- **The pass writes every cell**: `enrich_gwas_summary_stats(spec_dir, studies=[...])`, over upstream's
  `just_dna_enricher.gwas_sumstats.enrich_gwas_summary_stats`. No cell is authored. Do not type a row:
  the next run merges by key and cannot tell a typed row from a read one.
- **The author decides only which studies**, by accession (`GCST…`). That choice is the whole
  question this table answers, and the file cannot give it back: a study that holds none of the
  module's variants writes no row. This is why `refresh_sidecar` refuses the table and says to re-run
  the pass with the same studies.
- **Orientation is the file's.** `effect_allele` and `other_allele` are the harmonised file's, and
  `hm_code` keeps the Catalog's harmonisation code, including evidence of a flip. Nothing is flipped
  to agree with an authored row or with `gwas_effects.csv`. Compare alleles before comparing signs.
  Since 0.15 (RM695) an indel is matched only in the study's other-then-effect order, so a deletion's
  line no longer answers for the mirrored insertion; substitutions still match in both orders. A table
  filled before 0.15 may keep such a row, since the pass merges. `refresh_sidecar` refuses this table
  (above), so copy it outside the spec directory, read the copy back, delete the table, and run
  `enrich_gwas_summary_stats` again with the same studies.
- **`p_value` is verbatim**, kept even when it underflows float64; `p_value_num` is then empty, and
  the report counts those rows (`p_value_underflows`).
- **`source` names the study's own licence row** (`gwas_catalog:<accession>`, layer `gwas_effect`),
  written in the same commit as the rows. The licence comes from the study's live record: the CC0
  deed, the EBI terms of use, or no named licence, which is written as unknown. Unknown is not
  permission, and `use` gates nothing here.

## How it is matched

By the variant's **GRCh38 position in `resolution.csv`**, then the unordered allele pair, each side
trimmed alone. So run `enrich_module` first: a variant with no GRCh38 placement is listed in
`unplaced` and not asked, and one resolved on another build in `off_build`. For one study and one
variant there are four outcomes, kept apart in the report:

| Outcome | Row? | Report field |
|---|---|---|
| the study holds the position with these alleles | yes, a null result included | `found` |
| the position, with other alleles only | no | `other_alleles` |
| not in the study at all | no; **never "no effect"** | `not_in_study` |
| the study could not be read | no; unchecked, never absent | `unread` (strict refuses the run) |

A matched line holding a cell the format cannot store is withheld and counted by column
(`withheld`); a window holding a line of another width than the header is `unreadable`, unknown.

## What moving this table moves

- Its rows hash into `manifest.gwas_summary_stats.signature` with `row_count` and the sorted licence
  `sources`; the compiled file is `gwas_summary_stats.parquet`. Any new row moves the artifact
  digest. A module without the table carries `gwas_summary_stats: null` in the manifest, and adding
  the key in 0.14 moved neither its parquets nor its `content_signature`.
- `compare_modules` and `compare_to_published` read it by that signature, so a study re-read with a
  changed file shows as moved.
- **An edit elsewhere can orphan it.** Drop or re-key a variant and its rows stay, naming a key the
  module no longer carries (`derived_row_orphan`, below). Re-run the pass after narrowing the
  variants, or delete the file first for a clean derivation: the pass merges, it never clobbers.

## Cost

Per study: a record request, a folder listing, the tabix index and one range read per variant
window, at the Catalog's pace. A study with no index (the legacy harmonised layout) is streamed whole,
up to `max_stream_mb`, so a legacy file can cost hundreds of megabytes. `bytes_read` says what the run
cost. Offline it is a no-op: there is no snapshot to fall back on.

## The symptom when it lies

- **`derived_row_orphan`: `gwas_summary_stats.csv carries statistics for N identity(ies) no variant
  in this module carries`.** A warning in both modes. The variant list was narrowed since the pass
  ran; re-run the pass rather than editing rows. [`SYMPTOMS.md`](../../module-101/references/SYMPTOMS.md)
  has the code.
- **A study absent from the table** is either one that held none of the variants or one that could
  not be read. Only the run's report tells them apart (`not_in_study` against `unread`); keep it, or
  re-run with the same studies.
- **A sign that disagrees with `gwas_effects.csv`** is usually two orientations, not two answers:
  read both rows' effect alleles and this row's `hm_code` first.
- **Consumers.** Format 0.14's integration note asks each consumer to include the parquet in its
  integrity checks when present and to join it by study and variant, checking both alleles in order;
  whether just-dna-lite shows it yet is unchecked here. A reader older than 0.14 ignores the key.

## Ask the live schema

`describe_machine_table("gwas_summary_stats.csv")`, `list_tables` (its `keyed_on`). Symbols worth
naming rather than quoting: `just_dna_format.gwas.GwasSummaryStatRow`,
`just_dna_format.integrity.gwas_summary_stat_signature`,
`just_dna_format.manifest.GwasSummaryStats`, `just_dna_enricher.gwas_sumstats.SummaryStatsResult`,
`just_dna_compiler.compiler.fact_checks._cross_check_gwas_summary_stats`.
