# Integration ledger: just-dna 0.16

Read at: `701589e0`

Source: `git -C /sources/just-dna-format show 701589e0:docs/INTEGRATION_0_16.md`, "Complete for the release" by its
own words (the 0.16.0 cut, 2027-01-01). First read at `b8c9944e`, then `6513ab5a` (2026-12-30), both previews; the
delta from `6513ab5a` was read whole with the source diff on 2027-01-01. **No tag and nothing on PyPI yet** (as of
2027-01-01 12:00 CET), so this is read at the cut's commit, and **`Read at:` moves to `v0.16.0` when the lock installs
it, before any release says "adopted"**.

Lock on branch `build/adopt-0.16`: format, compiler and enricher 0.16.0 at `701589e0`, and the registry client at
`94cb78c` (0.46's branch, which still calls itself 0.45.3), all by git source. The branch also carries `[tool.uv]
override-dependencies`, because that client still caps format below 0.16; **neither reaches `main`**.

States: carried (where it lives), not ours (whose, why), or owed (what is missing; each names `RM188`, the roadmap
item that builds the rest of this adoption).

The contract pin test, red on the previews, is green since the cut moved the enricher to 0.16.0.

**Nothing enriched with this build is published, and a `resolution.csv` it wrote is not sent to a registry on 0.45**
(registry 0.46's note): a 0.15 compiler cannot read its verdicts. So the release waits for 0.46 on both instances.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree | note |
|---|---|---|---|
| Title: "Integrating 0.16 — what changed against the 0.15 surfaces" | yes | this ledger; pyproject.toml floors on the branch | carried: this ledger is the account |
| Preamble: a preview opened with the `0.16` branch, grows until the cut; `D25` | no | n/a | not ours: upstream's release process. Our own D-series ids are unrelated |
| Preamble: "Versions": all three packages 0.16.0, floors `>=0.16.0` | yes | pyproject.toml (`>=0.16.0,<0.17` for all three), uv.lock | carried on the branch only; the floors reach `main` at the cut |
| "1. The surface delta" | yes | rows below | item by item |
| "Old-reader breaks" (the closed-vocabulary table) | yes | pyproject.toml floors; skills/module-101/references/SYMPTOMS.md | carried: the floors move every reader of ours to 0.16 together |
| Old-reader: `VALID_STATISTICS` gains `auc` (RM653) | yes | skills/module-tables/references/score_references.md ("discrimination, which is not a distribution"); SYMPTOMS.md (the two score auc codes) | carried |
| Old-reader: `VALID_WARNING_CODES` gains `logo_magic_mismatch` (RM764) | yes | SYMPTOMS.md (`logo_magic_mismatch`); skills/module-tables/references/logo.md | carried |
| Old-reader: `VALID_WARNING_CODES` gains `derived_rows_of_another_species` (RM741) | yes | SYMPTOMS.md (`derived_rows_of_another_species`) | carried |
| Old-reader: `VALID_WARNING_CODES` gains `trait_category_unused` (RM648, RM763) | yes | SYMPTOMS.md (`trait_category_unused`, with RM778's caveat); the two trait dossiers | carried |
| Old-reader: `VALID_WARNING_CODES` gains `condition_source_terms_unknown` (RM763) | yes | SYMPTOMS.md (`condition_source_terms_unknown`) | carried |
| Old-reader: `VALID_CONDITION_INTERVALS`, `VALID_CONDITION_KINDS`, `VALID_CONDITION_STATISTICS`, `VALID_CONDITION_UNITS` | yes | skills/module-tables/references/condition_facts.md | carried: the dossier explains what a model cannot (what each kind counts), and points at `describe_table` for the members |
| Old-reader: `VALID_HERITABILITY_KINDS` | yes | skills/module-tables/references/heritability.md | carried: the same, and the guard `test_no_shipped_prose_enumerates_a_closed_vocabulary_upstream_owns` keeps the members out of our prose |
| Old-reader: `VALID_TRAIT_BOUNDS`, `VALID_TRAIT_MATCHES`, `VALID_TRAIT_STATUSES` | yes | heritability.md (bound, status), condition_facts.md (`trait_match` as a judgement) | carried |
| Old-reader: `VALID_ERROR_CODES` stays out of the table (the pm's ruling, 2026-12-24) | no | n/a | not ours: upstream's own scoping rule for that vocabulary |
| Reader row: identity consumers, `covariate=constant` needs `just-prs>=0.12.9` (RM757) | yes | skills/module-tables/references/model_terms.md | carried: the dossier names the consumer floor and that a 0.15 compiler refuses the spec |
| Reader row: `multi` in `score_references.csv` (RM732) | yes | score_references.md (`multi`, and an empty cell in a pre-0.16 row) | carried |
| Reader row: optional `phenotype` in `score_references.csv` (RM653) | yes | score_references.md; it joins the key only when stated | carried |
| Reader row: `score_auc_phenotype_unmatched`, `score_identity_auc_phenotype` in `errors_summary` | yes | SYMPTOMS.md (one entry titled by both codes); models.py `ValidationReport.errors_summary` | carried |
| Reader row: `logo_unreadable` in `errors_summary` (RM768) | yes | SYMPTOMS.md (`logo_unreadable`); logo.md | carried |
| "New public names and fields" | yes | rows below | item by item |
| `ScoreReferenceRow.phenotype`; `rs334_dosage`'s digest moves on recompile (RM653) | yes | score_references.md | carried: the digest note is upstream's own example, nothing of ours pins it |
| RM731: `EnrichmentResult.withheld_rsids`, `.partially_withheld_rsids` | yes | models.py `EnrichReport.withheld_rsids`, `.partially_withheld_rsids`; tools/passes.py `enrich_module` | carried in `0d106260`; the description says to read the second even when `fully_resolved` is true. tests/test_upstream_0_16.py (both dictionaries over a fully resolved run, and `{}` rather than null on an unpatched one) |
| RM660: `draft_model_terms(long_class_column=, long_class=)` | yes | tools/passes.py `draft_from_supplement(long_class_column=, long_classes=)`; model_terms.md | carried in `0d106260`; tests/test_upstream_0_16.py (the classes reach upstream in equation order) |
| RM674: `PlacementCheck.pieces(rsid, locus)` | no | n/a | not ours: moved to 0.17. Withdrawn from 0.16 after this commit (upstream's correction, 656741617): its second review round found it refuses genotype sets 0.15.3 compiles, so mirrored sites behave as in 0.15.3 and the text written for it here is taken out |
| RM648, RM763: `HeritabilityRow`, `ConditionFactRow`, their parquets and authored identity | yes | tools/authoring.py `_SUBJECTS`; heritability.md; condition_facts.md; module-tables/GUIDE.md; the routers | carried |
| RM773: `condition_kind` gains `period_prevalence` and `age_at_diagnosis` | yes | condition_facts.md (neither age reading can be inferred from the other) | carried |
| RM764: `manifest.IMAGE_MAGIC`, `compiler.LOG_IMAGE_MAGIC` | yes | logo.md; SYMPTOMS.md | carried: we name neither constant, and read the warning |
| RM742: `spelling.module_taxon(species, genome_build)` | yes | species.py `resolve` (the build's taxon, as `module_taxon(None, build)`) | carried: upstream's own species gate reads a build's taxon the same way, so our refusal and its refusal cannot drift. `manifest.module_species` stays the answer for a compiled artifact, which this layer does not read |
| RM741: `spelling.SOURCE_TAXA`, `source_taxa(...)` | yes | SYMPTOMS.md (`derived_rows_of_another_species`) | carried: we read the warning, never the constant |
| RM752: `SV_DUPLICATION_OVERLAP_MATCH` 0.6, `SV_OVERLAP_MATCH` 0.7 for deletions and inversions | yes | skills/module-tables/references/sv_extents.md | carried: the dossier's "until 0.16" line is replaced, and says a stored `DUP` verdict is recomputed |
| RM746: `catalog_scores.override_rows(artifact_rows)` | no | n/a | not ours: a consumer's replay of a bound score |
| RM750: `table_checks.SILENT_PAIR_PHRASE` | yes | SYMPTOMS.md (the paragraph under the two diplotype ambiguity entries) | carried: the phrases are used only of conflicting groups now, codes and counts unmoved, so a message that used to say the rows disagree may now say they do not |
| RM761, RM762: the six `ancestry_panel` row models; the compiler's pairings; `subjects.names_module_sites` | yes | tools/authoring.py `_SUBJECTS` (six subjects); skills/module-tables/references/ancestry_markers.md; tests/test_skills.py `_COVERED_INSIDE`; module-tables/GUIDE.md; create-module and module-101; assets/reference_examples/gnomad_ancestry_panel/ | carried |
| RM761: `reference_examples/gnomad_ancestry_panel/` is the worked example | yes | assets/reference_examples/gnomad_ancestry_panel/ (copied from upstream's branch in `0d106260`); its README states the site-selection rule | carried: measured by hand on the branch — validates strict, compiles, verifies, reverses, compares `same` |
| RM781: `ancestry_site_allele` refuses a marker or loading whose `ref` and `alt` are not distinct A/C/G/T sequences | yes | ancestry_markers.md ("Both alleles are plain sequences that differ"); SYMPTOMS.md (the `ancestry_*` entry) | carried: probed on the installed format, where `*` and `N` meet the shared allele rule first and carry no code |
| RM782: a reader multiplies the placed genome's coordinate by its axis's `correction` | yes | ancestry_markers.md (`correction`) | carried on our half: copy it, never fold it into another number. The multiplication is a consumer's |
| "Behaviour changes" | yes | rows below | item by item |
| New CSV names (RM776): a private file under one of the eight names is refused; "Publishing with 0.15" compiles without the tables | yes | SYMPTOMS.md ("A file of your own named ...") | carried: probed, an unknown-column `heritability.csv` in `hfe` is refused by name |
| Field meanings (RM780); `reported_range` without a middle (RM771) | yes | condition_facts.md, heritability.md | carried: the members' meanings are in the descriptions `describe_table` passes through, the range rule in the dossier |
| RM775: only a central age needs a `statistic` | yes | condition_facts.md (`statistic`) | carried: the hedge written at `b8c9944e` is gone; probed both ways |
| RM777: `trait_match` other than `same` needs a `trait`; a withheld count needs its source | yes | condition_facts.md (`trait_match`, `status`) | carried: probed |
| RM778: section names are checked only where an annotation table can use them | yes | SYMPTOMS.md (`trait_category_unused`) | carried: the hedge is gone; probed on `hfe` (warns) and on the panel example (silent) |
| RM779: both tables store negative zero as zero | no | n/a | not ours: upstream's canonical form, and nothing of ours hashes a cell |
| RM674: multi-ALT mirrors, the ClinPGx drafter skips witnessed swapped carriers, rs746071566 | no | n/a | not ours: moved to 0.17. As the first RM674 row |
| RM744: coordinate queries skip and count off-primary GRCh38 loci | yes | SYMPTOMS.md (`resolution_off_primary`, 0.15); `refresh_sidecar(sidecar="resolution")` | carried: the 0.16 half is "check previously generated sidecars before publishing", which the refresh route already is |
| RM745: recheck animal rsID placements with `enrich --rederive`; a failed reference read gives no verdict | yes | skills/module-enrich/GUIDE.md ("Re-check an animal module's placements after 0.16") | carried: `refresh_sidecar(sidecar="resolution")` is the route, no verdict is not a negative, and a resolved rsID may still have a withheld locus |
| RM745, added at the cut: a re-derivation keeps a row whose only locus was refuted and names it in `withheld_rsids`; delete that row by hand | yes | skills/module-enrich/GUIDE.md ("Re-check an animal module's placements after 0.16") | carried |
| RM755: `draft --no-definitions` / `--definitions`; `draft_gene(..., definitions=)` | yes | tools/passes.py `draft_from_cpic(definitions=)` and its docstring (CC0 curation alone, or a refusal rather than a silent omission) | carried in `0d106260`; tests/test_upstream_0_16.py (all three states, `None` handed over as `None`) |
| RM747, RM783: a `same_event` verdict records the ALTs that agree individually; a row with none, or with one in common, is covered | yes | SYMPTOMS.md ("A strict compile refuses a coordinate disagreement after an `alts` edit", beside the 0.14.4 entry) | carried: `refresh_sidecar(sidecar="resolution")` is the route |
| RM751: `sv_extents.csv` can describe a symbolic `haplotypes.csv` allele; `sv_extent_describes_nothing` names both tables | yes | sv_extents.md ("a companion, never a lead table"); SYMPTOMS.md (`sv_extent_describes_nothing`) | carried: both now name either table, and the consumer's join is upstream's |
| RM784: an extent keeps its `variants.csv` key and position; two extents for one haplotype allele are `duplicate_row_key` | yes | sv_extents.md (the two joins, `duplicate_row_key`); SYMPTOMS.md (the `sv_extent_*` errors) | carried: the dossier's join on `variant_key` for both tables was the preview's and is corrected |
| RM786: `other_assembly` only when no locus survives on the module's assembly | yes | skills/module-enrich/GUIDE.md (the withheld reasons) | carried |
| RM748: `spec_tables` raises `SpecError` on a missing, unreadable or invalid `module_spec.yaml` | yes | tools/authoring.py `trace_module` (the guard, naming RM748) and `module_signature`; tools/research.py `registry_is_published`; tests/test_pipeline.py | carried: the one unguarded caller the liaison's probe found is guarded |
| RM750: the two diplotype texts say "different conclusions" only of conflicting groups | yes | as the `SILENT_PAIR_PHRASE` row | carried there |
| RM752: `sv_call_verdict` matches a duplication from 0.6 | yes | sv_extents.md | carried |
| RM757: an unbound identity sum starts at the constant or zero; added once to a mean | yes | model_terms.md | carried |
| RM768: an unreadable selected logo stops both commands before output | yes | SYMPTOMS.md (`logo_unreadable`); logo.md | carried |
| RM770: a workbook with a DTD or entity declaration appears under "unreadable file"; a missed quote stays unsettled | yes | skills/module-tables/references/literature.md (the `quote_source` bullet's 0.16 paragraph) | carried: it belongs with the pass's coverage, not with our four fetch tools, because it decides what a miss means |
| RM764: `validate` and `compile` warn once on a logo prefix mismatch; bytes and digests unmoved; a refusal at 1.0 | yes | SYMPTOMS.md; logo.md | carried |
| RM742: human-only passes warn and continue on no verifiable taxon; a conflicting species and assembly stop them | yes | species.py `_species_refusal`, `contradiction_message`; tests/test_species.py::test_a_contradictory_species_declaration_is_found_and_is_not_a_decline | carried: a contradiction is said as a correction to make, never as a step to skip, and the message says every pass is stopped by it. A warn-and-continue run raises nothing, so nothing of ours intercepts it |
| RM741: both modes warn once per derived table with facts outside the module's species; rows intact | yes | SYMPTOMS.md | carried |
| RM743: direct IPD-IMGT/HLA checks refuse animal modules before reading a reference | yes | species.py (`SpeciesMismatch` through `declined_message`) | carried |
| RM767: unsigned HTTPS to `pmc-oa-opendata.s3.amazonaws.com`; every version of an open article's supplements; a separate 60-second PDF limit | partly | literature.md (the same paragraph) | carried on our half: coverage names the versions and tells an absent article from a failed listing. The behaviour is upstream's pass, carried by the lock, and the egress allowance is a deployment's |
| RM670: the supplements extra searches Word `.docx`, including text split across runs | yes | literature.md (the same paragraph), naming `refresh_sidecar(sidecar="literature")` as the re-derive | carried |
| RM774: the literature pass searches one level of publisher archives; coverage can name `ARCHIVE/MEMBER` | yes | literature.md (the same paragraph), with the 200-file limit and both PDF clocks across all archives of one article | carried |
| RM787, RM788, RM789: a store image leaves a miss open unless JATS names it a figure; inline supplements, tar directories, a stale worksheet range | yes | literature.md (the `quote_source` bullet) | carried: the first changes what a miss means; the other three are repairs a re-derive picks up, by the route already named there |
| RM790: a script running the literature pass needs `if __name__ == "__main__":` | yes | server.py (its guard; the console script's own); launch.py | carried: the server is started only under a guard, so a child process that imports the main module again starts nothing |
| "Corrected derivations" | yes | rows below | item by item |
| RM674: `enrich --rederive` with witness snapshots, then recompile, to replace whole-locus verdicts at mirrored indels | no | n/a | not ours: moved to 0.17. As the first RM674 row |
| RM783: `enrich --rederive` and recompile to replace earlier 0.16 verdicts | no | n/a | not ours: only a module enriched by a 0.16 preview build holds one, and this branch publishes none |
| "Two variants at one coordinate" (RM747, RM783, RM808): a second row with a wrong ALT, compiled by 0.15.3, is refused under `strict`; correct the ALT or coordinate, then re-derive | yes | SYMPTOMS.md ("A strict compile refuses the second of two `variants.csv` rows at one rsID and coordinate") | carried: names the blank first row and the scoring term too |
| RM808: a module with a respelled blank-ALT row beside a positionless scoring term compiles again after `enrich --rederive` | no | n/a | not ours: only an earlier 0.16 preview build refused it |
| `manifest.stats` tier maps: a module with no variant row and no gene-bearing table now carries every tier at zero | yes | skills/module-tables/GUIDE.md and skills/module-101/GUIDE.md (`manifest.stats` is written at compile time) | carried: a reader of ours that treated an absent key as zero sees no difference, and the panel example is exactly the module that found it |
| "2. Per-consumer check / change lists" | yes | rows below | item by item |
| Score readers (RM653): skip `statistic=auc` when placing people; read it as discrimination | yes | score_references.md | carried |
| Publishers (RM747): upgrade the compiler before refreshing verdicts with the 0.16 enricher | yes | pyproject.toml floors move the trio together on the branch | carried: our floors cannot admit a 0.15 compiler beside a 0.16 enricher |
| Structural call readers (RM751, RM784): join `sv_extents.parquet` to `haplotypes.parquet` | no | n/a | not ours: a consumer's join; we read no sample |
| Report readers: display `heritability.parquet` and `condition_facts.parquet` by section; respect the unit; a `reported_range` with no `value` draws two ends | partly | condition_facts.md (the `reported_range` rule, stated for the author); just-dna-lite owns the report | carried on our half: the authoring rule is the dossier's, the drawing is -lite's |
| Discovery and registry readers (RM761, RM762): accept either panel table as a lead table | yes | ancestry_markers.md ("a lead table with no `variants.csv`"); the routers | carried on our half; the registry's index is its own |
| Manifest readers should upgrade format before reading the new warning code (RM741) | yes | pyproject.toml floors | carried |
| Publishers should check the species and remove stale human rows before distributing an animal module | yes | SYMPTOMS.md (`derived_rows_of_another_species`) | carried |
| Enricher callers should handle `SpeciesDeclarationError` (RM742) and `SpeciesMismatch` on direct HLA checks (RM743) | yes | species.py `_species_refusal` finds either, one walk, through causes and groups; `declines` wraps every tool | carried: the two are unrelated types, so neither shadows the other, and the test pins that |
| "3. Known issues": RM748 and RM750 are fixed on this branch | yes | the RM748 and RM750 rows above | carried there |
| Known issue RM800 (placed in 0.17): supplement searches skip comments, text boxes, images, charts, embedded and attached files without naming them; a table printed as an image is outside the search | yes | literature.md ("A complete search still has places it does not look") | carried: it limits what `quotes_found` 0 beside `supplement` may be read as |
| Known issue: mirrored indels (RM674, placed in 0.17): a homozygous longer insertion can be filled on the deletion's locus, as in 0.15.3 | no | n/a | not ours: unchanged from what we install, and upstream's to fix |
| "4. What changed since the preview": RM674 and RM785 out; the "Two variants" entry added; preview-enriched sidecars re-derived | yes | the rows above | carried there. No module of ours enriched with a preview build is published |

## What the release still owes

Every heading and id of the note at `701589e0` is accounted for above. `RM188` closes the rest once PyPI serves
0.16.0 and registry 0.46 is on both instances: read the note at the tag and diff it against `701589e0`, move
`Read at:`, and raise the floors without the git sources and the override.
