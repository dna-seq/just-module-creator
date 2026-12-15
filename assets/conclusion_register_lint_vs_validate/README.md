# `conclusion_names_other_genotype`: two wordings, one SYMPTOMS entry

A reference example from the tester seat's recheck of plugin 0.48.33 (just-dna 0.11.0) on 2026-12-14, installed copy,
host MCP, unattended. Not a module: two `variants.csv` rows and one copy of the HFE spec, enough to show the same
0.11 check speaking two ways.

## The rows

Two rs1800562 rows whose conclusions each open by naming the other row's genotype (`A/A` row says `A/G: …`, `A/G` row
says `A/A: …`), the swapped-pair case `SYMPTOMS.md` describes.

## What each surface says

**`lint_rows(variants.csv, …)`**, the two rows plus `conclusion_lay` with the same slip (the text sent is
`lint_rows_input.csv` here): 4 warnings, `source: upstream`, one per row per register, no code, e.g.

> conclusion_lay names genotype A/G (on line 3) at this locus and never this row's A/A — check that the text belongs
> to this genotype: two rows' conclusions may be swapped, or one copied from its neighbour

(`just_dna_compiler.hints`, line 906 of the installed 0.11.0.)

**`validate_module(strict=false)`** on a copy of `data/interim/r40_hfe_rev` with the slip in `conclusion` only
(`data/interim/r44_conc`): 1 warning for both rows, code `conclusion_names_other_genotype` in `warnings_summary`:

> 2 variants.csv row(s) carry a conclusion that names another genotype at the locus and never the row's own, and the
> rows name each other, so two conclusions look swapped: e.g. rs1800562 A/A names A/G; rs1800562 A/G names A/A. Check
> which text belongs to which genotype; nothing here is changed. Register: conclusion.

(`just_dna_compiler.compiler.variant_checks`.)

Our own conclusion rule (`authored_findings`, `source: just-module-creator`) is silent on both, by its stated design: it
matches only bare doubled tokens (`AA`), never the slashed spelling, for a measured reason in its docstring.

## What it found (F221, in `docs/dogfooding.md`)

`skills/module-101/references/SYMPTOMS.md` keys its entry on the compile wording (*"a conclusion that names another
genotype at the locus"*, *"ends `Register: <field>.`"*, *"a count of warnings is not a count of rows"*). The lint
wording shares none of those phrases, carries no code, and counts one warning per row per register, so an agent
decoding a `lint_rows` warning by its text does not land on that entry, and the counting sentence reads wrong for it.
The advice itself (read both rows, rewrite every register named, through a logged edit) fits both.

## Recheck on main e322bd1 (2026-12-14 ~23:15Z, read)

`skills/module-101/references/SYMPTOMS.md`'s `conclusion_names_other_genotype` entry now quotes the lint form,
*"`<register>` names genotype `A/G` (on line 3) at this locus and never this row's `A/A`"*, which is the wording
`lint_rows` gave above. Holds fixed on main; recheck on the installed copy at the release that carries 42f904b.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

`lint_rows(variants.csv)` on `lint_rows_input.csv`: 4 warnings, `source: upstream`, one per row per register, worded
*"conclusion_lay names genotype A/G (on line 3) at this locus and never this row's A/A — check that the text belongs to
this genotype: two rows' conclusions may be swapped, or one copied from its neighbour"*. The installed
`SYMPTOMS.md` entry now quotes that wording (up to the colon) beside the compile's and says a swapped pair in two
registers is four. **F221 holds fixed.**
