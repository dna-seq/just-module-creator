# The ancestry reference panel: six files, one table

> **Written 2026-12-30 against format, compiler and enricher 0.16.0** (`importlib.metadata`, this
> repo's venv). Every column, type, requirement and vocabulary is generated upstream at
> <https://just-dna.life/just-dna-compiler/tables/ancestry_markers/> and its neighbours, and live in
> a session from `describe_table("ancestry_markers.csv")` and `table_requirements(...)` for each file
> below. This file keeps what a model cannot state: who decides which cell, what an edit moves, and
> the symptom when the table lies. Where the two disagree, the generated page and the tool are right
> and this file is the bug.

**One dossier, six files**, because no one of them can be decided alone: the compiler checks them
against each other and refuses a half-panel. `ancestry_markers.csv`, `ancestry_groups.csv`,
`ancestry_parameters.csv`, `ancestry_loadings.csv`, `ancestry_axes.csv`, `ancestry_people.csv`.
They arrived in format 0.16 (upstream `RM761`, `RM762`).

## What it is

A module can carry **a detector's reference panel**: the sites an ancestry method reads, and what
each named group looks like at them. It annotates no genotype, names no person's result, and holds
nothing about the genome under test — a reader counts the alleles in its own VCF and compares. That
separation is the whole design: published counts about a group are annotation, versioned and licensed
like any other table, while the genome being described never enters the module.

**A panel is a lead table with no `variants.csv`.** The worked example is
`assets/reference_examples/gnomad_ancestry_panel/`: markers, groups, a licence row and a readme, no
variant rows, no studies, round-tripping under `strict`.

**Its sites are not the module's subjects.** Both site-bearing models set `_REFERENCE_SITES`, and
`compiler.subjects.names_module_sites` excludes them from subject discovery, so a panel's positions
are not offered to resolution, to a check, or to anything that asks "what does this module say about
this locus?" They are reference, not annotation. `describe_table` says so per column.

## The two halves

A panel is **counts**, or **a PCA decomposition**, or both. Which files are present decides which,
and the compiler enforces the pairing (`compiler/tables.py::_PANEL_NEEDS`, five rules, each missing
partner its own refusal):

| Half | Files | Says |
|---|---|---|
| Counts | `ancestry_markers.csv` + `ancestry_groups.csv` | at each site, how often the `alt` allele is seen in each group |
| PCA | `ancestry_loadings.csv` + `ancestry_axes.csv` (+ `ancestry_people.csv`) | at each site, its loading on each axis of a decomposition |
| Either | `ancestry_parameters.csv` | numbers a method fitted or chose for this panel |

- markers and people need groups; axes and people need loadings; loadings needs axes; groups and
  loadings need people or markers; parameters needs markers or loadings.
- **A combined panel may omit people.** `ancestry_people.csv` is what lets a reader project a genome
  onto the published individuals, and it is the one file that turns the loadings and the people into
  *two factors of one decomposition* — which is why it, and only it, switches on the unit-vector check.

**Indices, not file order.** `population_index` and `axis_index` number the positions in every
pipe-separated list, from 1 upward with no gaps, and the rows may sit in any order. This is the panel's
single most important property: a list member means nothing except by its index.

## Identity card

| | |
|---|---|
| Models | `just_dna_format.ancestry_panel`: `AncestryMarkerRow`, `AncestryGroupRow`, `AncestryParameterRow`, `AncestryLoadingRow`, `AncestryAxisRow`, `AncestryPersonRow` |
| One row is | markers/loadings: one biallelic reference site. groups: one named group. axes: one axis. people: one published person. parameters: one number |
| Natural keys | run `hints.key_fields(...)` per file — the site tables key on `(chrom, start)`, the index tables on their index, people on `person_id`, parameters on `(method, parameter)` |
| Becomes | one parquet per file, same stem |
| Authored | yes; no drafter fills any of them |
| Subjects | **excluded** (`_REFERENCE_SITES`) |

## Who decides which cell

- **Every number is the source's**, copied per group or per axis. `allele_counts` with
  `allele_numbers`, **or** `allele_frequencies` alone for a source that publishes no counts — never a
  mix of the two shapes across the panel (`ancestry_marker_shape` per row,
  `ancestry_mixed_shapes` across it). Counts are preferred because they carry how much was measured;
  frequencies lose it.
- **One `alt` per position.** The site tables hold a single counted alternate allele, so a position
  with two real alternates is not two rows — it is a position the panel leaves out.
  `ancestry_repeated_position` refuses the duplicate, because two rows would count an absent site as
  reference twice.
- **Both alleles are plain sequences that differ.** `ref` and `alt` hold A, C, G and T only, at any
  length, so an insertion or deletion is spelled out. A symbolic allele, or an `alt`
  equal to its `ref` once case is ignored, is `ancestry_site_allele`; `*` and `N` are refused by the
  allele rule every table shares, without that code. A panel counts copies of one exact
  sequence, and a site that cannot be spelled so is a site the panel leaves out.
- **`correction` is for the genome being placed, never for the panel.** Where the source publishes a
  shrinkage factor per axis, copy it; a reader multiplies the new genome's coordinate by it and leaves
  the groups' centroids and the published people alone (RM782). Empty means none was published. Do not
  fold it into `singular_value` or into the loadings: they are independent numbers.
- **An unknown member is empty, in both count lists at once.** `ancestry_half_known_count` refuses a
  count without its number, and `ancestry_count_above_number` refuses a count above it.
- **`population` is the token, `source_label` the source's own spelling.** The token is unique across
  the panel (`ancestry_population_repeated`) and is what `ancestry_people.csv` names
  (`ancestry_population_missing`). `ancestry` maps the group onto a 1000 Genomes superpopulation and
  is empty where none fits — gnomAD's `mid` and `remaining` are the worked examples of that honesty.
  `source_group` is the published broader label and is **stated for every group or for none**
  (`ancestry_source_group_partial`): a vote over a half-filled column has no meaning.
- **Which sites a panel carries is a decision, not a transcription.** The example's README documents
  its own rule (a called-alleles floor, a frequency floor, pairwise F_ST, a spacing rule) because
  nothing in the format records it. Write that rule down in the module's README: it is the only place
  a reader can learn why these sites and not others.
- **Site selection must not be read off the module it will score.** A panel chosen to separate the
  very samples it is then used on is a check agreeing with itself; the sites come from the published
  reference, and the rule that picked them is stated.
- **Parameters are the method's own numbers**, each with a `basis` saying what it was measured on or
  that it was chosen. `method` and `parameter` are spelled as the method's library spells them.

## What an edit moves

- **Removing a site is not a local edit.** The loadings and the people are two factors of one
  decomposition, so dropping a marker row breaks the sums (`ancestry_axis_not_unit`, tolerance 1e-6,
  checked only on a whole-read panel with people and only when nothing else is wrong). On a
  counts-only panel there is no such check: a dropped site simply makes the panel weaker, silently.
- **Renumbering an index renumbers every list in the panel.** `population_index` and `axis_index` are
  positions, so inserting a group means editing every marker row. Expect `ancestry_index_gap` and
  `ancestry_list_length` while a renumbering is half-done; they are the guard rail, not the problem.
- Adding or removing a file changes which half the panel is, and may draw a `*_missing` refusal naming
  the partner it now needs.
- Everything here is authored: a hand edit goes through `record_override` like any other.

## The symptom when the table lies

- **A shifted list is the defect this family invites**, and it is invisible: counts under the wrong
  group compile, hash and publish exactly like correct ones, and the detector reports the wrong
  ancestry with full confidence. The index rules (`ancestry_index_gap`, `ancestry_list_length`) catch
  a list of the *wrong length*; they cannot catch a list of the right length in the wrong order. Check
  one marker's numbers against the source by hand before publishing.
- **`ancestry_alleles_disagree`** means the two halves name different `ref` or `alt` at one position —
  one of them was copied against the other strand, and the loadings then point the wrong way.
- **`ancestry_number_above_people`** (above twice a group's `n_people`) is usually a count pasted from
  a different group or a different release.
- **A panel from one window of one chromosome is not an ancestry detector**, whatever its checks say.
  The example says so about itself. Scope belongs in the README, because no check can state it.

## Ask the live schema

```
list_tables()                                      # which table, and what each one is for
describe_table("ancestry_markers.csv")             # and each of the other five by name
table_requirements("ancestry_groups.csv")          # what is required, and what pairs with what
hints.key_fields("ancestry_people.csv")            # the natural key
```
