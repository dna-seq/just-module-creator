# Changelog

What actually shipped, newest first. Includes cross-repo integration changes made
on our side, so agents in sibling repos are not surprised.

## [Unreleased]

- **`module-revise` says what the card shows on registry 0.45.3 (F346).** Title, description and licence follow the
  latest version, whichever was published last, so a patch to an older line no longer changes them. Only the README
  stays behind when the latest version is yanked or deleted; the skill names `registry_amend_readme` for it. The
  README guide no longer says the last publish wins.
- **The texts on `test-` account names say what the registry now warns about itself (F343):** a rename, and not a
  registration.

### With registry 0.46 and format 0.16 (on `build/adopt-0.16`, not on `main` until both are out)

- **A `test-` organisation is refused for production before any request**, as its namespaces already were: registry
  0.46 refuses it (F341's rule). A new `test-` account production refuses is explained, with the way out.
- **`registry_search` takes `has_heritability`, `has_condition_facts` and `has_ancestry_panel`**, and each card
  carries the registry's `facts`, so an ancestry panel no longer reads as an empty module.
- **`remote_draft` takes `definitions`** for a CPIC draft, as `draft_from_cpic` does.
- **`registry_check` names the quotes that are settled as missing**, and no longer says an open case is one to look
  at first. It and `remote_derive` say why Ensembl gave an animal module's rsID no usable position.
- **`write_provenance_quote` says a replaced quote keeps the old one's result** in `literature.csv` until that
  table is re-derived: upstream counts an article's quotes and cannot see that one was edited.
- **Two 0.16 refusals have their cure written down:** a second variant row with a wrong ALT at a shared coordinate
  (`SYMPTOMS.md`), and an animal row whose only placement was refuted (`module-enrich`).

## [0.48.72] — 2026-12-30

- **The cleanup sentence for an organisation speaks of an organisation (F344).** `registry_create_org` called it
  an account with keys, and told a rehearsal organisation on the polygon to drop the prefix that gets it collected.
- **`trace_module` says which spec does not load** instead of passing a raw error on when a table does not
  validate; from upstream 0.16 a missing `module_spec.yaml` takes the same path (RM748).
- **A publish the polygon refuses as `duplicate_content` names the way out (F345):** `registry_delete_version` on
  the version holding the claim. On production, where nothing frees a claim, the refusal says so. `module-publish`'s
  symptoms row gives the same two answers.
- **A publish refused as `version_exists` says what that means (F347):** the number is taken, a yanked version
  included. It says how to tell with `compare_to_published` whether an earlier try whose answer was lost landed;
  otherwise another number, or on the polygon `registry_delete_version`.
- **`module-revise` says the card follows the version published last, not the newest (F346):** a patch to an older
  line puts its title, description, licence and README on the module's card, and a yank leaves the withdrawn
  version's there until a higher number is published. The registry's to change (their S53).

- **`registry_download` no longer mixes two versions in one folder or overwrites an edit (F348).** It wrote into
  `dest` as it found it and answered "verified", so a table a later version withdrew stayed and compiled in. A
  folder holding a file the download would change, or one it does not bring, is now refused with both lists and
  nothing is written; repeating a download unedited still works, and a hidden name at the top (`.git`) is not counted.

- **The 3668 title-quotes are no longer called published (Anton).** They were in a local copy of four modules
  converted from older ones; no public version carries one. The skills that cited them now say so, and the rule
  is unchanged: a title is never a `provenance_quote`.

## [0.48.71] — 2026-12-29

- **A `test-` account name is said to be what the cleanup deletes (F343).** The registry operator's
  `purge-test-data` removes an account or organisation whose handle starts `test-`, and the polygon gives no
  warning. `registry_rename_account` (its dry run too), `registry_register` and `registry_create_org` now say
  so; `registry_rename_namespace` says when a rename puts a namespace in the sweep's reach or takes it out.
  `registry_register` also said production refuses a `test-` account, which registry 0.45 accepts.
- **`SYMPTOMS.md` explains a draft refused over a row longer than its header** (upstream RM734, 0.15.3): what
  the message names, how to repair the row, and what an earlier draft may have cut off.
- **`module-publish` says which `test-` name is refused on production for a team (F341):** the namespace, by
  this plugin before any request, and not the organisation. The row said "a `test-` name" for both calls.

## [0.48.70] — 2026-12-29

- **just-dna format, compiler and enricher 0.15.3 in the lock**, no floor raised. A partial draft now refuses a
  CSV row longer than its header, where it dropped the extra cell (upstream RM734). Nothing to re-derive.
- **A logo whose name says another format is refused before it is sent (F340).** `registry_amend_version`
  sent it with a warning, and lost the warning when the registry refused the file; registry 0.45.2 refuses
  every such mismatch. The refusal now names the file name to use (`logo.png` or `logo.jpg`).
- **`registry_create_org` checks the name before it sends it (F339)**, as both namespace claims do: an
  illegal one is refused with the rule, where the registry's answer was a bare `invalid_org_name`. On
  production a `test-` organisation is created, as the registry allows, and the message says its namespaces
  cannot carry that prefix. The description says no call undoes it.
- **The organisation texts name the call that lists your organisations (F338).** `registry_create_org` and
  `module-publish` said the registry has none and that a saved account forgets an org namespace;
  since registry 0.32 `registry_whoami` answers `orgs` and `member_of`, and the account keeps it.

## [0.48.69] — 2026-12-28

- **just-dna format, compiler and enricher 0.15.2.** `check_variant_impact` with an AlphaGenome key the Atlas
  rejects now records `skipped: no_credential` (upstream RM756 and RM760, our S285), where the record said the
  check had run; re-run a check made with such a key. `next_step` says a key can be missing or rejected. A module that names
  no variant but carries variant facts draws `derived_row_orphan` (RM758), which has a `SYMPTOMS.md` entry
  now. The `frequencies.csv` dossier no longer says a source gives one `faf95` (RM759). No table needs
  re-deriving.
- **`registry_amend_version(logo_path=...)` reads the picture before it sends it (F337).** It checked
  only that the file existed, and the registry checks only the name's extension, so 123 bytes of plain
  text named `.png` became a published card's logo. The bytes now go through the reader `place_logo`
  uses: anything but a PNG or a JPEG is refused before any request, the changelog in the same call
  included. A picture worth a second look, or one whose name says the other format, is sent and said.

## [0.48.68] — 2026-12-28

- **The CPIC phenytoin guard is gone: enricher 0.15.1 fixes it at the source** (upstream RM754 and
  RM753; our F333). `draft_from_cpic` and `remote_draft(source="cpic")` no longer refuse phenytoin or
  fosphenytoin: the drafter writes no drug row for a recommendation CPIC keys on two genes and names
  the partner gene in `warnings`. Measured on this lock: 0 rows for both drugs live and from either
  CPIC snapshot, celecoxib unchanged. RM753 with it, live drafts work again — CYP2C9/celecoxib and
  CYP2D6/tamoxifen write rows where about two drugs in three used to fail.
- **A module drafted before that fix keeps its rows, and now something says so (F335).** A draft only
  appends, so re-drafting a module holding the old phenytoin rows leaves every one, and no upstream
  check names them. `lint_rows` and `validate_module` warn, per gene and drug, when a `diplotypes.csv`
  conclusion gives advice naming an allele of a gene the row does not carry. Read off the prose, not
  off a CPIC lane: a lane built before the fix answers "no partner gene" for exactly those rows, so the
  source would agree with itself. It asks rather than convicts — a row that only mentions the other
  gene is kept. `SYMPTOMS.md`, `module-draft`, `module-refresh` and `module-curate` teach delete, then
  re-draft.
- **`prune_rows` can keep the rows whose key cell is empty.** With `key_column`, `""` in `keep` names
  them instead of being dropped from the list in silence; an unmatched `""` is shown as `""` in the
  refusal rather than printed as nothing. On the measured module, trimming by drug took the 6 phenotype
  rows along with the 12 phenytoin ones.
- **`check_drug_labels` and `check_pgx` say what `use="unstated"` does (F336).** The descriptions
  promised a skip; where `licensing.csv` declares a use for ClinPGx or PharmVar, that declaration decides
  and the check runs. The behaviour is unchanged. `module-check` says the same, and no longer says CPIC
  forbids sale.
- **A test of the suite no longer fails on a busy machine**: the check that a cancelled Atlas pass stops
  gave the query 5 seconds to start. It now waits for the query, with two minutes only as a hang guard.
- **Both adoption ledgers read at what the lock installs**: `INTEGRATION_0_15.md` at `v0.15.1`, its
  first patch accounted for row by row, and `REGISTRY_0_45.md` with production on registry 0.45 since
  2026-12-27 21:08 CET. Both exit 0.

## [0.48.67] — 2026-12-27

- **The just-dna 0.15 and registry 0.45 adoption, built whole (RM187).** Both ledgers,
  `docs/adoption/INTEGRATION_0_15.md` and `REGISTRY_0_45.md`, account for every item of upstream's notes.
  - **An animal module with no `species` line is asked for it, not told to skip the step** (RM706, RM728).
    Enricher 0.15 refuses a known animal build that states no species, naming the line to add; our message
    said "Skip this step for this module", which left the module without its declaration. It now names the
    line, says to rerun, and shows upstream's sidecar advice (R2-2) when there is some.
  - **`lookup_eqtl` answers without a local lane** (registry 0.45's `hint_eqtl`). With no `gtex_eqtl` lane
    here, or with `JMC_SNAPSHOT_ROUTE=registry`, it asks the registry's copy, and `route` says which
    answered. The three states pass through unchanged; an instance without the endpoint (production until
    it moves to 0.45), without the snapshot (`503`) or unreachable is a refusal that says so, never
    `untested`. Offline it never routes out. Called once against the polygon: rs1800562 answered
    `significant` in 45 pairs, `route` naming the registry.
  - **An animal build with no `species` is asked for the line on every registry route** (registry 0.45's
    `422 species_unstated`). `registry_publish`, `registry_check`, `remote_derive` and `remote_draft` name
    the build and the `species:` line to add, never a pass to drop; `registry_validate`, which answers valid
    but not clear module-level, now puts the reason in `blocking` instead of leaving it empty. A SYMPTOMS
    entry covers the refusal locally and on the registry.
  - **`registry_publish` returns `publish_notes`** (registry 0.45): what the publish rewrote, found or could
    not check, with a sentence when there are some. Not part of the manifest, so it stays out of
    `published.json` and `logs/`; null means not known.
  - **CPIC's split reaches the checks and the remote drafter** (RM721). `check_pgx` runs CPIC under
    `unstated`, and a commercial refusal names `pharmvar=false`, which runs the CPIC leg alone, except on a
    module whose licence table records no-sale terms (CPIC's definitions among them), where it says no leg can;
    `registry_check` says `unstated` has CPIC alone; `remote_draft` says a CPIC draft withholds the allele
    definitions outside `non_commercial`, so their absence is not a gene without definitions.
  - **`remote_derive` tells a pass that came back `unavailable` (re-run later) from one `retired` (a
    re-run gets the same)**, both `failed` before registry 0.45.
  - **What 0.15 changed for an existing module is taught where an agent meets it.** SYMPTOMS entries for
    `breed_on_human_module`, `resolution_off_primary`, `haplotype_multiple_bases`, `sv_extent_describes_nothing`,
    the three `sv_extent_*` start and chrom errors, `not_utf8` / `csv_malformed`, the AlphaGenome skips
    (`no_credential`, `no_client`, `unreachable`) and RM747's strict refusal of a 0.14.4 symbolic verdict.
    The "known until 0.15" passages are rewritten as fixed: RM695 (no mirrored-indel line), RM700 (an animal
    SNV with a disagreeing base is withheld), RM703 (ClinPGx warns), RM704 (a flank stub's `gene` is empty;
    `draft_from_gwas` said the opposite and now counts `without_association_flank`), RM699 (another build's
    answer is asked again). `module-enrich` says how to clear human facts left by runs before `species`.
  - **The summary-statistics pass says why each study went unread, and takes time limits** (RM691).
    `unread_reasons` carries upstream's word per accession (`time_limit`, `too_large`, `not_published`,
    `unreachable` and the rest) and the warning names it; `run_seconds` and `study_seconds` reach upstream at
    its defaults (an hour, ten minutes); a cancelled call stops reading at its next request. A strict refusal
    made only of the Catalog's failures says strict=false would read nothing more, and that a re-run may
    succeed, except after a 410 (a retired endpoint) or a permanent refusal. The docstring's mirrored-indel
    caveat is gone (RM695 fixed it; a pre-0.15 table is captured outside the spec directory, deleted and
    re-run with the same studies).
    Cancellation is not exercised by a test.
  - **`enrich_module` reports `subjects`** (RM686): the distinct variant keys considered, `null` when not
    counted, so `resolved: 0` on a module a species declined reads beside a real denominator.
  - **A spec whose `module_spec.yaml` does not load gets words, not a traceback** (RM693, RM748).
    `module_signature` and `registry_is_published` say the spec has no signature and why; `compare_modules`
    asks `load_spec` first, still compares the rows (both sides are read, F67) but never as folded, and says a
    value moved into or out of `defaults:` reads as a change there.
  - **The dossiers and routers cover the rest of 0.15**: `breed` in `studies.csv` (RM687); how
    `diplotype_ambiguities` groups form, that a recompile refreshes them, and that the `phase`/`identical`
    wording overstates a silent pair (RM708, RM717, RM750); tables outside the overlay and why (RM675);
    MITOMAP's `[VUS*]` drafts once the lane is rebuilt (RM285); `sv_extents.csv` reached from `create-module`,
    `module-101` and `module-tables` (RM688). The four reference examples are re-copied from `v0.15.0`
    (RM723: only `cyp2c19_star_alleles`' licence rows moved).
  - **Read by a fresh auditor before the merge, and its findings fixed.** `registry_check`'s
    not-clear line quotes a warning as the reason only when it is the species one, else as the first of
    `warnings`; `scripts/integration_ledger.py` counts a row whose state reads "owed there" or "owed above"
    (eight such pointer rows had passed as nothing owed, now rewritten); SYMPTOMS and `module-close` stop
    telling an agent to re-derive `resolution.csv` for RM699, which 0.15 re-asks itself; the flank-stub test
    now pins the empty `gene` cell.
- **`check_variant_impact` explains each finding by its kind** (F334). The `ref_mismatch` sentence followed any
  finding, so a key the Atlas rejected (`refused`) sent the author to re-check a row the Atlas never looked at.
  A refusal now quotes upstream's reason, names `ALPHAGENOME_API_KEY` and says nothing was checked. That the
  attestation still reads as one subject checked is upstream's vocabulary, with the liaison.

## [0.48.66] — 2026-12-27

- **On just-dna 0.15 and registry 0.45, so the polygon answers again.** The polygon moved to registry
  0.45 / format 0.15 on 2026-12-27 and refuses a 0.14 client on check, publish and download; production
  stays on 0.44.1 until -lite 0.3.28 or 2027-01-05. Floors: format, compiler and enricher `>=0.15.0,<0.16`,
  registry `>=0.45.0`. **Not yet called adopted**: `docs/adoption/INTEGRATION_0_15.md` and `REGISTRY_0_45.md`
  are still owed, and so are `hint_eqtl`, `publish_notes`, `species_unstated` and `studies.csv`'s `breed`.
  Carried now:
  - `sv_extents.csv` (RM688) has a `list_tables` subject and a dossier.
  - `check_variant_impact` hands upstream a client factory, so a missing `ALPHAGENOME_API_KEY` records
    `no_credential` and a failed handshake `unreachable`, never `offline` (RM689, RM711; our S271, F327).
    A commercial declaration is now refused before any handshake.
  - `draft_from_cpic` and the licensing dossier teach CPIC's split (RM721): its curation is CC0, and its
    allele definitions are no-sale, drafted only under `use="non-commercial"` as a `cpic_definitions` row.
  - `registry_caches` carries a lane's `partial_reason` and its per-table terms (`remote_table_terms`).
  - The dry run reads `subjects`: zero beside an empty `unresolved` means nothing needed a position.
  - Upstream's note, said here: a module enriched under 0.14.4 needs `resolution.csv` re-derived once
    (`refresh_sidecar`) before a strict compile (RM747).

## [0.48.65] — 2026-12-27

- **No phenytoin or fosphenytoin drafted from CPIC until just-dna 0.15.1 (upstream RM754).** Upstream's
  drafter loses CPIC's HLA-B condition on those rows, writing "No adjustments needed" (strong) where CPIC
  says not to use the drug for HLA-B*15:02 carriers, and its published snapshot has the same fault.
  `draft_from_cpic` and `remote_draft(source="cpic")` now refuse a `drugs` list naming either, before
  anything runs or uploads; other drugs draft as before. `SYMPTOMS.md` explains the refusal and RM753's
  `Expected CPIC implications, received str` (live CPIC drafts failing for most drugs). The guard comes
  out once 0.15.1 is in the lock.
- The test suite's thread share counts only the cores the process may run on (its CPU affinity), so a
  host that reserves cores for the desktop is not oversubscribed; off Linux it counts every CPU.

## [0.48.64] — 2026-12-26

- **F332: a refused impact or drug-label run no longer reads as describing a record it kept.** When
  `verification.json` keeps an earlier answer (a skip never displaces one), `check_variant_impact` and
  `check_drug_labels` now say the record is the one checked at its own time, not this run's, and that the file's
  restamped envelope (`produced_at`, `producer`) dates the document, not the record.

- **Owed adoption rows, 0.14 and registry 0.44.**
  - `draft_from_gwas` says, in its description and in the draft's findings, that a stub drawn between genes
    (`include_flank`) carries the nearest gene in `gene`, naming those rsIDs (upstream RM704, known until 0.15).
  - Four descriptions carry what only a skill said: `enrich_gwas_summary_stats` (an indel row may match the
    mirrored pair, RM695), `registry_check` (`pgx` and a ClinPGx deletion annotation, RM703), `registry_get_module`
    (`missing_ref_count`, null is not zero) and `remote_derive` (`gwas` offline answers from a dated release).
  - `registry_search` takes `species`, an NCBI taxon id (`9615` for dog), and filters the catalog to that organism;
    a module whose organism cannot be said matches none, and an instance older than 0.44 is refused rather than
    asked, since it would answer the unfiltered listing.
  - `remote_derive` takes `studies` for the registry's `gwas-summary-stats` pass, and refuses `studies` without the
    pass, or the pass without `studies`, before uploading anything.
  - `registry_lane_lookup` carries each source's own licence and attribution (`source_licences`), so MITOMAP reads
    CC-BY-3.0 instead of a null that only meant "refuses no use" (F277).
  - `remote_derive` reads a planned pass's `would_refuse` to say a run of the interval would be refused, instead
    of matching the instance's prose (F326's last mitigation, retired), and says what Ensembl's own species answered
    for an animal module (`species_link`), with `live=true` as the way to ask it online.
  - `registry_check` says which side of `impact_threshold` each allele is on, and that a straddling one is decided
    only live and non-commercial; and a quote not found on an article whose supplementary files went unread is
    listed as unchecked, with the registry's reason, instead of as a miss to look at first.
  - `registry_validate` and `registry_check` carry the registry's `errors_summary` (refusals counted by code), and a
    refused `registry_publish` or `remote_derive` names those codes, so an agent branches on a code, not a phrase.
  - `remote_draft(source="gwas")` carries the registry's `gwas_effects` block: whether the effects pass ran or failed
    after the stubs, and which stubs carry only the nearest gene.
  - `enrich_module`'s `catalog_scores` say where each score's terms were read (`source`: EBI, the just-prs mirror, a
    local file or cache, the stored table) and that source's release.
  - `enrich_module` reads a harmonized PGS scoring file you hold (`pgs_file`) and can leave a score past a size
    unread (`max_score_terms`); `refresh_sidecar(sidecar="catalog_score_terms.csv")` takes both, so a score with
    stored terms is re-read from your file behind the usual capture.
  - `enrich_literature_pass` searches open articles' supplementary files up to `supplement_max_bytes` each, says
    which went unread and why (`unread_supplements`), and the plugin now installs the PDF and spreadsheet readers it
    needs for them.
  - `draft_from_supplement` drafts a multinomial model (one column per class, its reference class and sign, the
    intercept row) and reads cells that pack an estimate with its interval (`packed`), reporting `class_counts` and
    `packed_cells`.
  - New tool `lookup_eqtl`: what GTEx v8's measured eQTLs say about one allele, read from this machine's
    `gtex_eqtl` lane, keeping "tested, nothing found" apart from "never tested".

## [0.48.63] — 2026-12-26

- **just-dna 0.14 and registry 0.44 (format, compiler and enricher 0.14.1; registry client 0.44.0).** Both
  registry instances serve 0.44 from 2026-12-26 03:00 CET and refuse a client on another minor, so this release is
  the one that keeps publishing, checking and downloading working. The ledgers `docs/adoption/INTEGRATION_0_14.md`
  and `docs/adoption/REGISTRY_0_44.md` account for both integration notes; the rows they still mark `owed` are what
  this release does not yet carry, so it is not yet called adopted.
  - **Two new GWAS tools.** `draft_from_gwas` drafts identity-only `variants.csv` stubs for a gene or one exact
    trait from the local `gwas_catalog` lane, then records each drawn rsID's associations in `gwas_effects.csv`; a
    haplotype association drafts nothing, and an over-limit run refuses before writing. `enrich_gwas_summary_stats`
    writes named studies' harmonised tests of the module's variants, null results included, to
    `gwas_summary_stats.csv`, keeping untested (`not_in_study`) apart from unread. `enrich_gwas_effects` reads the
    `gwas_catalog` lane offline (RM607), and `remote_draft` takes the `gwas` source's own arguments.
  - **Modules for other species.** `create-module` and `module-101` lead a dog, cat, cattle, horse or mouse module
    to `module-start`; `enrich_module` reports what it did not ask for another organism and what Ensembl's own
    species answered (`declined`, `species_link`), and `module-enrich` says how the author carries a position
    Ensembl found into `variants.csv`. A registry card says which organism a module is about (`species`), and a
    registry refusal for a pass that cannot answer for it (`species_mismatch`) says which passes to drop.
  - **CPIC's either-base positions** are drafted into `haplotype_open_positions.csv` (RM669), which has its
    dossier and a `list_tables` subject; the CPIC trace no longer logs them as not drafted (RM694's consumer trap
    is in the dossier).
  - **Smaller moves.** Compile, validate and close carry upstream's `errors_summary` (RM378); the AlphaGenome
    Atlas is asked only under a declared use and a commercial one is answered as a refusal (RM668); a quote found
    in a supplement reads `quote_source: supplement` (RM496); the dry run reads 0.44's declined species,
    spellable deletions and stored rsID answers; `registry_caches` shows the terms each lane is read under.
    `SYMPTOMS.md` covers the new warning and error codes; the reference examples are copied again from `v0.14.1`.
- **`audit_module` tells an out-of-date table from an unread reference (F331)**: a `resolution.csv` written
  before format RM270 has no `left_aligned` column, and `indels_not_left_aligned` told its author the enricher
  "read no reference" for the indels, sending them to a cache that was never the cause. It now says the table
  predates the verdict and that `enrich_module` adds it; a blank verdict keeps its own sentence.
- **Codex installs from the `release` branch (D8, desk #838)**: the README adds the marketplace with `--ref release`,
  and `scripts/release.sh` fast-forwards that branch to each tag, so Codex replaces the plugin (and cancels the
  `/hooks` approval behind the provenance log) at most once per release instead of at every push to `main`. Added
  earlier without the ref: remove the `just-dna` marketplace and add it again once.
- **`verify_caches` no longer explains its unknown-directory answer backwards (F330)**: the comment over
  `_lane_row`'s `looked_in is None` arm said only a failed lookup leaves the directory unknown, when a failed
  lookup (an `OSError`, which every lane error upstream is) comes back `checked` with the directory named. The arm
  stays, since upstream types the field `Path | None`, and its reason now reads "the lookup raised before naming a
  directory" instead of `unreadable:`.

## [0.48.62] — 2026-12-25

- **`check_variant_impact` says when a threshold could not have asked anything, and why an online run had no
  Atlas (F327)**: a `threshold` that lies in no scored row's knot interval (most knots are single points, so a round
  threshold usually is one) asked the Atlas nothing and the reply read only `decided`. It now says, when some row
  was scored, that the threshold straddled nothing and no refinement was skipped. Upstream records an online run
  with no Atlas client under the skip key `offline` (their typed key is S271, RM689), and our `next_step` repeated
  that key alone. It now says the run was online and names the cause: no `ALPHAGENOME_API_KEY`, or a handshake
  that failed. A row's own score and interval, the way to aim a threshold, are upstream's per-allele sides (RM658).
- **An empty supplement walk says how wide it looked (F329)**: after #20 the Springer and Elsevier pattern rungs ask
  ten indices under every candidate extension, but a `not_determinable` answer still said it tried the first name
  "and the next"; it now names the range and the extension count, the grounds an author weighs before reading the
  article page by hand.
- **`trace_module` counts a ledger line cut mid-character instead of raising (F328)**: `logs/trace/*.jsonl` was
  read as strict UTF-8 whole, so one append cut inside a multibyte character (a `why` carrying a β) lost the join
  over every authored row; that line now counts in `unreadable_lines`, as a line that is not JSON always did.
- **`audit_module` names an indel spelled right of its leftmost position** (`indels_not_left_aligned`): the
  enricher already records `left_aligned` in `resolution.csv`, and a `false` row joins a sample's VCF only
  through `vrs_id`. A position-and-reference join (just-dna-lite's) misses it on every sample that carries the
  event, and ClinVar's readers miss it too (F198). A row the enricher could not check is reported as unknown.
- **A registry card carries the module's `genome_build`**, and the card's fields are held to a partition
  (`CARD_FIELDS_READ` / `CARD_FIELDS_LEFT_OUT`, each left-out field with its reason), so a field the catalog adds,
  0.44's `species` first, fails a test instead of being dropped unseen.

## [0.48.61] — 2026-12-25

- **`remote_derive` no longer sends an author from a plan to a refusal, and from the refusal to a green tool (F326)**:
  a plan past the instance's per-request cap (20,000 bp on the polygon) said *drop `plan_only`* right after the
  instance said it would refuse; it now says to split the interval. A `422` that refuses the call's arguments
  (`expression_interval_too_large`, `unknown_pass`, `plan_needs_expression`, `expression_needs_interval`, keyed on
  the code) was glossed as a spec that did not validate and sent to `registry_validate`, which answered valid; it
  now says it is about the call, not the spec. The cap is read from the plan's prose until the registry's typed
  field (our S48) ships.
- **`draft_from_cpic` no longer raises on a `logs/authoring.log` holding a byte that is not UTF-8 (F325)**: the
  F324 fix left the dedup read strict, so such a log (one that travelled from another machine) raised out of the tool
  after five files were written. The read now replaces bad bytes, as `review_logs` and `trace_module` do, and the
  dropped positions are logged; a log that still cannot be read or written costs the log line only.
- **`list_supplementary` finds a publisher's files when their numbering starts above one** ([#20](https://github.com/dna-seq/just-module-creator/issues/20)): the pattern rung stopped after the first two
  absent indices, so an Elsevier article serving only `mmc4` to `mmc7` came back `not_determinable`. Every
  numbered walk (Elsevier, Springer, PLOS) now asks the first ten indices until one answers, and only then ends at
  two consecutive misses. An article with no files costs ten indices instead of two; `find-evidence`'s
  `SUPPLEMENTARY.md` says the same for a hand probe.

## [0.48.60] — 2026-12-24

- **format, compiler and enricher 0.13.1 adopted** (the lock moves exactly the three; ledger
  `docs/adoption/INTEGRATION_0_13.md` read at `v0.13.1`, nothing owed). Two of ours land: an expression dry run
  prices a window inclusively (S255, HFE's 21 bases plan 63, as the Atlas answers), and the online `rsid_currency`
  and `variant_impact` records name their rows in `detail` (S256, F315's upstream half). `draft_from_cpic`'s
  `alleles` filter now keeps the gene's CPIC reference allele, the one stating every site (`*38` for CYP2C19, `*1`
  for CYP2C9), and another `*1` only on request: the docstring, `module-draft`, the diplotypes dossier and
  `DOMAIN.md` said `*1` was always kept. `SYMPTOMS.md` names `haplotype_site_without_ref`'s new `no fill ran` reason.
- **A CPIC draft's dropped positions are explained by the reasons the run reported (F323), and survive a log that
  cannot be written (F324)**: the warning said a position read as the reference base "is wrong for an ambiguity
  code" on TPMT and NUDT15, whose every drop is a notation (`DEL`, `GAGTCG(3)`); it now says that only of the
  ambiguity codes it counted, and of a notation that the reference reading is right only where CPIC's value is the
  reference. With `logs/` unwritable, `dropped_positions` came back null and "could not be traced" although the
  trace needs no log; the list now stands and the warning says the log line was not written, and why.

## [0.48.59] — 2026-12-24

- **Registry 0.43 adopted** (ledger `docs/adoption/REGISTRY_0_43.md`, nothing owed; floor `just-dna-registry>=0.43.0`,
  format stays 0.13): `registry_get_module` says what `drafted_from` means (the sources and releases a module's own
  tables were drafted from, the publisher's word, three states never coalesced, no newer-release inference);
  `registry_caches` names each closed live leg with the instance's `closed_because` (S46; a 0.42 client dropped the
  field); the licensing dossier asks a hand-added `annotation` row for its `dataset`; `registry_check`'s description
  no longer says the registry asks the Atlas about a row near `impact_threshold` (it never did), and
  `check_variant_impact`'s `refined` no longer says "resolved": upstream drops the score the Atlas returns (compiler
  RM658, open), so a refined variant's side of the threshold is unknown. A plan the instance
  answers `skipped` (0.43's S46) leads `remote_derive`'s step as a `failed` one does; that is 0.48.58's F317 fix,
  not a change here (the tester's recheck: 0.48.58 opens the same step word for word). Seen live on the polygon (registry
  0.43.0, 2026-12-24 ~02:25 UTC): `alphagenome` reads `open: false` with "the operator opened it ..., but this server
  has no Atlas client" (F316's case) and the note names both closed legs. Production answered HTTP 502 then (its
  deploy); at ~03:20 UTC it served 0.43.1, and `registry_get_module(target="prod")` over 20 modules read 8
  `drafted_from` lists (some entries `dataset: null`) and 12 `[]`, each passed through as sent.
- **A CPIC draft names the defining positions it did not draft, and logs each once** (RM184, issue #19):
  `draft_from_cpic` returns `dropped_positions`, each position of a kept allele that no `haplotypes.csv` row carries,
  with the value CPIC gave and upstream's reason (the tester's recheck on the CPIC snapshot: five for CYP2C19
  across `*2`, `*4` and `*35`, given as `R`, `M` and `Y`; TPMT's and NUDT15's are notations, `DEL` and `GAGTCG(3)`),
  and a real run appends each to `logs/authoring.log` once, so a later reader can tell "either base" from "never
  listed". Read from the client the draft used, at no extra request; null where upstream picked its own client
  (offline with no snapshot). Until upstream's table of open positions (compiler RM669) ships.
- **An unread cache lane is said whatever else the check found (F322)**: `verify_caches` now leads its step with the
  lane it could not read in every branch, so damage in another lane, or in the same one, no longer hides it; a lane
  read in part says how many files were compared instead of "no file was compared"; and a damaged lane with files
  nobody could read calls its `differs` and `missing` floors. Tested on the tester's eight recorded answers.

## [0.48.58] — 2026-12-24

- **A lane nobody could read is said as unknown, with the host's repair (F320)**: `verify_caches` now opens its step with a lane whose `lane_state` is `unreadable` (a permission error, say): nothing in it was compared, not damage and not absent, and the repair is the host's access, not a re-pull. `registry_caches`' note counts a lane this machine could not read apart from the lanes it holds, instead of letting "holds 18 of 20" read as two absent.
- **A failed or offline GWAS pass leaves its two tallies null too (F321)**: `associations_without_effect_allele` and `effect_units` read null where the pass raised before reporting or skipped offline, as F318 made its lists.
- **A `remote_derive` plan that was not made leads its step** (F317, the tester's recheck): the plan's outcome now opens `next_step` instead of following the dry-run advice, and the instance's sentence no longer ends in two full stops.

## [0.48.57] — 2026-12-23

- **A failed or offline GWAS pass no longer reports empty lists (F318)**: `enrich_gwas_effects`' `covered`, `missing` and `unanswered` are now null when the pass raised before reporting or was a no-op offline, as its counters already were. An empty `unanswered` on a run that asked nothing said no rsID went unchecked. Found by the tester on a run the Catalog rate-limited.
- **A `remote_derive` plan that was not made says so (F317)**: with `plan_only=true`, an expression pass that came back anything but `planned` (the polygon answers `failed`, "no Atlas client") now gets its own sentence in `next_step`, the instance's status and words, and that a run without `plan_only` meets the same answer there. Before, the step gave only the dry-run advice to re-run with `dry_run=false`. Found by the tester.

## [0.48.56] — 2026-12-23

- **The registry client is no longer capped at its minor** (D6): `just-dna-registry>=0.42.0`, where 0.48.54 and 0.48.55 carried `<0.43`. The contract is the `just-dna-format` minor, which format, compiler and enricher hold at one minor, any patch; a registry release floors its own format, so a cap on its minor only refused a registry release on the same format until the plugin was re-released. `tests/test_dependency_pins.py` holds both rules.

## [0.48.55] — 2026-12-23

- **A contract refusal says which side moves** (issue #18): a publish, check, validate or download refused for a `just-dna-format` contract mismatch now says it is not an outage (a retry gets the same answer), names the format the instance serves and the one the plugin runs, and says whether the plugin is behind (update it) or the instance is (its operator upgrades it). The same holds when the refusal arrives as a plain 409 carrying upstream's sentence. Asked by antonkulaga on #18.

## [0.48.54] — 2026-12-23

- **Type-clean against upstream's `py.typed`** (RM183, RM544 of format, compiler and enricher 0.13): every name the type checker called private now comes from the module that defines it (`read_verification` from format's `verification`, `PanelProvenance` from its `manifest`, `RsidStatus` from the enricher's `identifiers`, and so on), and the code reads the newly typed `Vocabulary`, `EuropePmcRecord` and LitVar node as typed; none needed a private name. A LitVar node whose `clingen_ids` is not a list is now read as listing none, where a string would have been split into characters. `uv run pyright` reports 0 errors where 0.13 brought 46.
- **The guides say what 0.13's drafters now write** (RM180): ClinVar, MITOMAP and PubMind drafts carry `direction` and `stat_significance=unknown` on a definite call, and CIViC's carry `stat_significance=unknown` (RM624); `module-curate` says a drafted `direction` is the call's sign, kept only if the author's model agrees. `LAYOUT.md` says `draft_rows.csv` (RM560) stays in the spec directory, travels in an upload, and is in no artifact or download, so the author keeps their copy.
- **`enrich_gwas_effects` names the rsIDs the Catalog never answered** (RM180, enricher 0.13 RM606): a page read that timed out leaves the rsID out of both `covered` and `missing` and writes no row for it; upstream says so only in its log. The report's new `unanswered` lists them, with a warning that they are unchecked, not absent, and that a re-run asks again.
- **Compiler 0.13's four new warning codes each have a symptom entry** (RM180): `haplotype_site_without_ref` (RM593: a site a star-allele table omits whose reference base the artifact lacks, named once per gene by `validate_module` and `compile_module`, now tested through both on the CYP2C19 example), `study_effect_units_disagree`, `symbolic_deletion_spellable` (logged by the enricher only, not in its answer: filed upstream) and `citation_not_open_access`. The variants dossier says that `pathogenic`/`benign` mirror the row's call from whichever source made it, not ClinVar's: a fresh PubMind draft sets them since 0.13 and leaves `clinvar` blank (RM640, checked live on HFE: 15 rows, `pathogenic` true, `clinvar` blank).
- **`enrich_module` says an rsID's currency warning (F191)**: with the dbSNP history lane absent, upstream checks an rsID live and warns in `rsid_warnings` (for instance `rsid_served_without_placement`, an rsID dbSNP serves with no placement) without refusing it. Only the dry run read that field, so an online enrich said nothing about rs2152382691 while `lookup_variant` warned. The warnings now reach `warnings` in upstream's words. Found by the tester; the compiler's answer to S254 placed the silence on our side.
- **`verify_caches` is upstream's `caches.verify_lanes`** (RM180, compiler 0.13 RM612, our S226): upstream now finds each lane's directory where `cache status` looks, `.env` included, and keeps one lane's failed lookup out of the others' answers, so we stopped working out the directory ourselves. What is ours is unchanged: `cache status`'s word beside each lane, an absent or unreadable lane never a pass, and the repair line pinned by the lane's variable. An `absent` lane now names the directory it was looked for in.
- **`enrich_expression_effects(dry_run=true)` asks upstream for the plan** (RM180, compiler 0.13 RM610, our S224): `enrich_expression(plan_only=True)` checks a writing run's inputs and stops before connecting, where we handed it an empty stand-in client and counted the SNVs ourselves. The cost is now upstream's: it reads a window as `end - start` bases, one fewer than the 21-base HFE window the live Atlas query scored (63 candidates against a planned 60), handed to the liaison as an upstream off-by-one; the dry-run tests pin 60 and go red at its fix. A plan now also refuses where a writing run would (a placeholder licence table).
- **Drafting reads compiler 0.13's own accounts instead of ours** (RM180): `draft_from_supplement` reads each group's kind from upstream's `group_kinds` (RM615, our S228) where it held the written, stub and note names by hand, and reports the `model_terms.csv` append in `tables` from upstream's `report` (RM611, S225); every drafter's `tables` counts a key the same draft repeated as `repeated_in_batch` (RM562), apart from `already_present`, which counted both until 0.13. `withheld` and the stub count are unchanged on the reference supplement.
- **`remote_derive` plans the expression pass, and a pass status it does not know reads as did-not-run** (RM180, registry 0.42): `plan_only=true` with `alphagenome expression` asks the registry what the interval would cost (status `planned`, its sentence named in `next_step`) and scores nothing; without that pass it is refused, not ignored. A status outside the registry's own set, held to its `PassOutcome` calls by a test, is said to be read as not run. `compare_modules` and `compare_to_published` show each check's `drafted_copies` (format 0.13: rows left out as copies of the release compared with; null not reported, never 0) beside its counts, outside the verdict; `registry_get_module`'s description says how to read 0.42's `written_here` (null is cannot say, never false).
- **`remote_draft` reads what registries 0.40 and 0.42 added to the draft report, and carries ClinVar's panel block** (RM180): each table's `repeated_in_batch` (a key this same draft repeated, which `already_present` counted until 0.42) and `other` (rows under a status this client does not know, counted and named in `next_step`, never dropped); CIViC's `folded_variants` and `folded_studies`; ClinVar's `unjudged_links`. ClinVar's `panel_provenance` block, which upstream leaves writing to the caller, is now written into module_spec.yaml exactly as `draft_from_clinvar` writes it (read back, logged, withheld where an authored significance differs), so the two routes agree. An older instance's report leaves every new count null.
- **`registry_check`'s literature and frequency passes read registry 0.40's counts** (RM180): a missed quote is counted out of `quotes_checked`, the quotes a retrieved text settled, as the registry's note says, not out of `quotes_authored`; the PMIDs whose full text was read and lacks the quote (`fulltext_misses`) are named first; quotes `literature.csv` pins at another count (`quotes_unexamined`) are said as never looked up, with upstream's remedy (re-run the pass online); rows cited `pmid=NONE` and works cited by DOI alone that were not established get `unchecked` lines beside `missing_pmids`, which says nothing about them. An allele gnomAD answered with an error (`frequencies.unanswered`) is `unchecked` with a re-run, never missing. An rsID state dbSNP's history gave while dbSNP was out (`live_asked: false`) says so in the stale and warning lines.
- **`registry_check` reads registry 0.40's three always-run fields** (RM180): the conflicts line counts what ClinVar compared (`clin_sig_comparison.compared`), values ClinVar holds no record for get an `unchecked` line (an empty conflict list over them is a comparison with nothing), and the values never asked are left to the registry's own "partial" sentence in `notes`, so they are not said twice. `hla_assignment` with `findings: null` says the HLA allele-name check compared nothing and why (`no_reference`: only the operator builds the lists); a deleted or unassigned name is a non-blocking line. `answer_usage` says, where some subject came from the instance's stored answers, which source and release, since a stored answer is as old as its release. Tested on the registry's models, not yet against a live 0.42 instance.
- **`lookup_variant`'s registry route carries the rsID warning code, history release and merge targets** (RM180, registry 0.40 closed V13): `rsid_warning_code`, `rsid_source_release` and `rsid_history_targets` were null on that route by design; they are read now, and an rsID the registry never checked (no state, `[]` targets) still reads null, as on the local route. The warning's sentence is not read twice: it reaches `findings` on both routes.
- **`registry_caches` names why a `stale` lane is stale** (RM180): registry 0.40's `stale_reason`, naming each parent that moved since the lane was built, is the row's `remote_reason`.
- **just-dna 0.13 (adoption in progress, RM180): `check_variant_impact` reports upstream's `unplaced`, and `absent_rsid_only` is gone**: compiler 0.13 (RM630, our F305 part 2) answers an rsID-only row it never looked up `unplaced`, so `absent_from_snapshot` now means looked up and absent, and nothing else. The report field `absent_rsid_only`, which named rows that could be either, is removed; the `next_step` says what `unplaced` means.
- **Findings carry upstream's warning code** (`LintFinding.code`): format 0.13 names a warning with a code, and the registry's 0.42 puts one on each `/hint/*` finding. `write_provenance_quote` now recognises the open-access note by its code, `citation_not_open_access`, because enricher 0.13 reworded the sentence (RM634).

## [0.48.53] — 2026-12-23

- **`registry_caches` counts a `stale` lane as held**: registry 0.40 added the state `stale`, a lane on disk and answering over a parent that moved since it was built. Its note says to treat it as held. We counted only `present` and listed `stale` under `unreachable`, which would send an operator to pull a lane the instance already has. That happens with any installed release from the moment an instance serves 0.40 or later; both take 0.41 on 2026-12-25. `remote_count` now counts `present` and `stale`, and the `remote` field names the state. Its `stale_reason` comes with the 0.41 client (RM179).
- **`record_decision` no longer blames a dismissal on a headless host (F314)**: a dismissed question read "a headless host does so at once" whatever `waited_s` said, so an attended dismissal of 35 minutes read as something a host did at once. The sentence now names both causes (a person closing it, a host with nobody there) and says the wait it measured; it picks no boundary between them. Found by the tester on the installed 0.48.52.
- **`list_supplementary` no longer reads a rate limit as "no supplement"**: Europe PMC can answer `fullTextXML` with HTTP 200 and an `errorBean` body (`errMsg` "Failed: HTTP error code: 429") instead of the article. Parsed as an article it listed no file, which said the article is in Europe PMC and lists none, and for an unpatterned DOI gave that as the answer. A body with no `<article>` element is now no answer: the note names Europe PMC's own message and says a later retry may get through, without promising it (the curator asked seven times over three hours for one article and was refused every time). Reported by just-dna-curation's curator on PMC4884152; upstream's `fetch_fulltext` already treats such a body as an outage. Also: `test_an_unreadable_lane_reaches_the_caller_as_words_never_as_an_oserror` read enricher 0.12.0's wording of the unreadable-ClinVar warning and went red on 0.12.3's; it now holds the part both carry (the lane named, upstream's "could not inspect").

## [0.48.52] — 2026-12-23

- **`list_supplementary` finds Elsevier's supplements (F313)**: a `10.1016` DOI (Cell Press and The Lancet included) was `not_determinable`, "no pattern known". Elsevier keys its files on the article's PII, which Crossref lists as `alternative-id`, on an open CDN (`ars.els-cdn.com/content/image/1-s2.0-<PII>-mmc<N>.<ext>`, 404 for an absent key). The pattern rung now asks Crossref for the PII and probes `mmc1`, `mmc2`… like Springer's, and the fallback for listed files no host serves asks it too. Crossref naming no PII, or not answering, stays `not_determinable` and says which. Reported by just-dna-curation's curator, who reached Nethander 2022's and Wendt 2023's tables this way after every other route failed; checked live through the tool on Nethander 2022, which lists `mmc1.pdf`, `mmc2.xlsx` and `mmc3.pdf`. Upstream's `CrossrefClient.work` keeps no `alternative-id`, so the record is read through a paced service of ours.

- **A module logo defaults to the catalog's badge** (D5, the person on desk #927): `module-logo` now hands an image generator the badge prompt from `references/logo.md` (a ring in the module's colour, the helix medallion, the title inside, transparent outside, 10:9), and says how the 17 drafts were drawn from a reference badge; just-dna-lite's edge-to-edge prompt stays for an author who asks for it. `place_logo`'s heavy-file warning no longer suggests a square 512 x 512 export. Text only, beside that one warning string.

- **`record_unchanged` no longer claims a call did not replace its record**: it compares the record before and after field by field, and an identical record rewritten within the same second (`checked_at` has one-second resolution) reads the same as one kept. `check_drug_labels` and `check_variant_impact` now say the record equals the earlier one and that either reading describes that run; the field descriptions say the same. Text only.

- **`check_variant_impact` says which rsID-only rows its answer cannot vouch for, and its counts add up** (the audit of the 0.12.3 adoption): upstream scores an rsID-only row through `resolution.csv` only where that names a usable locus and the genotype calls one of its ALTs; a row it cannot place, a reference-homozygous one for one, still comes back `absent_from_snapshot`, the reason a looked-up absence gets, until compiler 0.13. The adoption had removed `unplaced` outright, leaving such rows unmarked; `absent_rsid_only` now lists every rsID-only row with that reason and the next step says it cannot tell the two readings apart. The next step counts the unanswered side in labels too (entries beside them) and names a label in both `decided` and `unanswered`, a decided row left unrefined or another row of the variant, so where the two halves add past `subjects` the overlap is counted; an offline `enrich_facts` warns that a skipped pass's `missing` list was never asked, naming each pass and its count; `decided` is described as one entry per scored allele. The stale hedge about upstream's never-fetched sentence is gone (S244 is in the lock), and the ledger's RM631 row is carried on today's live re-run.

- **`enrich_facts`' schema says what an offline skip leaves**: a pass in `skipped_offline` stays in `passes_run`, `covered` (`[]`, not an answer) and `missing`, where `frequencies` lists every resolved allele its sidecar has no row for, unasked rather than absent, and it is absent from `unanswered`, `uncovered` and `unconsulted`; the field descriptions now say both, and a test ties the asked-only set to the text. Descriptions only; the report is unchanged.

- **An offline `registry_check` that sends you online says the online cap in its next step**: where rsIDs could not be asked offline, `next_step` (both the plain and the two-reasons form) now adds that an online check is refused (HTTP 422) over the instance's `enrich_max_variants` subjects, the same sentence the `unchecked` line already carried, so a reader of the step alone does not re-run a large module online into a refusal. Text only; the verdict is unchanged.

- **just-dna 0.12.3 adopted** (the liaison's 026a157: format, compiler and enricher floors `>=0.12.3`, the lock moves exactly the three; duckdb stays `<2` for the shared cache's 1.x readers). `check_variant_impact` loses `unplaced` and its next-step sentence: upstream now scores an rsID-only row at its `resolution.csv` placement, `overrides.csv` applied (compiler RM630, our F305), and the guard written to go red on that release did. module-check's guide and CLI.md say so. Its next step counts decided labels against `subjects`: genotype rows of one variant now share the rsID as their label (one subject, upstream's design), and the sentence read "11 of 12" with 10 labels decided on a copy of `hfe_hemochromatosis` run live against this machine's AVI snapshot (2026-08-27), where 9 rsID-only rows are now scored. The ledger `docs/adoption/INTEGRATION_0_12.md` is read at `v0.12.3` and accounts for every item of the 0.12.2 and 0.12.3 sections (`integration_ledger.py 0.12 --tag v0.12.3`: nothing missing, nothing owed). F306's frequencies re-run on a copy of `metaprs_cad` came back `unreachable` with gnomAD answering "Service overloaded", so it settles nothing yet (upstream says the frequency pass still raises on rs334 anyway).

- **A compiled artifact names the plugin release that wrote it (F298)**: `compile_module`'s manifest now carries `compilation.compiled_by: "just-module-creator <release>"`, where it was null, so a consumer reading only the artifact sees what `built_with` told the caller (issue #12's other half). The value can never equal the registry's trusted `marketplace-server`, which the registry's rebuild stamps, so a local artifact still verifies as local; it is outside `artifact.digest` and outside the release records' comparison, so no digest or signature moves. Rejected: leaving it null (upstream's default for a local compile, which says nothing to the consumer the issue was about).

- **`write_provenance_quote` no longer says a quote checked against the whole article could only be checked against the abstract (F290)**: upstream's citation lookup notes that a paper Europe PMC lists as not open access can only be checked against its abstract. Beside a quote this call checked in PMC's copy (`text_source: pmc_bioc`) that note is replaced by one line of ours naming the text checked; an abstract-only check keeps upstream's note. The test produces the note with upstream's own `lookup_citation` (two clients stubbed), so a reworded note fails it. The note's wording is upstream's to change; handed to the liaison.

- **`lookup_variant`'s `rsid_live_asked` says true is not a request (F297), and `rsid_state`'s words are held to upstream's (F296)**: true can be a batch the answer store replayed under a pinned release with no request; the description now says so and points at `answer_usage` (`live=0`). `rsid_state` already listed upstream's words since RM174; a test now reads them from the comment on upstream's `RsidStatus.state` and fails if ours drift. Upstream's half of F297 (a replay is not a live ask) handed to the liaison.

- **What a fresh auditor found in the unreleased work, fixed before the cut**: `saved_blank_headers` counted a nameless column over the rows before `save_keep_column`'s filter, so a column holding a value only in a dropped row was listed while empty in the file; it now counts the rows written. A one-row header's cells are now saved with their outer spaces stripped, as a deeper header's are (a re-save of an existing range can change its header bytes). `draft_from_supplement`'s preview that adds no term no longer says the apply writes nothing: upstream still appends an absent outcome row to `meta.csv` and records provenance, and the answer names the outcome row when one would be added. The shared draft answer's preview whose every row is already present, differing or invalid no longer invites the apply. `enrich_gwas_effects` carries `unparsed_effects` (RM354: a `beta` string outside upstream's grammar, its effect columns withheld), says it as a warning, and every text naming what strict escalates on names all three causes. `waited_s` is null, never negative, for a stamp ahead of this clock, and its text names a failed question. `provision_lanes`/`provision_mb` say they also read empty and `0` where the instance could not read the lane. A header-range error read backwards and is reworded.

- **`registry_caches` no longer says the instance's provisioning cost is this machine's (F311)**: `provision_lanes` and `provision_mb` come from the registry's per-lane answer, where they price the instance's own box (the lane's closure less what the instance holds), and the call tells the instance nothing about this machine. They were described as what provisioning would cost here, so a laptop holding no lanes read `provision_mb: 0` for Ensembl's 15 GB. Both descriptions now say whose cost it is and point at `provision_caches`, which prices this machine from the same closure. Rejected: filling the two fields from this machine (two producers under one upstream name) and renaming them (a surface break for a wording fault). Nothing upstream: the registry's own field text says "on this box".

- **`record_decision` says the question to the person can hold the call, and how long it stood (F310)**: an `author` decision's question holds the call until someone answers at the host, and nothing in this server times it out: an open Claude Code session nobody attended held it 35 min, and `claude -p` cancels the same question in a millisecond, both `approved: null`. The description, the result's `approved` field and `module-check`'s guide no longer say a run with nobody there reads `null` at once; they say not to state an `author` decision with nobody at the session. A new `waited_s` says how long the question stood (null when none was put, or the host did not echo the time back); the 2026-07-28 wire times it through the `request_state` the host echoes, the handshake wire around the push. Rejected: a fallback in the wire test (the liaison measured `on_modern_wire` right under Claude Code; the filed cause, a skipped initialize, did not reproduce) and a server-side timeout (no server wait exists on that path). Not asking at all when nobody is there changes RM32's decision 4 and is the person's to decide. Tested on fastmcp's client on both wires; whether Claude Code echoes `request_state` is not yet seen live.

- **Enricher 0.12.2 is the floor** (the liaison's 734480c): `enrich_gwas` takes an injected client again (RM616), so 0.12.1's exclusion comes out, and a strict GWAS refusal now writes nothing (RM614). `enrich_gwas_effects`' strict warning said the sidecar was written before the escalation; it now says the refusal comes before the write and the file is as it was, and the test pins that nothing is written. The `gwas_effects` dossier says the same.

- **`read_supplementary` saves a header two rows deep (F308)**: `save_header_rows=2` (or more) takes that many rows from `save_from_row` as the header and names each column by its non-blank header cells, top to bottom, joined by a space. A blank is never filled from its neighbour: the read-only reader shows a merged cell's span as blanks, and a blank may as well be a blank, so a cohort's name reaches only the column it sits over and the existing numbering tells the later columns apart. Every save now lists `saved_blank_headers`, the columns written with no name that hold a value, by position; nothing can bind them. A deeper header saves to a file of its own. Rejected: renaming columns by position (one more argument the author fills by hand where the sheet already names the columns) and binding by position in the drafter's `columns` (upstream's surface; its empty-binding wording is their RM627). Run live on Chen et al. 2019's ESM Table 3 (doi:10.1007/s00125-019-4880-7): saved from row 2 with `save_header_rows=2`, every data column named; `draft_from_supplement`'s preview went from 0 terms of 40 rows to 36 of 37 (30 forward, 6 strand stubs, one `chr:pos` id refused), where the row-3 save left SNP, Chr., Position and the locus column unnamed.

- **A preview that would write nothing no longer invites the apply (F309)**: `draft_from_supplement(dry_run=true)` with no term to add, and the shared draft answer (ClinVar, CIViC, MITOMAP and the rest) with an empty source, ended "Re-run with dry_run=false to apply". The empty answer now comes before the preview one in both, and says applying writes nothing. Upstream's `added` counts what a preview would add, so the order is safe. Tested on the shapes upstream returned (the Chen probe's 40 refusals, CIViC's empty EGFR); the live probe above ran the non-empty preview.

## [0.48.51] — 2026-12-22

- **`registry_caches` says which release each side holds (RM158)**: every lane row carries `local_release` and `remote_release`, each with its `*_release_unreadable` flag (a `release.json` that exists and does not parse), and `release_labels_match`, which is true or false only when both copies name a release and null otherwise. The report lists `release_differs` and its note names them, because the same lookup can answer differently depending on which side serves it. This machine's side is read by the enricher's own `lane_status`; both sides take the label from the lane's `release_label`, so they compare when both run the same enricher version. When the instance was not asked, `release_differs` is null rather than an empty list, and a lane the instance does not report present has a null `remote_release_unreadable` (an auditor's findings, fixed before the cut). A label names a release, never the bytes, and the field says so. Run live from october against the polygon: 4 lanes differ (pharmvar, strchive v2.29.1 here against v2.28.0 there, mitomap, mitomap_miss), `acmg` is held on both and names no release, so its match is null.

- **RM157 done**: registry 0.39's fields were run against the polygon. `lookup_variant`'s registry route carries `source` and `rsid_live_asked` (null there, since the route asks offline); `remote_draft` carries `withheld` by reason for ClinVar and MITOMAP, with `withheld_brackets` null for ClinVar and `{}` for MITOMAP; `registry_check` on a copy of `metaprs_cad` without `catalog_score_terms.csv` came back `invalid_spec` with the compiler's sentence, now quoted as measured in SYMPTOMS. Not run there: an online hint, which the polygon refuses anonymously (`401 online_hint_needs_a_token`; the tool falls back live and says so), and a remote `unreadable` lane, since none was unreadable that day.

- **`lookup_variant` keeps what the registry withheld (RM157)**: on the registry route every entry of `withheld` arrived blank (row 0, no column, value, source or refusal), because the registry sends alterations as dicts in the enricher's `as_report_rows` shape (`value`, no `row`) and they were read as attributes; F194 was the same defect for findings. They now carry their column, value, source, refusal and note, and PubMind's collapse into one entry as on the local route. Found running RM157 live on the polygon (registry 0.39.0): rs4988235 came back with 17 blank entries, and with six real ones after the fix, the same six the local route gives.

## [0.48.50] — 2026-12-22

- **What an auditor found in the unreleased work, fixed (RM178)**: `check_variant_impact`'s reading with no AVI snapshot names the Hub pull, `provision_caches(lanes=["alphagenome_avi"])`, where it said the snapshot is never fetched (only the source artifact behind the sign-in is; upstream's own warning still says so, handed to the liaison), and it no longer explains how unplaced rows are counted when nothing was counted. `check_drug_labels` says a module with no gene + drug claim is one the check does not apply to, rather than pointing at the `drug_labels` lane, and carries `recorded_at` and `record_unchanged` as the impact check does: a skip after a comparison keeps the earlier record, and the report now says so. `lookup_litvar_gene` tells a retired LitVar endpoint from an outage: a re-run will not help the first. `registry_health` lists the instance's listing groups in `groups`, the half of RM172 that was not built: the values `registry_search`'s `group` takes, readable without a refused search. Run live on 2026-12-22: `check_variant_impact` with `threshold=3.0` on a copy of `hfe_hemochromatosis` plus the chr6:26001343 G>A row (the Atlas refined it; the failed-handshake path ran only in tests); `check_drug_labels` on a copy of `cyp2c19_star_alleles`, a comparison and then an `unstated` skip that kept its record; `registry_health` on both instances, each listing six groups. A second auditor's pass then found that `check_drug_labels` on a module with no PGx table read an older record back as this call's; it now reads none there, as the impact check does on a module with no rows. The checks that attest themselves (PGx, ClinPGx, drug labels, variant impact) now read the record back where upstream writes it, `derived/verification.json` on a split module; they reported a split module's record as missing before. Not run live: the LitVar retired branch and the offline fact-pass skip, which are tested on upstream's own types.

- **`refresh_sidecar` says which stated model frequencies gnomAD contradicts (RM177)**: re-deriving `frequencies.csv` now carries the frequencies pass's `model_frequency_differences` as a warning on a completed refresh, worded as `enrich_facts` words it (one function serves both). It never stops a refresh. Tested on upstream's `FrequencyResult`; not run live, for the reason RM176 gives.

- **`enrich_facts` carries the rest of what the fact passes report (RM176)**: per pass, `sources` (the `source` values the sidecar's rows name after the merge, not what this run asked), `model_frequency_differences` (a model term whose stated `effect_allele_frequency` differs from gnomAD's global one, in upstream's words, with a warning to check cohort, strand and the effect allele on both sides; offline it says it compared the table already on disk), ClinGen's `dataset` (absent when the pass read none) and the run's `mode`. A test holds every field of upstream's three result types to the map or to a written reason, and the tool fills the report's per-pass lists from that map, so a list left out of it is left out of the report (RM178, after an auditor found the map drove no code); `rows_written`, `covered`, `missing`, `dataset`, `mode` and `skipped_offline` are filled by name. ClinGen's `source_row` stays out because the sources table carries it. Not run live: no reference example states a training frequency, and a live frequencies pass on `metaprs_cad` stopped before comparing anything, because gnomAD now answers a multi-allelic rsID (rs334) with an error the enricher reads as an outage (handed to the liaison as F306). `refresh_sidecar` carries them too (RM177, above).

- **`lookup_litvar_gene` lists the variants LitVar holds under a gene (RM175, 3 of 3; RM175 done)**: it wraps the enricher's `litvar gene`, the last command `cli_map` had listed as not wrapped yet, so `cli_map._NOT_YET` is gone. One NCBI request, through the server's shared LitVar gate. Nodes are grouped by the tier upstream gives each, ranked by papers and cut to `limit`, with `total_nodes` stated. Per tier, `paper_node_links` sums only the counts the listing stated and `counted` says how many stated one, so an unstated count is never a zero. `answered`, `none` (LitVar holds nothing under the symbol) and `unchecked` (offline, unreachable, retired, unreadable) stay apart. Tested on upstream's recorded HFE listing (copied into `assets/litvar_gene_nodes/` from v0.12.1); run live on HFE: 588 nodes in four tiers, C282Y the most cited allele, and an unknown symbol came back `none`. `find-evidence` names it. The registry 0.39 ledger's V19, V50 and §10.2 rows are carried and it owes nothing.

- **`check_variant_impact` reads a module's variants against AlphaGenome's impact scores (RM175, 2 of 3)**: it wraps the enricher's `alphagenome check`, which `cli_map` had listed as not wrapped yet. The local AVI snapshot decides rows offline; a PHRED `threshold` asks the AlphaGenome Atlas only about rows whose score interval spans it, up to `refinement_cap` requests, on a gate a cancelled call stops (`passes._until_stopped` moved to `net.until_stopped` for it). An offline probe that writes nothing asks upstream which rows straddle the threshold and whether the cap refuses, and the Atlas client is built only when a row straddles, so a run where nothing straddles, or one the cap refuses, makes no handshake (RM178, an auditor's finding; a test patched at the `connect` the tool calls counts them, with a control that does connect). A failed handshake is said in `warnings`, upstream records the rows `no_client`, and its skip keeps an earlier refined record (a first version connected lazily instead, and then attested `ran` over that record; never released). Every field of upstream's result reaches the report: a test holds the map to upstream's dataclass, and a second runs the tool on a result with every field set and fails on any field the report leaves at its default (RM178). Each row with no answer keeps upstream's reason. **What the report adds**: upstream reads authored coordinates only, never `resolution.csv`, so an rsID-only row is never looked up yet comes back `absent_from_snapshot`, all such rows under one label (`subjects` counts them once). The report lists them in `unplaced` and says so first; a test goes red once upstream reads placement. Filed as compiler S242 (our F305). A skip never replaces an earlier record (upstream RM72), so `record_unchanged` says when the record on disk is an older run's, and a module with no variants never reads an old record back. Run live on october's `alphagenome_avi` lane (dataset 2026-08-27) over copies of `hfe_hemochromatosis`: with no threshold, 2 rows decided and 11 rsID-only rows unplaced (rs1800562 among them); with `threshold=3.0` and a row added at chr6:26001343 G>A (score in the knot spanning 3.0), the Atlas answered and refined it; offline, the same row came back `offline` and the earlier record stood.

- **`check_drug_labels` reads a PGx module's drug claims against regulators' drug labels (RM175, 1 of 3)**: it wraps the enricher's `clinpgx check-labels`, which `cli_map` had listed as not wrapped yet. It compares the gene + drug and allele + drug claims in `diplotypes.csv` and `pharm_variants.csv` with ClinPGx's drug-label snapshot (FDA, EMA, Health Canada, PMDA, Swissmedic) and writes the `regulator_label_agreement` record, never a cell or a `licensing.csv` row. `use` is required, as on the other PGx checks. Every field of upstream's result reaches the report: a test holds the map to upstream's dataclass, and a second runs the tool on a result with every field set and fails on any field the report leaves at its default (RM178). Run live on october's `drug_labels` lane (`clinpgx_drug_labels_2026-08-05`) over a copy of `cyp2c19_star_alleles`: 9 claims compared (1 gene tier, 8 allele tier), 8 regulator disagreements (the EMA's Informative against four agencies' Actionable for clopidogrel), 26 alleles answered at the gene tier only.

- **`lookup_variant` carries the enricher's rsID warning code, history release and merge targets (RM174)**: three new fields, `rsid_warning_code`, `rsid_source_release` and `rsid_history_targets`, read off the enricher's `RsidStatus` on the local route. A live rsID whose dbSNP history disagrees, or a merge split between two rsIDs, used to arrive as a bare `rsid_state`. The warning's sentence was already in `findings`; what was lost was its code, the release and the targets. On the registry route the three stay null, because the registry does not carry them yet (its V13). `rsid_state`'s description now gives the enricher's own words (`live`, not `current`). The registry 0.39 ledger's V13 row is carried. A live call on rs4988235 (current, answered locally) returned the new fields; the warning and merge paths ran only in tests, on upstream's own `RsidStatus` with a real split merge from this machine's `dbsnp_history` lane (rs5777528, `dbsnp_157`).

- **What gnomAD left unanswered is reported, and a refresh no longer reads it as withdrawn (RM173)**: `enrich_facts` now reports, per pass, the alleles gnomAD answered with an error (`unanswered`, in no other list before), the alleles it never covers (`uncovered`), and the genes no constraint route answered (`unconsulted`, which `missing` also holds), each with a warning that names them. A pass whose result has no such field is left out rather than shown as empty, and so is a pass that skipped offline, whose empty lists are upstream's defaults and not answers (RM178). `refresh_sidecar` on `frequencies.csv` or `gene_metrics.csv` now restores its capture when gnomAD left a subject unanswered; before, that subject had no fresh rows and was classified as one the source withdrew. The registry 0.39 ledger's V4 row is carried. Not run against live gnomAD: the tests use upstream's own result types.

- **Registry 0.39's integration note is accounted for whole (RM166)**: `docs/adoption/REGISTRY_0_39.md` holds a row for every heading of just-dna-registry's `INTEGRATION_0_39.md`, every id it names, each of the 83 client methods, and each of the registry's verified gaps the note names. It is read at `d555ff7`, because the `v0.39.0` tag does not contain the note. `scripts/integration_ledger.py 0.39 --upstream registry` checks it. It found three rows owed, each a gap in our own code that mirrors one the registry has: `enrich_facts` dropped gnomAD's `unanswered` alleles (RM173), `lookup_variant` dropped the enricher's rsID warning (RM174), and three enricher commands were not wrapped (RM175). All three are carried (above), and the ledger owes nothing. The script now reads the registry's notes as well as the format's: it counts `V<n>` ids for the registry and accepts a commit as the `Read at:` ref. Its output for the format's 0.8 to 0.12 ledgers is unchanged.

- **An offline `registry_check` no longer sends unplaceable rsIDs to an offline re-run (RM170)**: when the check ran offline, `unreachable_rsids` holds what the registry's snapshot could not place. The installed enricher puts an unreadable lane's leftovers there. The reading now says that an offline re-run gives the same answer, and points at `offline=false` and `registry_caches`. `next_step` says to re-run online, and the line says an online check is refused over the instance's `enrich_max_variants` subjects (500 unless its operator changed it; the number is read from the installed registry package, RM178). Before, it said "live Ensembl did not answer ... Re-run", the registry's own V1.

- **`remote_derive` states what its frequencies pass costs (RM171)**: one gnomAD lookup per rsID and per placed model term, up to three per unplaced term, charged before the pass runs. Past the allowance the call is refused and nothing is spent.

- **`registry_search` lists the groups an instance has (RM172)**: an unknown `group` is refused with every group the instance defines and its description, read from `GET /modules/groups`.

## [0.48.49] — 2026-12-22

- **Dependencies (the weekly bump, 5c4670d)**: just-dna-compiler 0.12.1, which both registry instances serve (the enricher stays at 0.12.0), fastmcp 4.2.10, mcp 2.4.0 and 20 more. The 0.12 integration ledger read at v0.12.1 owes nothing. Compiler 0.12.1 declares `needs_rederive` for `sources.csv` and `gwas_effects.csv`, so `audit_module` now names a re-derive on a module compiled on 0.12.0. Seven typing errors in the suite fixed.

- **The supplementary readers stay inside the workspace (RM168)**: `describe_supplementary` and `read_supplementary` resolve their path like every other tool, so with `JMC_WORKSPACE` set a workbook outside it is refused instead of read.

- **A ClinVar lane the Hub has moved past is re-pulled through `provision_caches`, and the tools say so (RM165)**: `provision_caches(dry_run=false, lanes=["clinvar"])` hands a held lane to the enricher's `prepare_lane`, which re-pulls a lane it pulled once the Hub publishes another release; it did so already, but the docstring said a held lane is left alone, `module-draft` sent the re-pull to the host CLI, and `verify_caches` read the Hub's newer release as a lane with no record. Each now names the re-pull. Measured on this machine: `clinvar_2026-11-29` re-pulled to `clinvar_2026-12-08`, the release whose citations carry assertion-method roles. The plan does not compare a held lane with the Hub itself: upstream's reader for that is private, and the request went upstream.

- **The build reading says what an applied draft left on disk (RM169)**: with `dry_run=false`, `next_step` now says how many terms were written and how many are stubs at the table's own coordinates, and that a second draft adds beside them rather than replacing them, so this model's rows come out first (measured on Cho 2024 into a scratch spec: 269 rows, then 538 after a re-run with the position columns ignored). A tool-level test pins the reading to `draft_from_supplement` in both modes. A packed cell whose bounds do not hold the estimate (`12 (13, 45)`, or bounds the wrong way round) is counted unread rather than split; one whose bounds happen to hold it (`12 (3, 45)`, two counts beside a third) is still read as an interval, so which column is an estimate stays the author's call. `SYMPTOMS.md` and the `model_terms` dossier carry the build reading.

## [0.48.48] — 2026-12-21

- **A supplement on another build is said once, and a column can be left unread (F302, F303)**: when most of a table's rows stub as `prs_supplement_locus_mismatch`, `draft_from_supplement` says in `source_findings` and `next_step` that this is usually one fact (coordinates on GRCh37), names `lookup_old_assembly` to settle it and both repairs with their costs, instead of handing over a stub per row; it decides neither. `ignore_columns` names headers the drafter does not read at all, through a copy without them in the supplementary cache (upstream binds a header by its alias and `columns` cannot unbind one). Live on Cho 2024's urate table (PMID 38658550): bound, the sentence names 267 of 270; with the position columns ignored, 179 forward, 1 flipped, 89 stubs, no hand-edited file. The supplementary cache helper moved to `_shared.supplementary_cache_dir`.

- **A supplement's packed estimates and long tables reach the drafter (RM167)**: `read_supplementary`'s save step takes `save_estimate_column`, which adds `<name> estimate`, `lower` and `upper` columns read from cells packing an effect with its interval (`-0.12 (-0.14, -0.097)`, square brackets, `to` or a dash between the bounds, a `95% CI` label, a typeset minus folded to `-`), and `save_keep_column` + `save_keep_values`, which keep one trait of a table that repeats each variant per trait. Both execute a column and values the author named; nothing is guessed. A cell in neither shape (`n/a`, `±`) is left blank and counted with examples (`saved_estimates_unread`), so the drafter refuses it instead of reading a number out of it; a filter matching no row is refused with the values the column holds; each counter is null when its option was not asked. Each shaping is saved under its own name, so a second trait never overwrites a `saved_path` already handed on. Run live on Bell 2021 (PMID 33536631, Supplementary Data 2, Ferritin, the meta-analysis column): 42 rows saved, 42 estimates split, the drafter now plans 40 terms (22 forward, 18 stubs to decide) where it planned none; the 2 it refuses are a `3.5 kb del` allele and an rsID of `-`. Whether upstream's reader should take a packed cell itself is offered through the liaison.

## [0.48.47] — 2026-12-21

- **A workbook reaches the supplement drafter (F295)**: `draft_from_supplement` refuses a spreadsheet by what its bytes are (an xlsx, saved under any name, a legacy `.xls` or `.ods`, a zip archive), each told the step that reaches a table, where it met a utf-8 codec error from upstream's reader; a gzipped text table still passes. `read_supplementary(save_from_row=, save_to_row=)` writes a sheet range as CSV in the supplementary cache (never a spec directory): the named row as the header, blank rows left out, a cell's tabs and line breaks flattened, and a repeated header name numbered from its second use (`P #2`, listed in `saved_renamed_headers`) because the drafter binds by name and refuses one that matches twice. CSV, not TSV: upstream sniffs the header line, and a tab header with a comma in a cell sniffs as comma-separated. Run live on Bell 2021's workbook (PMID 33536631, Supplementary Data 2): refused by name, then 86 rows saved and all 86 read by the drafter, offline and online; 84 are refused as `invalid coefficient` because the paper packs each effect with its interval in one cell, which is RM167. `find-evidence`'s supplementary ladder teaches the step; `module-draft`, `module-start` and the `model_terms` dossier name it.

- **Ensembl's column groups stay a host step, said where an author meets them (RM159, 0.9 gap 3)**: `cli_map` maps `cache pull --groups` to the annotating engine's host, since no authoring pass reads a group (their readers are just-dna-lite's pipelines); without the line, an upstream message naming it read as `provision_caches`, which pulls no group. A test fails the day an enricher module beyond the pull and its locator reads one.

- **A re-derive scoped to named subjects, and checks scoped to the rows a run wrote (RM159, 0.9 gaps 1 and 2)**: `refresh_sidecar(sidecar="resolution.csv", subjects=[...])` runs upstream's `enrich(rederive_subjects=...)` in place behind a verified capture: every other row is carried byte for byte, `drift` passes through upstream's `SubjectDrift` (its `case`, and `respelled` as true, false or unknown), `reasked` is upstream's list, and a named subject's `source=manual` row, which upstream replaces with the rest of its loci, is named in `conflicts` and a warning. A named key no authored table names, any other sidecar, or a recorded subject upstream did not re-ask is refused, the last with the capture put back. `enrich_module(verify_written_only=true)` passes upstream's switch, and the answer says what it costs: `checks_scoped_to_written` and a warning that carried rows were not checked. `cli_map` maps `--rederive-subject` and `--verify-written-only`; `SYMPTOMS.md` decodes `Verification scoped to fresh resolution rows.` The scoped re-derive is tested against a stand-in for the source; no live scoped re-derive was run here.

- **`enrich` spends the server's clients (RM159, 0.9 gap 5)**: `enrich_module` and `refresh_sidecar("resolution.csv")` hand upstream's `enrich` the server's `LookupClients` and GRCh37 client through one helper (`NetworkServices.enrich_clients`), so the run's dbSNP witness and merge check are paced by the same NCBI gate as every other NCBI call; `refresh_sidecar` used neither before. `rsid_index` is not passed: given, it would be the only place looked and bypass `JUST_DNA_ENSEMBL_RSID_INDEX_CACHE`. One live online run over `assets/fto_bmi` sent its NCBI request through the server's gate and left the server's client open.

- **A lane built only when named is never offered (RM159, 0.9 gap 6)**: `provision_caches` carries upstream's `CacheLane.named_only` on the plan row (`named_only`) and keeps such a lane out of both offers; with the Ensembl core held, the 6 GB rsID index fitted the full offer, and a yes sent it to `prepare_lane`, which never builds it. Named in `lanes`, it is built through `rebuild_lane` with `named=True` (`cache rebuild --only`). The route is pinned against a stubbed build; the real 42-minute build was not run here.

- **0.10's ledger owes nothing (RM160), and 0.9's owes six (RM159)**: `module-enrich` routes the HLA name check (and the per-host `ipd_imgt_hla` lane) and the fact tables it does not write; `SYMPTOMS.md` decodes RM494's widely-linked citation, `positional_rows_unjoinable`'s name-no-variant clause, the sequence-service miss, the SIGILL on a CPU without AVX2, and names `rsid_expanded_to_multiple_loci`; the HLA check's tables are current (0.11 RM475). Tests pin the 0.10 authored fields on `describe_table` / `describe_spec_file` and hold the unread-contigs line's words to the enricher's `VALID_FASTA_CONTIG_STATUS`. `LookupClients` comes from `just_dna_enricher.clients`.

- **0.8's ledger owes nothing (RM163)**: `refresh_sidecar` fills and re-derives the Open Targets tables (`locus_to_gene.csv`, `colocalisations.csv`, `consequences.csv`, one pass from the provisioned lane) and `ld_pairs.csv` (online), where it refused them as a parity gap; a skipped pass or an unasked pair stops it before classifying. `clinvar-gkm lookup` stays unwrapped with its reason (every enrich asks that witness and records its answer per row). The dossiers teach `pmid=NONE` (a DOI in `pmid` is refused), the witness fields (a self-consistent green is no evidence), `studies.csv`'s 0.8 columns and their measured refusals, licensing's 0.8 relabelling and retirement, a missing sidecar read as unknown, `tier_scale`, the haplotype key's `gene`, the resolution dossier without the GraphQL leg and with its provenance columns, the CPIC drafts re-measured (DPYD and RYR1 draft, G6PD does not), and how 0.8 changed the join for a consumer.

- **0.11's ledger owes nothing (RM161)**: `QUOTING.md` and the literature dossier teach `supplementary_files` and that a body miss settles a quote only on an article with no supplements (RM496); `module-enrich` teaches the offline `dbsnp_history` lane and its variable, and no longer says a partial FASTA replaces the remote reference online (0.12's RM504); `SYMPTOMS.md` decodes strict's two history-miss refusals, an unreadable Ensembl or ClinVar lane file (RM505), CPIC's unspelled notations (RM500) and proxy gene lookups that could not be asked (RM459); the resolution dossier says the withdrawn check reads `proxy_rsid` and the positional tables and that a placed withdrawal credits `dbsnp` in `sources.csv`; `LAYOUT.md` says a 0.10 sidecar stays `0600`.

- **0.12's ledger, gaps 13 and 15 (RM162)**: `reverse_module` hands over upstream's own remedy (`reverse_loss_notice`, public since RM531) as `data.upstream_notice`, beside our `lost_checks`; `compile_module` returns the manifest's `resolution_misses` (RM507). The dossiers teach what nothing taught: a drug hashed lower-case and `meta.parquet`'s canonical `members_key` (RM543), a reused output directory now cleared of leftover parquets (RM550), ClinPGx's `del` skip in its new words (RM533), a bound Catalog score fetched live with no lane or local file to bind (RM551, RM552), and orphan findings withheld while a table fails to load (RM564). `CLI.md` says why `--vcv-xml` and `enrich --dbsnp-history-cache` stay host steps.

- **0.12's ledger, gaps 7 to 11 (RM162)**: `compile_module` returns the manifest's `scoring` block (`bound_models`, `analytic_models`, `catalog_terms_signature`; null without a prediction model), and the verification dossier says what `enrich`'s `scoring_digest` record checks and what `analytic_score_references.parquet` is. HIrisPlex, a class model, is a reference example the suite runs through validate, a strict compile and a reverse. `module-draft` teaches RM495's method-only citations, "kept unjudged", and that a ClinVar lane pulled before 2026-12-11 carries no roles (this machine's did; RM165 files our surface's half). `SYMPTOMS.md`'s `panel_unmatched_has_rows` reads under RM517's significance filter. The resolution dossier's `authority=dbsnp` is measured offline on the history lane's withdrawal, with the live case beside it.

- **0.12's ledger, gaps 6 and 14, and F299 (RM162)**: `enrich_module` names each authored clin_sig value the ClinVar comparison never asked (`clin_sig_not_asked`, `key (reason)`, with upstream's own count in the warning): a right-shifted indel whose leftmost spelling the run could not read, which counted as neither compared nor without a record. `refresh_sidecar("clinical_assertions.csv")` stops before classifying when the pass left an allele unasked, since its captured row would read as one ClinVar withdrew. The answer no longer says a `source=manual` `resolution.csv` row for a variant no table names is dropped: enricher 0.12 keeps it (RM569), and the note, the drop warning, `resolution_rows_dropped`, `cli_map`'s `--rederive` line and `module-enrich` say so and that deleting the file is what loses it (F299, the tester; measured on the installed enricher). The online `sequence_uri` line no longer says a partial FASTA replaces the remote reference: 0.12 reads the contigs it does not bind from seqrepo (RM504).

- **A module's logo (RM164)**: the new `module-logo` guide, linked from `create-module`'s close stage and `module-publish`, says when to make one (none yet; replace only on the author's ask or a changed topic), carries just-dna-lite's prompt rule and worked example (edge to edge, no margins, a thumbnail of 20 to 48 px; we add square and no words), says Codex draws it with its built-in image tool and Claude Code cannot (the author brings an image or the icon fallback stays), and how `registry_amend_version(logo_path=...)` updates a published version without a new one. **`place_logo`** reads the image's bytes (a PNG or a JPEG, whatever the name; a WebP, SVG or text file is refused), writes `logo.png` or `logo.jpg`, keeps one spelling, captures a replaced logo outside the spec directory and reads it back first, warns on a picture that is not square, tiny, over 1 MiB or a JPEG, and logs who drew it and the prompt, never a path. No crop: -lite's trim needed Pillow, destroyed alpha and did nothing on a coloured field, so the prompt asks for a full frame instead. The logo dossier's statements that nothing published carries a logo and that this plugin writes none are corrected: the `just-dna-seq/*` modules in the production catalog carry the badge family the dossier describes, and its badge prompt is now the one an author gets on asking to match it.

- **0.12's ledger, four rows carried (RM162)**: `enrich_module` tells a dbSNP withdrawal a row still places (compiles in both modes with `rsid_retracted_but_placed`) from one nothing places (refused in both), each on its own line with its remedy, where it said every withdrawal is refused; both measured on compiler 0.12.0. The `pgs.csv` dossier teaches `weight_coverage_floor` (blank means 1.0) and `match_rate_floor`'s deprecation; `module-weights` sends a model's coefficients to `model_terms.csv` / `catalog_score_terms.csv`; the resolution dossier, `module-enrich` and `module-compile` say reverse carries `rsid_status` and `fetched_at` back (RM547) and that `fetched_at` dates a withdrawal.

- **Integration ledgers for just-dna 0.9, 0.10 and 0.11** (`docs/adoption/`, D4): every heading and id of upstream's integration doc, read at the minor's last tag, with where we carry it; `scripts/integration_ledger.py` holds each to its doc and counts what is owed (RM159 to RM161). `SYMPTOMS.md` decodes twelve warning codes new in 0.12 that it did not before (`model_term_strand_ambiguous`, the two scoring-digest codes, `variant_without_study`, `population_without_ancestry` and seven more), quoted from the installed packages. `module-voice` no longer says the genotype-mismatch check reads `conclusion` alone (it reads each register since 0.11).

- **The routers lead to a prediction model** (D4, the 0.12 ledger): `create-module` gains an entry for a paper's equations or coefficients, `module-start` a start for a paper that publishes a model (`draft_from_supplement` or authored `model_terms.csv` with `meta.csv` outcomes), `module-tables` lists the `model_terms`, `score_references` and `catalog_score_terms` dossiers and a rule for an equation-shaped finding, and `module-101`'s map names the case and `hirisplex` / `metaprs_cad` as the examples to read. Its corpus facts are recounted on upstream's 24 examples at `v0.12.1` (eleven carry no `variants.csv`), and the table counts that rot are gone. Measured: HIrisPlex's eye model built from a scaffold through validate, compile and a polygon `registry_check`.

## [0.48.46] — 2026-12-21

- **Adopts just-dna 0.12** (branch `build/adopt-0.12`): format, compiler and enricher floors `>=0.12.0,<0.13`, with what the new releases moved on our side:
  - `lookup_old_assembly` reads the enricher's new `place_unknown` (RM559): a contig the GRCh37 service lacks or a position past a contig's end is upstream's to explain now, hg19's `chrM` included, so our next step no longer repeats that caveat beside every `none`. For hg19's `chrM` it still sends the author to `MT` by `m.` number; for any other unknown place it adds nothing, and never a strand flip.
  - A snapshot lane whose directory cannot be inspected (the enricher's `LaneInspectionError`, new in 0.12) is unknown, never absent, and no longer takes routing or `cache_status` down with it: the lane's row says `local: null` with the enricher's reason in `local_reason`, and a route names it apart from a missing lane. Found by the liaison's chmod-000 probe.
  - `draft_from_civic`'s nothing-drafted note survives an unreadable CIViC lane (RM509), losing only the somatic count beside it.
  - F284's `blocking` line reads under the compiler's per-cause refusal (RM584) as it did under 0.11's.
  - `check_pgx`: one value both legs state against a cell is one conflict naming both (`also`, upstream RM580), where our projection kept only the first leg. An allele PharmVar names with no function is no longer compared upstream (RM581), so the `unassigned` list, our F282 half, is gone: `next_step` counts such an allele with the authored functions no source states one for, and says it may be either.
  - `check_literature_coverage` asks a coordinate locus by the rsID `resolution.csv` gives it (upstream RM556, F234's half), so `not_asked` now lists only a coordinate no matching `resolution.csv` placement gives an rsID.
  - `enrich_expression_effects(dry_run=true)` no longer carries the "attributed no scored variant" warning a plan always met under 0.12's paged query (RM566), and says the cap stops a run at the page that passes it instead of after the whole query.
  - A module whose `pgs.csv` binds a PGS Catalog score (`model`, RM542) gets that score's scoring file and licence row from `enrich` (upstream RM542 C2). `enrich_module` takes `use` and requires it only then, online, since that licence row is the one place 0.12's `enrich` writes `declared_use` (the run still goes ahead under `unstated`; nothing in the pass gates on it); `refresh_sidecar("resolution.csv")` asks it on the same condition. Each bound score is reported in `catalog_scores` (`verified`, `mismatch`, `unverifiable` with upstream's reason). Asking `use` on every resolution run was rejected: the refusal would claim a licence row that no module without a bound score gets.
  - **`verify_caches`** (0.12's `cache verify`): each named snapshot lane's files against its manifest or published release, read where the passes read it (`lane.resolve()`), so it checks what `registry_caches` calls held. Upstream's command picks the directory itself and, until its RM612, misses a lane named only in `.env` and reports it absent with success (S226); here each lane gets its directory explicitly. A lane holding no readable snapshot but something else (`occupied`, `stale`, in `lane_state`) is checked where `cache status` looked, as upstream's command does. A lane is `checked`, `absent` or `not_checked`, and `intact` is null unless every file is `equal`. `lanes` is required (Ensembl's 27 GB hashed in 134 s on one machine), offline refuses it (a pulled lane's release listing comes from the Hugging Face Hub), and `--repair` stays the host's step, named in `next_step` with the lane's variable pinning its directory. Measured live on one machine: Ensembl 125 files `equal`, opentargets 428 `equal`; civic and clinvar `cannot_say` (the Hub publishes a newer release than the one on disk). `registry_caches`' description and `module-101`'s routing paragraph point at it for a lane that is held but answers strangely.
  - **`draft_from_supplement`**, the eighth drafter (upstream's `prs_supplement_draft`, `draft-model-terms`): a paper's supplementary table on this machine becomes `model_terms.csv` for one local score plus its `meta.csv` outcome, each term's strand checked against Ensembl's placement and an unsettled one written as a stub. `withheld` counts the terms not written by reason (refusals and zero coefficients; an indel flagged for review is written, so it is not there, and a group this tool does not classify is said in `source_findings` rather than miscounted); upstream's own accounting comes back whole in `source_findings`, and no per-table counts are claimed, since upstream's result does not carry them.
  - **`refresh_sidecar` re-asks the PGS Catalog** (`catalog_score_terms.csv`): it called the table authored and touched nothing, since neither its roster nor the registry's fact set named it. It now captures the table, runs `enrich` (which re-fetches every bound score once its rows are gone) and classifies; a score the Catalog did not serve, which `enrich` reports on its result rather than raising, puts the captured bytes back. The roster test reads the compiler's derived tables too, so the next one cannot slip past the same way.
  - **`variants_in_region`** (RM148, issue #7): what this machine's Ensembl snapshot records in a gene (MANE's GRCh38 span) or a window, one ALT per row with its rsID, in position order and spelled as `lookup_variant` spells it, read through the enricher's new public reader (`variants_in_region`, their RM489). The rows are candidates to check with `lookup_variant`, never cells to copy; at most 1000, with `truncated` when the window holds more; a cut page ends before the last position it reached, so following its `next_step` (always a window, also after a gene) gives every record once, and a single position fuller than the limit asks for a larger limit instead of a resume that would repeat. `chr7` reads as `7`, and a name that is not a primary GRCh38 contig (`chr23`, `7p`) or a `start` below 1 is refused rather than answered empty. Local only: no registry route lists a window yet (registry S37), so without a readable `ensembl` lane it refuses and names `provision_caches` rather than answer an empty list (and under `JMC_SNAPSHOT_ROUTE=registry` with the lane held, it says so and names the setting), and it has no live leg. A core it cannot read is said as such; one with the table's columns wrong still escapes as a raw DuckDB error, which is the enricher's to wrap (handed to the liaison for the format intake). `module-draft` teaches it for rows picked by hand. Run through an in-memory client on the real lane (2026-12-21, route `local`): the nine bases around CFTR F508del give 23 rows in 1.7 s, rs113993960 as `ATCT>A` and `A>ATCT` at 117559590, the loci `lookup_variant` prints. The snapshot is dense, so a gene is nearly always cut: MTHFR's span (1:11785729-11805964) is about 1–2 kb per 1000-row page; walking it by `next_step` on the real lane (2026-12-21) gave pages of 998, 999 and 999 rows, no record twice at either seam, 1.5 s for the first call and 0.5 s after, and the useful narrowing (by significance or frequency) is not in this lane.
  - **`variants_in_region` routes to the registry** (RM156, registry 0.39's `lane_range`): with no `ensembl` lane here, or `JMC_SNAPSHOT_ROUTE=registry`, the registry reads its own copy (one request per call) and `route.answered_by` says `registry`; the reply keeps its shape, and the page cut is the local one, measured against a stub built as the server builds its answer (upstream's reader, `asdict` rows). A registry that cannot list the window is refused with its reason and the remedy, never an empty list or a local substitute. A gene's window still comes from the `mane` lane here. An unreachable registry, or an answer without `rows`/`truncated` or a row field, is refused the same way, never misread; the tool's `open_world_hint` is now true. Not run against a live instance: none serves 0.39 yet.
  - RM542's tables have a home: `list_tables` names `model_terms.csv` and `score_references.csv`; dossiers for those two and `catalog_score_terms.csv`; `compare_modules` and `compare_to_published` read `catalog_score_terms.csv` (its signature, and the manifest's `scoring.catalog_terms_signature`). `cache verify` is named in `CLI.md` and not wrapped yet: the public route to the lane it checks is the same directory only by reading upstream's code (asked as S226).
  - The skills teach 0.12's authored surface: `meta.csv`'s model outcome columns, `pgs.csv`'s `model` and `scoring_digest` binding, where a symbolic allele's `start` sits (the padding base, compiler S222, in the haplotype dossier), and module-101 no longer says symbolic alleles are outside the grammar (`<DEL:5>` has been accepted since 0.6).
  - The reference examples are unchanged at `v0.12.0` and `v0.12.1` (diffs empty); their README says so. Format 0.12.1 moved only release records and `validate_allele`'s docstring (S222, already taught).
  - `registry_caches` carries registry 0.39's `unreadable` lane state (E1): `remote: unreadable`, the instance's cause and remedy in `remote_reason`, counted as not held there. Built against the client's model; no instance serves 0.39 yet (RM157).
  - `lookup_variant` says which resolution link placed the variant (`source`) and whether `rsid_state` came from a live dbSNP batch (`rsid_live_asked`: true, false for an outage the history lane covered, null when none was asked), on both the local and the registry route (enricher 0.12 RM528/RM529, registry 0.39). The registry half is built against the client's model only (RM157).
  - `remote_draft` carries what the drafter withheld, by reason (`withheld`, and MITOMAP's `withheld_brackets`), as registry 0.39 sends it (S40, F239): null is not counted, a reason counted null could not be measured. Rows withheld as `caid_unresolved` are named in `next_step` with the local drafter that can try them online. Built against the producer's report shape at registry `v0.39.0`; no instance serves 0.39 yet (RM157).
  - `lookup_identifier(kind="trait")` carries an obsolete term's `consider` CURIEs (enricher 0.12 RM558, F249's upstream half): candidates, never in `current`; null for a gene. `search_trait_terms` now sends an author there instead of to OLS4's page. `lookup_old_assembly` carries `starting_here` (records at the position with other alleles, never candidates) and `service_error` (the GRCh37 service's own words for a place it lacks), measured on the captured APOE reply asked for T>G.
  - Registry 0.39's D3 is taught: the server fetches no PGS Catalog terms, so a module binding a Catalog score uploads its `catalog_score_terms.csv`, and publish, check and `remote_derive` refuse it as `invalid_spec` without one (`module-publish`, SYMPTOMS' `catalog_terms_missing`). The compiler's message was measured locally on `metaprs_cad`; the registry's is from its changelog (RM157).
  - A guard holds every field of the registry's `CacheLaneStatus` and `VariantHintReport` to read or left out with a reason, so a field the next release adds fails a test instead of being dropped. The instance's lane `release` is left out for now (RM158).
  - Enricher `!=0.12.1`: that release's `enrich_gwas(client=...)` reads a private counter off an injected client (S229, fixed upstream as RM616 in 0.12.2, not yet on PyPI). The lock keeps compiler and enricher at 0.12.0.
  - `resolution.md` point 5 now says what compiler 0.12.0 does with a withdrawn rsID, measured on `assets/dbsnp_withdrawn_rsid`: a placed one warns in both modes (`rsid_retracted_but_placed`, upstream RM546), an unplaced one still refuses. It had said every withdrawal refuses in `best_effort` too.
  - Registry client `>=0.39.0` (it recognises all three 0.12 tables, D2), so the trial override on format is gone. The client floors format at 0.12.1 and leaves compiler and enricher to us: the lock holds both at 0.12.0.
  - `registry_check` lists 0.39's `rsid_warnings` in `non_blocking`, in upstream's words: a withdrawn rsID that a resolution row still places now warns in both modes instead of refusing (`rsid_retracted_but_placed`), and SYMPTOMS' WITHDRAWN entry says so.
- **`compile_module` names the just-dna releases it compiled with** ([#12](https://github.com/dna-seq/just-module-creator/issues/12)): a new `built_with` field gives the plugin's own version and the format, compiler and enricher releases the server runs, read when it started. `toolchain` (the manifest's `compilation.toolchain`) names only polars and python, so a consumer whose own environment had moved to a newer just-dna saw nothing saying its artifact was written by the plugin's older one, nor which cached plugin copy served the session.

- **`registry_publish` returns what it just published** ([#10](https://github.com/dna-seq/just-module-creator/issues/10), from a polygon delete and republish): with `published.json` already holding that version and target, it returned the earlier receipt, whose digest named bytes the registry no longer served, beside a note telling the caller to commit it. Now every accepted publish appends its own receipt and returns it; the earlier one stays as history, and the note says which of `canonical_id`, `artifact_digest` and `content_signature` moved.

- **`haplotype_sites_without_ref` gives the fill upstream recommends**: author `ref` at every site of the gene, not only the empty ones, from the reference allele's own row in the defining source (CPIC's `*1`), since the compiler's phase-ambiguity check reads only an authored `ref` (compiler S221, their RM596).

- **`audit_module`'s description names every signal it runs** (F286, the tester): it counted five questions while the audit ran nine, three of them unnamed, `haplotype_sites_without_ref` among them. Each is now named, the count is gone, and a test compares the description with the signals the audit computes.

- **Issue #9's case is committed, and the haplotype dossier says what a site with no `ref` does**: `assets/cyp2c9_null_ref_sites` is the CPIC CYP2C9 half of a module as enricher 0.11.0 left it (ten sites resolved with no base, 1 of 2,850 pairs reachable), and a test holds `haplotype_sites_without_ref` to name each of its ten sites. `module-tables/references/haplotypes.md` and `audit_module`'s description name the signal. Checked against the compiler on two more copies: an authored `ref` reaches `haplotypes.parquet`, and the signal drops that site; a site with no `resolution.csv` row compiles with a null `ref`, as the signal says.

## [0.48.45] — 2026-12-20

- **A haplotype site with no reference base is named, with what it leaves unplaceable** (RM155, issue #9): a haplotype carries `ref` at any site of its gene it does not list, so a site whose `ref` is empty makes every haplotype not listing it unplaceable and every diplotype naming one unreachable. Measured on a CPIC-drafted CYP2C9 copy, 12 of 88 sites had no `ref` and 1 of 2,850 pairs was reachable, while `enrich_module` said `unresolved: []` and the strict compile was green. `audit_module` has a new signal, `haplotype_sites_without_ref`, read from `resolution.csv` and `haplotypes.csv`'s own `ref`: per gene, the sites, the defined haplotypes that do not list them, and the distinct pairs naming one. `enrich_module` carries the same line when its run leaves one. An indel authored at a start the resolution table spells differently can also compile with no `ref` at the compiler's join; that road is not read here and is with upstream. `compile_module`'s `positional_rows_placed` now says placed means a coordinate, not a reference base.

- **The F284 and F171 lines no longer quote a compiler clause that is going away**: `registry_check`'s `blocking` line quoted the strict refusal's "inject a complete Ensembl reference (ensembl_cache=) or compile without strict", which compiler RM584 replaces with a remedy per case. The line now says an Ensembl cache or a compile without strict does not cure the rows it names, whatever `errors` suggests, and `compile_module`'s next step says this tool takes no Ensembl cache. Both read under 0.11's wording and RM584's. The tests anchor on the pinned phrase, not on `ensembl_cache=` in upstream's text (the liaison, 652246274).

## [0.48.44] — 2026-12-19

- **`registry_check` no longer leaves a wrong remedy standing first** (F284): under strict, `errors` carries the compiler's refusal, which tells every unplaced row to inject a complete Ensembl reference or compile without strict. For a row whose cause the registry gave (a genotype on the other strand, alleles the source does not offer, a withheld placement, a rejected reference) neither cures it: no tool here injects a cache, and the registry compiles strict at publish. A `blocking` line right under the errors line now names those rows and points at their `unresolved:` lines; transient rows keep the re-run remedy. Upstream's sentence stays verbatim. `compile_module`'s F171 next step and this line now read the refusal by one anchor, and `SYMPTOMS.md` says the same. Tried on the polygon with the tester's probe (`assets/registry_check_two_remedies`): the line names rs2152382691 and rs429358, and nothing else.

## [0.48.43] — 2026-12-19

- **`registry_check` says why a position did not resolve** (RM154): under strict an author read "N position(s) did not resolve" while the registry had named, per rsID, which remedy applied. The tier that always runs is now read whole, through upstream's typed models: a genotype that fits only on the other strand, alleles the source does not offer, an indel two authorities place differently, no variation in dbSNP and a reference that shows another event each get an `unresolved:` line with the registry's own remedy, beside the unresolved line in `blocking` (or `non_blocking` outside strict), and a new `unresolved_causes` maps each cause to its rsIDs. An indel whose anchor base was not read joins `rerun_rather_than_fix`; `next_step` no longer says "re-run before changing the spec" when a re-run cannot clear the rest. Contested placements, spelling findings, a pseudoautosomal twin folded onto X, a VRS shortfall, merged rsIDs and the format advisory are reported; single-witness placements, unanswered witnesses and unsettled spellings go to `unchecked`. A test holds every field of `EnrichmentReport`, `PlacementSummary`, `SpellingSummary` and `VrsCoverage` to read or left out with a reason.

- **`lookup_variant(allele_ids=true)` names the ClinGen allele ids an rsID stands for** (RM151, F86's residual): `lookup_allele_identity` went from a name to an rsID, and nothing went back. LitVar's node for the rsID lists them, one per ALT it knows (HFE rs146519482 two, rs1800562 one), through upstream's `LitvarClient` on NCBI's keyless budget, shared with E-utilities when that runs without a key. `clingen_alleles` keeps four outcomes apart: listed, a node listing none, no node, and unchecked (offline, a coordinate key, LitVar unreachable or retired). LitVar does not say which ALT each id is, and the coverage check accepts a recorded id found in this same list, so the answer carries a refusal rather than a value to write. The node's position-level clinical labels are not passed on.

## [0.48.42] — 2026-12-19

- **A memory-busy registry says it is busy, and when to retry**: registry 0.38.5 answers `/validate`, `/check`, `/derived` and `/drafts` with `503 spec_memory_busy` and a `Retry-After` when it has no room for another spec. `registry_validate`, `registry_check`, `remote_derive` and `remote_draft` now say the instance is busy, that the refusal spent no token, and to re-run after the wait it named. `remote_derive` had read any 503 as a missing lane snapshot.

- **Stopping `enrich_expression_effects` stops its Atlas query** (RM153, F259 point 4): a stopped task kept its query running and its memory climbing (5.3 to 8.9 GB in 95 s, ended by SIGKILL). The pass now runs on a gate that refuses the next page once the task is cancelled, in the interval and the rows form, and writes nothing; a page already asked finishes first. The description no longer says a stop does not stop the query. Built on upstream's public `connect(gate=...)`, which compiler S210 confirmed as the way to stop one.

- **`write_provenance_quote` puts a located passage into `studies.csv`, checked and logged** (RM149, F45): the quote was a hand edit, so nothing checked it before it landed and its log line was typed. The tool fetches the paper, refuses a passage that is not verbatim there (upstream's `quote_matches`, the test `quotes_found` runs) or that is the title or a piece of it, writes the cell and `curator` on the one row the variant and PMID name, captures `studies.csv` first, and logs the move. Several rows for one variant and PMID need `all_matching=true`; `quote=null` clears a cell offline. `find-evidence` teaches it instead of a hand edit.

- **`enrich_module` names the `resolution.csv` rows a run dropped** (F268, our half): an ordinary run removes the recorded row of a variant no table names, a `source=manual` placement included, and the result said nothing while its `note` said stale rows persist. A new `resolution_rows_dropped` lists each as `key (status, source=…)` (null when not counted), a manual row is printed whole in `warnings` so it can be put back, and the `note`, the `--rederive` mapping in `cli_map` and `module-enrich` say what runs. Upstream keeping manual rows is format S212 → RM569, unreleased.

- **`list_supplementary` reaches a publisher's own files when the PMC copy is an author manuscript**: the article's XML listed the NIH deposit's files (`NIHMS…`) with no URL, and the ladder stopped there while Springer served the paper's own. When no listed file is served and the publisher has a pattern, the pattern is asked too. The deposit's names move to `notes`, since nothing pairs them with the publisher's files. A deposit name is no longer addressed on the publisher's host. Tried on 10.1038/s41588-018-0183-z (PMC6128408): two NIHMS files before, Springer's MOESM1 and MOESM2 now.

## [0.48.41] — 2026-12-19

- **The start-up repair sees a cut `RECORD`, and gives the all-clear only when it is true** (F283): a package whose file list was emptied, cut mid-row or cut before the row naming itself was taken for complete, so a file missing from it went unseen. Such a package is now reinstalled. A list cut exactly between two later rows still passes. "The environment is complete" no longer follows "still incomplete after a reinstall". None of the 2704 real `RECORD`s in 33 environments here reads as cut.

- **`check_pgx` says what it compared and what it did not** (F280, F281, F282, our halves): an allele PharmVar names without a function came back as a conflict on every run, and is now in a new `unassigned` list; authored functions no source was found for are counted in `next_step`, where "none differs" passed over them; and the same difference on both legs counts as one. The description no longer calls PharmVar and CPIC two authorities that disagree: PharmVar displays CPIC's function, so its agreement with a CPIC draft confirms names only. `compared` and `verification.json` still count as upstream counts.

## [0.48.40] — 2026-12-16

- **`draft_from_cpic` says what `drugs` does** (F279): recommendations are drafted only for the drugs named, and no text said so, so a drug-response module drafted as taught held phenotypes and no drug. A run without `drugs` now says it drafted no recommendation, `population` without `drugs` is refused instead of ignored, and the description and `module-draft` no longer promise every clinical context or an error on a typo (it is a warning).

- **`registry_lane_lookup` no longer reads a null `licence` as "none is stated"** (F277, our half): the registry passes on the terms that refuse a use, which are null for MITOMAP's CC BY and for public-domain ClinVar alike. The field and the description say so, attribution included. The value itself is the registry's to correct.

- **`read_supplementary` keeps a superscript apart, and "ESM Table" counts as a title** (F275, F276): a footnote mark was joined to the gene beside it, so INS came back as `INSb` and KCNQ1 as `KCNQ1b`; they read `INS^b` and `10^-7` now, in files Excel saved (text stored inline still joins). `describe_supplementary` finds "ESM Table n" titles, and says so when no known label was found. Checked on the tester's workbook: all ten titles, every marked gene.

- **`paper_citations` says how many works cite a paper** (F270): it gave the length of its own list, so a paper cited 21 times and one cited 3,972 times both read 20. `truncated` says the list was cut, `total` gives the whole count (a second request, null when rate-limited), a `limit` over 1000 is refused before asking, and a list the publisher withholds is no longer "0 references". Its description no longer calls it a corpus-sized traversal.

- **The README says what an update does to the Codex approval** (F266): each change of this repository replaces the installed plugin, which cancels the `/hooks` approval in silence, and nothing is recorded until it is given again. The hook's own description says so too.

- **Five smaller wrong statements** (F267, F269, F271, F272, F273): a moved `resolution.csv` names a leftover local row among its causes; `registry_profile` and `module-publish` say a card shows the account handle, never `display_name`, and a blank name clears it; `literature_search` says `pmids` asks PubMed alone; `compare_modules` no longer files a `genome_build` edit under what no hash records; `registry_stats` names both filters when both were applied.

- **`list_supplementary` finds the files it called unpublished** (F274): it answered `none_published`, the verdict taught as the trustworthy one, for papers whose files sit on the host it asked. Springer's file names drop the leading zeros of the journal number as well as the article's, so every journal numbered from `0` missed (Human Genetics, Diabetologia); a DOI ending in a letter (`…-0183-z`) did not parse at all; a call with only a DOI never looked up the PMCID, so one paper had two answers; and an unreachable host counted as an absent file. All fixed and rerun live on the tester's papers. `none_published` is now said only when the article's own text was read and lists none, or PLOS's numbered endpoint has none: guessed names that miss are `not_determinable`, with the name that was tried. A DOI-only call costs two more PubMed requests.

- **A first install cut short no longer stays broken** (F265): a host stops its server when a session ends, and Claude Code gives a start 30 s, both shorter than a cold install. uv marks a package installed before its files have arrived, so every later start found nothing to do and the server died at import (`No module named '_duckdb'`) or failed in `compile_module` (`name 'PyDataFrame' is not defined`); Reconnect and the README's `uv sync` warm-up both left it so. Both manifests and `.mcp.json` now start `launch.py`, a standard-library launcher: uv runs detached from the host, so an install or a repair the host gave up on finishes anyway (measured: stopped at 10 s and at 2 s, complete afterwards); after uv's sync every package's files are checked against its `RECORD` by size, and a package that comes up short is reinstalled; bytecode is compiled there too, once per set of installed packages, not at the server's first import; an environment still without `pyvenv.cfg` after a sync is rebuilt (judged before one, it deleted another start's install in progress, 3 of 3 aimed runs). `launch.py prepare` is the README's warm-up now. A warm start takes as long as before (4.9-6.7 s against 5.3-7.0 s, alternated on a loaded machine). uv's half is upstream's (astral-sh/uv#21968). A new test cuts a real install short and compiles `assets/fto_bmi` through the Codex manifest's command; with the old command it fails at import. On Claude Code itself a cut-short install finished alone and a later session compiled a module; on a machine this loaded (about 100) a cold start can still miss the 30 s, since the server's own libraries take 24 s to load there.

- **`registry_check` reports every pass you asked it for** (RM152, F44): of the five optional passes our result read only `identifiers`, so `literature`, `frequencies`, `acmg` and `pgx` could cost minutes and say nothing. On a module whose 69 quotes are all their papers' titles it answered `verdict: true` with three empty lists, while the registry's own answer named the three papers. Findings now reach `non_blocking` and gaps `unchecked`, each line opening with its pass, and a new `passes` field says whether each one ran, ran in part, was not requested, or could not run. None of it moves the verdict. `registry_check` and `registry_validate` also say, from your local `studies.csv`, when one passage sits on every row quoting a paper. `enrich_literature_pass` counts papers, not rows, in its title warning.

- **`compare_to_published` reads this side's fact signatures from a compile** (RM150): it rebuilt them from the files, and answered `unknown` for literature a table other than `studies.csv` cites. It now compiles the spec once, best-effort, into a scratch folder outside it, reads the manifest and removes the folder: usually under a second, 10.8 s on the slowest of 43 local specs. A spec that does not compile yet keeps the old rebuild, with the refusal quoted in `unknown`. `signature_source` is now `compiled`, `replayed` or `unavailable` there, and the compiler and library versions show this side's too. A test holds the rebuild and the compile to the same signatures on three references. Run live on the polygon against five published modules.

- **`compare_to_published` stops calling a sidecar the registry made "removed"** (F261): a spec published without a local enrich was told its `licensing.csv` and `resolution.csv` had been removed or emptied since, and that nine check records "differ" when this side held none. The first now names both causes, and records on one side only are counted apart from ones that moved. Tried live on the polygon with the tester's spec.

- **`module-refresh` names the sidecars a re-run takes rows out of** (F263): the guide that owns re-runs said every derived sidecar merges and nothing recorded is replaced, so an author sent there by the router could type a row and lose it. It now lists three exceptions and where a correction goes instead: the concordance pair, rewritten whole by `enrich_module`; the Open Targets tables (`locus_to_gene.csv`, `colocalisations.csv`, `consequences.csv`), whose pass replaces every row of a variant it got an answer for; and `ld_pairs.csv`, which drops a pair no study names. `DOMAIN.md`, `module-enrich` and `refresh_sidecar`'s description agree. A test holds the guide to all six, and any skill stating the rule for every sidecar to naming the pair.

- **The interval dry run of `enrich_expression_effects` hears `min_score`** (F264): with `min_score` set it still advised setting it. It now says `max_rows` is tested on the rows that score leaves, a number only the query can give, and that narrowing the interval is the sure way under the cap.

- **`describe_table` gives one answer about a check that never opens the table** (F262): the top-level `redundancy_bearing` said ClinVar's check does not read `heteroplasmy.csv`, while the `clin_sig` entry in `columns[]`, the one read while filling the cell, named that check as if it ran. Both now come from one function, across the thirteen table and column pairs affected (`clin_sig`, `doi`, `evidence_level`). Five dossiers are corrected with it: `heteroplasmy.md`, `repeat_alleles.md` and `activity_phenotype.md` taught the bare reason, `copynumbers.md` and `diplotypes.md` quoted a `lint_rows` line that has since been scoped, and their hand-kept column counts are gone.

## [0.48.39] — 2026-12-15

- **An interval dry run of `enrich_expression_effects` asks the Atlas nothing** (F259): `dry_run=true` with a `gene` ran the whole query, about 47 minutes for a gene, and skipped only the write, then reported no cost. It now runs upstream's pass up to the query, through its public `client` argument, and returns `interval`, `estimated_snvs` and `estimated_minutes`, saying when that is over `max_rows`, which upstream tests only after the query. `chrom`, `start` and `end` are given together or refused: without `end` the query silently widened to the whole gene. The description says that stopping the task does not stop a query already sent; that half needs a hook upstream.

- **An indel no longer reads as a gene nobody asked about** (F260): `row_status` gains `allele_not_scored`, the row's own gene at that position for other alleles only. HFE's two deletions read `gene_not_at_locus`, whose advice was to run the call that had just run.

- **The dossiers name the schema call that answers** (F256): `overrides.md` and `locus_to_gene.md` taught `describe_spec_file("overrides.csv")`, which takes no argument and always failed; they name `describe_table("overrides.csv")`. `module_spec.md` said no tool describes that file; it, `module-start` and `logs.md` now name `describe_spec_file()`, and `gene_metrics.md` and `resolution.md` name `describe_machine_table` instead of `authoring_reference`, whose answer is past a host's result limit. A test refuses an argument to `describe_spec_file` in any skill.

- **`registry_publish` lets a review pass through** (F257): its duplicate pre-flight stopped on any version holding the same rows, the module's own earlier one included, so appending an `authorship` entry and publishing the next version, which `module-revise` teaches and the registry allows, was refused on both instances. The pre-flight now names the module, and refuses only on production for rows held by another module; on the polygon, whose gate counts the publishing account's versions alone, the server decides and a hit is a note. `registry_validate` and `registry_check` list this module's own version under `non_blocking` and the refusing ones in a new `published_elsewhere`, so `blocking` no longer contradicts `module_level_clear`. `registry_is_published` takes `namespace` and `name`, and **`free_to_publish` is now null** where the lookup cannot say (a hit with no module named, or one on the polygon). `module-publish` taught that a pass which only improves declarations cannot ship as a version; it can, under the same name. Tested on the installed client's own filter; no live publish was made.

- **The `create-module` router names the sidecars a re-run rewrites whole** (F255): its re-run row still said every sidecar merges after F253's fix had named the exception, so it routed an author to expect a typed row in `clin_sig_concordance.csv` or `clin_sig_authority_calls.csv` to survive a plain re-run.

- **`verify_artifact` names every bad file of a part, not the first** (F254): upstream's check stops at the first mismatch within a part as well, so after F250's per-part pass three tampered sidecars still named one, and a tampered `variants.csv` hid a deleted `studies.csv`, while `checked` said the whole part was hashed. A part that fails is now hashed again one file at a time, each through upstream's `verify_manifest` on a copy of the manifest listing that file alone. Each of those calls re-hashes the parquet set too, a cost paid only on a failure.

- **`lint_rows` stops echoing rows that read exactly as you sent them** (F66): `normalized_csv` came back whole on every call, doubling the response on a large table. It is now null when the loader's rows hold exactly the caller's cells, row lengths included, so needless quoting alone no longer returns it, while a repair upstream does not report (a short row padded) or any alteration still returns the whole text. Measured on the 106 CSVs under `assets/` with no alteration: 102 echoed byte for byte, 4 differed by quoting only, none by a cell.

- **`lookup_variant` says what a position key returns, and what `checked` lists** (F179's residuals): `checked` was described as the tiers consulted, while upstream fills it with the lanes that answered the coordinate question, so an rsID key returning ClinVar's calls lists only `ensembl`, and `clinvar` on a position key means ClinVar placed the position; whether `clin_sig` was asked is a finding (RM490). `rsid_candidates` was "alternate rsIDs", while on a position key it is the whole answer, `loci` and `rsid` staying empty by upstream's design (RM125). Descriptions only. Upstream declined a per-question `checked`; re-run on enricher 0.11 offline, an rsID ClinVar holds nothing on (rs9939609) gets "ClinVar holds no record at 16:53786615 T>A", so nothing is owed.

- **`published.json` records the module's owner** (F22): the receipt read `owner` from the manifest's `identity`, a model with no such field, so every receipt since 0.5 said `owner: null`. It now takes `ModuleManifest.owner`, the namespace's owner as the server stamps it (an org's, for an org namespace); an answer naming none costs one `get_module` read, and a failed read leaves the owner null with a sentence saying why, never failing the publish. Not run live: no publish was made for it; the polygon's card for `test-sheep/test_longevitymap` was read to confirm the field.

## [0.48.38] — 2026-12-15

- **`already_present` stops being described as rows you already had** (F252): upstream counts there a draft's own repeated keys too, dropped without comparing cells, and answered (S207) that the repeats differ: CIViC VHL into an empty spec gave 218, every one another evidence item on a variant already drafted. The drafter's and `remote_draft`'s field descriptions now say both cases, and `module-draft` (with `module-refresh` and `module-revise` pointing to it) says a repeat is not inert and to read the dropped items at the source when they bear on the conclusion.

- **`enrich_module` refuses a `<<REPLACE>>` in `module_spec.yaml` too, and numbers a stub as `validate_module` does** (F251): F241's scan read the authored tables only, so the HFE reference with `module.title: '<<REPLACE>>'` (the stub `scaffold_module` writes) enriched green and rewrote five files while `validate_module` refused it; and the refusal named a `studies.csv` stub `studies.csv:19:pmid`, a row count that matched neither validate's line 20 nor `lint_rows`. The spec is now read through upstream's `reject_template_placeholders`, whose sentence names each key, and a cell reads `studies.csv line 20: pmid`. The refusal points at `validate_module`, which numbers the same way, instead of `lint_rows`.

- **`verify_artifact`'s `checked` lists only what was hashed** (F250): upstream's `verify_manifest` stops at the first mismatch and hashes the parquet first, while `checked` was read off the directory before the call, so a copy with the parquet and the README both edited named the parquet and listed the README, inputs and sidecars as re-hashed. On a failure the tool now checks the artifact alone: if it fails, every other part moves to `not_checked` as not reached; if it holds, each part is hashed on its own, so every bad file is named, not only the first.

- **`describe_machine_table` stops telling an author to mark a hand row in the concordance pair** (F253): one refusal served every sidecar, saying the passes merge, a typed value survives and `source` marks it, while `clin_sig_concordance.csv` and `clin_sig_authority_calls.csv` have no `source` column (strict validate refuses one) and every `enrich_module` rewrites them whole, so an `authority=manual` row or an edited call was erased. Those two now get a refusal of their own pointing to `overrides.csv`, named by a new `refresh.REWRITTEN_WHOLE` that a test holds against upstream's writer. `enrich_module`'s note, `refresh_sidecar`'s description, `DOMAIN.md` and the enrich guide stop saying every sidecar merges. Upstream's half (`authority` documents `manual`) is compiler S208.

- **`enrich_literature_pass` reports `quotes_checked`** (F111): upstream's RM256 added the denominator `quotes_found` is read against, on the pass result and the manifest, and our report dropped it, so a pass where only abstracts could be read showed `quotes_found: 0` beside the authored count with nothing saying how many were settled. The report carries it now, and `module-publish`'s read-back step and the quoting guide read `quotes_found` against it instead of inferring from `abstract_only_count`.

- **`lookup_allele_identity` names the rsID the registry links to an allele** (F86, the tester's 2026-12-15 corroboration): a registered answer listed `dbSNP` among `external_records` and dropped its identifier, so a variant known only by name (BRCA1 `NM_007294.4:c.68_69del`, CA003783) stopped at the CAID. New `rsids` reads the registry's dbSNP record (`rs80357914` there), so the next call is `lookup_variant(rsid=...)`; an entry with no integer `rs` is skipped, not parsed from its URL. Tried live on CA003783. LitVar2's reverse join (rsID → CAID) stays unwrapped.

## [0.48.37] — 2026-12-15

- **`remote_draft` no longer teaches an upload a local call avoids** (F238): its description said four of its sources had no local drafter, and `module-101` said the plugin had three, while every source has had a `draft_from_*` tool since 0.34.0. The description now names each local drafter and says the route is for a source whose lane this machine lacks.

- **`lookup_old_assembly` no longer reads an unknown contig as a confident absence** (F248): the GRCh37 service refuses a contig it lacks or a position past a contig's end, upstream reads that as nothing there, and our next step then offered a strand flip, so hg19's `chrM:3243` A>G (m.3243A>G, rs199474657 at `MT`) read as "records nothing". Every `none` now says to check the place first, and `chrM`/`M` says hg19's chrM is NC_001807, not GRCh37's `MT` (the rCRS), and to ask at `MT` by the `m.` number. Upstream's half is format S204.

- **`search_trait_terms` stops calling an obsolete term's successor current, or a missing one a dead end** (F243, F249): `next_step` said `replaced_by` "names its current successor" while nothing asks the successor's state, and `replacement_checked: obsolete` beside it read as the successor's state. It now names a successor known current only when the same answer lists it under `current`, and `replacement_checked` says it is the obsolete term's own state. An empty `replaced_by` is no longer described as "the record names none": upstream reads replaced-by only, and four of ten such MONDO records on "diabetes" list a term to consider (MONDO_0001445 → HP_0000011), so the next step counts them and sends the author to the record. Upstream's half is format S203.

- **`toolbox`'s description stops listing groups by hand** (F242): it named nine of thirteen groups and a layered size of 40,800 tokens that neither listing has (about 27,000 measured). It now leaves the roster and each group's cost to the call, naming only `publish`, which needs a token.

- **`registry_caches` says what a lane's `remote_reason` is about** (F240): it called the sentence "why the instance lacks it", while upstream's `route_reason` says why nobody can pull or build the lane, so five lanes the polygon holds carried one and read as missing. Each row now carries `remote_route` (`pullable`, `buildable`, `none`), the subject of that sentence, and the description says it is about acquiring the lane. The docstring no longer counts the lanes.

- **The registry-stamped-key refusal's `--strip-identity` is translated** (F247): upstream's refusal of an authored `namespace`, `owner` or `canonical_id` offers the compiler CLI's `--strip-identity`, which no tool here takes, and `on_this_surface` said nothing of it. It now says the flag is the publishing consumer's step and to delete the keys from `module_spec.yaml`, naming them from upstream's set.

- **`enrich_module` refuses a `<<REPLACE>>` in any authored table, as it says** (F241): upstream stops only on one in `variants.csv`, so a stub in `studies.csv` or `allele_function.csv` enriched green and wrote sidecars over the half-filled spec, while this tool and `get_template` promised a refusal. The tool now scans every authored table first and refuses, naming each cell as `table:row:column`, before anything is written.

- **`module_signature` names what it hashes and what it leaves out** (F246): its note said it covered "the authored content", while a licence, title or `weighting:` edit leaves it unmoved. New `covers` lists the tables the signature reads (upstream's `spec_tables`) and `outside` the spec files present that it does not, and the description and note say so.

- **`remote_draft` reads the registry's counts and keeps its warnings** (F239): it read `added` at the top level of the archive's `draft-report.json`, where the registry writes the counts per table under `tables[]`, so every draft answered `added: 0` (a VHL draft that installed 429 rows among them), and the report's `warnings`, `lanes_read` and `skipped` were dropped, with them the sentence saying 138 CIViC rows were left unplaced. The counts are now summed from `tables[]` and shown per table, null when a report carries none; `warnings`, `lanes_read` and `skipped` pass through, and `next_step` says to read the warnings.

- **`verify_artifact` re-hashes everything the manifest records, and says what it could not** (F244, F245): it passed only `require_marketplace` and `public_key` to upstream's `verify_manifest`, so only the parquet files were re-hashed, and a download with a rewritten `variants.csv`, README, `resolution.csv` or log, or with its inputs deleted, answered `verified: true`. Every optional check is now on: authored inputs (when any is on disk; a local compile's `out/` holds none and says so), readme, logo, provenance, derived sidecars and logs. New `checked` and `not_checked` say what was hashed and what the manifest records that was absent, and `not_checked` names the manifest identity, which no hash covers. `signature_checked` is now true only when a signature was compared with the key; a key on an unsigned manifest, or a hash failure before that step, answers false, and `public_key=""` means no key.

- **`compare_to_published` no longer says "Nothing to chase" beside moved facts** (F236): `next_step` read only `content`, so a published version whose fact signatures moved under unchanged authored rows, the case the tool exists to surface, ended "Nothing to chase". It now names each moved fact and each differing check record, points at each fact's `reading`, and names the download-and-compare pair whenever a fact moved.

- **A stale local `verification.json` no longer hides the other side's check records** (F237): when one side's records describe other bytes, `checks[]` was empty, which read as "the published version carries no checks". The usable side's records are now listed with their counts, each `unknown`, in `compare_to_published` and `compare_modules` alike.

- **`prune_rows` says how many variants a trim's orphaned studies cite** (F235): `orphaned_study_keys` stopped at 50 with no count, so on the BRCA1/2 draft its 50 chromosome-13 keys read as the whole of 4,457. `orphaned_study_keys_distinct` and `orphaned_study_keys_truncated` now sit beside it, as `dropped_distinct` and `dropped_keys_truncated` sit beside `dropped_keys`, and `next_step` names the count.

## [0.48.36] — 2026-12-15

- **`check_literature_coverage` lists the loci it never asked** (F234): upstream's pass asks by rsID only, so a locus authored by coordinate was in no count, and on the HFE reference example (11 loci, 6:26091590 by coordinate) the answer read "10 of 10 loci were answered", leaving `total_loci - answered` at 0 while one locus was never established. A new `not_asked` lists each such coordinate with the tables naming it and any rsID `resolution.csv` holds there (rs773443949 for HFE), and leaves out one whose resolved rsID another row names, since the pass asked that rsID; `next_step` says "of the N rsIDs asked", names them, and names a table present but unreadable (a draft's `<<REPLACE>>` cells), whose loci are counted nowhere. The `verification.json` record's `subjects` still leaves them out; a count of loci not asked is upstream's to add.

- **`describe_supplementary` finds a workbook's own titles, whatever it calls its tables** (F233): it matched the phrase "Supplementary Table" anywhere in the raw shared-strings XML, so Bell 2021's 18 "SUPPLEMENTARY DATA *n*:" titles came back as nothing but two footnote tails ("Supplementary Table 2)"), Kunkle 2019's titles were cut at rich-text runs with `&gt;` left escaped, and 10 sorted before 2. A title is now a whole cell string that opens with a supplementary label and its number (Table, Data, Dataset, File; "Additional file"; "Table S1"), its runs joined and entities decoded, sorted by number. Inline strings in each sheet's top 200 rows are read too: a workbook written by openpyxl (pandas' default xlsx writer) keeps none in the shared-strings part, so it returned no titles at all. Sheet names come back with their entities decoded (`1kgen <0.01`, not `1kgen &lt;0.01`). On Bell's workbook it returns the 18 titles; on every workbook in this machine's supplementary cache it answered within 8 s, the 86 MB one in under a second.

## [0.48.35] — 2026-12-15

- **`prune_rows` takes a panel that mixes rsIDs and positions, and says what a trim orphans** (F231, F232): a ClinVar draft writes indels and multi-allelic sites by coordinate with no rsID, and one `key_column` could name only one shape, so a mixed panel could not be applied and the three BRCA founder variants kept ten rows by `start`. A keep value now names a row by its variant identity (an rsID, `chrom:start:ref:alts` as `validate_module` prints it, `chrom:start:ref`, or `variant_key`); a value reaching several alleles is refused with them listed. A trim of a locus table counts the `studies.csv` rows it leaves citing nothing and points to the same list run on `studies.csv`, where an allele key matches its position and a study naming no variant is kept. A dry run now answers the real run's refusal, and `dropped_distinct` / `dropped_keys_truncated` say what the first 50 keys leave out. `key_column` stays for a table that carries no variant.

- **`compare_to_published` no longer calls an author's correction a source changing its answer, and reads every fact signature and check record** (F230): it hashed each derived file as it sits on disk, while a compile hashes it after `overrides.csv` (and literature over the cited rows only), so a module with one correction read `gwas_effects.csv: moved` against its own published manifest. Each signature is now recomputed over the compile's view, `unknown` with the reason where that view is not rebuilt here; all fifteen of the manifest's fact signatures are compared, each that an author can move too says so in `reading`, and a new `checks[]` sets the published check records beside this spec's. Checked against manifests our own compile wrote for every spec in `assets/` that compiles; six of the fifteen tables appear in none of them. Called live on the polygon, it named a real move: a rehearsal published over a newer ClinVar release than its local spec.

## [0.48.34] — 2026-12-15

- **`check_clinpgx` and `check_pgx` say when a count includes the drafter's copies** (F228, our half): after one edited cell on a drafted module, the leg runs over every row and the unmoved rows agree with the release they were copied from, while nothing records how many there are. `next_step` now says so; the per-row count is upstream's to add.

- **`todo` no longer lists another directory's records, and shows the other key's** (F229): a stored relative `module` was read against the reader's working directory, so a session in one benchmark run listed a sibling run's pending items as its own; it now matches only as written. A `namespace/name` and the spec directory stay two keys, and a new `same_name_elsewhere` list shows open records filed under another key of the same module name, so an empty answer no longer reads as nothing pending.

- **`compare_modules` reads every derived table and compares check records** (F224): it read seven derived sidecars of the fourteen upstream names and no `verification.json`, with `unknown: []`. The other seven (the two `clin_sig_*` tables, `colocalisations`, `consequences`, `expression_effects`, `ld_pairs`, `locus_to_gene`) are now compared on their fact signatures, a derived table nothing reads is named in `unknown[]`, and a new `checks[]` section sets each check record's subjects, findings and skip reason side by side, so a check that compared ten rows on one side and none on the other reads `moved`.

- **A check that compared nothing for want of a re-derive names the route** (F223): after an authored edit or a `reverse_module`, `enrich_module` writes `placement_agreement` back under its own name over 0 subjects, because upstream compares recorded `resolution.csv` rows only under `--rederive`. `enrich_module` now warns when a check it recorded was skipped that way, `audit_module`'s `checks_that_never_ran` and every upstream line naming `--rederive` say that here it is `refresh_sidecar(sidecar='resolution.csv')`, and `reverse_module`'s `next`, `verification.md` and `module-refresh` say so.

- **`registry_search` shows a module's subtitle** (F226): each card now carries `short_description`, so a subtitle set with `registry_set_subtitle` reads back from a search as well as from `registry_get_module`.

- **`registry_yank` no longer promises a previous version** (F225): yanking a module's only version said new installs "land on the previous good version" when there was none. The message now says new installs get the newest version not yanked, and that a module's only version yanked leaves `latest` with no published version.

- **`review_logs` withholds a credential's value and knows the current key shapes** (F227): a flag reprinted a short credential line whole, and the `sk-` pattern missed Anthropic's and OpenAI's hyphenated keys. Every matched value is now replaced by `‹withheld›` before the line is shown; GitHub, Hugging Face, AWS key-id and zuliprc `key=` shapes are recognised too.

- **`enrich_module(answer_store=false)` asks every source live** (F222): `answer_usage` described a "store off" line that nothing on our surface could reach. The argument is `enrich --no-answer-store` (an answer run with no store); `.env.template`, `module-enrich` and the CLI flag map name `JUST_DNA_ANSWER_STORE` set empty for every tool.

- **`module-symptom` finds the genotype-swap warning from `lint_rows` too** (F221): the `conclusion_names_other_genotype` entry quoted only the compile's wording, so the uncoded lint form (one warning per row per register) did not lead to it. The template-stub, ragged-row and PAR-twin entries now quote their `lint_rows` wording as well.

## [0.48.33] — 2026-12-13

- **just-dna 0.11 adopted** (format, compiler and enricher `>=0.11.0,<0.12`, registry client `>=0.38.0`): both registry instances serve format 0.11 since 2026-12-13, so a 0.10 plugin's `registry_check`, validate, publish and download answered `HTTP 409: just-dna-format contract mismatch` ([#8](https://github.com/dna-seq/just-module-creator/issues/8)). `answer_usage` documents the `Live lookups (answer store off)` line that replaces the store's when it is off. The cache plan carries the new `unreadable` lane state with its reason, names it in the note, and gives it no route and no offer, as `prepare_lane` answers a failed inspection. `dbsnp-history` is in `CLI.md`, its `publish` abstained as the publisher's. The skills teach the `withdrawn` remedy (drop the rsID, keep the coordinates; an offline enrich now emits it from dbSNP's unsupported list), the `overrides.csv` overlay for an ambiguous rsID, `rsid_ambiguous_one_variant`, and `conclusion_names_other_genotype` firing once per register.
- **`enrich_module` names an rsID dbSNP withdrew** (F190): from 0.11 an offline run records `rsid_status=withdrawn` from the dbSNP history lane, which validate and compile then refuse in both modes; the answer said `success` with no warning. It now names each such rsID, its placement and the remedy. `stale_rsids` says it holds the identifier check's verdicts only.
- **The README tells a Codex user how to bring skill descriptions back**: from Codex 0.176 the model sees each skill's name and not its description (`features.omit_skill_descriptions`, on by default), so our commands' trigger phrases never reach it. The README names the setting; a plugin cannot ship it (the liaison's hosts ledger, 0.177.3).
- **`sequence_uri` takes a seqrepo service** (`enrich_module`, `draft_from_cpic`, `draft_from_civic`): `seqrepo+https://…` names a seqrepo REST service read in place of the default remote one, online only; the registry serves GRCh38 at `/api/v1/seqrepo` from 0.37.0 on both instances. The tool asks the service for chromosome 1 before the run, so a URL that does not answer refuses instead of reading no bases, and offline refuses. Before, every URI but a FASTA's was refused.

## [0.48.32] — 2026-12-12

- **`todo` finds a module's records however its directory is spelled** (F219): a trailing slash or a relative path listed nothing for a spec directory with open records, which a resuming agent reads as nothing pending.
- **A large draft's answer stays readable** (F217): a whole-gene `draft_from_clinvar` of BRCA1/2 carried 6,579 per-row genotype lines (560 KB), so the host saved it to a file and `tables` and `next_step` came after half a megabyte. A per-row list longer than fifty lines is now aggregated by reason under its count, one example and a count per reason.
- **`enrich_facts` says when a run added nothing** (F216): `rows_written` was the merged table's length, so a re-run that changed nothing reported 156 rows written. `rows_before` sits beside it, and a warning names the passes that added no row.
- **`audit_module` keeps an unrecorded enricher release beside a known change** (F208): a table with a known change dropped the release upstream has no record for, and without `enriched_with` that release was called the table's last change.
- **`registry_upgrade_status` says what each state asks of you** (F209): it answered "21 current version(s) match ..., 21 not current" and explained `held` and `behind` to modules that were all `would_upgrade`. The message now tallies by state and explains the states present; `would_upgrade` asks nothing of the author yet.
- **`check_acmg` says when nothing was stated, and names the blank cells to decide** (F210): with every `acmg_sf` blank it answered "Every stated acmg_sf agrees with the list". It now counts `stated`, says nothing was compared when that is zero, and puts a listed gene's blank cell in `next_step` as the author's call.
- **`reverse_module` says the attestation it cannot carry** (F212): reversing a closed, checked module answered "Spec written" and pointed at a signature comparison that passes, while the reversed spec had lost its closure and check records. `data.lost` and `data.lost_checks` name them and their producers, and `data.next` says to re-run those before closing again.
- **`study_facts` names the coded `ancestry` column and says how far its join reaches** (F206, F207): it pointed the Catalog's cohort at `population` only, counted the Catalog's `not_found` rows as a study, and told the author to join on pmid without saying the join found nothing. It now reports `not_found_rows`, `studies_csv_pmids` and `joined_pmids`.
- **`refresh_sidecar` on a first fill and on literature.csv** (F202, F203): a first fill no longer lists every row as one "the source added", and literature.csv is no longer warned about as sized by how much has been published; its pass checks the PMIDs your module cites.
- **`refresh_sidecar` says why it asks for `use`** (F201): the refusal said `unstated` silently skipped ClinGen or the GWAS Catalog; neither pass skips. `use` is the declared_use of the licence row the pass writes, and `unstated` is accepted.
- **`draft_from_mitomap` is described as the increment over ClinVar it is** (F211): it called itself the only mtDNA source, and an empty draft said the source might have nothing when every candidate was withheld as ClinVar's. Both now name `draft_from_clinvar`. **`draft_from_clinpgx` no longer says a re-run recovers F508del** (F214): the carrier genotypes are still skipped upstream (S193).
- **`draft_from_pubmind` says what it does, and what a commercial draft costs** (F204, F205): it was described as always skipping; it drafts under any `use`, and PubMind's terms forbid sale. A commercial draft that wrote rows now says compile will refuse them, and the compiler's no-sale refusal maps `--use` to the `use` argument here. A line that read 306 ClinVar positions over 41 PubMind ones as "306 of 41 could be mapped" is gone.
- **`lookup_old_assembly` no longer sends a substitution to a neighbouring base** (F213): a strand-flipped SNV (HFE C282Y asked as C>T) was told, as for an indel, to ask one base right, where another variant answers. `next_step` now reads the alleles: a substitution is asked again at the same position on the other strand, or without alleles. Upstream's message still reads every miss as an indel (format S192).

## [0.48.31] — 2026-12-11

- **`refresh_sidecar` says when a fill is half a table** (F200): a pass that did not run (STRchive's lane unreadable, a source down) is named in `next_step`, which no longer tells a first fill to commit the file as if it were whole; run it again once the source answers.
- **`enrich_module` counts the clin_sig values ClinVar could not compare** (F198, our half; upstream's is S189 → RM518): `clin_sig_compared` and `clin_sig_no_record` carry upstream's comparison, and a warning names rows with no ClinVar record at their coordinates (a right-shifted indel is one cause), which an empty `clin_sig_conflicts` read as agreement.

## [0.48.30] — 2026-12-10

- **`refresh_sidecar`'s refusal says which tool a CLI step it names is** (F199): upstream's "run `just-dna-enricher enrich` first" now comes with `on_this_surface` naming `enrich_module`, and `next_step` no longer points at a copy that does not exist.
- **`gene_validity.csv` and `clinical_assertions.csv` are filled by `refresh_sidecar`, first time included** (F197): the CLI reference and the table's dossier said no tool did and sent agents to the CLI.
- **`genes_unmatched` is described as what it is** (F196): the asked genes with no row of any origin in `variants.csv`, upstream's definition. A hand-authored row takes a gene off the list, so the tool, the drafting guide and SYMPTOMS no longer say the list names every gene that yielded no ClinVar row.
- **`lookup_variant` on the registry route keeps the registry's findings as they were said** (F194): each arrived as `info` with a dict's text, a PubMind warning among them. A coordinate lookup the registry answered is no longer taken for a miss (F193, introduced and fixed before release), and the route's reason no longer says the registry answered what it could not (F195).
- **`lookup_variant` on the registry route asks live when the registry's snapshots place nothing** (F192): the registry's batch is its free offline pass, so an rsID its snapshots lack came back `loci: []` labelled as the registry's answer. It now falls back to the live service and the route says `local_online_after_registry_miss`; on a hit, `route.why` says rsID currency was not asked there.

## [0.48.29] — 2026-12-08

- **Online, the unread-contigs warning says a `sequence_uri` FASTA replaced the remote reference** (F188): on a networked run upstream reads the FASTA in place of the remote reference, so a row on a contig it does not bind gets no bases at all and a draft withholds the indels it cannot anchor. The line said such a row was treated as if no FASTA were given, true offline only; it now says which, and to pass online only a FASTA that binds all of GRCh38. The fallback itself is upstream's (format S183).
- **A draft that wrote nothing says so** (F189): `next_step` no longer asks to curate stubbed cells that do not exist, and `draft_from_civic` warns when none of the genes asked had a row, naming the snapshot as germline-only (CIViC curates most genes somatically, EGFR among them).
- **Weekly dependency bump** (2026-12-08): 16 packages, fastmcp 4.2.7; the registry client stays at 0.36.0, what both instances serve.

## [0.48.28] — 2026-12-07

- **`enrich_module` says what the reference-allele check did, from upstream's own record** (F186): `ref_checked` counts the rows compared and `ref_not_checked` says why the check did not run, with the reads that failed. Offline with a host FASTA the check runs, and the answer no longer says it did not; a FASTA left unread no longer reads as a clean pass. Upstream's VRS shortfall line (how many alleles carry no id, and why) reaches the answer beside `vrs_minted`.
- **`enrich_module`, `draft_from_cpic` and `draft_from_civic` name the contigs a `sequence_uri` FASTA does not supply** (F186): one warning, grouped by reason (bases that differ from GRCh38's, or not in the file). Ensembl's primary assembly is such a file on several contigs; its rows were treated as if no FASTA were given, with nothing said.
- **`audit_module`'s derivation signal names the licence table as the file on disk** (F187): `licensing.csv` where that is the spelling, never upstream's canonical `sources.csv`.
- **`different_events` calls a Y pseudoautosomal twin one place on two contigs** (F183), in the compiler's own words, instead of "a different variant"; `SYMPTOMS.md` has the entry.

## [0.48.27] — 2026-12-07

- **just-dna 0.10 adopted** (branch `adopt-0.10`): format, compiler and enricher move to `>=0.10.0,<0.11`, and the registry client to 0.36.0, which both instances serve on format 0.10.0 (read 2026-12-07); its client surface is unchanged.
- **`draft_from_clinvar` writes the run's `panel_provenance:` block into `module_spec.yaml`** (upstream RM265): the genes asked for, the significance drafted, the snapshot's sha256, and the genes that yielded no row. Only that key changes, the write is read back through upstream's reader and logged, and it is withheld, never overwritten, where an authored significance differs; `panel_provenance_status` says which. The skills stop teaching the `panel:` pin, whose one reader moved to the licence row's `dataset` in 0.7.
- **`enrich_module` says which answers came from the host's stored copy** (`answer_usage`): since 0.10 the enricher keeps live answers between runs and asks each source's release first, so per source the answer now counts stored and live subjects, in upstream's wording.
- **`lookup_variant`, `lookup_citation` and `lookup_old_assembly` say the same** (`answer_usage`): each opens one answer run around its upstream call, so a source's release is asked once per call and a stored answer no longer reaches the caller looking live. `lookup_identifier` now passes the server's one client set to HGNC and OLS4 instead of opening a fresh one per call.
- **`enrich_literature_pass` and `refresh_sidecar` say the same** (`answer_usage`): the literature pass asks PubMed in batches, and each batch used to open its own answer run, asking PubMed's release again and dropping its count. Each pass now runs inside one run; a refresh also carries the count a pass returns itself (`enrich` for `resolution.csv`).
- **`audit_module(enriched_with=…)` names the derived tables a later enricher derives differently** (upstream RM399/RM441, `needs_rederive`): given the release the module was last enriched with, each derived table on disk is a decision (with the release and items that changed it), clear, or not computed across a release with no record. No module records which enricher wrote a table, so without the argument the signal is not computed and names each table's newest declared change. `module-refresh` says when to ask.
- **`enrich_module(sequence_uri=…)` reads reference bases from an indexed GRCh38 FASTA on this host** (upstream RM385): an offline run can then left-align indels, on the contigs whose bases match GRCh38; the others are named as not read. An unindexed file or another scheme is refused before the run, and a first use says it is digesting the file. Upstream's `--sequence-uri` now reads in this server's terms.
- **`draft_from_cpic` and `draft_from_civic` take the same `sequence_uri`** (upstream's `draft --sequence-uri` and `draft-panel --source civic --sequence-uri`): offline, the FASTA is the only source of the bases a CPIC DEL, INS or repeat-count allele is spelled with, and of those that anchor a one-sided CIViC indel; without it those rows are withheld with the reason. The three tools share one check, so they accept and refuse the same strings.
- **`provision_caches` no longer calls the IPD-IMGT/HLA download published**: a `pull` route is upstream's `ensure`, which for that per-host lane fetches the curators' own release directly; nothing publishes it.
- **`lookup_variant` by coordinate drops this server's F179 warning**: the enricher 0.10 asks ClinVar at the authored allele (RM490) and says itself, as an `info` finding, why a `clin_sig` came back empty.
- **`refresh_sidecar` re-derives `gene_validity.csv` with both its producers**: since 0.10 STRchive's locus grades are rows of that table, so a refresh that ran ClinGen's pass alone would have read every one as withdrawn. A STRchive outage stops the refresh only when STRchive rows were captured; otherwise it is named in `passes_not_asked`.

- **Development: pytest-xdist joins the dev group.** `nice -n 18 uv run pytest -n 4` ran the suite in 1 min 33 s against 7 min 44 s serially at the same head, both 1169 passed and 1 skipped.

- **The compiler's pseudoautosomal line now reads in this server's terms**: it says *"Re-run the enricher without --keep-par-twin"*, and a finding carrying it now adds that `--keep-par-twin` is `enrich_module`'s `keep_par_twin` argument (the tester's note on F182).

## [0.48.26] — 2026-12-01

- **`enrich_module` says which pseudoautosomal twins it left out, and can keep them** (F182): the enricher records a PAR rsID on X only and reports each Y twin it dropped; the answer threw that report away and said `warnings: []`. It now lists them in `par_twins_dropped`, and `keep_par_twin=true` records both spellings, for a reference whose Y PAR is unmasked. The skills had named a `--keep-par-twin` no tool took; they now name the argument.

- **Dependencies**: the weekly bump of 19 packages, among them fastmcp 4.2.6 and httpx 0.29.0; the registry client stays 0.35.0, what both instances serve.

## [0.48.25] — 2026-11-30

- **`enrich_module` names a row whose rsID and coordinate are two different variants** (F181): it answered a clean success while the `resolution.csv` it wrote marked such a row `different_event` (an HFE rsID on a row authored at MT:3243). The answer now lists them in `different_events`, with where the rsID landed and the coordinate it was judged against.

- **`lookup_variant` by coordinate no longer passes an empty ClinVar answer as a clean one** (F179): the enricher's coordinate key returns no ClinVar call for variants ClinVar calls pathogenic (HFE C282Y, m.3243A>G), while naming the rsID that would answer. When that happens the answer now carries a warning naming the rsID to look up again by. The fix itself is upstream's, filed as format S169.

- **`authenticate`'s refusal no longer sends an agent to a dead end** (F178): on the 2026-07-28 wire it offered "a session-bearing HTTP transport", and a default client over this server's own `http` mode is refused the same way. It now names the env var, a saved account, and over HTTP the request header that carries the token on each call.

## [0.48.24] — 2026-11-29

- **The `gwas_effects.csv` dossier names its second writer**: the Open Targets pass fills `posterior_probability` and `fine_mapping_method` on rows the GWAS pass wrote. The page now says when it leaves them empty, that filling them moves the table's fact signature, and that deleting and re-deriving the table drops every posterior until that pass runs again.

- **No loop on a module without `variants.csv`** (F176): `check_identifiers` told the agent to run `enrich_module` and call again whenever the gene/chromosome comparison was skipped, even where resolution could not help (no `variants.csv` rows, no gene, no chromosome from HGNC). It now offers that step only when a variant's chromosome is what is missing.

- **A table-level edit record keeps its counts and its history** (F175): `record_override` on a whole table (`variant_key` a file name, `field` `rows` or `file`) kept one record per table in `provenance.json`, so a second trim replaced the first, and `review_queue` showed its counts empty. Each such move is now its own record, and its counts come back in `review_queue`.

- **`check_identifiers` checks a module with no `variants.csv`** (F174): a PGx-only module, or one whose genes and traits sit in `model_organisms.csv`, `meta.csv` or `studies.csv`, was answered *not applicable* while upstream's check reads every authored table carrying a gene, trait or PGS id. Only a module with no such table is now not applicable. The answer says which tables were read (`tables_read`) and which were present but unreadable (`tables_unreadable`).

- **Six table dossiers** (F173): `module-tables` now has a page for `locus_to_gene.csv`, `colocalisations.csv` and `consequences.csv` (the Open Targets pass), `ld_pairs.csv` (how well a study's proxy rsID stands in for its variant), `meta.csv` (statements about other rows) and `model_organisms.csv` (animal lifespan evidence on a human gene), each saying who decides which cell and what a re-run moves. A test now holds the rule that every table upstream names has one. `refresh_sidecar`'s refusal for the four machine tables names `remote_derive` as the registry route.

## [0.48.23] — 2026-11-28

- **just-dna 0.9.0**, now that both registry instances serve it (registry 0.35.0, format and compiler 0.9.0, 2026-11-28): the three floors move to `>=0.9.0,<0.10`. Nothing a compiled module carries moved. What moved here: a snapshot lane can now be `stale` as well as present, absent or occupied, and `provision_caches` offers a stale lane again like an absent one, with the enricher's reason in `stale_reason`; `clinvar-gkm publish` and `opentargets publish` join the operator commands this server does not wrap. The reference examples are byte-identical at v0.9.0.
- **Registry client 0.35.0** (liaison, 493715e), which moves with the trio. Two answers it adds are carried rather than dropped: `registry_lane_lookup`'s rows say per key column how it was compared (`compares`: `exactly`, or the lane's own fold, so `apoe` finding `APOE` reads as a fold and not a guess), and `lookup_variant` says which lanes were read from the Hugging Face hub rather than a snapshot on the answering host, with the release and commit read (`routes`), on both the local and the proxied path.

## [0.48.22] — 2026-11-27

- **`registry_rotate_key`** (registry 0.34.1): replaces the API key a call uses with a new one, for a key that leaked. The new key replaces the old in the saved account (backed-up write, read back) and in this session; it is returned in the reply only when it could not be saved, since the registry shows it once. `revoke_others=true` revokes the account's other keys and marks this machine's other saved keys for it invalid. Refused, with nothing sent, on an instance older than registry 0.34.1; both instances serve 0.34.4 (2026-11-26), and the client is 0.34.3 (the liaison, f547e16). `module-publish` says when to reach for it.
- **Registry client 0.34.3** (liaison, f547e16): the hold at 0.32.1 ended when both instances began serving registry 0.34.4; the floor is now `>=0.34.1`, the first client with `rotate_key`.

## [0.48.21] — 2026-11-26

- **just-dna 0.8.10** (liaison, read and tried 2026-11-26): the three floors move to `>=0.8.10`. Its RM453 fills both spellings of a mirrored indel site that no witness placed, so a strict compile after an offline enrich no longer refuses such a row, the case behind F171 (checked on the liaison's `pathogenic_clinvar` reproduction: it refused on 0.8.9 and compiles strict on 0.8.10). `compile_module`'s `next_step` for an unplaced row and its `SYMPTOMS.md` entry keep the repair and drop that example, which no longer produces the refusal. The server's instructions lost one word ("say so aloud" is now "say so") to stay under the host's 2048-character ceiling with the longer version string.

## [0.48.20] — 2026-11-24

- **An author's decision is asked again on Claude Code** (F172): Claude Code negotiates MCP's 2026-07-28 wire with us, where a server cannot push a question, and 0.48.19 therefore read it as a host that cannot ask: `record_decision(basis="author")` returned `approved: null` and nobody saw the wording. The tool now asks the way that wire provides, by returning an input-required result the host puts to the person, and reads the answer on the host's second call. Handshake-era hosts are asked as before. The box is labelled "Approve this wording" on both.
- **Weekly dependency bump** (liaison, 2026-11-24): `uv lock --upgrade` moved 24 packages within their caps, among them pydantic 2.14.4, pydocket 0.32.1, typer 0.29.2 and filelock 4.3.1. The registry client is held at 0.32.1, what both instances serve; 0.33 and 0.34 add only `rotate_key` and a site-admin `deploy`.

## [0.48.19] — 2026-11-23

- **fastmcp 4.2.5, and the `<4` pin of 2026-09-26 is lifted**: 4.2.5 closes fastmcp#4920, so a tool group revealed with `toolbox` now reaches a client on the 2026-07-28 wire, which fastmcp 4 clients negotiate by default; the lift gate `test_a_reveal_reaches_a_default_mode_client` passes. Two things still do not hold on that wire, and both are refused rather than faked: a token given to `authenticate` or minted by `registry_register` is not stored where no transport session id carries it (stdio and in-memory have none), and the message names the environment variable and the saved account instead; and `record_decision` cannot ask the person from inside the tool there, so an author's decision is kept as stated, `approved: null` (F172). On the handshake wire nothing changed. The approval question is now a yes/no, and a "no" records nothing, as a decline does. Tool hints are spelled in the new SDK's field names, and a test reads every tool's off the wire. Lock: fastmcp 3.4.11→4.2.5, the MCP SDK 1.30.0→2.3.0, `fastmcp-tasks` and `mcp-types` added.

## [0.48.18] — 2026-11-22

- **A strict compile refused for unplaced rows says how to place them here** (F171): upstream's refusal names `ensembl_cache=`, which `compile_module` pins off, so an author had no way on. `compile_module` now returns `next_step`: `enrich_module` or `refresh_sidecar(sidecar="resolution")` with the network on. SYMPTOMS.md carries the message, and `module-compile`'s strict table now says strict refuses unresolved rows rather than counting them. 0.48.17's line under-stated 0.8.9: a mirrored indel site that an offline enrich places on neither spelling is now unplaced, and a strict compile refuses it; an online enrich places it.

## [0.48.17] — 2026-11-21

- **`provision_caches` no longer calls an unwritable cache location fine** (F170): with the location variable unset and something in the way there, the offer was withheld while the note said "a default, not a problem" and every lane said it fit. `fits` is now null wherever the caches cannot go, and the note names the obstruction.
- **just-dna 0.8.9 adopted** (format, compiler and enricher floors `>=0.8.9`): upstream's RM449 fixes an rsID row whose indel sits at a mirrored insertion/deletion site, whose genotype was filled as both events with no warning. Recompile a module with such a row to pick it up. The polygon (format 0.8.6) accepts a 0.8.9 compile: `registry_check` of fto_bmi `verdict: true`.

## [0.48.16] — 2026-11-20

- **No skill hands a benchmark run its answer** (F168): `module-curate`'s worked cases named the sirt6 fixture's variant and odds ratio and the centenarian paper's variants, and the supplementary ladder used two fixture papers' DOIs. The lessons stay with their measured numbers and without the identities, and a test now fails if any fixture's paper or reference identifier appears in a skill or the source.
- **`registry_lane_lookup` says which lane release answered** (registry 0.33, our S34): `release` (the lane's label, which names a release, never the bytes), `release_unreadable`, and for a remote read the `revision` it was pinned to. Null from a registry older than 0.33; both instances serve 0.32.1 today.
- **`provision_caches` says its sizes are the lanes' own** (F167): 0.48.15's note and description still said the sizes were measured on one machine and were not the lanes' declarations, while every lane's result said `declared by the lane (approx_mb)`. Both now say what the result says, and the description and skills stop counting lanes.

## [0.48.15] — 2026-11-19

- **An author's decision is shown to them before it counts** (RM32, slice 3): `record_decision(basis="author")` asks the person to approve the paraphrase from inside the tool. Declined, it returns `approved: false` and nothing is recorded; approved, `trace_module` says so. A host that cannot ask from inside a tool, or a dismissed question (which is what `claude -p` answers with nobody there, F166), leaves `approved: null`, kept as stated and labelled unseen. `module-check` says what to do with each.
- **The ledger counts the questions the author answered, never their words** (RM32, slice 1): on Claude Code the hook records that a question was asked and answered, with no text, and `trace_module` reports `questions_answered` beside `author_decisions` (decisions recorded with `basis="author"`), pointing at answers no decision records. Codex is not matched yet: its question tool's hook payload is unmeasured.
- **A table written through the shell no longer drops the ledger** (F165): a session that wrote `studies.csv` with a script run in Bash left no ledger at all, its searches and fetches discarded at the session's end. The hook now knows every module the session names to one of this plugin's tools, and after each shell call, each of our tool calls and at the session's end it records what changed there, naming the route (`Bash`, the tool, or `unobserved`). The command's text is never read. `trace_module` no longer names a cause for a missing ledger that it cannot know.
- **`trace_module`'s description says what its states mean now** (F164): 0.48.14 still listed a citation no search returned under `contradicted`, which F161 had made `not_traceable`, and said nothing of decisions. It now says both, and that `anchored` is never support.
- **The cache-size fallback table is gone** (F94, format S97): `provision_caches` read each lane's own `approx_mb` already, and every lane the enricher floor registers declares one, so the dated table measured on one machine in September was never reached. No estimate moves; a lane that one day declares no size reads null, never small.
- **The sidecar spelling shim is gone** (F93, format S96/RM224): `remote_derive`'s install and its displacement diff ask format's `sidecar_write_path` directly, which follows `sources.csv` or `licensing.csv`, whichever the author has, for every format our floor allows. No behaviour change; the test now pins upstream's answer for both spellings.
## [0.48.14] — 2026-11-18

- **Decisions no edit shows go to the ledger** (RM31, part 3): `record_decision` states a paper set aside, a variant left out or how a weight was set, as `read` (with a verbatim passage), `recalled` or `author`. The host hook records it; `trace_module` reads each back as `anchored`, `declared` or `recalled`. `anchored` says where a passage sits (with its PMID, offset and length, to read it at), never that it supports the reason (F162): it needs the passage verbatim in a fetched text and naming the variants the decision names, and a reason naming none reads `declared`. `module-check` carries the brief for an independent reviewer, who reads each anchored passage beside its reason before seeing any label.
- **The enricher floor is 0.8.8** (upstream RM445): a cache pull could label kept files with a release it never fetched, so a ClinVar cache could serve older rows under a newer release name. A machine pulled before 0.8.8 should run `just-dna-enricher cache pull` once.
- **Registry 0.32 adopted** (both instances serve it; the registry floor is 0.32.0):
  - `registry_review` and `registry_reviews` say what `curated` now means: a highlighted `verified` review from outside the module's namespace (S33). 0.48.12's "whatever its verdict" became false when the instances moved.
  - `registry_claims` reports `spellings` and `matched`, so an empty answer says whether no module spells the variant or modules name it without a claim (S32); the gene-symbol guard came out because the client now quotes the symbol.
  - `registry_lane_lookup` takes a lane's licence from the registry's own answer and names where it came from (`terms_from`), falling back to the installed catalogue only for an older registry (S29).
  - `registry_caches` adds each lane's size and provisioning cost, and the proxy's live legs.
  - A namespace an organisation owns stays on the saved account at the next check, read from `whoami`'s `member_of` (S31); `registry_create_org_namespace` no longer warns that it will be forgotten.
  - New: `registry_upgrade_status`, which of your published versions the registry's upgrade sweep left `held` or `behind`.
- **`registry_publish` refuses a `test_` rehearsal name over an unprefixed spec** (F160): 0.48.13 let that one name difference through, and the registry refuses it (`422 name_mismatch`). The name must now equal `module.name` exactly; `module-publish`'s rehearsal recipe says to set `module.name` to the rehearsal name and back before publishing for real.
- **`trace_module` joins every authored row back to the ledger** (RM31, part 2): each row is `written: recorded | not_recorded | unknown`, and each row of the quote-bearing table gets a citation state, `traced`, `contradicted` (a quote that is the article's own title or a piece of it, a quote not in the text fetched for its PMID) or `not_traceable` with the reason. A PMID no recorded search or citation list returned is `not_traceable`, never `contradicted`: the ledger cannot see every route to a paper (F161). Following citations (`paper_citations`) counts as a route. It says what it covers and what it does not: never whether a row is right, and not the basis of weight, direction or conclusion. A row written before the ledger reads `not_traceable`, an unknown rather than a defect. The hook now records each search result's title as a hash, so a title used as a quote is caught.
- **A provenance ledger travels with each module** (RM31, part 1): a host hook, on Claude Code and Codex, records what an authoring session searched, which articles it fetched (by hash and length, never their text) and which table rows it wrote, into `logs/trace/*.jsonl`, which publishes with the module. A quote is anchored where it sits in the article fetched that session. A row is identified by the hash of its cells, so the hook needs no schema and costs about 20 ms. On by default; `JMC_TRACE=0` turns it off, and this repository sets that for its own fixtures. Codex runs it once the author approves the plugin's hooks in `/hooks`.

## [0.48.13] — 2026-11-17

- **The pre-publish log check reads every file that ships** (F159): `review_logs` and `registry_publish`'s note found only `*.log`, while compiler 0.8 also ships text, JSON and images from `logs/`, so a `.jsonl` there went to the registry unread. The list now comes from the compiler's own `discover_logs`; an image is weighed by size and not read as text. The `logs` dossier, `module-publish` and the layout reference say what 0.8 ships.
- **`registry_publish` refuses a spec that names another module** (F158): the registry publishes under the call's `version` and ships `module_spec.yaml` as written, so a spec saying `1.0.0` beside a `0.1.0` publish handed the next downloader the wrong base. A mismatched version is refused, and so is a name that differs by more than the rehearsal's `test_` prefix.
- **`compare_to_published` lists a file on one side only** (F155): it walks the published inputs and the local authored files together, so a table added since the publish reads `only_local` and a removed one `only_published`, where before the first appeared nowhere and the second read `unknown`.
- **The enricher floor is 0.8.7** (F152 follow-up, from the liaison): 0.48.12 trimmed `lookup_old_assembly`'s advice to what 0.8.7's own message leaves out, but still allowed 0.8.6, where an install got neither the old advice nor upstream's new wording.
- **`search_trait_terms` finds a trait's ontology term by name** (RM28, `F79`): `lookup_identifier` could only confirm an id the agent already held, so the id came from memory, and a recalled `EFO_0007796` ("parental longevity") confirmed as `current` for a lifespan module. The new tool searches OLS4 for current and obsolete terms in EFO, MONDO, OBA and HP. It returns each term's label and definition, and for an obsolete term the successor its record names, because in that case the obsolete `EFO_0004300` was the record that pointed at the right term, `OBA_VT0005372`. Only terms an ontology defines are listed, not its imports (F156). An ontology name OLS4 does not hold is refused rather than read as no match, and `limit` is at most 100 (F157). Two requests plus one per obsolete hit; choosing stays the author's.

## [0.48.12] — 2026-11-16

- **`lookup_old_assembly` leaves to upstream what upstream now says** (F152): enricher 0.8.7 (RM444) says a `none` beside overlapping records is not absence, and names `ref`/`alts` for an ambiguity, so our `next_step` keeps only the neighbouring base to ask after a `none` for given alleles. It no longer suggests asking without alleles, which at a padded indel position returns the anchor base's own record. The lock moves to just-dna-enricher 0.8.7.
- **`registry_review` and `registry_reviews` say `curated` ignores the verdict** (F154): a highlighted `concerns` review marks a card `curated: true` on the registry, so both descriptions now say a highlight counts whatever its verdict, and point to the verdict the listing carries.
- **The toolchain behind a moved digest is named**: `compile_module` reports `toolchain`, the library releases that wrote its artifact (upstream's `compilation.toolchain`), and `compare_to_published` lists the published version's beside its compiler, or says a pre-0.8 compile recorded none. A different polars moves `artifact_digest` with nothing authored changed; the two lines let an author read that as another polars rather than as changed content.

## [0.48.11] — 2026-11-15

- **`registry_members`**: list, add, re-role or remove the members of a namespace or an organisation, so the organisation `registry_create_org` makes can take a second person. Token-gated, listing included, since both instances refuse a member list without one; the registry enforces who may grant which role. A new `people` toolbox group holds it.
- **`registry_profile`**: edit your own registry profile, or one of an organisation you own: display name, the funding link a module card shows beside its author, avatar, email. Only the fields passed are sent, and an empty string clears one; nothing is filled in from the session.
- **`registry_amend_version`** and **`registry_set_subtitle`**: a published version's changelog (replace or append) and logo, and a module's card subtitle, each with no version spent. The subtitle overrides `module.description` beside the module, so the spec and its content identity do not move; clearing the override and a deliberately blank subtitle stay two requests. Closes F59's open half: rewording a published subtitle no longer reads here as costing a version.
- **`registry_reviews`**, **`registry_review`** and **`registry_star`**: read a module's reviews (no token, highlighted first), post or delete your own review of a version, highlight one as the module's owner (the card's curated signal), and star or unstar a module. The rating and verdict parameters carry the registry model's own descriptions, so their ranges move when upstream's do. A review is public and signed by the person's account, and the description says it is theirs to give.
- **`registry_stats`**: the catalog totals (modules, downloads, stars, reviews, curated and more) over one namespace or listing group, where `registry_health`'s `catalog` block gives only the instance as a whole. The message names the listing the totals were counted over.
- **`enrich_module` reports the wrong-build diagnosis**: `build_diagnoses` (which reference-mismatched rows read as hg19 coordinates in a GRCh38 module, upstream's summary lines) and `build_not_diagnosed` (why it did not run). Upstream's `enrich` computed both and this report dropped them. The pass now uses the server's one GRCh37 client, shared with `lookup_old_assembly`.
- **`lookup_citation(pmcid=...)`**: a PubMed Central id is looked up too, and the PMID it maps to comes back in `withheld`, never filled; given beside a `pmid`, the two are checked against each other. Upstream's lookup took it since RM50; this tool did not pass it.
- **`lookup_old_assembly`**: which rs-number GRCh37 (hg19) dbSNP records at an old coordinate, wrapping the enricher's `recover_rsid` (upstream RM48), so an author working from older literature authors the rs-number and lets resolution place it on the module's build. It never converts a position; several candidates are reported and never picked, and an unreachable or offline service reads as unchecked. Until now this was CLI-only (`hint recover`, a named gap in `cli_map`). An indel is matched only where Ensembl anchors its own record, so a `none` for given alleles carries a `next_step` saying it is not absence and which base to try (F152).
- **`registry_claims` on a gene no longer reads as "nothing to report"** (F151): its description said `conflicts` is always whole, while the registry computes that marker per variant only and a gene answer carries none. The description and a gene answer's message now say so and name the per-variant call; the refusal on an instance older than 0.31 names `registry_search(gene=...)` as what still works there.

## [0.48.10] — 2026-11-14

- **`registry_claims`** (registry 0.31): what every visible module's latest version says about one variant (by rsID, VRS id or `chrom:start:ref:alt`) or one gene (authored genes only), with the registry's disagreement marker passed through verbatim. Its message never reads silence as agreement: a `compared` of 0, the pairs skipped by reason and unprojected modules are each said as such, and a conflict pair is named as a fact about two statements, not a verdict. An empty answer says it is about the spelling asked, since registry 0.31.0 matches exactly (registry S32, on their roadmap, undecided). `claims` is cut at `limit` (default 50) in a fixed order, with `modules` and per-module counts kept whole; production's MTHFR answer is 385 claims. An instance older than 0.31 is named rather than answered with a bare 404.
- **`registry_search(pgs_id=…)`** finds the modules whose `pgs` table names a PGS Catalog score. A 0.30 instance ignores the filter and answers its whole listing (the polygon gave 47 of 47), so the tool reads `/version` first and refuses there instead of sending it.
- **The floors move to just-dna 0.8.6 and registry 0.31.0**, which the two reads above need. 0.8.6 moves no public name, field or warning code.
- **Account and organisation tools** (registry parity, 0.28/0.29): `registry_rename_account` renames your own handle, a dry run by default though upstream's default applies (the report lists every version whose `owner` is amended and the namespace that renames with the handle); `registry_create_org` and `registry_create_org_namespace` make a namespace members publish to by their organisation role. The account rename's reply shape is a live polygon dry run, kept in `assets/registry_replies/`; the org replies were read from the registry's route code. Not wrapped: `merge_accounts` and `admin_rename_account`, which only a site admin may call.
- **A renamed namespace or account is recorded on the saved account.** `registry_rename_namespace` left the old name on the account saved here, so the next publish to the new name found no owner token and refused; an applied rename now moves it, and an account rename moves the handle too. An organisation's namespace is recorded the same way, but the registry's `whoami` lists only namespaces an account owns itself (registry S31, filed), so the check of saved accounts at each start drops it again and a publish to it then needs the key passed to `authenticate`; the claim says so.
- **`audit_module` drops `checks_older_than_the_last_edit`** (F139's mitigation, from 0.48.4). Upstream's RM423 (in our lock since 0.8.3) drops carried records when the module's bytes move, and `validate_module` / `compile_module` report `verification_stale` the moment an authored edit lands after a check, decided on the bytes rather than on our log. With both in place, the signal could only fire on a logged move that changed no authored bytes, a false alarm.
## [0.48.9] — 2026-11-13

- **Locked at just-dna 0.8.5** (a patch: two snapshot readers raise rather than answer empty on an unreadable reference, and `resolve_variants` back-fills fewer rsIDs). Nothing here calls either directly; floors stay at 0.8.4.
- **`remote_derive`'s `passes_report` is filled** (F150): the registry sends `passes` as a list of `{command, status, detail, tables}`, and 0.48.8 read it as a dict, so the field was always null. A skipped pass now says why, where `not_produced` lists its table.
- **`remote_derive` no longer crashes on a spec that holds `verification.json`** (F149): the displacement check asked every derived member for a row key, and `verification.json`, which has none, raised. A non-table member is now replaced whole, with a decision line saying so, and the old copy captured like every displaced file.
- **`registry_lane_lookup` carries the lane's terms** (F148): `licence`, `licence_notice`, `licence_url` and `redistribution`, read from upstream's lane catalogue, so rows from PubMind (CC BY-NC-ND, not redistributable) or PharmVar say so where they are read. Whether the registry should serve those lanes by key at all is filed upstream.
## [0.48.8] — 2026-11-12

- **`registry_lane_lookup`** (registry 0.30): a keyed read of one snapshot lane a registry holds, without downloading it. With only `lane`, the lane's tables and the key columns each answers by; with `table` and `keys`, the matching rows, `truncated` when there were more, and `served_from` saying where the deployment read them. Read-only, no token, refused under `JMC_OFFLINE`; `target` is required, as for every catalog read.
- **`remote_derive` takes registry 0.30's options**: `passes` adds upstream's other derived-table passes by command name (`gwas`, `frequencies`, `gene-metrics`, `literature`, `alphagenome expression`, …), `live=true` lets a pass's live leg run on the server (off by default, so an unasked call spends no live leg), and `gene`/`chrom`/`start`/`end` aim `alphagenome expression` at one interval. The run's own account of each pass comes back as `passes_report`.
- **`enrich_expression_effects(rows=true)` names the genes within reach of a row that authors none** (F105, upstream's RM259): `no_gene_candidates` lists, once per position whose rows name no gene (every row key there named, F147), the MANE genes whose 512 kb attribution horizon covers it, each with its span and distance (0 when the position is inside it), or why there are none (`no_snapshot`, `no_gene_within_horizon`, a build MANE does not place). They are query hints for the interval form; nothing writes one into `variants.csv`. Local, from the MANE lane, so it costs no request.
## [0.48.7] — 2026-11-12

- **`enrich_gwas_effects` says when the Catalog refused its page size** (upstream's interim for our S144, their RM429): the tool now builds the GWAS client itself and reads its public `size_refusals` after the pass, since 0.8.4 only logs the refusal. A warning names how many rsIDs were asked again without a size; the extra requests are in `requests_made`. Offline it builds no client, so the pass stays a no-op.
- **The floors move to just-dna 0.8.4**, which carries RM428: the GWAS Catalog's v2 search caps a page at 500, and 0.8.3's page of 1000 got a 400 on every module (F146). Measured live on `assets/fto_bmi`: `rs1421085`'s 223 associations in one page, 218 requests with study facts on, in 4 min 45 s; the tool's description now says time follows the request count (one a second at most), since a module of dozens of studied variants runs for hours.
- **`registry_rename_namespace`** (registry 0.29.0, which reverses its S28 refusal): renames a namespace you own in place. Every version moves with its digest, content signature and signature unchanged, and the old name stays a permanent alias. A dry run by default, as upstream's is. The registry floor moves to `>=0.29.1` (0.29.1 floors format `>=0.8.4`, in step with the trio).
- **F113's Crossref read is gone**: from enricher 0.8 the DOI path names the work itself and resolves a PMID through Europe PMC as an advisory, so `lookup_citation(doi=…)` returns the title from the enricher and any mapped PMID in `withheld` with its `redundancy_bearing` refusal, never in `pmid`. The DOI-in-`pmid` symptom routes the PMID through `literature_search`, as for any PMID. F108's PMC BioC rung stays: 0.8's `PmcBiocClient` reads the same manuscript but flattens its tables into one run of words, and ours keeps cells tab-separated, which is where a GWAS paper's per-locus rows are.
- **0.8's new warnings and refusals are in the symptom table, by code**: each of the eleven warning codes 0.8 adds is named in an entry, most of them in its title, so a `warnings_summary` key from `validate_module` or `compile_module` can be looked up by name; the DOI-in-`pmid`, HLA-grammar and half-stated-pair refusals have entries too. `validate_module` is now described as the compile's own pre-flight (since 0.8 it runs the resolution step, so the expansion and hosting findings refuse on both paths), and the callability note in `variants.md` follows 0.8's `qual_floor_on_reference_evidence` (the retired QUAL-inversion advice and its `FORMAT/GQ` recommendation are gone). A test holds every code the table titles to upstream's live vocabulary.
**just-dna 0.8.** Built on the `adopt-0.8` branch from 2026-11-10 on the person's word, and merged once production served format 0.8.4 (2026-11-12). 0.48.6 and earlier get `HTTP 409: just-dna-format contract mismatch` on `registry_check`, `registry_validate` and publish against both instances from that day; the GWAS pass works again.

- **just-dna 0.8 adopted**: format, compiler and enricher `>=0.8.3,<0.9`, `just-dna-registry>=0.28.5`. 0.8.3 rather than 0.8.0 because the 0.8.3 compiler requires format 0.8.3. polars and duckdb stay capped `<2` by decision, since 0.8.3 runs on both 1.x and every 0.7 tool on a machine shares the Ensembl cache a duckdb-2 enricher would rewrite. The reference examples are recopied from upstream's `v0.8.3`. Until production serves 0.8, publish to the polygon only: production refuses a 0.8 client's guarded calls with `HTTP 409`.
- **An rsID whose alleles no locus can host is named on `enrich_module`'s result** (`allele_mismatches`). 0.8 no longer writes a `not_found` row for it; it leaves no row and logs why, which a caller of this server never saw. Each line names the authored genotype, every locus offered, and `(fits the other strand)` when a strand flip explains it. The symptom guide's `not_found` entry now reads this way.
- **`fetch_fulltext` tells a Europe PMC outage from an absent copy** (F133). It calls 0.8's `fetch_fulltext`, which raises for a request that got no answer, so "call again" is said only for an outage, never for a copy Europe PMC does not hold.
- **`draft_from_strchive` no longer resolves the STRchive lane itself** (F129): 0.8 does it when no catalogue is passed, reproduced on 0.8.3 (HTT and FMR1 drafted with none). The `catalogue` argument stays.
- **The GWAS pass's cost is stated for the Catalog's v2 API**: a request per page of associations for each variant plus one per distinct study for its ancestry, where it was `1 + 2N`. pmid, trait and study accession now come with the association, so `study_facts=false` leaves only `ancestry` null.
- **0.8's new commands and tables are named, as gaps**: `opentargets enrich`, `ld-pairs` and `clinvar-gkm lookup` have no tool here yet (`cli_map`, `references/CLI.md`), and `refresh_sidecar` refuses the four tables they write with the command to run. `meta.csv` and `model_organisms.csv` have a subject in `list_tables`. Sweeping the new authored tables into the skills is the pm's scope and not done.
- **The gene-metrics guide drops the 0.7 gnomAD label sentences**: live-API rows read `gnomad_api_constraint`, and a row an older module carries as `gnomad_v2.1.1_constraint` is read as the live API.

## [0.48.6] — 2026-11-11

- **`validate_module` reports `warnings_summary` and `carried`**, as `compile_module` already did: the warnings counted by upstream's code, and the ones no edit to the spec can clear. Upstream's validate result has carried both since 0.7; this server dropped them.
- **`enrich_gwas_effects` says the GWAS Catalog retired the API it reads** (F146, our half): the Catalog now answers the v1 REST API with HTTP 410, so the pass fails on every module under just-dna 0.7. The result keeps upstream's "returned 410" and adds that retrying or editing the spec will not help, and that the pass returns with an enricher release on the v2 API (upstream's RM428).
- **`remote_derive` and `remote_draft` say a contract skew is the instance's** (F144): a 409 `just-dna-format contract mismatch` now carries the same note every other registry tool gives, instead of advice about 503 and 422 that sent the author to their spec.

## [0.48.5] — 2026-11-10

- **Upstream text that names a CLI command now says which tool does it here** (F132): `validate_module`, `compile_module`, the drafters and every upstream lint finding carry `on_this_surface`, so the closure warning's `just-dna-compiler close` arrives with `close_module` beside it. The map covers every command upstream registers, mapped or abstained from with a reason, and a test holds it to upstream's own command list.
- **`registry_register` says where an omitted install-id comes from, and stops echoing a reused one** (F126): `JMC_INSTALL_ID`, then the saved account, then a fresh grind. The result leaves `install_id` empty when it came from the environment or the saved account, so an existing secret is not written into the transcript; `install_id_origin` names where it lives.
- **Weekly dependency bump** (liaison, 2026-11-10): `uv lock --upgrade` moved 56 packages within their caps, among them fastmcp 3.4.11, pydantic 2.14.3, starlette 1.10.0, typer 0.29.0, tenacity 9.2.1, just-dna-registry 0.27.1 and cachetools 8.0.0 (a new major, pulled in only through fastmcp's `py-key-value-aio`). tenacity 9.2.1 renamed the backoff base from `initial=` to `multiplier=`, so `net.py` uses the new name, the floor is now `tenacity>=9.2.1`, and `tests/test_net.py` refuses the old name. The same warning still shows from enricher 0.7.3's own clients until the 0.8 adoption, because enricher 0.8.0 made the same rename.
- **`top_expression_effects` explains `gene_not_at_locus` in its result** (F140, tester's recheck): when a row has that status, `next_step` says the sidecar holds other genes there, that the row's own gene may never have been asked, and that `rows=true` asks it. Before, the field descriptions said so, and a host can keep stale copies of those.

## [0.48.4] — 2026-11-09

- **The Atlas `rows` pass reports the time it took** (F141): `seconds_elapsed` and `slowest_window_seconds`, and the dry run calls its ~2 s a window a floor, since single windows have taken minutes.
- **`gene_not_at_locus` no longer claims the Atlas lacks a gene** (F140). It reports what the sidecar holds, and the row's own gene may never have been asked; the `rows=true` path now says it asks each row's own gene only and that a distal target takes the interval form.
- **`audit_module` names recorded checks older than the last logged edit** (F139). A later pass re-signs `verification.json` with records of checks it did not re-run, so a bound file can carry a verdict from before the rows changed (upstream's RM423 fixes the writer). The new `checks_older_than_the_last_edit` signal dates each record against `logs/authoring.log`.
- **`audit_module` names derived rows for variants nothing authors any more** (F137). A sidecar row, such as a `resolution.csv` row for a variant the author dropped, is kept by merge-not-clobber and published by the next compile. The new `sidecar_rows_nothing_authors` signal lists them per sidecar and points to `refresh_sidecar`.
- **`audit_module` no longer decides on a stale attestation, and reads diplotypes' directions** (F138). `checks_that_never_ran` checks the attestation the way the compiler does and reports `not_computed` with upstream's reason when it no longer binds the module. `directional_claims_without_studies` reads `diplotypes.csv` module-level instead of skipping a diplotype module. `refresh_sidecar` says when a dropped row's subject is one the author removed, rather than the source having changed its answer.
- **A skipped gene/chromosome comparison says how to unblock it** (F135). Triage authors rows by rsID only, and `check_identifiers` reads a row's chromosome from `chrom` or `resolution.csv`, so at triage it skipped. Its new `next_step` says to run `enrich_module` first, and `module-start` step 2 says so too.
- **`lookup_variant` states PubMind's withheld call once** (F136). Upstream withholds one `clin_sig` per PubMind record with the same reason; the first is kept verbatim and the rest collapse into it with a count and a tally of the calls, while every record stays in `pubmind`. The docstring says the first call on a fresh server can take minutes.
- **The expression tools say why a row's size and direction can split** (F142). `effect_size` is the single strongest tissue track and `effect_direction` the majority across tracks, so a row can read +0.024 with `decrease`; both docstrings say so, and `top_expression_effects` explains it when a returned row splits.
- **An empty `fetch_fulltext` with a known PMCID says to call again** (F133). Europe PMC refuses some fulltext requests with HTTP 500 at random (half of them for one article on 2026-11-09), and the installed enricher reports that the same as no copy, so the same paper came back whole on one call and empty on the next, by DOI, PMCID or PMID alike. The warning now says so.
- **`draft_from_strchive` says what it drafts: one row per locus, no bands** (F134). Its description promised ranges; upstream drafts the locus and leaves the bands to the author by design. Its next step now says to split the row into bands and run `check_repeat_bands`, not to fill a genotype and weight the table does not have. Its contested-locus finding called a gene and motif claimed by two catalogue loci a threshold dispute; it now says what upstream meant.

## [0.48.3] — 2026-11-08

- **The gene-metrics guide no longer reads the live gnomAD API's label as v2.1.1.** On the 0.7 line those rows say `gnomad_v2.1.1_constraint`, but the API serves gnomAD 4.1.1 or later (upstream RM417, relabelled `gnomad_api_constraint` in compiler 0.8.2). The guide had explained BRCA1's snapshot-versus-API difference as v4.1 against v2.1.1.
- **`fetch_fulltext(doi=…)` finds what a PMID would** (F122). A DOI given alone is joined to its PMID and PMCID through PubMed, checked to carry that same DOI, and fetched by them. A paper returned whole by PMID used to come back empty by its DOI.
- **The no-token refusal names the saved-account route first** (F123): `registry_accounts(action="add", …)` for a token you hold, `registry_register` for none. `authenticate` is named as this session only.
- **A drafter refused over a scaffold's stub row names this plugin's repair again** (F125). Upstream reworded that refusal in 0.7.1 and the appended repair stopped firing; it now names `scaffold_module(kinds=[...], rows=0)` in place of upstream's CLI flag.
- **`draft_from_strchive` drafts again** (F129). On enricher 0.7.3 it drafted nothing on any machine: it never looked for the STRchive lane that `provision_caches` builds. It now uses that lane, or a new `catalogue` argument. `check_repeat_bands(catalogue=…)` also accepts a bare `STRchive-loci.json` now, as its description always said; before, it refused anything but a directory.
- **`check_pgx` no longer calls a copy a comparison** (F124). On a module drafted from CPIC, its summary said *"compared against cpic, pharmvar and none differs"* while upstream had found the CPIC leg could not disagree: the values were drafted from the release it read. The summary now names only the legs that compared, from upstream's own record, and says which leg answered with a copy.
- **A finding the literature tools compute now says it is this plugin's** (F120). `fetch_fulltext`'s outage notices, the PubMed join and the "nothing was retrieved" warning went out with `source: "upstream"`, the compiler's label, because the field defaulted to it. `source` now has no default, so every producer names its layer.

## [0.48.2] — 2026-11-06

- **`fetch_fulltext(pmid=…)` joins the PMID to its PMCID and DOI through PubMed when Europe PMC cannot** (F31). Europe PMC's lookup is no longer the only route: a record it lacks the PMCID for, or a lookup that cannot be asked, falls to PubMed's own record, and the result says which ids PubMed supplied. A missing DOI is fetched only when nothing was retrieved, where it is used. A Europe PMC outage on that lookup used to fail the whole call; it is now a warning naming the record unchecked. Checked live on PMID 41427385 during a Europe PMC 503.
- **"Try the locations below" only when there are some** (F50). An empty open-access answer names the DOI it asked about; a call with no DOI says nothing was looked up.
- **The test suite is hermetic by mechanism, not by care** (F119). No test reaches a live `httpx` transport: one that tries fails naming the URL. A `fetch_fulltext` test had been fetching from NCBI and passing.
- **The suite no longer reads `../just-dna-format/reference_examples`.** The HFE and CYP2C19 reference examples it measures on are copied into `assets/reference_examples/` from just-dna-format's `v0.7.3`; the sibling checkout's move to 0.8 had failed five tests.

## [0.48.1] — 2026-11-05

- **`remote_derive` and `remote_draft` send the registry token.** Both routes are bearer-gated on
  the registry, and without the token the server answered `401 missing_bearer_token` (Anton's fix,
  `d26f0fb`). The token is resolved the way the registry write tools resolve it, aimed at the call's
  `target`. With none found, both tools now refuse before uploading anything, with the message that
  says how to get one (`authenticate`, the header, the environment, `registry_register`), instead of
  passing the server's bare 401 through. Tested against a stubbed client only; no live call to
  either instance was made for this release. Neither tool is in `auth.GATED_TOOLS`, so
  `authenticate`'s list of unlocked tools still leaves them out.

## [0.48.0] — 2026-09-27

- **The server saves the environment's registry token by itself at start.** A `JMC_TEST_API_KEY` /
  `JMC_API_KEY` no saved account holds is saved with `JMC_INSTALL_ID` after one `whoami`, which answers
  both whether it is good and whose it is; a refused one is left alone. A token already saved only gains
  a missing install-id, with no request. So the single-token setup moves into `registry_accounts`
  without an agent call, and a second account can no longer silently outrank it as the default.
- **The start-up check skips a token answered `valid` within the last hour.** Several sessions start
  several servers, and the polygon rate-limits a burst, which would record an outage over a good
  answer. `registry_accounts(action="refresh")` always asks.
- **Correction to 0.46.1:** the early `.env` load that mislabelled a value's source is the enricher's,
  not the registry client's. `EutilsSettings` runs `locations.load_env` when `net.build_services`
  constructs it; `just_dna_registry.config` is never imported on our path. Refiled upstream as
  format-tree `S124`, fixed in their tree as `RM301` and not yet released (`F115`).

## [0.47.1] — 2026-09-27

- **`registry_accounts(action="add")` without a token imports `JMC_INSTALL_ID` along with the
  environment's token.** Found on the first real import: the account came back `valid` with its
  namespace but no install-id, although the environment had one. An explicit `token` still takes only
  the `install_id` passed beside it, and re-saving an account keeps the install-id it already had.

## [0.47.0] — 2026-09-27

- **Any number of registry accounts per instance, each with its namespaces and install-id.** Kept in
  `state.json` beside the user config file, so they survive plugin updates on every host. A registry
  call picks the saved account that **owns the namespace it names**, or the instance's default account
  when it names none, and when neither answers it refuses with the saved accounts listed so the author
  can choose. New core tool `registry_accounts` (`list`, `add`, `refresh`, `set_default`, `forget`).
- **`registry_register` saves what it mints** (token, install-id, namespaces) before it answers, so the
  install-id, the account's only recovery path, no longer depends on an agent remembering to save it.
  A later register with no install-id reuses the saved one. `registry_claim_namespace` records the
  namespace on the account that claimed it.
- **Saved tokens are checked when the server starts**, on a background thread: each account records
  `valid`, `invalid`, `unreachable` or `timeout` with the time, and a valid answer refreshes its
  namespaces. An agent reads `registry_accounts` instead of spending a `whoami` per token. Only
  `invalid` takes a token out of selection. Live on the polygon: a real token came back `valid` with
  its namespace, a made-up one `invalid` (HTTP 401).
- **New core tool `todo`**: a list that outlives the session, each record optionally tagged with a
  module. `module-status` reads it before the disk, and `create-module` asks for a record whenever
  work stops unfinished. Closed records are kept.
- **Every change to the saved state or the settings file takes a verified backup first**, newest 50
  kept, under a file lock so two sessions cannot interleave writes.
- Registry tokens and install-ids are no longer `remember_setting` names; `JMC_API_KEY` /
  `JMC_TEST_API_KEY` in the environment still work as the single-token fallback.

## [0.46.1] — 2026-09-27

- **`remember_setting` names the right layer when another loader got there first.** The registry client
  loads a `.env` at import (`F115`, registry-tree `S27`), before our loader runs, so a value from the
  project `.env` was reported as `source: environment`. The layer is now decided by comparing the value
  with each file. What is in force was already right; only the label was wrong.
- **Checked on Linux end to end:** a stdio server started outside any project saved to the platform
  config directory (`$XDG_CONFIG_HOME/just-module-creator/.env`, directory `700`, file `600`), kept a
  saved value against a second one without `replace`, and read both values back after a restart.
  Started inside a project, the project `.env` outranks the saved value and is named as the source.
  The same flow was confirmed on Codex under Windows.

## [0.46.0] — 2026-09-27

- **Settings an author gives once now survive, on Codex as well as Claude Code.** The skills and
  `registry_register` told the agent to "save it in `.env`"; the agent wrote the project's, and
  Codex starts the server inside the plugin's per-version copy, so it never read that file. The
  contact email was lost after the first run and a registry token with it. The server now reads
  three layers, highest first: the process environment, a `.env` walked up from the working
  directory, and a **user config file** (`~/.config/just-module-creator/.env` on Linux, the
  platform config directory elsewhere, or `JMC_CONFIG_FILE`), which is the same for every host
  and project and survives plugin updates.
- **New core tool `remember_setting`.** Writes the user config file (owner-only) for a name this
  server or the enricher reads, applies it to the running session at once, and with no value
  reports what is in force and where it came from. A different saved value is kept unless
  `replace=true`; secrets come back as their last four characters. `module-start` (email, cache
  answers), `module-publish` and the `registry_register` messages now point at it instead of a
  file, and a test fails if any skill or source line tells an agent to persist into `.env`.
  **Only an author's own answers are savable**: the email, the two tokens, the install-id, the
  cache answers, the Semantic Scholar key, cache locations, `JUST_DNA_CONTACT_EMAIL` and
  `NCBI_API_KEY`. The registry URLs, `JMC_WORKSPACE`, `JMC_OFFLINE` and the deployment settings
  are refused, since a registry URL saved by one injected tool call would collect every later
  session's token. A test makes every new setting pick a side. The cache-offer messages and
  `record_with` point at the tool too.
- **The project `.env` is found from the working directory.** `load_dotenv()` with no path walks
  up from the package's own file, which under any install is the plugin copy, so non-`JMC_`
  variables in a project `.env` (`JUST_DNA_CONTACT_EMAIL`, `NCBI_API_KEY`, cache locations) did
  not reach the server on either host.

## [0.45.0] — 2026-09-27

- **Adopted upstream's `v0.7.3` cut and registry 0.27.0.** Floors are now format `>=0.7.1`, compiler
  `>=0.7.2`, enricher `>=0.7.3` and registry `>=0.27.0`, ceilings unchanged. Checked by symbol, not
  by changelog: all 57 pydantic models in `just_dna_format` carry the same fields as in 0.7.0, so no
  authored field arrived to sweep. What a module gains comes from re-running the enricher: indels
  anchored and same-size indels settled against the reference, non-base alleles withheld rather than
  served as a locus, STRchive's own Refuted/Disputed grade named on a drafted locus, MITOMAP `:`
  deletions joined, and a stale literature quote count re-fetched on an online run.
- **`registry_publish` takes `pack`.** It uploads the spec as one compressed archive instead of loose
  files, which is the only way a spec over the registry's 25 MiB transfer bound publishes through
  `publish`. Off by default, since an instance older than 0.27 refuses the archive; both live
  instances serve registry 0.27.0 / format 0.7.1, and a polygon `registry_check` of `assets/fto_bmi`
  with this client came back `verdict: true, blocking: []`. The docstring also says a dropped connection on a
  large publish is not a failed publish, and to check `registry_is_published` before retrying.
- **The literature dossier no longer says the pass cannot fix a stale quote count.** An online re-run
  now re-fetches a pin whose `quotes_authored` disagrees with `studies.csv`; deleting the sidecar is
  still the only way to back-fill `license` or `doi_checked`.
- **`module-publish`'s read-back step says how to read an abstract-only zero** (`F111`): `quotes_found:
  0, quotes_unchecked: 0` beside `abstract_only_count > 0` means nothing was checked against a full
  text. Upstream kept that shape for 0.7.x and moved the settling field to 0.8.

## [0.44.0] — 2026-09-27

- **`module-install-local` drives just-dna-lite's MCP server, and is the loop back into curation.**
  just-dna-lite ships an MCP server (`just-dna-lite`, stdio or HTTP) that lists the machine's genomes
  and modules, installs a compiled module by copying its bytes, runs annotation jobs in the background
  and validates one module across several genomes: per locus, whether each genome matched, was restored
  as hom-ref, was called with a genotype the module never authored, was called with a different ref, or
  had no call; per genome, the summed weight; across genomes, whether the scores are constant,
  one-sided, dominated by one variant, carried by inferred rows or shifted by a genotype everyone
  shares. The skill maps each finding to the stage that owns the cell. No code here talks to -lite: the
  host runs the two servers side by side and the agent calls both. **Cross-repo:** the server lives in
  just-dna-lite's `just_dna_pipelines.lite_mcp`, documented in its `docs/MCP_SERVER.md`.
- **It connects just-dna-lite itself, in the host's own format.** When the `just-dna-lite` tools are
  absent, the agent asks where the checkout is, checks it with `uv run --project <path> python -c
  "import just_dna_pipelines.lite_mcp.server"` (which also installs its environment, so the first launch
  does not time out on `uv sync`), and registers it over stdio for Claude Code, Codex or Cursor, asking
  only when it cannot tell which host it is in. With no checkout, it offers to clone one and clones only
  on a yes.
- **just-dna-lite is opt-in.** The agent engages it only when the author asks for a run on real genomes
  or VCFs, or names just-dna-lite. A green compile ends stage 6; nothing offers a trial run unasked, and
  an unqualified `validate_module` means this plugin's spec check, not -lite's.
- **A phenotype module's run reads differently.** -lite's `get_results` returns its per-gene calls and
  its `validate_module` refuses it with the reason (its checks are about per-variant weights). The skill
  routes each kind of call to the stage that owns it and names a family check as the real ground truth.
- **New skill: `module-voice`.** How a module's labels, conclusions, title and description read to a lay
  reader and a professional: three layers, every term explained at first mention in the conclusion that
  uses it, full sentences rather than telegraphic ones, and a README `## How this works` section, which
  just-dna-lite shows before a phenotype module's results. The twin of just-dna-lite's
  `docs/REPORT_VOICE.md`; `module-curate` and `create-module` link it.
  Every conclusion says what the reader would notice compared with people who carry the most common
  version (not always the reference genome's), how big it is and how sure, or that no noticeable
  difference is known; what the gene does is the supporting sentence, never the substitute.
- **The manual install routes** (no server) live in `module-install-local/references/MANUAL_INSTALL.md`.
- **No sample id or genotype goes into a module.** `record_override`'s reason is published in
  `logs/authoring.log`, so a finding is named by its code and locus, never by whose genome showed it.
- **README rewritten in plain language.**

## [0.43.3] — 2026-09-27

- **Codex startup timeout back to 300 s.** 0.43.2 set 120 s, which is Claude Code's hard cap and
  not a Codex limit; Codex honours the per-server value, so a cold Windows install gets the full
  five minutes to build its venv.

## [0.43.2] — 2026-09-27

- **The Codex manifest sets its own timeouts: 120 s to start, 1800 s per tool call.** Codex reads
  `startup_timeout_sec` / `tool_timeout_sec` from a plugin's server declaration (Claude Code does
  not), and its defaults are 30 s and 300 s. The first launch builds the venv — on Windows with
  `UV_LINK_MODE=copy`, and possibly a Python download — which can lose a 30 s race, and a
  corpus-sized pass like `enrich_gwas_effects` can outrun 300 s.
- **The repo `.mcp.json` launches with `"cwd": "."`** so the fallback Codex reads when a manifest
  declares no servers does not depend on the host's working directory. Claude Code still parses it.

## [0.43.1] — 2026-09-27

- **The Codex plugin's MCP server starts again; in 0.43.0 and before it never did.** The Codex
  manifest launched `uv run --no-dev --project ${PLUGIN_ROOT} …`, and Codex substitutes nothing
  inside an MCP declaration's `args` — `PLUGIN_ROOT` is an environment variable for hook commands
  only. So uv received the literal `${PLUGIN_ROOT}`, warned that the directory did not exist, ran
  outside any project and failed with `Failed to spawn: just-module-creator`; the handshake closed
  before `initialize` and Codex dropped every tool while the skills still loaded. Reported from a
  Codex Desktop install on Windows with the uv stderr from `logs_2.sqlite`. The manifest now sets
  `"cwd": "."`, which Codex's `parse_plugin_mcp_config` joins onto the installed plugin root, and
  drops `--project` so uv discovers the project from that directory. The Claude manifest is
  unchanged — Claude Code does expand `${CLAUDE_PLUGIN_ROOT}` in `args`.
  `test_the_codex_mcp_config_launches_this_checkout` now refuses any `${` in the Codex `args` and
  was run against the 0.43.0 manifest to watch it fail.

## [0.43.0] — 2026-09-26

- **The installed plugin no longer ships the `dev` dependency group (~350 MB it never runs).**
  Every launch — both plugin manifests and the repo `.mcp.json` — used `uv run … stdio`, and
  `uv run` syncs the default groups, `dev` among them, so every install pulled `pypandoc-binary`
  (a bundled pandoc, 155 MB), `pyright`, `tecto`, `grpcio-tools`, `pytest` and `ruff` — none of
  which the stdio server touches. Added `--no-dev` to all three launch commands; measured on a
  clean sync the `.venv` drops from 739 MB to 392 MB and the server still builds and lists its
  tools. The dev workflow is unchanged — a plain `uv run pytest` / `ruff` / `manuscript` still
  resolves `dev`. `test_plugin_manifest.py` now pins `--no-dev` in both manifests so it cannot be
  dropped. Reported from the just-dna-lite session against an installed 0.41.1.

## [0.42.0] — 2026-09-26

- **Pinned `fastmcp[tasks]>=3.4.6,<4`, reversing the 0.37.0 fastmcp-4 adoption.** fastmcp 4
  (MCP SDK 2.x) makes clients negotiate the sessionless 2026-07-28 wire by default, so
  `ctx.enable_components` / `set_state` last one request and `tools/list_changed` is silently
  dropped (fastmcp#4920) — which breaks the layered / hide-gated tool reveal — and a comment on
  that issue reports Antigravity 2.0 cannot connect at all to a FastMCP 4 server lacking
  `subscriptions/listen`. This is the only user-side exposure of the toolchain, so we hold at 3
  and let upstream fix compatibility. The lock moved fastmcp 4.0.9→3.4.7 and mcp SDK 2.2.0→1.30.0
  and dropped `fastmcp-tasks` and `mcp-types`; no just-dna package moved.
- **New guard against a blind re-upgrade:** `test_a_reveal_reaches_a_default_mode_client` builds
  the default-mode client and asserts a revealed group's tools are actually reachable on the next
  request. It went green under the pin and fails on any 4.x where the reveal evaporates — the
  thing the 0.37.0 upgrade did not catch, because every other reveal test runs the legacy
  handshake. Measured break, fastmcp 4.0.9, 2026-09-26: `toolbox` returned `revealed=["evidence"]`
  and the server logged "revealed evidence (7 tools)", yet the next `list_tools` carried none.
- **Under the hood for the pin:** dropped the fastmcp-4-only `mcp.add_extension(TasksExtension())`
  (the 3.x `[tasks]` extra carries background tasks in-process); `session_state_persists` returns
  `True` because the handshake wire always persists (the `MODERN_PROTOCOL_VERSIONS` branch is kept
  dormant for a re-upgrade); `ToolAnnotations` kwargs converted snake_case→camelCase, which is
  version-robust (SDK 1.x drops a snake_case hint silently; SDK 2.x accepts camelCase via aliases)
  and must not be reverted. Lift condition and full re-upgrade recipe: CLAUDE.md §11.

## [0.41.1] — 2026-09-25

- **Stripped upstream-version archaeology from the skills.** The "used to / fixed in 0.6.x / since 0.N /
  new in 0.7" package history woven through the skills is gone, along with the three era-corpus census
  sections (`readme` "Era buckets", `module_spec` "0.1-era corpus", `gene_validity` §11 "Era check") and
  the `logs` era-classification table — a backwards-compatibility measurement is upstream's to hold, not
  a result we report (§10). The floor is 0.7.x, so every dated fix below it is strictly dead. Each edit
  keeps the present-tense fact; reversion-guards, verification stamps, ⚠️ CHECK markers, live
  cross-version handshake behaviour, and the "out of date, not broken" stance are kept. Fixed a stale
  "not released yet" on the thin path (registry 0.25.0 is released; floor is 0.26.1). Skills only — no
  tool-surface change.

## [0.41.0] — 2026-09-25

- **`list_supplementary` hands out only URLs that download** (`F114`). The Europe PMC rung used to
  list `europepmc.org/articles/<PMCID>/bin/…` links, and none of those serve a file. It now takes the
  file names from Europe PMC, addresses them on the publisher's host (Springer family or PLOS), and
  checks each with a HEAD request, which also fills `size_bytes`. A file no reachable host serves is
  still listed, with `url: null`. **`SupplementaryFileInfo.url` is now nullable.** PLOS (`10.1371`)
  gets a publisher-pattern rung. The Springer probe uses HEAD, so it no longer downloads each file.
- **`lookup_citation(doi=…)` returns the paper's title** (`F113`, a stopgap until format-tree `S113`
  ships). Upstream's DOI path only confirms the DOI exists. Given a DOI and no PMID, we now read
  Crossref's record for it and fill `title`, `journal`, `year` and `first_author`, with an info finding
  naming Crossref as the source. `pmid` stays null.
- **`fetch_supplementary` fetches from any host.** A full URL was joined onto Springer's base, so every
  other host answered 404. That 404 was then explained with Springer's 403 wording. Both are fixed, and
  a web page returned in place of the file (PMC's bot challenge) is refused rather than saved.

## [0.40.1] — 2026-09-25

- **Adopts `just-dna-enricher` 0.7.2; the floor is now `>=0.7.2`.** `lookup_variant(frequencies=true)`
  now asks gnomAD about every allele at a site with more than one alternate allele, where it used to
  return `populations: []` with no finding (`F110`, upstream `S108`/`RM255`). Each population row now
  carries `allele`, `variant_id` and `vrs_id`, and we pass them through unchanged. The same release
  stops the Atlas tier dying at import beside `protobuf<7` (`RM254`). Format stays 0.7.0 and the
  compiler 0.7.1. The same lock refresh takes fastmcp 4.0.9, cyclopts 5 and huggingface-hub 2; the
  suite passes on all three.

## [0.40.0] — 2026-09-25

- **`registry_publish` hands back the module's page in the registry's web console.** Both instances
  serve a console at `/ui/` (checked 2026-09-25: `200` on production and the polygon, registry 0.25.2),
  and a successful publish now returns `data.page_url` — `<instance>/ui/#/m/<namespace>/<name>` — and
  names it in the message. `module-publish` tells the agent to give the author that link and say which
  registry it is on. The console has no per-version route, so the page opens on the latest version.
  The URL is built in `targets.module_page_url` and kept out of `published.json`. A test reads the
  installed wheel's console script, so the test fails if upstream moves the route.

## [0.39.0] — 2026-09-24

- **`prune_rows` applies an author's keep-list to one authored table** (`F104`). The list is the
  decision and arrives as an argument; the tool refuses a keep value that matches no row, captures and
  verifies the old table outside the spec directory before rewriting, and logs one table-scope record.
  `module-curate` teaches it after the trim criteria. `record_override`'s log line moved into a shared
  `provenance.move_line` so both tools publish the same shape.

## [0.38.1] — 2026-09-24

- **A module row with a coordinate and no known reference allele is `no_reference`, not
  `reference_only`.** 0.38.0 read an empty `ref` — the shape a pre-0.7.1 `source=authored`
  `resolution.csv` row has (`F103`) — as "the genotype carries no non-reference allele", a claim about
  a reference nobody had. The row-mode reader and planner now say the effect allele is unknown.
- **A rows-mode AlphaGenome run that plans no window no longer reports every candidate accounted
  for.** Zero windows made `0 == 0 + 0` true; it is now null, with a warning and a `next_step` naming
  what the rows lack.

## [0.38.0] — 2026-09-24

- **The AlphaGenome pass and its reader can be aimed at the module's own rows** (`F105`, `F106`).
  `enrich_expression_effects(rows=true)` plans small windows from `variants.csv` × `resolution.csv`
  keyed on each row's own gene and queries them in turn; `top_expression_effects(module_rows_only=true)`
  keeps only predictions for a row's own gene and non-reference allele. Both report a per-row status,
  and the reader adds a `direction_counts` tally. The join is `expression.py`.
- **`fetch_fulltext` reads PMC's BioC copy when Europe PMC has none** (`F108`). A new rung after Europe
  PMC, on the shared NCBI budget, returning tables as tab-separated rows and naming itself
  `text_source: "pmc_bioc"`; "PMC holds no copy" and "PMC could not be asked" stay two answers. The
  Kunkle 2019 author manuscript, which Europe PMC answers with a 500, now comes back with the Tables
  1 and 2 its rows live in. The enricher's quote check does not see this rung yet (format-tree `S110`).
- **`literature_search` no longer tells an author to add a `pubmed` licensing row** (`F109`). Its
  `licensing` notes now say a literature service takes no `licensing.csv` row at any layer (RM46) and
  point at `literature.csv` and `lookup_open_access` for the article's own terms.

## [0.37.0] — 2026-09-21

### fastmcp 4, and enricher/compiler 0.7.1 with registry 0.26.1

- **fastmcp 4.0.5.** Background tasks moved out of the core into `fastmcp-tasks`, which a server has
  to register: `build_server` adds `TasksExtension()` (memory backend, the single-process stdio
  deployment a plugin is) or refuses to start with fifteen `task=True` tools. A worker context carries
  no live session, so `ctx.info` raises inside a task and the logging capability is deprecated on the
  2026-07-28 wire; every long tool now narrates through `_shared.narrate`, which puts the sentence on
  `report_progress` and stderr. The SDK's camelCase spellings (`readOnlyHint`, `inputSchema`) became
  deprecation warnings and are renamed throughout.
- **A token store that cannot hold the token says so.** On the 2026-07-28 protocol era every request
  is its own connection, so session state persists only where the transport carries a session id
  (streamable HTTP); stdio and the in-memory client have none, and `authenticate` used to report
  `authenticated: true` about a token gone by the next call. `auth.session_state_persists` is checked
  first: `authenticate` refuses and names `JMC_API_KEY` / `JMC_TEST_API_KEY`, `registry_register` still
  mints but says the token was not stored. The handshake era — what fastmcp 3 spoke and what the suite's
  `make_client` now pins with `mode="legacy"` — is unchanged; the `client` fixture stays modern so the
  worker path is exercised. Whether a given host speaks one era or the other is the host's fact.
- **Enricher and compiler 0.7.1; format stays 0.7.0.** `AcmgReport.clean` is a `Verdict` (their
  RM234, our `S100`): `check_acmg` maps its `offline` code to `null` and keeps the house tri-state, and
  the guard that re-derived `clean` is gone. The wheel on PyPI also carries `S102`–`S106` (the tag is
  at the tree's head, the wheel byte-identical to it), so: the placeholder remedy names the one field
  a draft still refuses on (`S103`); `enrich_module`'s restated-row warning now says the sidecar
  predates 0.7.1 and names `refresh_sidecar` (`S104`), and `module-draft`, `module-start` and
  `SYMPTOMS.md` say the same. Floors `>=0.7.1,<0.8` on both.
- **Registry 0.26.1.** `RegistryError` carries `bucket` and `retry_after` from the `S23` headers;
  `throttle_note` reads them ahead of its endpoint map and says a busy refusal no longer spends an
  `enrich` token. Floor `>=0.26.1`. Both live instances still answered `registry 0.25.2 / format 0.7.0`
  on 2026-09-21.


### Three findings from the ClawBio PGx run (F102, F103, F104)

- **A throttled registry write says which budget it hit.** `targets.throttle_note` suffixes the
  three write arms: a `429` names the bucket (`enrich` for the dry run, `validate`, `publish`) and
  calls it the instance's budget rather than the module's, pointing the dry run's at
  `registry_validate` as a batch's pre-flight; a `503 enrichment_busy` says the instance runs one
  dry run at a time. `registry_check`'s docstring and `module-publish` state the rule and not the
  operator's numbers. No retry inside the tool. Registry-tree `S23` asks for the bucket in `detail`.
- **`enrich_module` names the rows whose coordinate was restated rather than resolved.** A row
  authored with both an rsID and a position comes back `resolved` under `source=authored` with no
  `ref`, `alts` or VRS id, which is every CPIC-drafted haplotype row; the report now says so beside
  the count, with the compile warning it will produce and upstream `S104`. `module-start`,
  `module-curate`, `module-draft` and `SYMPTOMS.md` say what the sidecar carries per shape.
- **A table-level authoring move has a documented record.** `record_override` takes a table's file
  name in `variant_key` with `field` in `{rows, file}`, refuses any other field beside a table name,
  logs it as `table <csv> rows=…`, and `review_queue` lists it as `scope: table` (new `table_scope`
  count) instead of a missing subject. A tool that applies a keep-list is surfaced, not built.

## [0.36.0] — 2026-09-20

### The two PGx cross-checks get tools (F101)

`module-check` taught `just-dna-enricher pgx` and `just-dna-enricher clinpgx check` as bare CLI
lines beside four tools, and `CLI.md` listed them in the wrapped-or-not table with an empty tool
column. Eleven of the thirteen modules in a PGx run carry the three star-allele tables, and none had
an in-surface way to read `function_status` back against PharmVar or CPIC. Found by the dogfooding
seat on the second module of that run; the same parity rule that wrapped three checks at 0.35.0
had left these two.

- **`check_pgx(spec_dir, use, offline, pharmvar, cpic)`** — authored allele functions against
  PharmVar and CPIC. Reports `compared`, `conflicts` field-for-field, `routes` (which leg answered,
  snapshot or live), and the two skip lists apart: `skipped` is a licence refusal, `skipped_offline`
  is no snapshot under the ceiling. Reads `allele_function.csv` and `haplotypes.csv`, never
  `diplotypes.csv`, and the docstring says so. Writes the `licensing.csv` rows and the
  `allele_function` record upstream's pass writes; `attested` is read back from the file rather
  than inferred from the call. **No `mode`**: upstream stores it and never reads it, and a `strict`
  that cannot fail is a gate the surface would advertise and not have.
- **`check_clinpgx(spec_dir, use, snapshot, offline)`** — `pharm_variants.csv` evidence levels
  against the ClinPGx snapshot. `not_checked` carried verbatim as the third value; `snapshot` is
  optional because upstream resolves the cache and provisions one, and the download is gated on
  `offline` the way `enrich_module`'s is. A module with no `pharm_variants.csv` mints no record.
- Both join the `pgx` toolbox group beside the drafters they pair; the group is re-measured.
  `module-check`, `create-module`'s stage-5 row and `CLI.md` name them, and the skills test that
  reads `CLI.md`'s table now fails if either is listed as CLI-only again.
- **Not wrapped yet, and named so it is not forgotten**: `clinpgx check-labels`, a module's drug
  claims against five regulators' labels. It is the third PGx check and is its own unit of work.

### A fresh scaffold no longer dead-ends the drafter it was made for (F100)

Found by the dogfooding seat on the first module of a PGx run: `scaffold_module` with the three
CPIC kinds, then `draft_from_cpic`, failed twice on the scaffold's own output — once on the spec's
`<<REPLACE>>` title fields, whose remedy (*"pass genome_build= explicitly"*) is a CLI flag no tool
here takes, and once on the stub row in `haplotypes.csv`, which the drafter refuses to key against.

- **`scaffold_module` takes `rows=0`** and writes the header line only. Upstream's `stub_template`
  already did; only our `rows >= 1` guard stood between a scaffold and a drafter. `next_step` and
  the docstring say when zero is the right number.
- **Both refusals now reach the caller translated.** `EnrichmentError` and the compiler's
  `DraftError` join the one tuple `_guard` catches, and `_translate` appends the repair this surface
  can make — the spec's three fields, or the stub row — keyed on `<<REPLACE>>` so an authored row
  that fails on type is not called a scaffold stub. Upstream's text is kept verbatim.
- **The order is written where stage 1 owns it**: `module-start` says fill the three title fields
  and never give a drafter's table a stub row; `module-draft` and `SYMPTOMS.md` map both messages.
  Upstream half filed by the tester as format-tree `S103`.

### The table dossiers stop restating the schema, and upstream generates it instead

Upstream's `3e7d6f4` added one generated reference page per table kind and named the reason in its
own docstring: our hand-written dossiers were a release behind — audited at format/compiler 0.6.1
while the tree was 0.7.0, with their own banner admitting the `file:line` citations had drifted.
Nothing read them, so nothing reported the gap.

- **1237 `.py:NNN` citations removed** across 25 files; symbol names kept, because the symbols held
  and the numbers did not. The banner on all 24 stamped dossiers now points at
  `https://just-dna.life/just-dna-compiler/tables/<name>/` for columns, types, requiredness,
  vocabularies and the identity card, with `describe_table` / `describe_machine_table` as the
  in-session answer, and says which half stays here: who decides which cell, what an edit moves, the
  symptom when the table lies. Where the two disagree, the generated page wins and the dossier is
  the bug.
- **Every counted roster was one era behind and is re-measured.** Fact-signature tables six (and,
  elsewhere, seven) → ten; the machine-produced tables `describe_machine_table` answers seven →
  eleven; `_INPUT_FILES` gained `overrides.csv`; `DERIVED_FILES` gained the two clin_sig tables and
  `expression_effects`; `DRAFTABLE` is fourteen names. `LAYOUT.md`'s five sizes were taken on
  registry 0.25.0 and **three of the five moved by 0.25.2** — a patch release — which is the
  argument for running the snippet beside them.
- **`refresh_sidecar`'s refusal for `expression_effects.csv` is rewritten, because both of its
  reasons had expired.** It said *"no pass here derives this table"* one sentence before naming
  `enrich_expression_effects`, and it said a credential-less re-derivation would write nothing and
  make the classification report every real row as withdrawn. Measured: with the key neutralized the
  pass **raises** and writes no file, so nothing is ever classified against a blank; with the key
  present a 4 kb window returned 12,003 rows. What refuses it now is the **query** — a row carries
  `dataset`, the query's date, and no `chrom`/`start`/`end`, `min_score` or `max_rows`, so a
  delete-then-re-derive cannot re-ask the question and could only default to a gene-wide interval,
  a different question at ~47 minutes rather than seconds. The reversal condition moved with the
  reason, `_CREDENTIAL_GATED_SIDECARS` is renamed `_UNREPRODUCIBLE_QUERY_SIDECARS` so the guard
  names what it guards, and the three prose restatements of the expired reason (`overrides.md`,
  `LAYOUT.md`, `F92`) are corrected. `F96`'s header said *Open* above its own *CLOSED in 0.33.0*.

- **Reconciled against upstream's new `docs/TABLES.md`, and two things came back the other way.**
  RM70 shipped in 0.7 — `requires_callable` is on `HaplotypeRow` and `PharmVariantRow` and
  deliberately not on `DiplotypeRow` — while five dossiers still listed it under *what does not
  exist*, one of them contradicting its own 0.7 section two hundred lines up. And upstream's
  `pgs.csv` paragraph says that table reaches the compile licence gate; measured three ways on one
  scaffolded module, it does not — the gate is entirely `licensing.csv`'s, a research-only score
  with an empty ledger compiles clean, and there is no `pgs` member of the `layer` vocabulary to
  file the row under. Filed as format `S101`, tracked as `F99`, and written into `pgs.md` with the
  measurement rather than conformed to.

- **`expression_effects.md` is new**, the last table kind with no dossier. It is the format's first
  *prediction* table and reads differently from every other sidecar: a null `effect_direction` means
  the tissue tracks disagreed rather than no effect, the step from a direction to `risk`/`protective`
  is an authored judgement, filling it makes the module non-commercial with no way to run it
  otherwise, and `refresh_sidecar` refuses it because a row records the query's *date* and not its
  *interval*, so a re-derivation cannot re-ask the question that filled the file.

## [0.35.0] — 2026-09-12

### The 0.7 adoption: PyPI floors, the probes out, and three checks that had no tool

`just-dna-format`, `-compiler` and `-enricher` **0.7.0** and `just-dna-registry` **0.25.2** are all
on PyPI, and both live instances answer `/api/v1/version` with `format: 0.7.0` / `compiler: 0.7.0` /
`registry: 0.25.2`. The `preview-0.7` source overrides are gone; every dependency resolves from PyPI
again.

- **Floors are `>=0.7.0,<0.8` on the three and `>=0.25.2` on the registry.** The floor bump is
  adoption, not hygiene: a registry refuses a client on a different `0.x` minor **in either
  direction**, so the day the instances moved to 0.7 the old `>=0.6.6` floor became the broken end.
  That is registry `S20`'s argument arriving from the far side, and it is why the `<0.8` ceiling
  stays — a floor cannot express *one minor, both ends*. `0.25.2` is verified against the **wheel**,
  because seven of the nine proxy methods landed on their client after the tree was stamped 0.25.0.
- **`F87` and `F77` are both closed**, and the rollout went better than either predicted: the
  instances were deployed *before* the wheels were published, so the write surface never went dark.
  `F77` is closed on the call that produced it — a `studies.csv` carrying `curator` now returns
  `valid: true` with zero findings from the live polygon — never on the handshake, which passed
  throughout the outage it failed to notice.

### The offline ceiling was being held by a missing method

`registry_caches`, `remote_derive` and `remote_draft` gated on `proxy_gap()` and **not** on
`offline`. That held the ceiling only while the installed client could not proxy, so adopting 0.25.2
turned a read and two writes into live requests under a flag that forbids egress — the suite caught
it by making a real `cache_status` call and counting fifteen remote lanes. The read now answers
locally and says the ceiling is why; the two writes refuse, naming what they would have sent. The
three assertions that should have caught this asserted the nulls without asserting the **reason**,
which is now pinned.

### Every capability probe comes out, and one becomes a test

Each probe carried its own delete-condition and none of them was "the floor moved" — it was "the
fact went unconditional", which differs because a symbol can land after its release is stamped. All
were verified against the **published wheel**, and the commands are in the comments that replaced
them. Gone: `proxy_gap()`, `LANES_KNOWN`, `route_for`'s `lanes_known` branch, both guarded
`just_dna_enricher.caches` imports, `CacheReport.proxy_gap`, `CachePlan.lanes_known` and six pytest
markers that skipped nothing. `proxy_gap`'s refusal had to change regardless: it said *"0.25.0 is not
on PyPI yet"*, which is now false.

`PROXY_METHODS` stays and is read by `test_the_floor_buys_every_proxy_method_this_layer_calls`, so a
method retired upstream fails the suite rather than a caller's first proxied lookup — a fact you
cannot generate is guarded by a test, and the test's subject moves rather than the test being
deleted. `KNOWN_REGISTRY_LAG` is empty for the same reason and a name returns only with its `S<n>`.

### Three checks upstream ships that had no tool here

`check_acmg`, `check_repeat_bands` and `check_literature_coverage`, in a new `catalogue_checks`
group. `check-acmg` was reachable only as `registry_check(acmg=True)` — a registry round-trip, a
`target` and a token, to answer a question about a directory on this disk — and the other two not at
all.

**`check_repeat_bands` is what makes this a bug rather than a gap**: `draft_from_strchive` *writes*
`repeat_alleles.csv` from the STRchive catalogue and nothing checked one against it. The surface
named a step it could not finish, and every test passed throughout.

Wrapping found what filing would not have: **`AcmgReport.clean` is `True` on a run that consulted no
list**, because it is `not mismatches` and an unchecked verdict is not a mismatch. Filed as
format-tree `S100` the day it was found. Our tool re-derives `clean` and `checked` against `version`,
reports null where no list was read, and says why in `skipped`.

`test_every_enricher_check_command_has_a_tool_or_a_written_reason` enumerates the enricher's
`check-*` commands plus `litvar` from the installed Typer app and fails on one with no tool in a
toolbox group — so the fourth gap fails the suite instead of waiting for a dogfooding run.

751 tests pass, zero skips, ruff and pyright clean.

## [0.34.0] — 2026-09-12

### Parity with upstream's drafting surface, and a guard that keeps it

**Upstream ships seven `*_draft.py` providers and this plugin exposed three.** CIViC, MITOMAP,
PubMind and STRchive had no tool for several releases and nothing said so, because the gap is only
visible from outside the code. The plugin is the **only** user-side exposure of the toolchain — a
library and a CLI reach nobody driving an agent — so an unwrapped source is a capability that does
not exist for a user. Parity is now the stated default (CLAUDE.md §5), and abstention is what needs
a written reason.

- **`draft_from_civic`** — CC0-1.0, expert-curated. Its `source_findings` carries the **refutations
  recorded beside the claims they refute**, which is what `direction=contested` is for. Nothing is
  auto-resolved.
- **`draft_from_mitomap`** — CC-BY-3.0, the only source here for mtDNA. Surfaces MITOMAP's **stale
  identities** (the `S41` shape: a re-draft converges to *0 missing, N stale* rather than to
  nothing), its indefinite alleles and its bracketed withholdings.
- **`draft_from_pubmind`** — and it **always skips today**, which the description says outright.
  PubMind's terms are null and upstream refuses an unestablished source under every declared use;
  measured on all three values and asked upstream as `S99`. Wrapped anyway, because a named refusal
  beats silence and it starts working the day terms are recorded.
- **`draft_from_strchive`** — MIT, and the only drafter that writes a **binning** table. A repeat
  locus is a count with thresholds, not a variant with a genotype; drafting HTT into `variants.csv`
  is the mistake it prevents. Reports the **contested** loci, where published thresholds disagree.

`DraftResult` gains `candidates`, `withheld` and `source_findings` — a source that offered 400 rows
and wrote 12 is not the same module as one that offered 12, and only those fields tell them apart.
`candidates` is `null` rather than `0` where a drafter does not report one.

**The guard is the deliverable, not the four tools.**
`test_every_upstream_drafting_source_has_a_tool` reads the provider roster off the **installed**
enricher and fails on one we do not wrap, with an `UNEXPOSED_DRAFTERS` escape that requires a
written reason — "not exercised yet" explicitly is not one. Verified in both directions: it fails
on a simulated eighth provider, and it fails on an empty enumeration rather than reading "upstream
ships no drafters" as a pass. A first cut asserted `site-packages` in the resolved path and broke on
this very branch, where the packages are deliberately editable installs from `../just-dna-format`.

### A skip that blamed the licence when the cache lane was missing

`skipped` means "nothing was fetched", and upstream sets it for **more than a licence refusal** —
STRchive sets it when no catalogue is provisioned. We reported every skip as *"your declared use
does not satisfy this source's terms"*, which sends an author to argue with a licence gate when what
they need is to build a snapshot. Caught by actually running `draft_from_strchive` against a machine
with no STRchive lane.

The reason is now **decided** rather than inferred, by asking the same public predicate the drafter
asked — and that predicate has **three** outcomes, not two: a reason string, `None` to proceed, and a
*raise* for the direct contradiction of a no-sale source against a commercial declaration. Handling
only the first two reported the clearest licence problem there is as "not a licence problem"; the
existing `test_a_licence_refusal_is_reported_not_raised` caught that within a minute of it being
written.

### Also

`refresh_sidecar`'s refusal for `expression_effects.csv` still told authors to run the enricher CLI
directly, a release after 0.33.0 gave them a tool. It names `enrich_expression_effects` now, and
warns that the sidecar merges rather than clobbers.

## [0.33.0] — 2026-09-12

### The AlphaGenome surface the plugin named and had no tool for

0.7's headline consumer-facing feature is `just-dna-enricher alphagenome expression`, and the MCP
surface wrapped none of it — while `list_tables` listed `expression_effects.csv` among the sidecars.
The surface named a table an author had no way to fill, which is the defect the tier removal in
0.21.0 existed to stop: **the surface taught a step it could not run.** Found by building a real APOE
module with it (`F96`), which meant driving the enricher CLI by hand — the ad-hoc route the product
exists to remove.

- **`enrich_expression_effects`** fills `expression_effects.csv` for an interval. Corpus-sized and it
  says so: a whole gene plus its attribution flanks is ~3.1M SNVs and about 47 minutes, so
  `chrom`/`start`/`end` take a window instead. `use` defaults to `non-commercial` because AlphaGenome
  **Atlas** output is non-commercial-only, and the report says outright that running it binds the
  whole artifact to `commercial_use=false`. `offline` is a **refusal**, not a no-op — there is no
  snapshot lane, so the question is not asked rather than answered from a cache.
- **`top_expression_effects`** reads the sidecar back strongest-first. The pass answers for every
  scored variant in the window, so a 4 kb query returns ~12,000 rows and a gene-wide one millions;
  without this an author has no way to find the handful worth reading, which is exactly the ad-hoc
  polars script the dogfooding run had to write. Rows where no track agreed keep a null
  `effect_direction` and are **counted in `direction_unknown` rather than dropped**.

**Neither tool takes the step from a predicted expression direction to a clinical one**, because
upstream's own field documentation says that step is not derivable — *raising a gene may be good, bad
or neither*. Both say so, and `skills/module-enrich/GUIDE.md` carries what to do if you take it
anyway: name the basis in the conclusion, set `method` and `stat_significance=unknown`, log it with
`record_override`, and do not invent a `studies.csv` row.

### A directional claim is a clinical claim, whatever column it arrived in

`audit_module`'s `clinical_claims_without_studies` reads `clin_sig` and headlined its result as *"no
row in this module asserts a clinical significance"*. A module asserting `state=risk`,
`direction=risk` and a non-zero `weight` with no paper anywhere came back **clear** — §8's first prose
trap in our own code, found by writing a module shaped to trip it (`F98`).

**`directional_claims_without_studies`** asks it per row and per variant: does a study name *this
row's* variant. The sibling clears as soon as `studies.csv` has any row at all, which passes a
thousand-row module carrying one citation. Its headline now names the column it reads.

**The first cut was wrong in both directions and the reference corpus caught it**, which is the only
reason it is trustworthy. Over 21 real modules it fired four times and two were its own join failing:
`mt_common_deletion` spells its contig `chrM` where its studies say `MT`, and a hand-rolled
`lstrip("chrCHR")` folds those apart — the whole signal inverted by a spelling, now
`normalize_chrom`'s job. `cyp2d6_structural`'s CNV spans an interval its study cites a point beside,
so symbolic alleles are set aside **and counted**: a row that could not be assessed is not a row that
was cleared. Three fire now, all verified true by grep — two uncited directional rows in upstream's
own reference examples, plus the six in the module that prompted this.

### Filed upstream

**`S98`** — `alphagenome expression` writes `expression_effects.csv` and only then records its licence
row, so an invalid `licensing.csv` leaves 12,003 rows of non-commercial-only Atlas output with no
licence record while the command exits `EXPRESSION FAILED`. It contradicts 0.7's own §2.7 and
reproduces every time on the default path, because a scaffolded module carries a `<<REPLACE>>` licence
stub. Our half is `F95` and the symptom entry in `SYMPTOMS.md`.

`F97` — `atlas generate` failing in an editable install with a bare `CalledProcessError` — was
**fixed upstream at the root** the same day: `atlas_protos.py` now catches the missing `grpcio-tools`
and names it. `grpcio-tools` stays a dev dependency here because an editable checkout still has to
generate the bindings a released wheel ships.

## [0.32.0] — 2026-09-11

### Five lanes nobody may publish, priced before anybody is asked

Ten of the fifteen snapshot lanes are published parquet: a pull, or a registry acting as a caching
proxy for a box that holds none of them. **Five are not ours to publish, and each carries the reason
in `lane.unpublished`** — PharmVar's bulk data is behind a personal key, PubMind's ANNOVAR source
states no terms, NCBI states a policy rather than a licence for MANE, the ACMG SF list is Elsevier
supplementary material, and `mitomap_miss` is a join nobody distributes. For those five there is no
pull and no proxy: building locally is the only route there will ever be, and together they are
**about 15 MB**. Pre-building them beats spending a metered round trip per question for the rest of a
session.

`provision_caches` prices that and, on a yes, does it. The route is never ours to choose — upstream's
`prepare_lane` already encodes the ladder (pull what is published, build what is not, say why when
neither), licence check included, so this calls it rather than restating it. What is ours is the part
upstream does not answer: **does it fit, what does it cost, and should the author be asked at all.**

**The offer has two numbers, because a derived lane's price is dominated by a parent it pins.**
`mitomap_miss` is a megabyte built and pins ClinVar, which is 300 MB to pull, so "about 15 MB" is
true of the build and false of the session. `prewarm_build_mb` and `prewarm_pull_mb` are reported
apart: somebody who said yes to 15 MB did not say yes to a third of a gigabyte. Neither number means
*no network* — four of the five fetch their own inputs, they just do not keep them, which is why
`dry_run=false` is refused under `JMC_OFFLINE`.

**No lane declared its size** — `CacheLane` carried fifteen fields about whether and how and none
about how much — so `_LANE_KB` is measured, dated and carries the `du` that produced it, and a
present lane reports what it *actually* measures beside the estimate rather than instead of it. Asked
upstream as **`S97`**, for an order of magnitude on the lane, and **answered in their tree the same
afternoon**: `CacheLane.approx_mb` and `provisioning_closure(lane)`, the second walking parents
transitively. Both are read where the install has them and our table is the fallback, with
`estimate_basis` naming which answered — gated on the **release**, not on the symbol, because
`main` installs from PyPI where the whole `caches` module is absent (`F94`).

### Not asking is a feature, and three shapes of it

- **An unset cache directory withholds nothing.** Requiring `JUST_DNA_PIPELINES_CACHE_DIR` first was
  a developer's mindset wearing a prompt — nobody configures an environment as their opening move, and
  it made the offer conditional on the one thing an author has no reason to have done. Unset is a
  **default**: `cache_dir` names where the lanes already resolve, the 15 MB set fits there, and `fits`
  declines per lane on a cramped volume. What does withhold is a location that cannot be *written* —
  `cache_dir_usable` is three-valued and `False` names the obstruction with the one `.env` line that
  moves it, which is a fix rather than a prerequisite. (Some boxes keep a read-only file at the
  platformdirs path on purpose, so an unconfigured run raises instead of filling the root filesystem;
  that is the case this state exists for.) Free space is read at the nearest *existing* ancestor and
  stops before `/`, so a variable pointing into an unmounted volume reports null rather than the root
  disk's number — a number from the wrong volume is worse than no number.
- **A lane that does not fit is reported with both numbers and never offered.** Ensembl's 14 GB on an
  8 GB volume is the canonical nag; the answer is a bigger volume, not a smaller ask, so it is said
  rather than silently dropped. `fits` is three-valued: an unpriced lane and an unreadable disk are
  both `None`, and neither is a lane that failed to fit.
- **A declined small offer is never escalated to the big one.** The full surface needs the small set
  *satisfied* — accepted, or on disk with nothing left to build — not merely unrefused. A refusal
  answers whether they want caches at all, and coming back with a bigger number is what gets a
  first-run prompt turned off for good. `JMC_CACHE_PREWARM` / `JMC_CACHE_FULL` record it, three-valued
  either way: null is *not asked*, false is *asked and declined*, and **recording the refusal is the
  half that matters**.

Above a documented ceiling a lane is reported with its price instead of offered, even where it fits:
AlphaGenome's AVI artifact is 88.5 GB behind a sign-in whose eligibility clause bars classes of
holder outright, taken under the operator's own acceptance. A prompt cannot accept terms for
somebody. It is provisioned only when a caller names the lane.

The offer joins `skills/module-start/GUIDE.md` beside the contact-address question and inherits its
discipline exactly: ask once, only when nothing is answered, write the answer into `.env` and nowhere
else, and never raise it again.

## [0.31.3] — 2026-09-11

### A check that ran, was attested, and reached nobody

`check_identifiers` grew a fourth leg upstream (enricher RM163): `check_pgs` defaults **true** on
the pass *and* on `verification_records`, so every run of this tool was putting authored `pgs_id`
accessions to the PGS Catalog and writing a PGS record into `verification.json` — while the answer
reached **no field of our report**. The module was attested as having had its accessions checked and
could not tell you the result. That is the vacuous-green shape one layer up: the record is true and
says nothing, which is worse than the leg not running.

Wired through on the same three-valued terms as the other two halves: `pgs_tally` (`known` is the
clean state; **`unrecognised` is the Catalog holding no score under a shape-valid accession**, which
is the finding `^PGS\d+$` cannot make), `pgs` withheld to the flagged records unless `detail`,
`pgs_drift` naming both values and applying neither — the Catalog re-releases, so the row may be the
current side — `pgs_release` so a drift line stays re-checkable, and `pgs_check_skipped`, which is
deliberately separate from the gene and trait halves because an outage at the Catalog says nothing
about HGNC or OLS4. `check_pgs` is now an argument, and turning it off makes the record say *not
asked* rather than making the half pass.

**A test had been asserting the old shape.** `test_both_halves_off_is_refused_before_any_socket`
passed `check_genes=False, check_traits=False` and asserted *"no question to put"* while the PGS leg
was still running on upstream's default — so it certified an empty run that was merely narrowed. It
now turns all three off, and is named for three halves.

### Two dossier markers settled on measurement

`pgs.md`'s ROADWORKS said *"nothing anywhere resolves a `pgs_id`"*, which was true when written and
is now false in both halves — **inverted to ✅ FIXED** with what is still true kept (`fully_resolved`
on a `pgs`-only module is structural). `verification.md`'s was **narrowed**: our `close_module` does
carry `dropped_checks` through, so *"only the CLI says so"* is no longer whole — what stands is that
it is not a compile warning and nothing reaches `manifest.verification`.

Found by auditing the dossiers' 29 markers rather than the 77 the first count reported: two of every
file's four hits are the legend, which is a haystack-shaped miscount of exactly the kind §6 now warns
about.

## [0.31.2] — 2026-09-11

### What was consulted is a label on both sides, and the field that changed meaning kept its name

The enricher adopted our `S93` by **splitting** `VariantHint.checked` rather than scrubbing it (their
RM205): `checked` is labels only — `ensembl`, `clinvar`, `ensembl-live` — and `snapshots` is the
label → path map, *"the one place a path lives in the payload, so a host that does not want to publish
its layout drops this field"*. This layer **is** such a host, so `snapshots` is never carried across
the boundary and `VariantLookup` has no field for it.

**The hazard was that the meaning moved under an unchanged name.** Before the split, `checked` mixed
`str(reference)` — an absolute snapshot path — with live-source labels, and our local branch emitted
that mixture verbatim. `routing._labels_only` now reverses the producer's own map where there is one
and keeps the entries that are already labels; **a bare path on a pre-split enricher is withheld
rather than guessed at**, which loses nothing, because *a snapshot answered* is already said twice
over by `route.answered_by` and by the enricher's own findings. Two tests, one of them asserting the
shape (no separator can appear) rather than a known string, so it fails earlier than a match would.

### A table the run could not produce is a question, not a clean result

The registry's derive archive now reports `files_absent` in its `check.json`, which closes the gap we
asked them about: a pass gated on a credential the deployment lacks **writes nothing and records no
reason**, so the archive could enumerate the absence but not explain it. `DerivedTreeReport` gains
`not_produced`, and it is three-valued for the reason that matters — `null` means the archive carried
no report, so the question could not be put, and collapsing that into `[]` would report an old
deployment's silence as a clean run.

It stays out of `decisions`, which is at row grain, and the `next_step` sentence names **both**
readings, because upstream deliberately names neither: a gated pass, or a snapshot this deployment
lacks, with `registry_caches` answering only the second. A third party's bytes, so a report that is
not JSON, not an object, or carries the key as something other than a list answers *it did not say*.

## [0.31.1] — 2026-09-11

### A derived table lands on the spelling the author already has

`remote_derive` asked `sidecar_write_path` with the filename the archive uses, and that is not how
the helper follows the file you read: `SIDECAR_SPELLINGS` is keyed on the table key `sources.csv` —
the name `sources.parquet` and `manifest.sources` keep — so asking with `licensing.csv` finds no
alias at all. On a module carrying the deprecated spelling the write created the **second** copy,
which the next upload refuses rather than merges.

**The write was the loud half. The read failed silently**, and that is the one that matters: the
displacement diff looked for `licensing.csv`, found nothing, and reported no rows leaving the table
while the replacement went ahead under the other name — the exact silent wrong write the capture rule
exists to prevent. Fixed by translating filename → table key through their own map (`_dest_for`), so
a second aliased table costs no edit here. A spec already carrying **both** spellings is now a
refusal passed through from upstream's `SidecarCollision` before anything is written, because two
copies of one table are two claims and neither can be preferred.

So the third case in 0.31.0's capture rule below is **closed rather than surfaced**: the residual
list is a pass that could not reach its source, and the concordance pair.

**Filed as format-tree `S96`, and answered within the hour — their RM224, in the uncut 0.7.0.**
`sidecar_spellings` now normalises through a filename → key map published as `layout.sidecar_key`, so
every caller is right for either spelling and their reply says *"delete the shim."* It stays: our
floor is 0.6.6, `main` installs from PyPI, and a fix in a sibling checkout is not a fix our users
have. The test that announced the turnover was **reshaped rather than deleted** — it probes for
`sidecar_key` and asserts the matching upstream answer either way, so a third behaviour fails instead
of being absorbed. `F93` carries the deletion trigger.

### `expression_effects.csv` earns a refusal with a third reason

`S22` closed too: it is a fact table, it never touches `content_signature`, and the registry carried
the name into all three rosters the same afternoon — so a publish no longer drops it and
`registry_lag()` is empty on this branch. **Our roster guard went red naming it**, which is the guard
working rather than breaking: *a new fact table must fail this suite, not be silently unrefreshable*.

It gets an `UNREFRESHABLE` entry, and the reason is neither of the two that were there. `sources.csv`
is refused because nothing can put it back; the concordance pair because its producer rewrites both
tables whole. This one has a producer that works — and it is gated on an AlphaGenome Atlas credential
and a declared licence use, and nothing here wraps it. Delete-then-re-derive on an install without
that access writes **nothing**, and the classification afterwards would report every real row as one
the source withdrew: §2's *never classify against a partial re-derivation*, exactly. The bytes would
come back from the capture and the author would still be handed an answer about the credential rather
than about the source. The refusal names `just-dna-enricher expression` instead, and the reversal is
a tool rather than a roster line.

## [0.31.0] — 2026-09-11

### Two-way mode: thick where the snapshots are, thin where they are not

**RM30**, and the largest capability this plugin has been handed since publishing.
`just-dna-registry` 0.25.0 turns that service into a **caching proxy**, and its changelog names this
plugin as the consumer it was built for: *"it has the enricher package — it calls these drafters as a
Python API already — and what it does not reliably have is the snapshots."* Fifteen lanes, the
Ensembl one about 14 GB, and the compiler never fetches — so the authoring half of the ecosystem was
available only to whoever had already downloaded it.

**Decided with the owner, four answers, none of them re-litigated below.** Auto **per lane** with an
env override; landing on `main` behind a capability probe; remote derive **captures first and
surfaces the collision**; and no `target` in a proxy signature, which the producer measured at our
asking — none of their drafts/hints/caches routers reads `is_test_instance` or `settings.mode`.

**`answered_by` has four states and each is a different fact.** `local`, `registry`,
`local_online_after_registry_miss` — the proxy had no snapshot either, the egress was ours, and the
values may look identical to a snapshot answer — and `unrouted`, for a tool whose sources publish no
snapshot at all, where calling it `local` would claim a snapshot answered it.

**Local lane presence is three-valued, and that is the part that took the work.** The lane registry
is a whole module 0.6.6 does not ship, so the import is guarded — §2's one exception — and an
unguarded one does not fail as a missing attribute: it takes the server down on every install that
has not upgraded. `()` there means **cannot ask**, never *no lanes*. So `local_lane_presence()`
returns `None`, `LaneStatus.local` and `CacheReport.local_count` are nullable, and `auto` on that
toolchain routes **local** with the reason stated — routing out on an unanswerable probe is a guess
dressed as a measurement. `registry_caches` still answers there, from the instance's rows, which is
precisely the install the proxy exists for.

**Three tools, and the line between them is who sends the module.**

| | |
|---|---|
| `registry_caches(target)` | which lanes are here and which are there. **Target-required**, like every catalog read: two deployments provision independently. Anonymous, one request |
| `remote_derive` | the registry enriches your spec and hands the `derived/` tree back — `resolution.csv` above all |
| `remote_draft` | drafting on a box that holds the snapshot, and **four of its seven sources have no local tool at all**: `pubmind`, `civic`, `mitomap-miss`, `strchive` |

Reads route themselves. **The two that upload the module never do** — every authored CSV,
`module_spec.yaml` and the `logs/` subtree go up, which is outward-facing and not a thing a tool may
decide on the author's behalf to be helpful. The reversal recipe is in `routing.py`'s docstring.

**`remote_derive`'s capture rule generalises `refresh_sidecar`'s, through the same two functions
rather than a second copy.** Measured before it was designed: `gather_spec_files` uploads the
existing sidecars and the server runs the enricher's own merge, so a hand-curated `source="manual"`
row normally survives the round trip. Normally is not always — a pass that could not reach its
source, the `licensing.csv`/`sources.csv` collision the archive's own note warns about, and the
concordance pair, which is rewritten whole. So `dry_run` defaults **true** and reports every row the
incoming tree does not carry, as a decision line and never an applied edit. **A capture that fails to
verify aborts the whole install**, not one file: a `resolution.csv` from this run beside a
`frequencies.csv` from the last describes no module that ever existed.

**`lookup_variant` is routed, and it uses the batch with one key rather than the single form.** Not
politeness — an online single lookup egresses *unconditionally*, because dbSNP merge status has no
snapshot in that tree; the batch runs the offline pass over every key at zero cost and goes online
only for misses. `frequencies=true` falls back to the single form, which is refused in a batch
outright at six seconds per key. The hint models are **theirs, not the enricher's**, so a translation
is owed and is not optional: `rsid_status` is flattened, `checked`'s absolute snapshot paths become
`cost.served_from` **lane names**, and `ambiguous` — a `@property` upstream, which does not survive
serialization — is a real field there. `cost.charged` is surfaced, and an **empty `charged` is the
product**: it is what teaches a caller their traffic is free.

**Three tools say they have no thin path**, because `/derived` runs what a publish runs and not what
`/check` runs: `enrich_facts`, `enrich_literature_pass` and `enrich_gwas_effects` are opt-in check
passes — egress spent on a verdict rather than on the bytes a compile needs.

**There is no eighth rule in `server.INSTRUCTIONS`, and the budget is why.** One was written and
taken back out: the host keeps 2048 characters, this sits at 2012, and a 254-character rule pushed
the *registry* rules off the tail — which is exactly what gets dropped without an error. The reason
is now a comment above the constant, so the next attempt starts from the measurement. The split is
taught in `module-101` and `module-enrich` instead, and `registry_caches`' docstring opens with *ask
this first*.

**There is no instance anywhere, and this says so rather than implying it.** Both live boxes answer
`format: 0.6.1`, nothing listens locally, and our venv has no `fastapi`, so an in-process ASGI run
was not available either. **These routes have never been exercised over a network by anyone** — only
through the producer's `TestClient`. Built and tested against the shapes, with the double at the
`RegistryClient` method, which is the socket and the one boundary this suite may exclude. Deployment
is gated on the same sequencing as our `S20`: format 0.7 on both instances *before* 0.25.0 reaches
PyPI.

**Measured on both toolchains from one commit**: 697 passed on format 0.7.0 + registry 0.25.0 from
the sibling trees, 681 passed / 16 skipped on the PyPI 0.6.6 + 0.18.2 that a user installs today.
Every skip names the symbol it looked for.

## Unreleased

### The 0.7 integration audit: a guard that inverted, a lock that moved, and two calls we were not making

**RM29's second half** — reading format's settled `SCHEMAS.md` / `COMPILER.md` / `ENRICHER.md` and
`INTEGRATION_0_7.md` § 2.4–§ 4 against our own surface. Four things on our side were wrong or missing.

**`gene_metrics.md`'s 🚧 ROADWORKS had inverted and was teaching the wrong test.** It said *never write
`if row.constraint_flags:`*, with the 96.1%-of-snapshot-rows measurement attached. Format `RM110`
normalized the column, and **measured here on the installed 0.7.0**: `"[]"` → `None`, `""` → `None`,
a JSON array literal → pipe-joined. So that test is now the right one. Two things make the fix bigger
than it looks — it is normalized **on the model**, so a row an older enricher wrote reads correctly
without re-deriving, and it moves `gene_metrics.signature` and `artifact.digest` on any module
compiled from the gnomAD v4.1 snapshot, which is the correction arriving rather than drift. **The half
a model cannot fix still holds**: read the CSV yourself with `csv.DictReader` and `"[]"` is still on
disk. The old guard is kept, marked as correct under 0.6.x, with the one-line call that tells you
which model you have.

**`enrich_module`'s docstring claimed a refusal that is now upstream's.** Since 0.7 `enrich()` takes
an advisory `flock` on the spec directory (`transaction.spec_lock`), so it excludes another *process*
and not only another call of this tool — and on a filesystem that will not take the lock it warns and
proceeds unexcluded, which is a real state to say out loud rather than a theoretical one.

**Two upstream calls we were not making, both closing a known gap.** `base.field_first_seen` reads a
column's release of origin off the field itself, **per `(model, field)`** — `curator` is on
`VariantRow` from 0.2.0 and on `StudyRow` only from 0.6.5 — which is exactly what separates the two
readings of `Extra inputs are not permitted`: a real current column the server has not heard of, or a
typo. `SYMPTOMS.md`'s entry for that message now carries the call, and `None` from it means the
spelling is the problem. And `release_records.needs_recompile` answers *must I recompile* per axis in
three values **over the interval** rather than one release's notes, which is `module-revise`'s whole
question; its section says so, with the measurement that matters — `0.6.1 → 0.7.0` answers
`complete=True`, `0.5.1 → 0.7.0` answers `complete=False` with `content_signature: None`, and
`lactose_tolerance` on production is stamped `just-dna-compiler 0.5.1`, so the incomplete case is the
ordinary one for an inherited module. Not wired into `compare_to_published`; that is a roadmap item,
not a docstring.

**Two symptom entries for refusals a 0.6.6 spec did not have.** `RM207` — a `resolution.csv` row
recording `rsid_status=withdrawn` now refuses at `validate` in **both** modes, so a spec that passed
before can newly fail, and the sharper case is an *expanded* variant carrying one, which used to
compile clean and was never legal. And `.<name>.staging/`, which is work in progress rather than
litter.

**Four discrepancies reported to the format tree by message rather than as an `S<n>`**, because they
said `INTEGRATION_0_7.md` was being corrected that day: `ARTIFACT_PARQUETS` is **23** where § 2.2 says
22 (the AlphaGenome round landed after the count); `VALID_WARNING_CODES` is **73** where § 2.4 says 72
and § 3 says 71 — three numbers for one quantity in one document; `OVERRIDABLE_TABLES` names
`expression_effects.csv` while § 2.3's covered set does not; and § 1 / § 2.5 still called `RM143`
uncommitted where § 5 has it shipped.

**Two workspace facts corrected, both of which had been wrong in a way that only bites when a path is
recorded.** `/data/sources/just-dna-registry` is the real directory and `../just-dna-marketplace` is
a **symlink** to it — CLAUDE.md § 11 said there was no such directory. `uv` resolves the symlink, so a
source override written with the old name installs from and reports the new one. And the
`preview-0.7` note's claim that a branch→main merge *should conflict* on the overrides hunk was wrong:
it never conflicted, the block was deleted on `main`, and the branch had quietly become a strict
ancestor.

### The 0.7 authored surface reaches the skills, and the registry joins the preview overrides

**RM29.** Sixteen authored fields arrived in format 0.7 and none of them was taught. The list is
**walked from `json_schema_extra["first_seen"]`** over every authored model rather than read off a
changelog — 53 fields stamped `0.7.0`, of which 16 are authored: `StudyRow.statistical_test`,
`.confidence`, `.confidence_unit`; `HaplotypeRow.requires_callable`;
`PharmVariantRow.requires_callable`, `.pmid`; all nine of `OverrideRow`; and
`ModuleSpecConfig.authority_precedence`. **Read the key as `first_seen`, not `since`** — `since(…)` is
the helper that writes the marker, and reading for a `since` key returns zero fields and looks like a
clean release.

`authority_precedence` is the one a per-table sweep cannot find: it is authored in `module_spec.yaml`
and belongs to no dossier. Independently confirmed against the format tree's own walk, which returned
the same sixteen.

**Two new dossiers, and `overrides.csv` is the one that is not a column list.** It is an authoring
*mechanism* — a declarative correction laid over a derived table at compile time, carrying the reason
— and this plugin had code for the adjacent thing (`record_override`, `logs/authoring.log`) while
teaching neither. `references/overrides.md` covers the three asymmetric operations, the required
`reason` and why it sits outside `content_signature`, the no-op silence that is forced rather than
tidy, the reachable/unreachable split on an `update` that matched nothing, and the one vindication
signal in the format. `references/clin_sig_concordance.md` covers the concordance pair — **two tables,
one dossier, because the join is the point** — including the two verdicts that are two questions and
why `unchecked_count` beside a shrinking row count is an outage rather than progress.

**A table this pass deliberately did not teach.** `expression_effects.csv` is in the compiler's
`DERIVED_TABLE_MODELS` and `ARTIFACT_PARQUETS` (**23**, not the 22 `INTEGRATION_0_7.md` § 2.2 states)
and in **none** of the registry's three rosters, so a server-side rebuild drops it. Filed as
registry-tree `S22` the moment it was found; carried in `LAYOUT.md` as 🚧 ROADWORKS with the guard
stated, and as `F92`. `F88` closes: the overlay is recognised *and* in `SIGNATURE_INPUTS` from
registry 0.25.0, so `module-curate` gained *the third option* — the step that finding said was owed.

**`refresh_sidecar` refuses the concordance pair, with a reason that is not the licence rows'
reason.** `sources.csv` is refused because nothing can put it back. These two are refused because
there is nothing to protect: their producer replaces both **whole** by design — a subject the
authorities stopped contesting has to *leave* the record — and the judgement about a contested
subject goes in `overrides.csv`, never into these files. So a capture would protect nothing and the
classification afterwards would call every row withdrawn or added on every run. The refusal names the
route that works: `enrich_module`'s clin_sig leg.

**Counted claims in `LAYOUT.md` and `module-tables/GUIDE.md` became calls.** *Twenty-four tables*,
*12 names*, *9 names*, *the 7 fact tables*, *it answers seven* — five of those were already stale, and
two packages on two release cadences fill them. Each is now the command that answers it plus a dated
measurement.

**Four SYMPTOMS entries and one staging note.** The overlay's two file-level refusals (including the
two-spellings case, where matching canonicalized and grouping did not), the silence a no-op leaves,
the one recorded finding `strict` refuses on (`genome_build_agreement`, format `RM143` — an exception
on internal-consistency grounds that does **not** move the strict line), and `.<name>.staging/`, which
is work in progress rather than litter: a killed run leaves it either way and the next run resumes
from it.

**`preview-0.7` gained a fourth source override.** `just-dna-registry` editable from
`../just-dna-marketplace` (a symlink to the real `../just-dna-registry`) — its unreleased 0.25.0 is
what carries all three roster additions, and it declares `just-dna-format>=0.7.0` itself, so the two
overrides have to travel together. The branch had become a strict **ancestor** of `main`: `da26a3d`
deleted the sources block there and the hunk never conflicted, which is the opposite of what the
branch note predicted.

**Measured on both toolchains from one commit**: 667 passed on format 0.7.0 + registry 0.25.0 from the
sibling trees, 657 passed / 6 skipped on the PyPI 0.6.6 + 0.18.2 that `main` installs. The overlay
test carries a second marker for that reason — `needs_overlay` is a compiler capability and
`needs_kept_overlay` a registry one, and neither implies the other, because format 0.7 beside a PyPI
0.18.2 becomes a real combination the day 0.7 is cut.


### 0.7 adopted, and a `<0.8` ceiling so cut day is not an outage

**Merged from `preview-0.7`. The version is not bumped**, and the floors stay `>=0.6.6`, because 0.7
is not cut — moving a floor to an uncut release publishes a lie.

**`main` installs from PyPI; the preview lives on the branch.** `preview-0.7` carries a
`[tool.uv.sources]` block taking `just-dna-format` / `-compiler` / `-enricher` editable from
`../just-dna-format`'s 0.7 branch, and **that block is deliberately absent here** — a source override
pointing at a sibling checkout makes a clean install resolve to a path nobody else has. Enter the
preview with `git checkout preview-0.7 && uv sync`, and leave it the same way.

**Editable means the branch tracks their HEAD, so a commit there is a measurement and not a pin**:
first measured at `f4a9b14`, gates last green at `67db26c` — which moved seven times during one
session, twice because of notes filed from it.

**Everything below is verified on both toolchains from one commit**: 662 passed against the 0.7 tree,
and **657 passed with 6 skipped** here on `main` against 0.6.6 from PyPI, which is what a user
installing today gets. (Re-measured 2026-09-11 after the AlphaGenome sync: 663 on the 0.7 tree, 657
plus the same 6 here — the CLI guard runs on both, since a document naming more commands than the
installed toolchain ships is the safe direction.) Every skip names the symbol it looked for rather than a version:

```
tests/test_authoring.py:512  installed compiler does not draft overrides.csv (RM124)
tests/test_passes.py:1073    installed enricher has no progress callback (RM128)
tests/test_passes.py:1090    installed enricher has no progress callback (RM128)
tests/test_pipeline.py:33    installed format predates 0.7 (no OUTSIDE_CONTENT_IDENTITY)
tests/test_pipeline.py:206   installed compiler writes no warnings_summary (RM131)
tests/test_pipeline.py:240   installed compiler writes no warnings_summary (RM131)
```

The day 0.7 lands, those six start running and nothing else changes — which is the property that made
the merge safe, and it was measured in a throwaway worktree before it was claimed.

The point of the branch is to find integration problems while they are still cheap to move. **Six
notes filed; all three into the format tree were answered, fixed and verified within a day, and that
inbox is empty again**: `S87` → `RM180` (an overlay's `reason` is out of `content_signature`),
`S88` → `RM183` (`needs_recompile` answers the unknown arm on an unstamped compiler version instead
of raising `AttributeError`), `S89` → `RM184` (`CacheLane.env_var`). **Still open, all three with the
registry**: `S19`, `S20`, `S21`. Carried here as `F87`–`F91`, of which `F89`, `F90` and `F91` are
closed.

**The cadence is the thing to plan for rather than a surprise.** `S87` was filed, answered, decided
with the maintainer, shipped and re-verified inside two hours — so a status line written at filing
time was stale before the session ended, which is exactly what
`docs/just-dna-format-pending-fixes.md` warns about and the reason this branch re-reads both inboxes
before quoting its own state.

**`registry_health` reports the format contract, and that is the shipped change.** Running 0.7 against
the live instances, `registry_check` and `registry_validate` return
`HTTP 409: just-dna-format contract mismatch: server 0.6.1, client 0.7.0`, while health, search,
whoami and get_module all answer normally — upstream's guard runs on the guarded calls only. So the one
tool an author runs to ask *can I work with this instance* was reporting `status: ok`,
`mode_matches_target: true` and nothing about the number that decides it. It now carries
`server_format`, `client_format`, a tri-state `contract_compatible` and upstream's own sentence;
`skills/module-publish/SKILL.md` and `SYMPTOMS.md` say to read that field rather than `status`. `F87`.

**Two restated vocabularies went stale in one release, and now a test says so.**
`VALID_DIRECTIONS` gained `contested` (their RM150), which made `describe_table`'s own docstring wrong
— the tool whose whole claim is that it generates vocabularies had four of the five members typed into
its description — and the `activity_phenotype` dossier with it.
`test_no_shipped_prose_enumerates_a_closed_vocabulary_upstream_owns` walks every `.md` and `.py` under
`skills/` and `src/` for a line naming *all* the members of any `vocab.VALID_*` set, and found two more
nobody was looking for (`VALID_AUTHOR_ROLES`, `VALID_RESOLUTION_STATUS`). Naming a member to make a
point is still fine; listing the set is the claim that rots.

**`overrides.csv` is answerable and deliberately not taught.** The overlay is draftable in 0.7 (RM124),
so `list_tables` offered it with no subject line; it has one now. It is *not* in any skill's procedure,
because no released registry recognises the filename and a re-publish drops it silently while the
module recompiles green — `F88`. An agent that asks `describe_table` gets the truth; nothing routes an
author into writing a file that does not survive.

**Re-synced against the AlphaGenome round (RM191–RM199), 2026-09-11.** Upstream's 0.7 branch took 46
commits in a week and is at `99f4737`; the branch's gates are green against it unchanged, which is the
whole answer for this plugin — **AlphaGenome adds no column, no table, no manifest field and no
signature.** It touches us in exactly one place, and that place is an author's publish:

- **`variant_impact_agreement` is a new `VALID_VERIFICATION_CHECKS` member** (RM193), and
  `VerificationRecord.check` is validated against that vocabulary by a field validator rather than
  merely annotated with it — so a reader older than the writer refuses the **whole record**, not one
  cell. Upstream measured a real 0.6.6 refusing it where `rsid_currency` is accepted. No reference
  module runs `alphagenome check`, so the corpus never shows it, which is why it reaches an author
  before it reaches a test. `SYMPTOMS.md` carries the reading beside the two contract entries it
  belongs with.
- The vocabulary is now **26 members, up from 17 at 0.6.1**. The three dossier lines that quote a
  measurement are re-dated: 24 of 26 named as literals against the installed enricher, where the same
  walk answered 23 of 25 eight days earlier and 15 of 17 under 0.6.4. **The two RESERVED names have
  not moved once while the ratio has moved three times**, which is the argument for stating the
  exception rather than the fraction, now with three data points instead of two.
- **`just-dna-enricher[alphagenome]` is deleted and `[atlas]` replaces it** (255 MB and 81 packages
  down to 19 MB and 2). We declare no extras, and nothing in `.env.template`, `README.md`, the
  `justfile` or `pyproject.toml` names the old one — checked rather than assumed.
- **The enricher's build backend moved to hatchling** (RM196) and its gRPC bindings are generated at
  build time from `.proto` sources fetched and sha256-verified rather than vendored. Our editable
  install of their checkout is unaffected, because their tree carries the generated files; **a clean
  clone of `preview-0.7` on another machine needs that one fetch**, which is worth knowing before
  somebody meets it offline.

**`CLI.md` had gone ten commands short, and now a test says so.** It claims to be *the* CLI surface,
and was missing `alphagenome`, `atlas`, `civic`, `pubmind`, `mane`, `strchive`, `mitomap`, `litvar`,
`check-repeat-bands`, `draft-repeats` and the compiler's `sweep` — every one of them from a release we
had already adopted, which is the floor-bump-is-not-adoption shape at document scale. The hand-kept
"snapshot builders" line is replaced by a pointer to `caches.CACHE_LANES` plus the three commands
worth knowing by name (`cache prepare` over `cache pull`, `atlas generate` once per checkout,
`alphagenome build --input` with no default URL). The guard enumerates both **installed** Typer apps
and fails on a command the document does not name — it asks only that a command be named, because
whether it is described well is not a thing a test can hold.

**`F88` moved to state 2 and its status line was the thing that rots.** The registry's tree carries
all three 0.7 spec files now (`33fabd7`); PyPI is still 0.18.2, which carries none. The un-defer test
is correct to stay green and flips when a release reaches our lockfile, not when their tree looks
right. Corroborated on their `S19` rather than filed as anything new — they acted before replying,
which is their usual order.

**The `<0.8` ceiling, which is the `S20` decision.** All three just-dna packages are now
`>=0.6.6,<0.8`. A registry serves one `just-dna-format` contract and refuses a client on a different
`0.x` minor **in either direction**, so an unbounded floor meant cut day would take the write surface
off every install — with the reads still working, so it reads as a partial outage. The ceiling turns
that into the resolver holding the pair together. It costs the obvious thing deliberately: 0.8 does
not arrive on its own, and adopting it is an explicit bump, which is right because the same 409 fires
when the instances move ahead of us.

**Six assertions and one keyword now probe a capability rather than a version, so this branch is
honest on either toolchain.** Measured before merging: with the preview sources removed and 0.6.6
resolved from PyPI, eight tests failed — six asserting 0.7 behaviour, plus one restated vocabulary the
guard only catches on the older set (`module-curate` named all four `VALID_DIRECTIONS` members, which
is right on 0.6.6 and wrong on 0.7), and one that was a real production break: `enrich()` on 0.6.6 has
no `progress` parameter, so passing it is a `TypeError` on the one call that costs an author twenty
minutes. Each probe asks the narrowest symbol that answers its own question, against the **installed**
package — `hasattr`, not a version string — and every one of them is marked for deletion the day the
floor moves to 0.7. `_REGISTRY_LAGS_BEHIND` stopped being a literal pair and became a computed set,
which is better than a skip: the two packages move on their own cadence, so the lag is empty on 0.6.6
and two names on 0.7, and `KNOWN_REGISTRY_LAG` is what keeps the comparison a guard by failing when a
third name appears.

**The suite's cache clear-list is derived now** (`F91`). `CacheLane.env_var` shipped from our `S89`,
so the fourteen `JUST_DNA_*_CACHE` variables plus the shared base come from the registry rather than
from a list — upstream's own recommended expression. It fixed nothing that was broken: exporting all
fourteen changed no assertion. What it removes is the question, which is the `F24` shape.

**The enrich heartbeat reports work instead of time, and the docstring stopped being wrong.**
0.7 gives `enrich()` a `progress` callback over subjects with the total known up front — our `S66`
ask 4 — so the elapsed-seconds heartbeat, which reported a duration precisely because we had no
denominator and would not invent one, now reports `(done, total)`. The timer itself stays: upstream's
resolver batches, so the silences the heartbeat existed for are still there, and a caller with an idle
timeout needs a tick on the wall clock rather than on somebody else's progress. And the docstring's
*"nothing is written until the very end, so an interrupted run persists nothing"* became false with
RM128 — answers are staged as they arrive and the next run resumes from them, so a killed run is
recoverable where it used to be wasted.

**`warnings_summary`, `carried` and `actionable` on `compile_module`.** See the commit; the care is
that `carried` is tri-state, because an empty summary means either no warnings or an unclassifying
compiler, and reading null as empty turns "nobody asked" into "nothing is carried".

**Six new authored columns are visible to `describe_table` and swept into no skill — named here so
the deferral is not silent.** `statistical_test`, `confidence` and `confidence_unit` on
`studies.csv`; `requires_callable` on `haplotypes.csv` and `pharm_variants.csv`; `pmid` on
`pharm_variants.csv`; and the `authority_precedence:` block in `module_spec.yaml`. All are optional
and absent-means-nothing-was-said, so no module is wrong for lacking one — but a floor bump is not an
adoption, and `weighting:` shipped invisible for two releases by exactly this route. They are the
first sweep to do if this branch is taken forward.

**One of our tests was encoding a defect.** `validate_module(strict=True)` was asserted green on a
fixture `compile_module(strict=True)` has always refused — a pre-flight blessing what the build
rejects. Upstream's RM141 calls one predicate from both sides, and the assertion is now the agreement
itself.


### `find-evidence` splits: the skill keeps the loop, three references keep the subjects

It hit the 500-line ceiling adding `lookup_allele_identity` and the honest reading was that three of
its four subjects had already outgrown a section. `provenance_quote` alone was **197 lines** — a
reference living inside a skill, loaded whole by every session that wanted to know which sources to
search. Trimming prose to fit would have kept that shape, which is how the monolith grew the first
time.

**505 lines → 250, and nothing was rewritten.** The quote rules moved to `references/QUOTING.md`
(221) and the copyright, `licensing.csv`-by-hand and no-legal-copy sections to `references/LICENSING.md`
(113), both byte-preserved apart from relative links; `references/IDENTITY_FROM_A_NAME.md` (233) is
new with 0.30.0. The skill keeps what a reader needs *without* a subject in hand: existence is not
identity, the loop, which source answers which question, what you may write and from where, preprints.

**Each stub carries the one fact that decides whether to open the reference** — that a title-as-quote
passes `quotes_found` every time and cost 3668 published rows; that a `null` licence is free to read
with no reuse grant and drops a whole module's `commercial_use` to `null`. A pointer that only points
gets skipped, which is the failure `test_a_referenced_job_is_cued_from_a_door_not_only_linked_to`
already records for `SUPPLEMENTARY.md`.

`test_a_delegated_section_stays_a_signpost` is new and pins both stubs at 30 lines, because **the
whole-file ceiling cannot catch this**: one section can grow past being a signpost while the file
shrinks elsewhere. Verified by pasting the reference back into the stub and watching it fail.


### `lookup_allele_identity`: what allele a source's bare variant NAME denotes

Upstream published `docs/probes/IDENTITY_FROM_A_NAME.md` — the source-agnostic procedure for turning
`N150fs (c.448delA)` or `IVS2+1G>A` into an allele identity, derived from two probes over 43 records
and 313 queries. It is evidence, not contract, and no code upstream implements it.

**One rung of it is mechanical and nothing here could do it.** `lookup_variant` needs an rsID or a
coordinate, which is exactly what a name-only record does not have, so the ClinGen Allele Registry was
the one service in that ladder we had no route to at all. `lookup_allele_identity(expressions=[…])`
asks it and reports what came back.

**Five outcomes, kept apart because they are different claims**, each verified against the live
service rather than taken from the prose:

- `unregistered` is **not** "does not exist" — and the registry answers an allele it does not hold
  with **HTTP 200**, a populated payload and a blank-node id, so the outcome is decided on the
  identifier and never on the status. 9 of 20 identities in that survey had no external
  cross-reference at all: registration is not fame.
- `reference_mismatch` is the most informative answer the service gives. It names the base actually
  at that position, which is how an inverted ref/alt is caught, and the opposite expression is the
  one the locus can host. Rendering it as a failed request throws the finding away.
- `malformed` means no allele was asked about, so no negative may be recorded from it. A position
  past the end of a transcript returns **500** here — a 400 in disguise, and left to the retry layer
  it spends the budget three times to learn the same thing.
- `collapsed` answers the legacy-insertion problem for free: `c.204_205insG` and `c.203_204insG` both
  return `CA913189244`, so there was never a choice. Send every candidate reading in one call.

**The tool asks; it does not decide.** Reading the name, pinning the transcript *per gene* rather than
per record, constructing the readings and choosing between two that both register stay with the
author — that survey needed a human for four of its 33 identities, and its §08 lists ten decisions the
procedure reaches and hands back. Those live in
`skills/find-evidence/references/IDENTITY_FROM_A_NAME.md`, with the ranked discriminators written as
*what each one cannot settle*, which is the half that matters.

**A live run caught what the fixtures could not.** `communityStandardTitle` comes back as a **list**,
and the frozen fixture said `str` — so the first real call raised a validation error a green suite had
passed over. Same defect shape as a check that compares a convention against itself; the fixture is
corrected and a test pins the list form.


### `read_supplementary`: the ladder finally reaches the cells

Four of four authoring runs in the last round asked for one thing above everything else — a way to get
rows out of the workbook `fetch_supplementary` had just downloaded. Each hand-wrote an xlsx parser to
do it; two produced a column-alignment bug that puts a BETA in the chromosome column, and one called it
40% of its run. There was no spreadsheet engine in the venv at all: `openpyxl`, `pandas` and `xlrd`
absent, `polars.read_excel` with no backend.

`read_supplementary(path, sheet, offset, limit)` returns the rows of one sheet you name. Offline — a
local file, no request. It **picks no sheet, finds no header and selects no rows**: those are judgements
about the row being authored, which is why `describe_supplementary` still returns none and why
`fetch_fulltext` still returns no best-matching passage. What it guarantees is the mechanical half,
and each guarantee is a bug one of those runs actually hit:

- **Every row padded to the sheet's width.** A row whose trailing cells are absent arrives short, and
  zipping it against a header shifts every column after the gap.
- **Both counts streamed, never read off the workbook's dimension record** — which is optional, is
  frequently wrong, and was the "missing `ref` attribute" one run lost two bugs to.
- **`last_populated_row` beside `total_rows`**, because they disagree by however many blank rows the
  producer left. Measured on the ARDS paper's `ST9`: spans 1000, holds 266. A caller paging on the span
  spends three quarters of its calls on nothing.
- **A `.xls`, PDF or CSV is refused as THIS READER's limit**, never as a file with no rows — the same
  `not_determinable` / `none_published` distinction the inventory rung keeps, one rung further down.

Validated against both papers' real workbooks, not only fixtures: `ST9` of the ARDS supplement (22
columns, header on row 2) and the centenarian supplement's `Del SNPs and ref` (113 rows, whose in-cell
title says *Supplementary File 14* while the file is `MOESM13`).

**`openpyxl` is a new hard dependency**, chosen over `polars.read_excel` on two grounds: polars builds
a DataFrame and infers a column schema, which silently coerces the mixed columns a supplementary table
is full of, and §5 says we do not build dataframes. openpyxl's read-only mode streams, so a 50 MB
workbook is not read into memory to reach one sheet.

**`F68`'s deferral is overturned, and the reason it was wrong is recorded there.** That finding
bundled two acts under one refusal — choosing a sheet (a judgement, still refused) and returning the
cells of a named one (decoding a zip). The layer argument only ever applied to the first. A refusal
that names a judgement is worth checking against what it actually blocks.


### The second pair of the round: what agreed, what split, and one report that did not survive

Two more runs (`run-centenarian-d`, `run-ards-d`) on 0.28.0, completing a four-run round over two
papers. **The three 0.28.0 fixes held in a real run**: `review_queue` returned `unbound: 0,
subject_absent: 2` where the same surface had reported five-of-five falsely unbound. The strict-enrich
fix was not exercised — that run resolved everything and never asked strict to refuse — so it still
rests on its unit test alone.

**`F83` — the headline.** Two independent ARDS runs selected the identical 49 rsIDs and identical 147
`(rsid, genotype)` pairs, agreed on `stat_significance` for all 147, and split on `direction` for
exactly 49 rows — every one of them the reference homozygote, and nothing else. Both wrote
`state: neutral`, `weight: 0.0` and the same `effect_allele` on that row. The schema settles it:
`direction` is *"orthogonal to `state`"* and `effect_allele` is *"the allele that
`direction`/`weight`/`effect_size` refer to"*, so `direction` repeats across a variant's genotype rows
and the ref-hom carries the variant's. `skills/module-tables/references/variants.md` had the
orthogonality bullet and never named the subject; it does now. **A closed, validated vocabulary does
not make its subject unambiguous** — both readings compiled green under `--strict`.

**`F84` — and the correction is the finding.** A run reported that `check_identifiers`' trait check
never runs and that its wrong CURIE had passed every gate. The transcript says otherwise: the check ran
three times, `checked: 0` then `checked: 1, clean: 1`, and the run's own `lookup_identifier` caught the
wrong id before `variants.csv` had the column at all. What survives is narrower and real — the roster
is `module_trait_ids(variants)`, so a trait id living only in `studies.csv` is never checked, and
`checked: 0, clean: 0, flagged: 0` cannot be told apart from a module with no traits. Filed with the
gene half (a binning row's `gene`, in our own notes since 2026-08-20 and never filed) as format-tree
`S86`.

**The round tally is in `docs/dogfooding.md`**, and the counts are the point: 4 of 4 runs asked for a
way to read rows out of a downloaded `.xlsx`, 4 of 4 for `lint_rows` to take a path, 4 of 4 for
`lookup_citation(doi=…)` to return a title it currently nulls.

**`F85`** records upstream's answer to `S85`, accepted both halves within the hour and shipped in their
tree as `RM154` — **uncut**, so our `SYMPTOMS.md` mitigation stays until an installed release carries
`allele_mismatches`. They found a second defect we had not: a snapshot that genuinely lacks the rsID
writes a byte-identical row, and the warning our run read asserted the wrong one of two arms' reasons.

`registry_check`'s docstring now says that `offline=true` clamps the registry's egress and not ours, so
the call still reaches the registry and can still be rate-limited. The code comment said it; the
docstring did not, and a run read the difference as a contradiction.

## 0.28.0 — 2026-08-31

### A paired benchmark round found three defects in this layer, and one in the corpus

Two runs on 0.27.0 — one centenarian paper, one ARDS paper, launched together from the same wrapper.
Every finding below is theirs; each fix has a test that was watched to fail against the broken code.

- **`enrich_module(strict=true)` returned `unhandled errors in a TaskGroup (1 sub-exception)`** and
  nothing else, for every strict run that had something to refuse. The heartbeat's `anyio` task group
  re-raises as `ExceptionGroup`, and `except EnrichmentError` does not catch a group — so the arm
  written to turn a typed refusal into a structured report was dead, invisibly, because a clean strict
  run raises nothing. `strict` is the mode the skills teach. The run diagnosed it by driving the
  upstream CLI by hand, which is the surface teaching a step it cannot run. `except*` now unwraps any
  lone exception, not just this one: every error the pass can raise arrives through that group, and a
  group loses the type every arm and every reader matches on.
- **`resolved` counted the rows written rather than the loci resolved.** Upstream writes a
  `status: not_found` row for a subject it also puts in `unresolved`, so a 64-subject module reported
  `resolved: 64` beside five unresolved keys — all of them, and also not five of them.
- **`still_bound: false` fired on all five override records of a module nobody had edited.** A variant
  is several rows, so `genotype` has several values and `current_value` renders them joined; that
  rendering — the only string the surface ever shows for such a record — hashed to nothing, because
  `bound_to` was asked one cell at a time. The stored digest was byte-identical to the joined form the
  same call printed. Both bind now; several cells matching none stays `false`, which is a real signal.

**`F82` — the dogfooding loop burns its own benchmark papers.** A run reported, against its own
interest, that two skills it loads name the paper it had just been given — its PMID, `rs61849494` on
both builds, and what two earlier runs on it decided. So its two headline decisions were
guidance-following rather than independent judgement. This is structural: §7 turns every probe into
committed guidance, and the corpus is made of the papers those probes ran on. The skills stay as they
are — they are correct, and masking a real identifier to protect a fixture is the wrong trade — and
`assets/benchmarks/centenarian/metadata.json` records `pre_briefed` instead. **Budget a fresh paper per
round rather than expecting the corpus to keep.**

Filed upstream as **`S85`**: the enricher writes `status: not_found` for an rsID the source has, when
what failed was allele-aware matching against a paper's GRCh37 strand. That is a third state collapsed
into a word `enrich.py`'s own neighbouring branches refuse to write for exactly this reason, and it
cost the run its largest diagnosis detour. The reading is in `SYMPTOMS.md` so the next author is sent
to the strand rather than to dbSNP.


### Benchmarking gets a runbook, after two ways a round can leak

`docs/BENCHMARKING.md` — how to run a round, the isolation clauses a prompt must carry, and how to
prove afterwards that a run did not read the answer. Separate from
`docs/manuscript/claw-bio-inspired-benchmark.md`, which describes what the scorer measures.

Three scored runs on 0.27.0 turned up two problems with the *setup* rather than the tool (`F80`,
`F81`):

- **Our own memory index told every benchmark run to read the answer key** — an entry opening *"read
  `data/interim/repro-bench-2/HANDOFF.md` first"*, which is the round's handoff naming the reference
  and its findings. One run flagged the conflict and refused; nothing would have caught compliance.
  Retired. The lesson is that **the prompt is not the isolation boundary**: `CLAUDE.md`, the memory
  index and the skills all reach a subagent unasked. And the ban must name **listing** as well as
  reading — a run took `ls data/interim/` as permitted.
- **Convergence on the reference partly measures our own guidance.** Two runs matched the
  adjudicated reference cell-for-cell; one volunteered why, and it verified — `validate_module`
  names the missing genotype outright and `module-weights/GUIDE.md:122` dictates blank-over-zero. The
  claim that survives is that the workflow is prescriptive enough to produce consistent output from
  independent runs, not that the output is thereby confirmed correct.

**The write-up of the first then re-created it.** Quoting the `validate_module` warning verbatim put
the SIRT6 answer variant into `CLAUDE.md` §11 and into the memory index — both injected into every
subagent — sixteen minutes after the last scored run of that round. No run in the round read it; any
SIRT6 run started between then and the mask would have been void. Masked to `<the fixture's rsID>`,
which costs the quote nothing: the point is that the tool names a missing genotype, not which one.
The runbook now says to grep the injected context for the answer **before each round**, because an
evidence quote is the shape a leak arrives in.

Both original findings were caught by agents volunteering against their own interest, which is not a
control — hence the transcript audit in the runbook, which depends on nobody's honesty. It parses `tool_use` inputs
rather than counting name mentions: `registry_download` and `registry_search` appeared 18 times in
one transcript with zero invocations, the hits being tool-schema text.

## 0.27.0 — 2026-08-31

### The benchmark scorer becomes a tested module, and the framework is ready for a real round

`scripts/bench_score.py` was a one-off outside `testpaths` and pyright's `include`, so it had never
been collected or type-checked. It is `src/just_module_creator/bench.py` now, beside `compare.py` and
`audit.py`, with the script kept as an argv shim because the round's already-produced numbers were
generated against that contract.

**Moving it exposed a crash it had been hiding.** `score()` filtered on `presence == "both"` and then
summed `keys_shared`, but an *unkeyed* table — the binning kinds, whose `hints.key_fields` rule is
`overlap` rather than `equality` — is `presence="both"` with every count `None`. `TypeError` on the
first binning module it would ever have met. The docstring already promised that a table nothing
could be counted over is reported as absent; that was true of one-sided tables only. Both tests were
written against the moved-but-unfixed code and watched to raise before the filter changed.

**`--fixture` is new and is the primary mode**: variant recovery, citation identity and direction
agreement against an adjudicated reference — the manuscript's own three questions. It does not wrap
`_compare`, because tier weighting needs to know *which* rows were missed and the comparison reports
counts. What it does import is upstream's loader and upstream's `draft.natural_key`: the manuscript's
"(rsID, genotype) pair" **is** that key, and it is never spelled out here.

Four judgements the pre-round design got wrong:

- **No partial credit for a right rsID with a wrong genotype.** `pair_recall` and `rsid_recall` are
  two numbers. Every SIRT6 run scores `rsid_recall` 1.00 while `pair_recall` splits 0.33 / 1.00 /
  0.33 — the gap *is* the "right variant, wrong genotypes" signal, and half a point averages it into
  a number saying neither thing.
- **`decoy_rate`, not precision, is the false-positive measure.** A fixture is one curation, not the
  set of all correct rows, so an unexpected variant is reported and not counted against the run. A
  decoy is an rsID an expert asserted does *not* belong — `rs2802292`, a real FOXO3 longevity variant
  absent from this paper, catches a run importing general knowledge instead of reading its source.
- **Citation identity is three-valued offline.** `null` means UNCHECKED, so a PMID the fixture lacks
  is `unrecognised` and never `hallucinated`; `recall` is the sound number and `accuracy` stays
  `null` until a resolver exists.
- **An unasked question never passes.** `thresholds_met` is `bool | None` and is `None` exactly where
  its metric is, with a reason in `unscored`.

**The census now separates three things it was collapsing into two.** A column absent from a header
whose model *has* the field is an authoring choice (`assets/fto_bmi` carries no `stat_significance`);
a column that is not a field of the table's model at all is a category error; and neither is a file
full of withheld cells. Withheld splits too — `assets/longevity_2026` writes the literal `unknown` on
9 of 19 `direction` rows and leaves the same 9 `weight` cells blank, and both withhold while only one
says so on purpose. `off_vocabulary` is the third case, read from `hints.field_vocabularies`.

**The corpus moved out of `data/` and is committed** at `assets/benchmarks/`: three papers, six runs,
one adjudicated reference, reachable by a test for the first time. `build/` does not travel and
`*.parquet` is now in `.gitignore` — a compile is deterministic, so only the digests are worth
keeping and they are in each fixture's `metadata.json`.

**`load_fixture` refuses five ways a fixture can lie about what it scores**, each silent if it is not
raised at load: a tier naming an rsID the reference lacks, a decoy that is also expected, an rsID in
two tiers, a scored table that cannot be paired, and an absolute `expected_spec` that would not
travel. An expected variant in no tier is *not* refused — it weighs 1.0 and is counted, because
adding a variant to a reference must not break its fixture.

Two seams are declared and neither is implemented: `RowJudge` for the cells a string comparison
cannot score, and `CitationResolver` for existence and title. A judge never moves a row out of
`unscored` into a pass.

### The paper describes a framework, and shows it working on prep runs

Section 4.2 said *"we report no recall or precision estimate."* It now describes the framework — how
a reference is adjudicated, what the three modes ask, and which two properties of a score have to be
read together — and illustrates it on the runs that exist.

**Those runs are prep, and the paper says so.** They were what surfaced the prompt changes and the
upstream items, so their numbers are a demonstration that the instrument works rather than a
measurement of how well the tool authors. The scored round happens against a stable plugin, and the
table is expected to change. `docs/manuscript/claw-bio-inspired-benchmark.md` is rewritten from a
pre-round design into a description of what was built, what it measured, and what each measurement
is worth.

## 0.26.0 — 2026-08-31

### Five surfaces that told an author something other than what happened

All five came out of one benchmark run against the current tree, given the plain-user prompt and asked
for blunt feedback. None is a wrong computation; each is a place a tool's account of itself was wrong.

- **`record_override`'s returned `note`** described an outrank on a call that recorded a judged cell.
  `F71` made that split in the persisted log line and left the note unconditional, so the one field a
  caller reads back said *"the cross-check still reports this mismatch"* when there was no source and
  nothing disputed. Both branches now, with a test run against the old code and watched to fail.
- **`OverrideRecord.authored_value`** promised *"what the module says"* and is empty on every record
  read back — upstream's `ProvenanceItem` has no slot for it, so only the digest survives the round
  trip. The description says so now and points at `current_value` and `still_bound`, which work. A gap
  named in a comment and denied in a description is the shape §7 exists to catch.
- **`declared_use` folded the hyphen in two of three tools.** `enrich_facts` and `refresh_sidecar`
  normalised `non-commercial`; the registry pre-flight passed it through to a 422 naming neither the
  hyphen nor the accepted spellings. One helper in `_shared` now, reading format's own
  `VALID_DECLARED_USE` — which also retires `passes.py`'s hand-written vocabulary tuple.
- **`literature_search` repeated one ninety-word DOI refusal per result** — ten copies in a call,
  against this repo's own aggregate-by-reason rule. Written once with the count; every row keeps its
  `refusal` token, so a caller filtering on it loses nothing.
- **`compile_module` now warns when `output_dir` is inside the spec directory.** The compile copies
  `README.md` into the output, the registry uploader walks the spec tree, and `registry_check` answers
  `ambiguous_spec_layout` with a 422 two steps later. A warning rather than a refusal: real modules
  here use that layout and their artifacts are fine.

- **A PMC accession arrived in two spellings in one session.** `literature_search` returned
  `"pmc-id: PMC12624115;"` — PubMed's esummary spelling, label and semicolon included — where
  `fetch_fulltext` returned `PMC12624115`. `pmcid_token` now mirrors `doi_token` at all three parse
  sites, and returns `None` rather than a wrapper that looks like an id.

`F71b`, `F71c`, `F74`, `F75`, `F76`, `F78` in `docs/dogfooding.md`.

### The version handshake does not mean your rows will be accepted

**`CLAUDE.md` §11 said *"every 0.6.x interoperates"* and that is false.** Both live registries validate
at format **0.6.1** while `uv sync` installs **0.6.6**, and every row model is `extra="forbid"` — so a
`studies.csv` carrying `curator` (format 0.6.5, and the per-row record of who located a quote) is
refused by prod and polygon alike with `Extra inputs are not permitted`, after every local gate passes.
Removing that one column flips `registry_check` to `verdict: true, blocking: []`.

The claim was measured on `assert_compatible()`, which is scoped to major.minor below 1.0 and therefore
**cannot fail** for the class of change that breaks a publish. That is the check-that-cannot-fail defect
applied to our own workspace notes. §11 is corrected, `SYMPTOMS.md` has the entry, and the guidance is
unchanged: keep the column. Conforming a module to a registry that lags the format is the stale-source
move §2 forbids. Filed as registry-tree `S18`; `F77`.

### One rule, one home: no `literature`-layer licence row

`module-start` carried a *"must cover every source … including PubMed"* claim; `module-tables`'
`licensing.md` said *"nobody, ever"*. Both shipped in 0.25.0 and a run reported the contradiction.

Measured: adding or removing the row changes **nothing** — same validate, same compile, same warnings —
because literature-layer rows are exempt from the orphan check outright. And the *premise* of the
"must" is false: a literature source's terms are per **article**, and `literature.csv` already records
`license`, `share_alike`, `commercial_use` and `redistribution` per PMID. So the row buys no
enforcement while inviting source-level permission booleans about metadata, where the constraint that
binds is the article's. The claim is struck; `licensing.md` owns the rule.

`reference-sirt6/` was brought into line — five literature rows removed, revalidated, re-closed,
recompiled. `content_signature` and the closure hash are unchanged (`licensing.csv` is outside both);
`artifact.digest` moved to `sha256:7610f0fa…`. Its README also stops claiming **zero warnings**: it
compiles with two, both documented there, one of them the compiler's own partial message filed as
`S79`.

### Two rules of ours that met badly, mended and then put upstream

**`licensing.md` said both "nobody, ever — the `literature` layer" and "the honest way to record a
hand-read source is to write the row yourself".** For a hand-read data source the second is fine; for
a literature service the only layer that fits is the forbidden one, so jointly they said *record it,
and there is nowhere to record it* — which is what the reference module did. The rule is scoped now,
on upstream's own `S77`/`RM142` principle that a pass contributing no row records no source:
consultation is not consumption.

**The residue is stated rather than designed around, and it is the part worth reading.** A literature
service read by hand that yields no article row leaves no trace anywhere — not the licence table, not
the manifest, not `logs/`. That is real authoring work with nowhere to go, and it is `S82`, asked as
an open question with *"it should not be recorded"* named as a complete answer.

**`direction` has no member for a concordant trend whose sign is not established.** Two runs of a
byte-identical prompt over one paper wrote `risk` and `unknown` for the same variant: two cohorts
trending the same way, p ≈ 0.073 and 0.074, OR 3.58 with a 95% CI of 0.96–13.4, and a `negatives`
entry recording the opposite direction in another stratum. `unknown` covers *not assessed*,
*conflicting* and *does not exclude either sign* with one word. `module-curate` now carries the
procedural half — where the interval contains the null or the row records a counter-direction, say
which value you chose and why in the `conclusion` — and `S83` asks whether the vocabulary or just the
field description is short. `reference-sirt6`'s decision list carries the disagreement.

### Filed upstream

Format tree: `S79` (the licence-disagreement warning prints only the sources that mismatch, so a
declaration matching one of two annotation-layer rows reads as matching none) and `S80` (`state`
publishes six values flat while `derive.py` calls two retired — 377 `risk` and 4 `neutral` across the
16 reference examples, zero uses of `alt`, `ref` or `significant`), **both accepted and shipped in
their tree the same day** as `RM144` and `RM145`; plus `S82` and `S83` above, open. Registry tree:
`S18`, open.

## 0.25.0 — 2026-08-31

### Supplementary tables become a tool surface

Three tools, in the `evidence` group. `list_supplementary(doi|pmid|pmcid)` inventories what a paper
published beside itself; `fetch_supplementary(url)` gets one file; `describe_supplementary(path)` reads
a workbook's sheet names and its in-cell `Supplementary Table …` titles. A minor rather than a patch:
this is a contract change, three new names on the tool surface.

**Why they exist.** A GWAS paper's body says *"263 variants across 180 loci"* and lists none of them;
the rsIDs, effect alleles and per-trait p-values are in the supplementary workbook, and `fetch_fulltext`
returns the JATS body without it. Two agents given the same task independently recorded *"no plugin tool
fetches supplementary material"* and dropped a paper's entire contribution — one then rebuilt the
publisher URL pattern from scratch over twelve blind probes with no pacing. The ladder was already
documented in a skill; what was missing was a tool, so the calls went out ungated. That is `F68`'s open
half, now closed: all three run through `net.py`'s `ServiceGate`, so pacing, `Retry-After`, 429/503
retries and the contact header are handled rather than left to a prompt to ask for.

**`verdict` is three-valued and that is the design.** `found` / `none_published` / `not_determinable`,
the last carrying `why_not` and naming the DOI prefix. A publisher we hold no pattern for is a gap in
our coverage and **never** evidence a paper has no supplementary material — collapsing those two is
precisely the inference that produced the finding above. `notes` bounds the answer: the pattern rung
stops enumerating on a guess so its list is a floor, while the Europe PMC rung is authoritative because
it carries each file's real extension. Extensions are not guessable — `MOESM1` has been observed as
`.txt` on one article and `.pdf` on another, and a peer-review PDF sits at `MOESM3` on a third.

**What they will not do.** No fetch-everything form: Europe PMC's bulk endpoint returns one zip of every
file *and every figure* with no way to select, measured at 224 MB to reach a 14 KB table. And nothing
parses a table into rows — which sheet supports a row's claim is a judgement about that row, the same
reason `fetch_fulltext` returns no best-matching passage. `describe_supplementary` reads the xlsx
container directly, so it needs no spreadsheet library and works where `openpyxl` is absent.

Coverage is Springer Nature — `10.1007`, `10.1186`, `10.1038` — measured against four real articles.
Everything else returns `not_determinable` with the prefix named, which is a to-do list rather than a
silent hole.

`net.py` gains `HttpService.probe`, a paced GET whose 4xx is an answer rather than a failure: on an
object store a 403 means *no such key*, and raising there would report a source as unavailable for a
file the publisher simply never posted. Throttling and 5xx retry exactly as before.

### An ask the sources do not support gets zero rows and a report

`create-module`'s step 0 triages the ask against each source before authoring. A source making no claim
about the module's subject contributes no rows, and the answer is to name it and hand the decision back;
zero rows is a legitimate outcome and a finding. The failure this closes is silent subversion — an ask
the sources cannot support, formally satisfied by authoring whatever identifiers the papers happen to
name, which passes every check while asserting something none of its sources says.

It carries the opposite error with it, because it looks identical: a module about a trait covers **both
directions**, and a subject named by a desirable word does not restrict the module to the desirable
half. The test is whether the source makes a claim about the subject, never whether the claim is
favourable.

## 0.24.3 — 2026-08-30

### The tools can be reachable and invisible, and no skill said so

A subagent probe showed the plugin's MCP tools arrive **deferred** — present but not listed until a
schema is loaded — so "I cannot see the tools" is a routine observation rather than a broken install.
Nothing in the skill set told an agent how to read it, and getting it backwards has already cost two
unattended runs their conclusions: both reported capabilities absent that were merely unlisted.

`module-101` now opens its tool section with the three states (answers / deferred / stale build
answering), the one call that settles it, and the spine an agent must be able to call before starting.
`list_tables` is the probe because its `produced_by` block reports the format and compiler versions the
server is actually running — one call proves the server is there *and* which schema it answers from.
`test_the_self_check_spine_is_callable` pins the roster, since a list in prose rots like a hand-kept
one. Deliberately narrow: a blanket "every tool a skill names must exist" false-positives on the thirty
files that name upstream symbols, which are the compiler's and the enricher's and correctly named.

### The mode tier finally leaves the prose

Twenty statements across sixteen skills still qualified a tool by the `essentials`/`extended` axis
removed in 0.21.0 — *"at essentials tier"*, *"in every tier"*, *"at any tier"*. Each told a reader a
route depends on a switch that no longer exists, one step from the same wrong conclusion.

Targeted rather than a rename, because `tier` is overloaded three ways and only one is stale. Kept: the
layer sense (the enricher is still the only one that fetches), `research_tier` and `clin_sig`'s
four-tier axis which are data, the `JMC_MODE` symptom entries which describe what an older server
actually says, and the four historical asides that carry a consequence — a published module still lacks
its literature pass, and the cost outlived the flag.

## 0.24.2 — 2026-08-30

### Supplementary tables are in reach, and `find-evidence` said they were not

`skills/find-evidence/SKILL.md` told an author that a GWAS paper's per-variant numbers are
unreachable — *"`fetch_fulltext` returns the JATS body and no supplementary file, so for those rows
there is nothing in reach to quote, and the honest cell is empty"* — and it was wrong on the example
it names. PMID `29500382`'s supplementary workbook is two HTTP requests from the DOI, on an open host,
no authentication, CC-BY, and **42 of the 65 `aggression_anger` rsIDs are in its Supplementary Data 2**
with the per-item p-values those rows assert. Those 65 rows shipped carrying the article title instead
(`F42` / upstream `S54`), so the rule did not even buy the empty cell it argued for.

The passage is corrected and the procedure is homed in
`skills/find-evidence/references/SUPPLEMENTARY.md`: the retrieval ladder (DOI → Europe PMC record →
`fullTextXML` inventory → publisher pattern, Springer Nature family measured), the four routes that
look right and fail, and the workbook-to-sheet step. The negative results are the half worth having —
`link.springer.com` is behind a bot challenge, `hasSuppl: N` is a false negative on a CC-BY article
with two downloadable ESM files, Europe PMC's `supplementaryFiles` endpoint is 224 MB for a 14 KB
table, and a 403 on a guessed extension means *unknown* rather than *absent*.

`SKILL.md` also gains the fifth empty-cell state its own counter cannot see: a quote located in a
supplementary file scores `quotes_found: 0` because `enrich_literature_pass` searches the article body
only, which is indistinguishable from *read and not found*. Nothing on the surface separates them, so
the author records the source file. The missing tool surface is `F68` in `docs/dogfooding.md`, filed
rather than built — rung 3 is publisher-specific, and a tool covering one family that returns nothing
for the rest would reproduce the same defect one layer down.

### Manuscript writing toolchain (EASRP 2026)

Same shape as glucose-forecasting: `docs/manuscript/` holds `template.tex`,
`easrp2026.sty`, and the paper draft; `uv run manuscript template` and
`uv run manuscript manuscript` build Markdown (via pypandoc) and PDF (via
tectonic). The CLI lives at `src/manuscript/`. The first draft follows the
EASRP section order and treats the old just-dna-agents write-up as inspiration
only — this paper is the plugin that wraps `just-dna-compiler`, not that
runtime.

### The beginner branch: 101 is pulled by the agent, never offered to the person

`module-101` came off the menu in 0.24.0 on the grounds that it is written for an agent. The sharper
reason, and the criterion the whole menu now encodes: **whoever needs the overview does not know they
need it, and whoever knows what it is has stopped needing it** — a menu entry serves neither. What
serves the first is an agent that notices, so `create-module`'s step 0 gains a branch for a question
rather than a task, or a wish in the author's own vocabulary with none of ours in it, and routes to
`module-101` to answer *from* before routing anywhere.

That also corrects the framing the router had: it told you the map was optional. It is optional for
your own routing and not optional when the person is the one asking, because that file is the half of
"driveable by a layman" that is not a tool — its analogies and its what-this-cannot-do list are there
to be said out loud. `test_the_command_menu_is_what_a_person_would_ask_for` carries the criterion so
the next addition is judged by it.

## 0.24.1 — 2026-08-28

### The cost of demoting thirteen skills, measured rather than asserted

0.24.0 said the price of the demotion was auto-loading and left it there. Three measurements:

**What it cost in the past: one invocation.** Across 337 transcripts in 21 projects on this machine,
`Skill()` was called 11 times on these names — 5 `create-module`, 2 `module-status`, 2
`module-revise`, 1 `module-install-local`, and **1** on a name that is now a guide (`module-check`).
Ten of eleven are still commands. The 50 times a skill file was opened with Read or Grep are
unaffected, because that path is a path either way. **No skill of this plugin has ever been invoked
by typing its name** — the value of a seven-entry menu is that it can be read, not that it was used.

**What it could cost in future: the trigger phrases.** The 13 guides carry 181 of them. 24% still
match a command's description; **58% match a tool description or `server.INSTRUCTIONS`**, which are
in context on every connection whether or not any skill loads; 18% match neither, and every one of
those 33 is mid-work vocabulary — `requires_callable`, `dropped_checks`, `resolution_signature`,
`newer gnomAD` — that a session only produces once something is already loaded.

**What recovery costs: one hop.** Every guide is one link from a command, and each is named by
between 4 and 16 documents (`module-tables` by 16).

Ten orphaned phrases that genuinely read as a first message — *"what does this plugin do"*,
*"getting started"*, *"I have a zip"*, *"which tables do I need"*, *"who wrote this"* — moved into
`create-module` and `module-status`, which are the doors that would have answered them. That took
unmatched from 39 to 33 and command-matched from 18% to 24%.

**So: not severe, and 0.24.0 overstated it.** The exposure is a first message that names no tool,
matches no command and uses a guide's vocabulary; the saving is 2,806 tokens in every session.

## 0.24.0 — 2026-08-28

### Seven commands, thirteen guides: the `/` menu is for people now

Twenty `/`-invocable skills asked a layman to choose between `module-curate` and `module-enrich`,
which are steps an agent is mid-way through rather than anything a person types — and cost 14,688
characters of every session's prompt to offer. Thirteen of them keep their content, their
`references/` subtrees and their frontmatter, and lose only their menu entry: `SKILL.md` becomes
`GUIDE.md`, loaded by a router, by path.

What is left is what somebody arrives *wanting*:

| | |
|---|---|
| `/create-module` | make one — from nothing, from sources you were handed, or from one that exists |
| `/module-status` | what is this directory, how far did it get, what has to be decided |
| `/module-revise` | open it again — second pass or twenty-fifth |
| `/find-evidence` | find, verify and read the papers behind a row |
| `/module-publish` | rehearse on the polygon, then promote to the catalog |
| `/module-symptom` | decode a message you did not expect |
| `/module-install-local` | run it against a real genome, no registry involved |

Their descriptions were rewritten for that reader — a plain first sentence, then the trigger
phrases — and the menu now costs **3,464 characters (~866 tokens) against 14,688**, a 76% cut on top
of a menu that can be read.

**The cost is auto-loading, and it is the whole risk.** A guide cannot be matched from its
description any more, so a router has to name it. `test_every_guide_is_reachable_from_a_command`
walks the link graph from the seven doors and fails on any guide nothing reaches — transitively, so
`module-refresh` through `module-revise` and the stage spine through `create-module` both count.
Every mention of a demoted name across the skills is now a link to its path rather than a bare
name, which is what makes the walk possible and the reference loadable.

This repo has been on the other side of exactly this: a `commands/` shim shadowed nine skills, every
test asserted the shim ROUTED to a skill that shipped, and none asserted that invoking the name
DELIVERED one. The reachability test is that lesson applied forward.

## 0.23.0 — 2026-08-28

### A description is context, so the ceiling depends on who pays for it

Twenty tool docstrings rewritten and two tests to hold the line: in `toolbox.CORE` — what every
session gets whether or not the server is layered — one paragraph is right, two is the outside and
three is water; everywhere else five is fine where the tool genuinely takes five, and six is the
point where it reads as an essay. Fifteen core tools were over, `record_override` at ten paragraphs
and `draft_from_clinvar` at nine; four outside it were, `refresh_sidecar` at ten.

**Nothing was deleted — the reasoning moved.** Why a tool is shaped this way, which defect it
closed, what was measured, which option was rejected: that is for whoever edits the code, and it now
sits in a comment above each tool where no session pays for it. `record_override`'s ten paragraphs
carried the whole history of a contradiction between its own docstring and the server's rule 2; the
history is in the comment, the discriminator (`source_value` given or omitted) is in the
description, and the caller reads one sentence instead of an argument.

| | before | after |
|---|---:|---:|
| description characters | 70,528 | 59,751 |
| flat listing | 61,458 tokens | **58,586** (29.3% of a 200k window) |
| layered listing | 20,103 tokens | **17,759** (8.9%) |
| layered + tool search | 2,593 tokens | **2,507** |

The layered surface falls furthest because that is where the trimming was aimed: `core` is the part
nobody can decline. The two `toolbox` group sizes that moved (`passes`, `integrity`) are updated,
both inside the 20% the drift test allows.

## 0.22.1 — 2026-08-27

`toolbox` no longer routes around `JMC_HIDE_GATED_UNTIL_AUTH`: a reveal by name beat that flag's
disable by tag, so any session could have listed the publish route by asking. The group is withheld
until the session holds a token, and the message names `authenticate`. Two claims corrected with it
— rule 3 of `server.INSTRUCTIONS` has *"Decide on what you verified"* back, and
`ToolboxGroup.tool_count` no longer promises a registration check it cannot perform. The 0.22.0 tag
predates all three.

## 0.22.0 — 2026-08-27

The context cost of the tool listing, measured and then acted on.

### `toolbox`: a two-layer surface with the roster always readable (opt-in)

`JMC_TOOLBOX=layered` lists the 17-tool core authoring loop plus `toolbox`, and holds the other
nine groups — `evidence`, `identifiers`, `pgx`, `passes`, `review`, `integrity`, `catalog`,
`publish`, `closing` — until a session asks. `toolbox()` returns the roster: every group, what it is
for, the tools in it, and roughly what listing it would cost. `toolbox(groups=["evidence"])` reveals
that group to the **calling session** through `ctx.enable_components`. Default is `flat`, which is
today's behaviour exactly.

**Why this is not the tier coming back, and it is a real distinction rather than a rhetorical one.**
The tier decided at startup, for everyone, that a tool did not exist; nothing named what was
missing, and reaching it meant a restart with a different environment. Here the roster is readable
before anything is revealed, the reveal is one call, it is scoped to the session that asked, and
everything `server.INSTRUCTIONS` teaches is in `core` — derived from the instruction text by a test,
so the taught order runs without a single `toolbox` call.

**Measured, because the tier's cost argument never was.** Over the serialized `tools/list` payload
(o200k tokenizer):

| Surface | Tools | Tokens | % of a 200k window | Saving |
|---|---:|---:|---:|---:|
| flat | 57 | 61,458 | 30.7% | — |
| layered | 18 | 20,103 | 10.1% | **67.3%** |
| layered + tool search | 5 | 2,593 | 1.3% | 95.8% |
| *the removed `extended` tier* | 50 | 53,844 | 26.9% | 12.4% |

So the tier was worth 12% of a listing that is itself 31% of a context window, and this is worth
67%. Two numbers that came out of the same measurement and matter more than the design: the mean
tool costs 1,083 tokens, and **`refresh_sidecar` alone is 6,133 — 80% of everything the tier hid**.
The heaviest 16 tools are 52% of the listing, so trimming docstrings is a lever independent of any
of this.

**Group sizes are written down rather than computed, and guarded.** Visibility filtering applies to
the server itself — a layered `get_tool` returns `None` for what it is hiding — so it cannot measure
its own second layer. `Group.approx_tokens` is therefore static, and
`test_the_group_sizes_are_still_true` rebuilds a flat server, measures, and fails on more than 20%
drift.

**Two behaviours that had to be measured rather than assumed.** A hidden group is *disabled*, not
merely unlisted, so calling one of its tools before the reveal fails with "Unknown tool" — that is
where layering is stricter than tool search, which leaves an unlisted tool callable. And a reveal by
*name* beats `JMC_HIDE_GATED_UNTIL_AUTH`'s disable by *tag*, because session rules override global
ones: without a check, any session could have listed the publish route just by asking for it. So
`toolbox` withholds the `publish` group while that flag is on and the session holds no token, and
says `authenticate` is the way in. The other groups in the same call are still revealed.

**The honest limit.** A mid-session reveal only lands on a client that honours
`notifications/tools/list_changed`; FastMCP sends it and our in-memory client sees it, but Claude
Code's behaviour has not been verified here. That is why the default is `flat` and why the reveal
message ends by telling the caller to reconnect once if the tools do not appear. `server.INSTRUCTIONS`
gains one line in layered mode, and the base was trimmed to keep both variants under the host's
2048-character ceiling — prose only: the six numbered rules are intact, which a first pass had not
been, having dropped *"Decide on what you verified"* from rule 3 as layout collateral.

## 0.21.0 — 2026-08-27

The MCP template this repo is built on (`../mcp_template`) moved, and these three changes adopt
it: its session-state auth, its two off-by-default discovery levers, and — going further than the
template, which keeps a mode axis and made it switchable at runtime — dropping ours entirely.

### Two discovery levers adopted from the template, both off by default

`JMC_HIDE_GATED_UNTIL_AUTH=true` hides the `registry_write`-tagged tools from a session until that
session authenticates: `mcp.disable(tags=…)` at startup, then `ctx.enable_components(tags=…)` inside
`authenticate` and `registry_register`. The reveal is **session-scoped** — that is the API's whole
point, and it is why `auth.py` no longer carries a "stdio-only, single-tenant" caveat about
`mcp.enable`. Off by default: a hidden tool answers a call by name with "Unknown tool" rather than
the refusal that says how to get a token, and `registry_register` is never hidden at all.

`JMC_TOOL_SEARCH=regex|bm25` (or `--tool-search`) replaces the tool listing with `search_tools` +
`call_tool`, capped by `JMC_TOOL_SEARCH_MAX_RESULTS`. **It narrows what is listed and never what is
callable** — an unlisted tool is still callable by name — which is the line that separates it from
the tier removed in the same release. `registry_register` and `authenticate` are pinned visible:
a client that has to search for the route to a credential is `F12`'s dead end arriving by a
different door. Two costs worth knowing and now written down: a direct call to an unlisted tool
degrades `result.data` to a plain dict, because the client never received a schema; and `regex` does
not rank, so a broad pattern plus a small `max_results` can cut the tool you meant.

They compose — search sees what the session may see — and `tests/test_discovery_levers.py` pins
that, along with the per-session reveal not leaking to a second client.

### The `extended` tier is gone: one surface, and the cost is said instead of enforced

`JMC_MODE`, `--mode` and the `extended` tier are removed. Every tool is registered on every start —
the PGx drafters, the three fact passes, `paper_citations`, and `refresh_sidecar` on any of its seven
sidecars. `build_server()` takes no `mode`, `Settings.mode` is gone, the `extended` tag is off every
tool, and the manifests, `.mcp.json` and `fastmcp.json` no longer pin a mode into the subprocess.

**The cost argument was real and is kept as prose.** A handful of tools are sized by a *corpus*
rather than by what the caller named, and each now says so in its own description — a whole-source
PGx draft, a pass that rewrites every row, a citation graph, and `enrich_gwas_effects` at `1 + 2N`
requests for a variant with N published associations, measured at 382 for one real module.
`refresh_sidecar` warns through `ctx.info` when the sidecar you named runs one of those passes.
`test_the_corpus_sized_tools_say_what_they_cost` fails if a tool stops saying it.

**Why the line went rather than moving a fourth time.** It was drawn on read-vs-write, which never
described the code; `enrich_module` was extended-only while being step 6 of the taught order (0.4.0);
`compare_to_published`'s own docstring handed the caller a `registry_download` + `compare_modules`
pair the default tier did not have, and an unattended run followed that sentence into nothing and
concluded the capability existed nowhere; `refresh_sidecar` was invisible to both 2026-08-21
unattended runs, which each reported that `rm resolution.csv` is how a stale sidecar is re-derived.
Each fix moved one tool across the line. **Hiding a tool never made its pass cheaper** — it made the
tool invisible to exactly the sessions doing the work that needed it. `F47` closes on this and moves
to `previous_issues.md`, against its own recommendation, which was to keep the tier and write a test
for the silence.

The two guards that caught three of those survive, narrower:
`test_every_tool_the_taught_workflow_names_exists` parses `server.INSTRUCTIONS`, and
`test_docstrings_only_name_tools_that_exist` asserts the same over every description — with the "that
is a field, not a tool" exclusions generated from the live input schemas and our own models rather
than hand-kept. `tests/test_modes_and_auth.py` is now `tests/test_surface_and_auth.py`.

Renames, for anyone with a call site: `register_extended` → `register_citation_graph`,
`register_extended_passes` → `register_bulk_passes`, `check_sidecar(name, mode=…)` →
`check_sidecar(name)`, and the `essentials_client` / `extended_client` fixtures → one `client`.

**Not adopted from the template: `set_mode`.** It makes the tier switchable per session instead of at
startup, which is the right answer for a server that keeps its tier — and the wrong one for a server
that has just concluded the tier costs more than it buys.

### The session token store is FastMCP's now, not ours

`SessionKeyStore` was reimplementing what the framework already provides. It is gone, and
`authenticate` / `registry_register` write into FastMCP session state instead —
`ctx.set_state("registry_token:<target>", …)`, which namespaces by `ctx.session_id` for us.
`resolve_api_key(ctx, settings, target)` is now awaited and is the only entry point; the
`require_key` alias goes with the store, as does `register_stdio_only_unlock`, which existed
because unlocking tools for one client used to be impossible without leaking them to every
client — `ctx.enable_components()` is session-scoped, so it is not impossible any more.

**The key stays two-axis.** The template this repo is built on keys session state by session
alone; here the target is part of the key, because an author may hold an account on production
and another on the polygon and the two tokens are not interchangeable. Flatten it and the second
`authenticate` silently retargets the first.

Two properties of the framework store that the hand-rolled dict did not have, both now stated in
`auth.py` and `docs/FOR_DEVELOPERS.md` because they are load-bearing: an entry **expires after
24h**, after which the session is asked for its token again, and the default backend is an
in-process `MemoryStore`, so a multi-process HTTP deployment must pass a shared
`FastMCP(session_state_store=…)` or a worker will not see what another worker stored. Neither
affects a stdio plugin, which is one process and one session.

Nothing changes for a caller: the resolution order, the per-instance scoping and the friendly
refusal are the same. `registry_publish`'s `ctx` stopped being optional, which is the one
signature that moved.

## 0.20.0 — 2026-08-24

Everything below this heading landed after `v0.19.0` was cut, including the entries that sat under
an `Unreleased` heading until this release absorbed them.

### `audit_module`: the offline arithmetic a curation pass had to write by hand (`RM26`)

Every other gate here answers *"will this build?"*. Two unattended curation passes over eighteen real
modules found **every** genuine defect by writing Python over the CSVs, while `validate_module`,
`compile_module`, `lint_rows`, `registry_check` and `registry_validate` all returned green — correctly,
because the modules built. `audit_module` asks the other question, offline, over the same files.

Five signals: whether `weighting:` says what the `weight` column means (in both directions, since an
empty weight column and a deliberately unweighted module are the same bytes); whether any recorded
check ran over zero subjects or was skipped; whether a check counted disagreements and kept none of
them; whether an `effect_size` is really the Z-statistic of its own p-value under a label saying
otherwise; and whether rows asserting a clinical significance have any paper behind them — over every
table the models say can carry `clin_sig`, not `variants.csv` alone. Plus a per-column fill count for
every authored table, which is data rather than a decision and lives in its own field.

**The output is three lists and the third is the point.** `decisions` is what somebody must choose;
`clear` computed and found nothing; **`not_computed` is not a pass** — the file that signal reads is
absent, and each entry says which and so what. It reports and never repairs, and a signal is not a
verdict: a module raising one is out of date or undeclared, never broken.

**Validated against the corpora that produced the complaint rather than against fixtures.** It
reproduces `superhuman`'s 190 empty weights, the six curated modules' undeclared scale, the 52
`detail: null` findings split 20/32 across `cancer` and `pathogenic`, and `clinical_significance` at
`subjects: 0` on all eight of the other corpus. It also finds seven rows a hand-repair pass missed —
still labelled `beta` while carrying the Z of their own p-value. The discriminator is clean at that
tolerance: 573 genuine betas do not match, 8 do, no OR matches, and all 296 rows already labelled `Z`
do.

Named in `module-check` and `module-status` rather than in `server.INSTRUCTIONS`, which has 49
characters of headroom under its ceiling. `validate_module`'s docstring now says out loud that a green
answer means the module builds and nothing more.

### `pyyaml` is a declared dependency, and `S74` is why it has to be

`compare.py` has always called `yaml.safe_load` on `module_spec.yaml` and leaned on a transitive pin;
`audit.py` does the same. Both do it because `compiler._load_yaml` is private and nothing public
returns a `ModuleSpecConfig` — filed upstream as format-tree `S74`, tracked here as `F67`. Declared for the same reason
`httpx` is: a transitive pin is not a contract.

### Two checks over `conclusion`, the required cell nothing compared to anything (`RM27`)

`conclusion` is the sentence a person reads about themselves. It is `required: true`, and until now
no gate anywhere read it — an unattended run handed `lint_rows` twelve real rows and got zero errors
and zero warnings while four of them described a different genotype than the one they sit on.

Two rules, both in `authored_checks.py`, both reaching `lint_rows("variants.csv", …)` and
`validate_module`'s `authored_findings`:

* **A conclusion naming a genotype that is not the row's own — `warning`.** The token has to be
  buildable from alleles that occur at *this rsID's own locus*, which is what makes the rule usable:
  it excludes `TG` inside "raised plasma triglyceride (TG) levels" by construction rather than by a
  stop-list. Aggregated per rsID, since a swapped pair is one decision.
* **One conclusion shared by genotypes that score differently — `info`.** A question rather than a
  defect: one association sentence over a het and a hom is reasonable when only the dose differs, and
  the point is that nothing asked. One finding for the table, not one per group.

**Both counts were reproduced before the code was believed.** The six curated modules the rule was
measured on are still on disk, so it was run over the same 1,418 rows: **20 rows and 492 groups,
per module identical to the published table.** That also settled a design question the prose could
not — matching the slashed spelling too gives 24, and all four extras are the same sentence, where
`C/A` names *the SNP's alleles* rather than anybody's genotype. So only the bare doubled form is
matched.

Rule 1's level is the measurement's doing: precision is roughly 60%, the remainder being comparative
or quoted prose, and a rule right six times in ten belongs in front of a reviewer rather than in
front of a compile. Neither finding blocks anything, and both carry
`source: "just-module-creator"`. `module-curate` said *"Nothing checks a conclusion"* and now says
what these two reach and what they do not.

### `review_queue` was losing its own records to a space in a source name (`F61`)

`record_override` appends a machine-readable marker to `ProvenanceItem.rationale`, carrying
the digest, the source and the timestamp that upstream's schema has no room for. The reader's
pattern encoded `source=` as `[A-Za-z0-9_.-]+`, and nothing on the writing side enforced that
— so `source_name="GWAS Catalog"` was written happily, failed to parse on the way back, and
the record was reported as **somebody else's provenance**. An unattended run recorded six
overrides on two modules and then got `{"total": 0, "entries": []}` from the tool whose whole
job is to say what to review.

`source` and `by` are now delimited by the literal key that follows them rather than by a
character class, so both are free text as they always were on the writing side. **Records already
written parse now, measured on the real ones rather than on a reconstruction**: the six records that
run left in `modules_dogfooding/work/*/provenance.json` are **0 of 6 under the old pattern and 6 of 6
under the new one**. Their source names are exactly the pathological shape — *"module's own prior
authored value (big_five_personality_snps@2.1.0 as published)"* — spaces, parentheses, `@` and `/` in
a field the reader thought was `[A-Za-z0-9_.-]+`. A verbatim pre-fix marker is also a test. Two smaller repairs in the same round trip: the
`Source said:` fragment is split off with `rpartition`, because a justification quoting the
phrase in its own prose had its sentence read back as the archive's answer; and a newline in
a handle is collapsed rather than splitting the marker beyond recovery, while a `field` that
is not a column name is refused rather than written into a published file unreadable.

### A second `enrich_module` on a directory already being enriched now refuses

The one data-integrity finding in either run, and it is fixed rather than warned about.
`enrich_module` dispatches the enricher into a worker thread, and a worker thread cannot
be interrupted — so a client that gives up on the request leaves the work running, and it
still rewrites `resolution.csv` when it finishes. Measured: an aborted 330-variant run was
still alive when the author restored the published sidecar and re-enriched; the second call
read the restored file, reported `resolved: 330, sources: ["cache"]` correctly and
instantly, and the first call then wrote its partial result over it, leaving **162**
distinct rsIDs plus a rewritten `verification.json`. The module validated, closed and
compiled green, because every count in it agreed with every other.

A directory with an enrichment in flight is now claimed, and a second enrichment of it
raises with what is happening and when the other call began, instead of succeeding into a
file that is about to be overwritten. The claim is released in `finally`, and that ordering
is the fix rather than an implementation detail: `run_sync` defaults to
`abandon_on_cancel=False`, so the await does not unwind until the thread returns — the
claim therefore covers exactly the window in which the abandoned write can still land.

**The honest limit is that it is in-process.** It cannot see an enrichment started by a
different server process, and there is no lockfile in this tree or upstream's. What it
stops is the sequence that actually happened, where both calls came from one session. The
durable repairs are upstream's — a tmp+rename write, incremental persistence, and an
advisory lock over the read-modify-write window — and are filed there.

### The duplicate-content gate rewards a cosmetic edit, and now says so

`weighting:`, `README.md`, `authorship:` and the entire verification record sit outside
`content_signature`. Both skills already said so. What neither said is what that does to a pass
that improved only the declarations: one run declared the weight scale, wrote a README, added an
authorship entry and re-ran eight checks, and `content_signature` had not moved a bit, so the
registry refused the publish as duplicate content. It was right to. But "declare the scale you
never declared" is the most-recommended improvement in this pack and there is no way to ship it
as a version.

The part worth writing down is the incentive rather than the gate. **Any trivial row edit defeats
the hash**, and the module that results looks identical to an honest one — same green compile,
same provenance record, same closure, and nothing flags it. An agent measured on "modules
published" has an obvious move and it is the wrong one. `module-publish` now names the three
honest options and says plainly not to manufacture a change to get past the gate.

Also unstaled in `module-weights`: it said `describe_table("module_spec.yaml")` "will not point
you at it", which was true and is the reason several sessions concluded `weighting:` did not
exist. `describe_spec_file()` answers it now.

### Stale `extended` markers in `docs/`, and two trip wires

The tier move's marker sweep covered `skills/` and the new guard reads tool descriptions, so
`docs/` was the one place nobody's pass touched — and it still carried the deleted clause
verbatim (`FOR_DEVELOPERS.md` twice, `BEYOND_BASICS.md`, `DESIGN-version-compare.md`). Fixed,
and the two entries that are still true — `literature.csv` and `gwas_effects.csv` remain
gated — are annotated as half-superseded rather than rewritten, since the finding they
record is unchanged.

**`check_sidecar` defaulted its tier argument to `"extended"`, so a call site that forgot it
skipped the gate silently.** A budget guard must fail closed; the default is `"essentials"`.

**`server.INSTRUCTIONS` had one character of headroom.** The block interpolates three version
strings now — format, compiler and, since this release, the plugin's own — against a
reservation sized for two, so an upstream patch bumping `0.6.9` to `0.6.10` would have failed
the suite on somebody else's release. Prose trimmed to 1,999 characters and the reservation
raised from 24 to 36, which is per version string rather than a flat margin.

## 0.19.0 — the review half of the lifecycle becomes reachable

Everything below came out of two independent unattended agent runs on 2026-08-21, each
against plugin 0.18.0 and each, decisively, **in the default tier**: a curation pass over
the eight modules then on the production registry, and a revision pass over ten modules in
`just-dna-lite`. Between them they logged 57 findings. The through-line is that this surface
implements the authoring half of its own model well and the reviewing half barely at all —
and that a good deal of what looked missing was present and hidden.

### the two read tools that answered the wrong question, and the file nothing described

**`describe_spec_file` is new, and `describe_table("module_spec.yaml")` now redirects to it.**
Rule 1 of the server instructions is *ask the tool, never memory*, and the one file every
module has fell through the authoring route into *"Unknown table kind 'module_spec.yaml'"*
followed by a list of CSV kinds — a dead end reached by following the rule. The only path
left was `authoring_reference`, which returned **164,297 characters**, overflowed the result
limit, spilled to a file and had to be grepped: three calls and a regex to learn three field
names. The redirect shape already existed for machine sidecars, which refuse by naming the
tool that answers; the spec file just was not wired into it.

Everything the new tool returns is generated from `just_dna_format.spec.ModuleSpecConfig`,
so it cannot drift from what the compiler accepts, and a test compares its top-level keys
against `model_fields` — an upstream addition fails the suite rather than going unmentioned.
`weighting:` and its three fields now arrive in one call. Both runs found that block
undeclared on every module they touched, and one of them called it *"invisible by
construction"*.

**`check_identifiers` returns the verdict by default instead of the roster.** It answered a
clean 325-gene module with every record in full — roughly 30 kB of `approved` — to report an
empty `stale`, putting the interesting fields last, after everything that did not matter. The
same call on a 4,793-gene module is about half a megabyte of agreement. Both runs reported
this independently. `genes` and `traits` now carry only what needs attention, `gene_tally` /
`trait_tally` say how many were checked and how many agreed, and `detail=true` returns the
full roster unchanged. The counts are produced by counting the verdicts, so they cannot
disagree with the records, and **`null` is not `0`**: null means that half was never asked.
A state meaning the check could not run is never counted clean, which is the same rule the
tri-state fields already held.

**`registry_check` stops asserting `false` about checks that never ran.** With no token
stored it returned `valid: false` and `name_matches_path: false` on a module that passes
`validate_module(strict=true)` clean and whose name does match its path — beside `verdict:
null`, `verdict_unavailable`, `unchecked` and a `next_step` that between them make the
network tier impossible to misread. Two plain booleans asserting the opposite of four
careful three-valued fields in the same response. Both are `bool | None` now and `null` when
nothing ran, as is `registry_url`, which was `""` meaning unknown rather than empty. The cost
was concrete: a caller branching on `valid` — the obvious field, named the same as
`validate_module`'s — concluded a clean module was invalid because a credential was missing.

**`registry_search` can reach the namespaces a listing hides.** It now takes `group` and
`namespace`, passed through to the client, and **neither is defaulted from `target`**. The
registry deliberately excludes test/sandbox namespaces from every listing except `group=test`
— documented policy since registry 0.8.0, and correct on production — and the polygon holds
essentially nothing else, so `registry_health` counted 9 modules there while `registry_search`
returned `total: 0` and no tool could list the instance whose entire purpose is rehearsal. The
temptation is to send `group="test"` whenever `target="test"`; that is refused deliberately,
because nothing forces the prefix on a polygon namespace and a silent default would hide an
unprefixed one, rebuilding this defect one level up. Instead the docstring says which group
lists a rehearsal, and **an unfiltered zero now says what it left out** rather than reading as
absence. A zero under an explicit filter does not get that explanation, because an explicit
`namespace` pops the exclusion server-side and blaming the filter would be a false reason for
a true zero.

### three descriptions that said something the code does not do

**`enrich_module` promised a task id and polling. There is neither.** The tool is
declared `task=True`, but that makes tasks *optional*: a client that sends no task
metadata gets an ordinary synchronous call, and the usual ones send none. So it blocks,
and progress is reported once before the work and once after and never during — which is
why a large module trips a client **idle** timeout rather than a duration one. Measured:
32 variants return in seconds; 330 and 474 were both killed client-side at 1800s. The
docstring now says all of that, along with the two consequences a run has to plan around:
nothing is written until the very end, so an interrupted run persists nothing and
merge-not-clobber cannot help because there is no partial write to merge; and the
interruption is client-side only, so the work continues here and still writes when it
finishes — a call reported as failed can overwrite the file *after* a later call has
already reported success against it. The same claim is corrected in
`skills/module-enrich` and `docs/FOR_DEVELOPERS.md`, which had it too.

**`record_override` contradicted the server's own rule 2, and there was no correct
answer.** The tool said *"call this in response to a reported mismatch, never ahead of
one"*; `INSTRUCTIONS` says *"you MAY write — and YOU log it: nothing logs a hand edit, so
call `record_override`"*. A run whose checks all came back clean made every edit on its
own arithmetic, so it could satisfy one instruction only by violating the other. Two
different acts were sharing one docstring, and the discriminator was already in the
signature: **`source_value` given is an outranking claim** and the ordering binds, because
an author who could mark a row outranked before the mismatch fires would destroy the
signal that catches a wrong row; **`source_value` omitted is an edit log** and nothing is
ordered. Also stated plainly now: one call is one `(variant_key, field)` pair with no bulk
form, so a column-wide correction is 214 calls in a real module — the workaround is named
as a limitation rather than left to be discovered; and `value_sha256` digests the authored
value *string*, so two rows corrected to the same value share one digest.

**`INSTRUCTIONS` now states the plugin's own version.** Both runs independently spent their
first calls working out which of two installed copies had answered — one by reading
`installed_plugins.json` by hand, the other by `ls`-ing both caches and counting skill
directories. The block already named the format and compiler versions and told the reader
to compare against them, which is a number the surface never showed. It fits inside the
2048-char host window that 0.14.0 overran by 7,172 characters, with the version slack left
alone: prose was trimmed to make room, because that slack exists for version strings
growing and spending it would be borrowing against the next bump.

### `compare_to_published` was hashing the local side by a rule nobody publishes

**It normalized newlines on the local side and compared the result against a published
digest taken over raw bytes.** `manifest.inputs[]` is filled by `file_entries` over the
bytes on disk — locally and server-side alike, since the registry runs the same compiler —
and upstream's RM82 docstring says so outright: *"`manifest.inputs[]` is deliberately not
[normalized] … that field is filled independently, by `file_entries(spec_dir,
_INPUT_FILES)` over the raw bytes, and the two were only ever equal by coincidence of
computing the same thing."* Our code comment asserted the opposite and cited a measurement
that does not reproduce.

The normalization exists for exactly one consumer, the closure attestation
`verification.module_binding`, so that an editor rewriting line endings cannot un-close a
module. Borrowing it here inverted its purpose: **it fired on precisely the CRLF-carrying
files it was meant to protect.** Python's `csv` writes `\r\n`, so 31 of the 34 authored
CSVs across the eight modules on the production registry are CRLF, and the per-file
verdict was wrong for effectively every file of every module. The digest printed as
`local_sha256` matched no bytes anyone had ever recorded — not the file's, not the
manifest's — so an author could not reconcile it by hand either.

`content` stayed correct throughout and is the governing verdict, which is why this
surfaced as noise rather than as a wrong answer. But the tool's own note lists "a CRLF"
among the real differences it tolerates, while here there was no CRLF difference between
the two files at all: it manufactured the discrepancy and then explained it away.

**The test suite could not see it, for a reason worth keeping.** `test_compare_published`'s
fixture built its manifest with `authored_input_entries` — the tool's own wrong rule — and
then confirmed the two agreed. A check whose expected value comes from the thing under test
measures nothing; that is a rule this repo holds about module data and had broken in its own
suite. The fixture now uses `file_entries`, which is what a publish writes, and three tests
fail on the old hasher including the round trip that had always passed.

### the extended tier stops hiding the way into somebody else's module

**`registry_download`, `reverse_module` and `refresh_sidecar` are in every tier now.**
The clause that put them behind the mode flag — *"or that reads back somebody else's
compiled artifact"* — is **deleted rather than narrowed**, because it was never a cost
argument. Fetching one named version of one named module is bounded by exactly what the
caller named, which is the essentials test; reversing one artifact directory is a local
read with no network at all. What is left in the flag is one rule and no exceptions: **a
corpus sizes it.**

The clause cost two independent unattended runs their whole task. Both ran in the default
tier. Neither could see `registry_download`, so both reported that no tool fetches a
published module — one wrote a bespoke script against an undocumented `/files/` endpoint
to get past it, and observed that an agent restricted to the plugin's own tools "could
complete step one of this task: list the modules, then stop, because it could not obtain
one." Neither could see `refresh_sidecar` either, so both reported that nothing re-derives
a stale sidecar and that `rm resolution.csv` is the sanctioned interface — which was the
single highest-value action either run took, and this tool does it with a verified capture
and the `signature_moved` canary instead of a delete.

**`refresh_sidecar`'s cost objection was real, so the gate moved to the argument rather
than being dropped.** It runs whichever pass owns the sidecar, and `gwas_effects.csv`'s is
measured at 382 requests for one real module. That is true of two of the seven entries;
the other five, `resolution.csv` among them, are bounded by the rows you wrote, and gating
the tool gated those too. `Sidecar.corpus_sized` now marks the two, `check_sidecar` refuses
them outside extended while naming what is reachable, and a test pins that set against the
passes `register_extended_passes` gates — two independent producers, so the marker cannot
drift from the tier.

**The guard that was missing.** `test_the_taught_workflow_runs_in_the_default_tier` has
covered `server.INSTRUCTIONS` since 0.4.0, and this defect walked straight past it:
`compare_to_published` is essentials and its docstring handed the caller a
`registry_download` + `compare_modules` pair, naming a tool the default tier did not have.
An unattended run followed exactly that sentence, found nothing, and concluded the
capability existed nowhere. `test_docstrings_only_name_tools_this_tier_has` now asserts the
same rule over every essentials docstring: naming an extended tool is fine, naming one
without saying so is not. This is the third time this shape has shipped — `enrich_module`
in 0.4.0, `lookup_identifier` before it — and the first time the guard covers descriptions
rather than only the taught order.

### nine skills stop being shadowed by a command that never loaded them

**`commands/` is deleted.** The nine routing shims RM20 shipped each carried one
instruction — *"load the `<name>` skill and do not work from memory of it"* — and a
command shadows the same-named skill, so invoking any of those nine names returned the
shim's own text and the skill body never loaded. The instruction not to work from memory
was delivered by the thing that prevented loading its source. Nine of twenty skills were
unreachable this way, `create-module` among them, which is the entry point
`server.INSTRUCTIONS` names: *"Load `create-module` to route."*

The eleven skills with no command file were reachable throughout, which is what made the
surface read as working: `module-status` and `module-install-local` delivered full bodies
in the same sessions where `module-check` and `module-revise` delivered routing text.

Nothing is lost by the deletion. A skill is invocable as `/<name>` on its own — the
eleven unshadowed ones always were — so `/create-module`, asked for by name on
2026-08-21, still exists and now actually loads its router. Both manifests drop their
`commands` declaration; `README.md` no longer claims nine of them.

**Every RM20 test passed the whole time.** Each asserted that a shim *routes* to a skill
that ships; none asserted that invoking the name *delivers* one. Those four tests are
replaced by one guard on the collision itself — a command may exist, it may not share a
skill's name — plus a check that neither manifest declares a directory that is not there.
The guard was run against the restored shim and fails on it.

Found independently by two unattended runs (`F-15`, `D25`), corroborated by the split in
a live session's own skill listing — the nine showed their command's short description,
the eleven their skill's long one — and confirmed by a `Skill(create-module)` call that
returned `commands/create-module.md` byte for byte.

## 0.18.0 — the catalog reads stop guessing which registry they are talking about

**`target` is now REQUIRED on every tool that reads a catalog** — `registry_search`,
`registry_get_module`, `registry_download`, `registry_is_published` and `compare_to_published`, which
is the one whose name carries no `registry_` prefix and was therefore the one the guard could not see.
`DEFAULT_CATALOG_TARGET` no longer exists, so a grep for it is the check rather than this list. It
used to default to `prod`, on the reasoning
that the published world is what such a question is about. That was right about the common case and
wrong about the common **mistake**: somebody rehearses a publish on the polygon, reads it straight
back without noticing that the read has a different default from the write, gets nothing, and
concludes the catalog is broken. Two instances that share no database cannot be disambiguated by a
tool — so it asks, and the schema's enum puts both options at the call site.

`DEFAULT_CATALOG_TARGET` is gone. `DEFAULT_WRITE_TARGET` stays and stays `test`, for the reason it
always had: a forgotten `target` on a write costs nothing on the polygon and is irreversible against
production.

**This is a wire-contract change.** A caller that omitted `target` on one of those four tools now
gets a validation error instead of a confident answer about the wrong instance, which is the point.

### One leftover, and two documents that still described the old rule

The change was written and tested on 2026-08-21 and left uncommitted when its session ended, so its
last mile was never walked:

- **`registry_search`'s docstring still promised the default its own signature had just removed** —
  *"`target` defaults to **production** — unlike the write tools"*. An agent reads the docstring, so
  the tool was arguing with itself at exactly the call site this change exists to clarify.
- **`module-101` and `CLAUDE.md` §11 both still said "catalog reads to production."** The claim is
  now stated where the enforcement is: the reads take no default, and the four tools are named.

### The server's map line follows the router

`server.INSTRUCTIONS` said *"Load `module-101` for the procedure"* — one hop indirect since 0.17.0,
and `module-101` was never the procedure. It now reads *"Load `create-module` to route."* The
instructions sit at 2012 characters against the host's 2048-character truncation, which is why the
line got shorter rather than more explicit.

## 0.17.0 — `/create-module` comes back as a router, and `module-101` gives up the flowchart

**The name was load-bearing and the split took it away with the file.** `create-module` was the
1431-line canonical procedure until 2026-08-20, when it was dismantled into the stage spine and
deleted. That was right — a file loaded whole to answer any question is a file nobody updates in the
right place — but it also removed the door an author walked through. Somebody arriving with *"make me
a module"* was left with a map that told them a door existed somewhere. Asked for back on 2026-08-21:
*"make it a small helper/wrapper skill hinting at relevant sequence of actions agent takes to create
module from different stages."*

**What shipped is a router and nothing else.** `skills/create-module/SKILL.md`, 106 lines against a
500-line skill ceiling:

- **An entry-point table read before anything runs**, because the entry is almost never step 0. A
  trait and nothing else, a theme plus sources, a zip from an outside session, a directory whose state
  nobody knows, a module that already exists, a gene panel a source publishes, a message nobody
  recognises — seven starting points, seven different first loads. **When two rows apply the later one
  wins**: a second pass entered as a first one re-derives what is already on disk and overwrites
  judgements nobody recorded.
- **The lifecycle diagram**, and the two ordering rules that matter more than the order — that only
  enrich and cross-check ever fetch, and that curating before enriching is load-bearing rather than
  tidy.
- **One row per stage**: the decision that stage exists for, the skill that owns it, and the two to
  four tools it calls. Tiers are named where they bite and stay `module-101`'s to explain.
- **The three re-entries**, which are the normal case rather than the exception.

It owns **no procedure, no column value, no warning phrase**. `tests/test_skills.py` pins that with a
200-line ceiling — half the skill ceiling — and asserts it names all eight spine skills plus
`module-revise` and `module-status`, because a router that cannot reach a stage is a dead end and one
that only knows the spine sends a second-pass author through a first pass.

### `module-101` lost what moved, rather than keeping a copy

One fact, one home, applied to the router itself. Out of `module-101` and into `create-module`: the
lifecycle diagram, the "curate before you enrich" rule, the `## "How do I create one?"` answer, the
eight stage rows of the routing table, and the closing spine roster — which had also gone false, since
it said no skill carries the whole procedure *because `create-module` was deleted*. The creation
triggers left its frontmatter with them; `module-101` matches orientation questions now, and two
skills matching one trigger was the duplication at the layer that decides which file gets loaded.

`module-101` keeps what it is for: what a module is, the four packages, the tool roster and its tiers,
the minimal authored surface, the sixteen worked examples, the framings that landed on a real
beginner, and the four rules the tools enforce. 410 lines → 383.

### The ninth command

`/create-module` — the ask was for a slash command and the command layer already had the shape for it:
route to the skill, add the one warning that matters at that door (a directory that has been here
before is a second pass), and carry no procedure. Nine commands against twenty skills; a command per
skill is still the crowding `RM20` refused.

## 0.16.0 — 0.6.6 adopted: four restatements retire, and one of ours contradicted itself

**Format / compiler / enricher 0.6.1–0.6.4 → 0.6.6, floors raised, adopted 2026-08-21.** The three
moved back into lockstep at 0.6.5 and 0.6.6 is the patch round after it. Nine `F<n>` of ours close on
it — `S47`, `S48`, `S49`, `S50`, `S51`, `S54`, `S55`, `S56`, `S57` — which is what filing at the
moment of discovery buys: every one was written in a single day's work five days earlier.

### Four maps we restated are now generated, and the fourth had teeth

- **`hints.DERIVED_TABLE_MODELS`** (`S47`) replaces `_PRODUCED_MODELS` *and* the roster, which had been
  borrowed from the registry so it could grow by itself while the models stayed by hand. One source
  now, and it is the compiler's own loader tuple. The `describe_machine_table` arm for a table that is
  real and undescribable by this build is gone with it: the two halves can no longer disagree.
- **`hints.key_fields`** (`S48`) replaces the `keyed_on` half of `_SUBJECTS` — the hand-kept string
  that named `modifier_cn` for all of 0.6 after upstream deprecated it, which is what the report was
  about. `list_tables` gains `key_rule` and both `describe_table` and `describe_machine_table` carry
  the whole `key` block, because `equality`, `overlap` and `subject` are three different claims about
  what a repeated key means and one string could only imply one of them.
- **`scaffold.companions_for`** (`S49`) applies the conditional half of the companion mapping and is
  what `scaffold_module` itself uses, so our answer and the act cannot disagree. Scaffolding a binning
  module beside `studies.csv` no longer invites an empty `variants.csv` that compiles strict-green
  while asserting nothing.
- **`hints.key_fields` again, for `refresh_sidecar`** (`S51`), and this is the one that changed
  behaviour rather than tidying it. Row identity there approximated each pass's merge key and was
  *different* on the two tables where one subject carries several rows: `clinical_assertions.csv` was
  keyed `(variant_key, dataset)` against a real key of `(variant_key, variation_id)`, so two ClinVar
  assertions on one variant collapsed into one subject and were **reported as a conflict**; and
  `gene_validity.csv` on `(gene, dataset)` against `assertion_id`, whose two-level fallback we had no
  way to express at all.

### `compare_modules` reported thirteen changed rows and no content change, in one payload

`authored_tables` read each CSV directly and never folded the spec's `defaults:` block. A `curator`
written on every row in one version and declared once under `defaults:` in the next is the same
content — `content_signature` says so — and the report came back `content: same` beside thirteen rows
changed on `curator` and `method`. Measured on a pair built from `hfe_hemochromatosis`: identical
digest, thirteen rows moved.

That is the defect we filed against upstream's `lookup_variant` the day before (`S61`), on our side of
the boundary this time: a finding that contradicts the data teaches the reader to discount findings.
`compiler.spec_tables` (`S53`) returns the folded rows, which is exactly what this needed and had no
public way to get — the fold lives in two private symbols and reimplementing it is what produces the
wrong answer.

### The one new authored column in the whole range

**`StudyRow.curator`** (`S55`) — who located this row's quote, on the table where the attestation
lives. `find-evidence` and the `studies.csv` dossier tell an author to fill it and say the two things
that keep it honest: it is free text resolvable against `authorship` rather than a `machine_located`
boolean, and **nothing checks it**, because it is legible to a reviewer routing scrutiny and not to a
gate. Responsibility stays with the human author however the cell is filled.

**`ProvenanceItem.outranks`** (`S52`) is written by `record_override`, so the column a row disagrees
with is legible to a reader who is not us. The marker stays and is not a duplicate: it carries the
digest binding the record to the cell, which source was disagreed with, when and by whom. The *check*
half — whether a mismatch is downgraded on the strength of a record — did not ship and is not assumed:
a record still downgrades nothing and passes nothing.

**`titles_as_quotes`** (`S54`) is surfaced on `LiteratureReport` with a warning naming the PMIDs. Ours
and theirs both stay: theirs runs in the pass and answers for a pinned sidecar row, ours runs in
`lint_rows` and `validate_module` before any pass has. The four modules that provoked the finding have
every row pinned, so a check living in the fetch loop would have fired on none of the 3668 quotes it
was written for.

### Three behaviours changed for anyone recompiling

Stated in the skills where they land, because none of them reaches an already-published module — a
manifest is written at compile time.

- **A duplicate `(source, layer)` row in `licensing.csv` is an error** in validate and compile both
  (RM107). An inherited module carrying one stops compiling, which is the pair being noticed rather
  than the module breaking; `merge_sources_csv` keeps the **last** row under the key, so it is the
  wrong tool exactly where the two rows disagree.
- **`manifest.stats` describes the module** (RM121), so a recompiled PGx, copy-number or binning
  module becomes findable by gene. Thirteen passages across nine files said otherwise. A `pgs`-led
  module is the one shape it does not reach — `PgsRow` has no `gene` column to contribute.
- **The `faf95` warning is published once** (RM106), so a recompile publishes one fewer warning with
  no text changed.

Five other guards come out — `RM104` (the gene-metrics re-run raised `UnboundLocalError`), `RM105`
(`logo.jpeg` was attested and never uploaded; **re-publish a module that shipped one**), `RM109` (a
`source="manual"` row now suppresses the fetch, though a duplicate pair written earlier is still in
the file), `RM111` (three strings claiming a registry override of `license`, two of them
`Field(description=…)` that reach authors through our own tools) and `RM123` (a redundancy advisory
now says when its checker cannot see your table). **`RM108` and `RM110` stay open as minors and their
guards stay live.**

The `lookup_variant` snapshot-miss strings lost their trailing clause and `position remains unset` is
its own finding now (`S61`), so `SYMPTOMS.md` carries all three phrases and says which to grep for.

### Also in 0.16.0 — three quarters of the server's instructions were never reaching the model

**`Server instructions truncated from 9220 to 2048 chars`.** Found in Claude Code's own MCP debug log
while diagnosing an unrelated startup timeout. Nothing on our side raises, so this had been true for
every release that grew the text: the cut landed mid-rule-3, leaving the surviving instructions ending
on *"A mismatch against a source is not a defect report. Archi"*, and **every registry rule was absent**
— the polygon default, the irreversibility of production, the explicit-yes before promoting. A surface
whose entire job is to carry those rules was not carrying them.

**Dried to 2020 characters, and the rules are all still there.** The fix was not fewer rules but moving
the *procedure* out to the skills that already owned it — `module-publish` holds the two instances,
`find-evidence` the PMID and quote rules, `module-start` the email consent, `module-curate` the
1-based trap. Each fact was checked to have a home before it was cut. What is left is the map, the
taught order, and the six rules no skill may soften, ending in a pointer to `module-101`.
`test_the_instructions_fit_in_what_the_host_will_actually_keep` holds the budget with 24 characters
held back, because the text interpolates two version numbers and `0.10.12` is longer than `0.6.1`.

**Cold-start timeout, diagnosed and documented.** A first launch on a fresh install has to create the
venv and build the package; that overran a 30 s connect limit by 4 ms, and the retry connected in
3180 ms. Both manifests now set `UV_LINK_MODE=copy`, which is read by the `uv` we spawn — the plugin
cache and uv's cache sit on different filesystems, so uv was attempting a hardlink, failing, warning,
and falling back to a full copy. The README says how to warm the environment after an install, where
the MCP logs live, and that **`MCP_TIMEOUT` is read from the client's environment and cannot be set per
server in a manifest** — so we do not pretend to set it.

**Three places still called this a Claude-only plugin with one skill**: `pyproject.toml`'s packaging
summary, `docs/DOMAIN.md`, and `CLAUDE.md`'s own opening sentence. README prose was already dual.

## 0.15.0 — a module can run on a genome without a registry

**465 tests. Nineteen skills.** Everything below was already written up in the three sections that
follow; this is what the release is *for*.

**`module-install-local` — the third destination.** Until now the shortest honest path from *"it
compiled"* to *"it matched something real"* ran through a polygon publish, which costs a namespace, a
token and a name you have to live with. It does not have to. A compiled module can be registered into a
local `just-dna-lite` install and annotated against a real VCF with no registry in the loop. Verified
end to end against `assets/fto_bmi` compiled by our own `compile_module`: discovered with
`lead = weights`, position join, provenance read straight off the manifest. **Our artifacts need no
adjustment to be consumable.** The skill is explicit that this verifies nothing and is not a rehearsal
for publishing — it exercises the annotation seam where the polygon exercises the registry one.

**Three defects that were all the same shape: a claim nothing read.** The plugin listing named four
literature sources while six ship (OpenAlex and Crossref landed in 0.14.0, the version the manifest
declared). `CLAUDE.md`'s asset table had never learned `module-status` or `module-symptom`, so an agent
reading the roster would conclude the two doors did not exist. The README told Codex users about
sixteen skills that were eighteen, and called all of them commands when eight are. None of these could
fail, because nothing checked them. All three now have guards derived from the code —
`discovery.SEARCHABLE` and the skills directory — and the roster guard caught `module-install-local`'s
own omission within the hour of being written.

**`check_identifiers` no longer returns a traceback on a real path**, and argument checks precede the
offline ceiling there as they already did elsewhere. **arXiv stopped ORing query words**, which had made
every multi-word preprint search return noise, and **`paper_citations` stopped reading `cited_by` as its
own opposite**. All three were found by running the tools against real identifiers rather than by
reading code.

**Filed upstream this cycle:** `S61` to the format tree (`lookup_variant` returning a correct coordinate
and a *"position remains unset"* finding in one payload), and — through the unnumbered handoff channel,
which `CLAUDE.md` §8 now names as the third intake — the missing CLI wrapper for
`register_downloaded_module`, plus two probe-to-learn findings and two stale doc lines.

## Unreleased — the lookup, check and registry surfaces exercised live

**`module-install-local` — the third destination.** Nineteen skills. Until now the shortest honest path
from *"it compiled"* to *"it matched something real"* ran through a polygon publish, which costs a
namespace, a token and a name you have to live with. It does not have to: a compiled module can be
registered into a local `just-dna-lite` install and annotated against a real VCF with no registry
involved at all. The skill teaches the three routes in, which one preserves the `artifact_digest` you
tested (only the one that does not recompile), and the two failure modes that are silent.

**Measured, not inferred.** `assets/fto_bmi` compiled through `compile_module` and put in front of
-lite's own discovery with a scratch `JUST_DNA_MODULES_YAML` and `--no-sync`, so nothing in that tree
was touched: discovered with `lead = weights`, `_lead_join_strategy` → `('position', 'lead table
carries coordinates')`, 3 rows scanned, `read_module_provenance` → `('1.0.0', 'sha256:c3d633f0…',
None)`. **A module this plugin compiles is annotatable as-is.** Also settled a worry that looked real:
a locally compiled manifest carries `identity.namespace: null`, and local discovery keys on the
directory name and never reads it, so the missing namespace costs nothing.

**What the skill refuses to sell.** -lite calls `just_dna_format.integrity.verify_manifest` nowhere and
recomputes no hash on the annotation path — their own spec says so under *"specified, NOT
implemented"*, and we quote them rather than paraphrase. So the skill states plainly that a local
install verifies nothing and that a clean annotation run is not evidence the module is correct — the
same rule as a green compile, in a new place. It also says what it is *not*: the polygon exercises the
registry seam, this exercises the annotation seam, and neither substitutes for the other.

**Filed with the -lite team**, in the handoff doc that already exists rather than a numbered series
they never agreed to run: `register_downloaded_module` is the right function and has no CLI wrapper, so
our skill currently ships a `python -c` that reaches past their CLI into an internal — which we would
rather not do. Plus two probe-to-learn findings (a partial `manifest.artifact.files` makes a module
invisible while `list-custom` still lists it; name collisions resolve to the earliest source silently)
and two stale doc lines.

**The roster guard that caught its own successor.** `CLAUDE.md`'s asset table had never learned
`module-status` or `module-symptom`, so "sixteen skills" was right about the table and wrong about the
directory. Fixed, and `tests/test_skills.py` now pins the roster against the directory — it failed on
`module-install-local` within the hour, which is the whole point. The manifest description had the same
shape of bug: it named four literature sources while six ship, OpenAlex and Crossref having landed in
0.14.0, the version the manifest declares. Also guarded now, derived from `discovery.SEARCHABLE`.

**458 tests.** Everything below was found by running tools against real identifiers and the real
instances, not by reading code. One defect was ours and shipped; one is upstream's and is filed.

**`check_identifiers` was broken on a real path, and it was mine.** Shipped in 0.13.0 with the "does
not apply" case *computed and then not acted on*: the underlying call raises `ValueError` on a missing
`variants.csv`, so a module without one got a raw traceback where it should have got the considered
answer. Now it returns early, before the call. A malformed-but-present file is a third state and gets
the row and column (*"variants.csv line 2 [genotype]: Field required"*) rather than a stack trace, and
neither path writes anything. Verified live in both directions: **0 records → 3** on a real module
(`gene_locus_agreement` 13 subjects, `gene_symbol_currency` 1, `trait_currency` 0 with
`skipped=nothing_to_check` — the tri-state doing its job), existing closure preserved, and **no
`verification.json` created** on the module that never asked.

**Argument checks now precede the offline ceiling** there too, matching `registry_publish`'s naming
refusal and `paper_citations`: what is decidable without a network is decided first, so nobody is told
"you are offline" about a call that could never have succeeded.

**Filed upstream as `S61`:** `lookup_variant` returns, in one payload, `loci` carrying the correct
live coordinate **and** a finding reading *"position remains unset"*. The warning is the cache stage's
and nothing revisits it after the live lookup fills the gap. On a surface whose discipline is that a
warning on a green run is the interesting output, a warning that contradicts its own payload teaches
the reader to discount warnings.

**Confirmed working:** `lookup_variant` resolves `rs4988235` → 2:135851076 G>A and `rs1799945` →
6:26090951 C>G, `rsid_state: live`. `lookup_identifier` reports `MCM6` approved and `FAM58A` **retired
→ CCNQ**, a real HGNC rename. Both registry instances answer, serve **0.18.2**, and confirm their own
mode, so `mode_matches_target` is `True` rather than assumed; the polygon token resolves to account
`sheep` / namespace `test-sheep`.

**Workspace fact corrected:** production holds **seven** modules, not five — `CLAUDE.md` said five for
a day, which is precisely the staleness that line warns about. Two are new, and one is from a
namespace that did not previously exist.

## Unreleased — the literature surface was exercised live, end to end

Every literature tool run against real identifiers rather than fixtures. **454 tests.** What follows
is what the exercise found; the arXiv defect below was the largest.

**Confirmed working, and worth recording because none of it had been shown before:**
`literature_search` dispatches all six sources and `merge` combines across them — Enattah 2002
(`11788828`) arrives as **one** candidate carrying pubmed + europepmc + crossref. A Semantic Scholar
429 is reported `results=null, rate_limited=true` with the *"UNCHECKED, not empty"* warning rather
than as a zero. `lookup_open_access(pmid=…)` resolves the DOI through Europe PMC first and then asks
Unpaywall, both reporting `queried=true`, so its `false` is a real answer rather than a silent skip —
that was checked specifically because a `false` from a source that was never asked would be the
`F6` failure. `fetch_fulltext` returns `text_source=fulltext` for an open-access paper and
`text_source=abstract` for a closed one, which is the distinction that keeps an abstract miss from
reading as a verdict. `lookup_citation` withholds `doi` and publishes the same value as
`registry_doi`, so the refusal does not hide the number — it keeps it out of the field an agent would
copy.

**`paper_citations`: the `cited_by` spelling reads as its own opposite.** Everywhere else in
bibliometrics "cited by" labels the citations a paper *received* — Scholar's "Cited by 1,234" — and
here it means the works in its own bibliography. The docstring was already correct ("cited by it");
the token alone was not, and the token is what an agent passes. `references` and `cites` are now
accepted as unambiguous spellings, **`cited_by` still works** because the tool surface is a contract
and a dropped spelling breaks a caller silently, and the docstring leads with the trap.

**Argument validation now runs before the offline ceiling** in `paper_citations`. A bad `direction`
was answered with "the server is configured offline", which sends the caller to fix the wrong thing —
the same dead end `registry_publish`'s naming refusal already avoids by checking the decidable thing
first. Found because a test asserting the direction message could not reach it.

**Measured and not a defect:** Semantic Scholar returns **zero** references for Enattah 2002 — its
own API, HTTP 200, empty. The paper obviously has a bibliography; S2's coverage of older closed
literature does not. The docstring already says a short list is weak evidence of little citation
rather than proof of none. And `fetch_fulltext` output opens with ~411 characters of JATS front
matter (ISSNs, PMC ids) before the title, which only bites a caller passing a small `max_chars`;
the default is `None`, meaning no limit.

## Unreleased — the arXiv leg was returning noise, and only a live run showed it

**Found by dogfooding the shipped surface, not by reading it or testing it.** Asked whether the
literature features had been exercised with live queries, they had not — parsers were validated
against real payloads and raw calls made to capture fixtures, but `literature_search` itself had
never been run end to end. Running it returned, among lactase-persistence hits, a **particle-physics
paper**: *"Observation of the rare B⁰ₛ→μ⁺μ⁻ decay"*.

**Cause.** The shared query string is PubMed-flavoured — parenthesised groups joined by `AND`, plus a
`2019:3000[dp]` date clause — and it was handed to arXiv behind a bare `all:` prefix. arXiv splits an
unquoted `all:` value on whitespace and ORs the words, so `all:lactase persistence` matched on
*persistence* alone. Measured directly: four of four hits were topology and statistics papers, none
about lactase. **Every multi-word query had been returning noise since the arXiv leg was written.**

**No fixture test could have caught this**, and that is the part worth keeping: the fixture was
captured with a query chosen by whoever wrote the test, so it agreed with itself. The defect lived in
the *request*, and every test here checked the *response*.

**Fix.** `arxiv_query()` translates rather than forwards: each parenthesised group becomes its own
quoted phrase joined with arXiv's `AND`, the PubMed date clause is dropped because arXiv has no
equivalent field, and an embedded quote is stripped so it cannot close the phrase early and silently
change the search. Measured after: the same query returns a population-genetics preprint on IBD tracts
and runs of homozygosity, and the query that produced the physics paper now returns **zero** preprint
hits — which is the honest answer, arXiv having little on lactase.

Live end-to-end run also confirms the rest of the surface behaves: all six sources dispatch, `merge`
combines correctly across them (Enattah 2002 arrives as one candidate carrying pubmed + europepmc +
crossref), and a Semantic Scholar 429 is reported as `results=null, rate_limited=true` with the
*"UNCHECKED, not empty"* warning rather than as a zero.

## 0.14.0 — OpenAlex and Crossref, ported rather than depended on

Five literature sources become seven. **452 tests**, ruff clean, pyright 0 errors. Version bumped in
all three files. No upstream floor moves.

**`RM23` shipped as a port.** The evaluation ranked three shapes — depend on `paper-search-mcp`, fork
it with a `[scihub]` extra, or port the two sources we actually wanted — and the port won because it
is the only one where the Sci-Hub question **stops existing** instead of being managed. The fact that
settled it: `download_with_fallback(..., use_scihub: bool = True)` at their `server.py:763` is
**default-on**, against their own README, and a wheel ships every module whether imported or not.

What was taken is **API knowledge**: endpoints, parameter names, response shapes, and OpenAlex's
inverted-index abstract encoding. Not the code — theirs calls `requests` directly with a hardcoded
contact, and both are rules here. `NOTICE` carries their MIT text byte-identical to their `LICENSE`,
and a test pins the attribution, because attribution living only in a comment is one refactor from
vanishing and that is a licence violation rather than an untidiness.

**Two of their defects were fixed in the port rather than inherited.** Their polite-pool contacts are
the literals `openags@example.com` and `paper-search@example.org`; ours resolve through the three-step
chain, and a test forbids the literals returning in a quoted position. Their `Paper.citations: int = 0`
types "not reported" as zero; ours is `int | None`, and Crossref's absent open-access verdict stays
`None` rather than becoming `False` — Crossref says nothing about OA, so `False` would be a claim it
never made.

**One defect found by using the parser rather than reading it:** Crossref carries HTML entities in
`container-title` as well as in titles, so a real record's venue arrived as `http://isrctn.org/&gt;`.
Routed through `_title`, the decoder the Europe PMC parser already used. The test asserts the fixture
really contains entities, so it cannot pass vacuously.

Fixtures are real captured responses to the request `Discovery` actually makes, contact included.
Two tests that hardcoded "four searchable sources" now derive from `SEARCHABLE` — the hand-kept-list
rot, caught in a test.

**What we gave up:** seven further sources (CORE, DOAJ, Zenodo, HAL, OpenAIRE, BASE, dblp), and two
clients are ours to maintain. Their suite covered neither of the two we took.

**`RM24` is answered by construction** for these two: a ported client goes through our gate, so there
is no unpaced third-party transport. It stays deferred for anything not yet taken.

## Unreleased — logs get read before the catalog keeps them

**`RM25` shipped.** `logscan.py`, a `review_logs` tool, and a warning inside `registry_publish` so it
fires at the one moment the decision can still be made. **443 tests**, ruff clean, pyright 0 errors.

`_collect_logs` runs on every compile with no flag and no opt-out, so any `*.log` in a spec directory
is hashed into the manifest and uploaded — and a published version is immutable, with `yank`
delisting rather than removing. That sweep is correct as designed; what was missing was anyone
looking first.

**Calibrated on real data in both directions, which is the part worth keeping.** The true negative is
`assets/logs/quote-remediation.log` — a real log that really travelled to two polygon rehearsals —
and it returns **zero** findings. The true positive is a real submitted bundle's transcript
(`chd_depression_v1.zip`, 450 KB): **16** findings, three absolute paths shaped like
`/tmp/module_spec_szu7uiko` and thirteen lines up to **8304 characters**, the embedded-system-prompt
signature. The clean fixture tops out at 92 characters, so neither is a close call.

The one measured false positive was designed out before the code was written: the fixture contains
*"every rsID token"*, so credential detection matches a **shape** — a name, an assignment, a value of
real length — and never a wordlist. A finding also never reprints the whole line, because this output
is read by an agent whose transcript is itself retained.

**It reports and never strips, and it refuses nothing.** A log is a provenance record; publishing a
flagged one is often right and is the author's call.

**Five roadmap items closed to history** with their verdicts: `RM9`, `RM19`, `RM20`, `RM21`, `RM22`.
`RM24` deferred by the owner — timing, not substance; do not open the upstream issue without asking.

**`RM23` evaluated, and the recommendation changed.** Licence confirmed MIT. The finding that decides
it: `download_with_fallback(..., use_scihub: bool = True)` — **default on**, contradicting that
project's own README. Verified independently, as were the other two load-bearing claims: zero
`sci.?hub` references across all ten platform modules and all four substrate files, so vendoring is
clean; and fabricated polite-pool contacts (`mailto:openags@example.com`,
`paper-search@example.org`) that §5 forbids outright. Recommendation is now **vendor OpenAlex and
Crossref only** — 661 lines, MIT-attributed, rewritten onto `ServiceGate` — which is the one option
where the Sci-Hub question stops existing rather than being managed, and which takes the split NCBI
budget, the second HTTP stack, an import-time `.env` mutation and an `F6` tri-state loss out with it.

## 0.13.0 — four roadmap items ship, and the skill surface gets a front door

Version bumped in all three files (`pyproject.toml` and both plugin manifests). **431 tests**,
`ruff` clean, `pyright` 0 errors. No upstream floor moves: format/compiler stay 0.6.1, enricher
0.6.4, registry 0.18.2.

**`RM9` — the check tools moved out, rather than the promise being narrowed.** `tools/research.py`
opens with *"no tool in this module writes to a spec directory"*, which was true and quietly costing
something: `check_identifiers` lived there and therefore left no trace, so a module authored entirely
through this server showed nothing where a CLI-driven author's showed a record. The alternative was to
soften the sentence to "writes no authored cell" — upstream's own wording — and it was **rejected**: a
module whose opening line is a literal claim keeps it literal. New `tools/checks.py` writes the
attestation and says so in its first line.

What it writes is an attestation, never a value, and it follows the enricher's own three rules rather
than inventing any: a module with **no `variants.csv` gets no record** (the check does not *apply*,
which is not a skip, and writing one would mine a nonce onto a module that never asked); an
**outage is attested too**, because that is the run where the report is empty and an empty report
with no record reads exactly like a clean one; and **one call for every record**, since the
proof-of-work binds the whole document. `check_genes` / `check_traits` are now arguments and are
recorded, so narrowing a run narrows what the record claims. Tier unchanged — the tier line is cost,
not read-versus-write.

**`RM19` — `compare_to_published`.** One or two bounded GETs, no download: `resolve_version` when the
version is `latest`, then the manifest. It compares `content_signature`, per-file digests, every
fact-signature block, and the metadata outside every hash, and it **hands over** rather than
escalating — `registry_download` + `compare_modules` for row detail.

One defect found by testing rather than by reading: the design specified `compiler.file_entries` for
the per-file layer, and the publisher actually hashes through `authored_input_entries`, which
**normalizes newlines**. Measured on the HFE reference example, the raw hasher disagrees with the
published entry on two of three files — so the first implementation would have reported a byte
difference on every module authored on a machine whose newlines differ, forever. Upstream states the
reason that function is public: *"two tiers must agree on it byte for byte."*

**`RM21` — `registry_yank` / `registry_unyank`.** The client had both and we wrapped neither, so an
agent that published a mistake had no route back and the bad version stayed at `latest`. Token-gated
like every registry write, defaulting to the polygon like every other one — an unaimed yank that
silently delisted a production version would be the same class of mistake the tool exists to recover
from. The wording refuses to let it read as a fix: it stops a version being recommended, corrects
nothing, does not release the content claim, and the fixed publish is a separate act.

**`RM22` — `study_facts`.** The enricher already fetches the GWAS Catalog's `ancestry` into
`gwas_effects.csv`, and nothing surfaced it, so `studies.csv`'s `population` was being written from
memory — a published module carries `"Nagel M et al. — GWAS Catalog GCST006941"` in every
`population` cell, a citation label in a column that wanted a cohort, by an author who had the cohort
in the next file over. Surfaced and never filled: the Catalog frequently answers with several
ancestries at once, so which applies to a row is a judgement. `find-evidence` now says where the
answer is.

**Two new skills and eight commands (`RM20`).** `module-status` answers *where is this module and
what is the next decision* — the lifecycle was spread across eight stage skills and nothing answered
it. `module-symptom` is the front door to `SYMPTOMS.md`, which previously required loading
`module-101` and knowing to look. Eight commands, not sixteen: a command is what somebody
deliberately types to start something, never a stage an agent walks through. A test pins the set and
another keeps a command thin enough to stay a router.

**Upstream: `S60` was answered the same night** — accepted as their **RM124 for 0.7**, and it
unblocks their RM83. They also report `S51` shipped as RM115 and cut as **0.6.5**, which would make
our derived sidecar subject keys stale on four of seven tables. **Not adopted: 0.6.5 is not on PyPI**
(0.6.1 is the newest published), so this is §8's *fixed in tree, not released* state and our
derivation stays.

**`RM23` / `RM24` filed** on adopting a 25-source literature library, and `RM23`'s first draft was
corrected the same day: it led with `JMC_OFFLINE` as the objection to bundling, and that was a niche
capability vetoing a broad improvement. Offline belongs to annotation-time, where a genome is being
read — not to author-time, which is networked by nature. The objection that stands on its own is the
shared NCBI budget.

## Unreleased — two untested parsers get real fixtures, and a paywall stops being a dead end

No tool change, so no version bump: tests, fixtures and documents only. Suite **385 → 391**;
`ruff` clean, `pyright` 0 errors.

**`RM6` closed, and its premise was stale.** `parse_semantic_scholar` and `parse_arxiv` had no
fixture and no test since 2026-08-11, on the finding that both services 429 this host at IP level.
Re-probed through `Discovery` itself — the same endpoint, params and pacing the client uses, not a
curl approximation — **arXiv answers 200** and Semantic Scholar's throttle is intermittent and
endpoint-specific (`paper/search` sheds load, `paper/{id}` does not). arXiv had a real rate-limit
incident in late February 2026 which its maintainers acknowledged and fixed; we measured inside that
window and carried the conclusion for six months without re-probing.

Both fixtures are now committed, each a genuine response to the request the client actually makes:

- `assets/literature/arxiv_query.xml` — `all:population genetics selection`, 5 entries, **3 carrying
  `arxiv:doi` and 2 not**, so the published-preprint DOI branch is covered in both directions. That
  branch is load-bearing: a DOI is the only handle that reaches Unpaywall.
- `assets/literature/semanticscholar_search.json` — `lactase persistence`, 3 records, captured with
  the full `_S2_FIELDS` list so every field the parser reads is present. Real PMIDs on the trait this
  repo already fixtures elsewhere.

Six tests, ground truth computed from each payload rather than pasted. `F6` keeps its entry in
`dogfooding.md` with the diagnosis corrected — the tri-state result it was really about is
unaffected, and **the lesson is the re-probe**: an environmental verdict is a measurement with a date
on it, and this one had no expiry.

**`find-evidence` gains "When there is no legal copy".** The skill refused a paywall bypass and then
said nothing about what to do instead, so the refusal was a dead end. Four routes, ordered by how
fast they actually work — preprint check, asking the corresponding author (usually the fastest for a
recent paper), Open Access Button, then institutional access or ILL — plus the rule that matters more
than any of them: a row waiting on a copy stays **unchecked**, never downgraded to the much stronger
"read and not found". Triggers extended so it fires on *"paywalled"* and *"how do I get this paper"*.
The Sci-Hub question was put and answered **no**: shipping the code is the act regardless of what
triggers it, and it is the opposite of the `declared_use` gate this repo already enforces.

Its 429 troubleshooting entry is corrected to the measured behaviour rather than the assumed one.

**`RM15` closed.** Its last loose thread — one unreproduced report of `describe_table` returning a
0.5 shape under 0.6.1 — reproduced, and it is not a `describe_table` defect: the plugin cache holds
two stale servers (`0.2.0` on format 0.5.0, `0.7.0` on format 0.5.4) while the workspace runs 0.6.1,
so a 0.5 server answered a caller who believed otherwise. `RM13`'s `produced_by: SchemaVersions`
already guards it.

**Filed upstream: format-tree `S60`** (`F57` here) — an authored **overlay table** so a correction to
a derived sidecar never has to be written inside it. Asked of their compiler rather than built here,
because an overlay is authored input rather than a repair; it depends on `S51`.

**Roadmap decisions recorded** for `RM9`, `RM16`, `RM18`, `RM20` and the `just-dna-lite` hand-off,
plus two new items: **`RM21`** (expose `yank` — the client has it, we wrap it nowhere, and a publish
that turns out wrong has no route back) and **`RM22`** (the enricher already fetches the ancestry
`studies.csv`'s `population` wants, and nothing here surfaces it).

## Unreleased — the skills surface finally has a gate, and three docs stopped saying false things

No tool change, so no version bump: tests and documents only.

**`tests/test_skills.py` — 137 checks where there were none.** Sixteen skills and ~4,300 lines that
nothing ever gated, which is part of how the monolith reached 1431 lines and how tonight's move of
`SYMPTOMS.md` and `CLI.md` could have broken thirteen pointers with the suite still green. It holds
portable frontmatter (the six fields that survive outside Claude Code), the published name and
description limits, the 500-line body ceiling, every named skill actually shipping, every relative link
resolving, the stage spine being complete, and a long reference opening with a way in.

One of its checks pins `RM15` rather than a style: *"report, never repair"* is **not** banned — three
skills quote it in order to say it was retired, one of them being the canonical statement of what
replaced it — so what fails is stating it as **current**.

**Three claims the night made false, corrected where they were made:**

- **`logs/` was "the provenance subtree nobody fills"** in its own dossier title, in `module-tables`'
  router row and in `CLAUDE.md` §2. `record_override` is its first writer.
- **`provenance.json` was "recognised, and nothing here writes or reads it"** in the layout dossier,
  the spec-directory tree and `RM16`'s own build list.
- **`docs/FOR_DEVELOPERS.md`'s tool table read as the roster and listed 32 of 48.** That is the
  counted-claim shape `CLAUDE.md` §8 now warns about, so the repair is the one that rule prescribes:
  say what the table is for and give the call that cannot drift.

---

## 0.12.0 — `compare_modules`: what moved between two spec directories (2026-08-20)

`RM19`, built from the 699-line design study that had been sitting without a roadmap entry. **Essentials
and offline** — the cost is bounded by the two directories the caller named, which is the same shape as
`module_signature` and `compile_module`.

Three grains in one report, because the caller does not yet know which one they need — that is why they
called. `content` and `frame`; then per-table presence, counts and `identity_scope`; then **rows grouped
by the set of columns that changed**. The grouping is what makes the row level readable: 1,190 rows
moving in one column for one reason is one fact printed 1,190 times, and grouped it is one line.

Two rules the implementation turns on, both from the study:

- **Compare the parsed models' `model_dump(mode="json")`**, never the CSV text and never the parquet. It
  is the same normalization `content_signature` applies, so the row level cannot contradict the
  signature level, and formatting differences become invisible for free.
- **Never pair rows whose natural key changed.** One removed and one added, never one changed — pairing
  asserts *this row became that row*, which two directory listings cannot support.

Verified on `hfe_hemochromatosis` rather than on synthetic rows: a row reorder is `content: same` with
13 unchanged; a licence edit is `content: same` with the change under `sources.signature`; a retyped
rsID is `+1 -1 changed 0`; a changed `genome_build` is `frame: moved` with the counts beneath it
labelled *not comparable*; and `sources.csv` compares as the same table as `licensing.csv`.

`module-diff` and `module-revise` no longer say nothing compares two versions. What they say now is
narrower and still true: **nothing in the artifact or the catalog relates two versions** — no parent
digest, no stored record — and a comparison of two directories you already have does not create one.

`compare_to_published` is specified and **not built** (`RM19`).

---

## 0.11.1 — the review queue stops accusing an author of an edit nobody made (2026-08-20)

`F52`, found by dogfooding 0.11.0's own `review_queue` on `assets/fto_bmi` an hour after it shipped.
The module carries no `clin_sig` column, so there was no cell to compare a record against — and
`still_bound` reported `false`, which reads as *somebody edited this after the reason was written*.

`QueuedOverride.still_bound` is now `bool | None` and `ReviewQueue` counts `unbound` and
`subject_absent` apart. `null` means the question could not be put; it is not a `false`. That is
`CLAUDE.md` §2's own rule — *never collapse unknown into a boolean* — broken by the tool written to
satisfy §2's other half, and caught by using the surface rather than by testing it.

---

## 0.11.0 — the skills split completed, and two checks the audit's own findings needed (2026-08-20)

The night run after the audit. **`skills/create-module/` is deleted** and `RM17` ships. No floor move:
format/compiler 0.6.1, enricher 0.6.4, registry 0.18.2. 216 tests green, `ruff` clean, `pyright` 0
errors.

### One skill per lifecycle stage, and no skill holds another's procedure

`create-module` was 1431 lines loaded whole to answer any question — the shape that guarantees every
session re-reads it and none updates it in the right place. Every line now sits in the stage that owns
it, and the file is gone rather than left as a husk:

| Written | Owns |
|---|---|
| `module-start` | stage 0–1: triage a handed source, the preprint-currency check, the six-step claim triage, the email asked once, and what to declare at birth — `weighting:`, `authorship:`, the licence position `--use` asserts |
| `module-draft` | stage 2: the three drafters, `differs` as a decision rather than a defect, the eleven CPIC genes that lose every allele, star-allele filtering |
| `module-curate` | stage 3: the cells only a pilot settles, the off-by-one essay, genotype spellings, **how many rows is a report** |
| `module-enrich` | stage 4: the resolver chain, the ref-mismatch report and why its count is a floor, unreachable ≠ absent |
| `module-check` | stage 5: severity, the skip vocabulary, the attestations that record a check nobody could have run |
| `module-compile` | stage 6: strict as *reproducible*, the three signatures, the round trip and what it silently costs |
| `module-close` | stage 6b: the closure, what re-opens a module, the check records closing can drop |
| `module-publish` | stages 7–8: the two instances, the pre-flights, onboarding, and when to advocate for production |
| `module-weights`, `module-consumer` | the references the stages load |

`module-101` grew to hold the map-level half — the tool roster and its tiers, the beginner framings,
the two known gaps — and `SYMPTOMS.md` / `CLI.md` moved to `module-101/references/` with a table of
contents each, because they are read *from* every stage rather than *by* one. Sixteen skills ship;
the manifest description and `tests/test_plugin_manifest.py` moved with the count, and the test's
pinned pair is now `{module-101, module-start}`.

**All sixteen end with the same discriminator section** — what to apply silently, what to put in front
of a pilot — replacing the "cells no tool fills, with the refusal reasons" framing `RM15` retired.

### `RM16` — the counterstance gets its record, and a review pass gets a queue

§2 says this layer may write, that every move is logged, and that editing **against** a source needs a
reason that outranks it. None of that was real: no tool wrote a reason anywhere and `logs/` had no
writer at all.

`record_override` writes one into **`provenance.json`** — upstream's own file, already carrying
`variant_key`, `rationale`, `human_reviewed`, already in the registry's `RECOGNIZED_SPEC_FILES`, and
already outside `artifact.digest`, so the record costs no identity — and appends the move to
`logs/authoring.log`, which every compile sweeps up and publishes with no opt-out.

Four properties are the design rather than the implementation:

- **The record answers a reported mismatch; it cannot precede one.** A row markable as outranked
  *before* the check runs would destroy the only signal that catches the other pathway — a
  hallucination or a stale recollection, where the warning is doing its job. The two are
  indistinguishable at the moment the check fires, which is exactly why the ordering carries the
  weight.
- **It never produces a pass.** Downgraded, still visible, still in the queue.
- **It is bound by digest to the value it justifies**, so editing that cell again makes the record
  stale rather than silently attaching an old reason to a new value.
- **Per-field inside a per-row schema.** An outrank is per field; `ProvenanceItem` is per
  `variant_key`. Rather than design around a guess at `S52`'s answer, this writes one item per
  `(variant_key, field)` with the machine fields in a marker on `rationale` — so the per-field record
  **travels with the module** instead of living in a local cache a second author would never see.

`review_queue` reads them back, ranked worst-first, and is the priority list a review pass has never
had. `still_bound: false` first (the value moved under the reason), then `standing`, then `resolved` —
which means the archive caught up and the override was **vindicated**, the only such evidence this
format holds. `unknown` is honest rather than green: only `clin_sig` has the archive's current answer
recorded inside the module.

Left open and named in `RM16`: `refresh_sidecar` reading these records, which needs a sidecar-subject
mapping that only became a question once the capture existed; both docstrings in `refresh.py` now
state that narrowed reason instead of the retired "the log is empty".

### `RM17` — the check that can see a quote nobody located

Two spec directories differing *only* in `provenance_quote`, one honestly located and one all article
titles, came back byte-identical from `registry_check(literature=true, strict=true)`. Nothing in the
product could tell them apart, which is how four published modules reached production carrying 3668
title-quotes.

`src/just_module_creator/authored_checks.py` groups `studies.csv` by `pmid` and reports any PMID whose
every **quoted** row carries the same passage — a `warning`, aggregated per PMID with the row count and
the first few words. Offline, over the authored file alone; deliberately **not** `literature.csv`,
whose counters are stale on exactly the modules that have the problem (`F49`).

**The layer question `RM17` left open is answered by making the layer legible rather than by choosing
a surface.** `LintFinding` gains `source` (`upstream` | `just-module-creator`) and `ValidationReport`
gains `authored_findings`, kept out of `errors`/`warnings`/`info` so the lists that transport
upstream's own strings stay untouched. So the rule is one line: **upstream's strings stay where they
are; anything we computed is a `LintFinding` that says so.** An authored finding does not move `valid`
— the compiler would still build the module, which is the whole reason it has to be visible here.

Keyed on the **shape, not the string**: a rule that only caught the title would miss the next variant,
which is one real sentence pasted onto two thousand rows. The title comparison needs
`lookup_citation`, a network call, so it stays out of the offline linter.

**Measured on the corpus that motivated it**: across the four externally authored modules, every one of
3,668 study rows carries a quote and each has **exactly one distinct quote per PMID** — 3, 26, 33 and 19
quotes for 3, 26, 33 and 19 PMIDs. The check flags 68 of those 81 PMIDs; the thirteen it leaves are
cited on a single row each, which is one quote and legitimately so. The fifth module reports nothing
because it carries no quote column at all — an absence, not a pass, and the same module that was immune
to the coordinate-shift class.

---

## 0.11.0 — the philosophy audit: what we may write, and who may say they read a paper (2026-08-20)

`RM15`. No new tool, no floor move: format/compiler 0.6.1, enricher 0.6.4, registry 0.18.2. 204 tests
green, `ruff check` clean, `pyright` 0 errors. **Released as 0.11.0** together with the night run below it — all three files bumped
(`pyproject.toml` and both plugin manifests), which is what `server.INSTRUCTIONS` changing required.

### The stance we were holding was the format's, and this is not that layer

`report, never repair` is correct for `just-dna-format`: the compiler cannot record *who* decided a
value, so writing one would launder a machine's guess as an author's judgement. This repo adopted it
as a non-negotiable of its own and never asked whether it belonged here. The owner's correction: they
delegate the business decision to us, so **we may write, revise and fix** — provided the move is
logged and the agent respects a discriminator.

Every surface that carried the stance was re-read against a three-way test: is it *physics*, is it
format's policy that is *also correctly ours*, or is it format's policy *we should not hold*. Most
bullets are physics and stand unchanged. What moved:

- **`server.INSTRUCTIONS` rule 2** said *"Report, never repair… those refusals are the feature."* It
  now says the writes are ours and logged, and names the two cells still withheld — one a check
  compares against that same source, one only a pilot can settle.
- **A new rule 3**, which was nowhere in the instructions and is the one an agent can do most damage
  by not knowing: **a mismatch against a source is not a defect report.** Archives lag the edge — a
  retraction, a refuting meta-analysis, a bigger cohort. A row disagreeing with ClinVar may be the
  module being right and current while the archive is stale, so silently conforming it *degrades* the
  module and the check then agrees with itself and reports green.
- **`CLAUDE.md` §2's "never widen the write surface"** bundled a security boundary with format's
  authoring boundary. Split: containment through `resolve_dir` is ours and absolute; "tools write only
  where the upstream API already writes" and "never overwrite an authored file" are gone, because a
  layer that may not touch an authored file is not an authoring layer.
- **The machine-sidecar refusal** (`_MACHINE_REFUSAL`, `describe_machine_table`) said a produced
  sidecar is "not yours to finish by hand". The hazard is real — passes merge, no check asks where a
  value came from, so an unmarked cell is hashed as though the source said it — but the remedy was
  wrong and contradicted our own `refresh_sidecar`, which exists to protect hand-curated
  `source="manual"` rows that upstream's vocabulary documents. Now: mark it, don't avoid it.
- **`models.py` / `_shared.py`** cited the slogan as the reason for carrying upstream's
  `applied`/`refusal` across the boundary. The behaviour is right and the reason is different: an
  `applied: false` records what the *compiler* did, and restating it as ours misreports another
  layer's act. Says so, and says it implies nothing about what this layer may write.
- **`refresh.py`'s conflict refusal** is physics, but conditionally — see above.

### An agent may locate a `provenance_quote`, and the old rule cost more than it bought

The rule said never extract a passage from a fetched document, because "a machine-located quote
asserts a reading that never happened". It does not: `fetch_fulltext` hands the agent the whole
article, so the reading is real. What the rule protected was a fiction about **who** read it, and it
left the column empty for the only reader present. Reversed: locate the passage, quote it verbatim for
the row's own claim, and **say who located it**.

Measured what the prohibition actually produced, across every `studies.csv` upstream (33 files, 44342
rows): the ten reference examples do not carry the column at all, and the four published
`antonkulaga/*` modules carry a quote on **all 3668 rows** — with exactly **one distinct string per
PMID** across 81 PMIDs, and that string is the article's **title**, verbatim from `esummary`. A title
always appears in its own fulltext, so `quotes_found` matches every one and the modules report
complete quote coverage while witnessing nothing. The refusal did not produce human-read quotes; it
produced a green check over metadata.

Filed upstream the same night: **`S54`** (the check cannot fail on a title — compare against
`CitationHint.title`, and flag one identical quote repeated across every row citing a PMID) and
**`S55`** (we withdraw S11's reasoning, and ask for the per-row attributor it was missing:
`StudyRow` has no `curator` while `VariantRow` does). Tracked here as `F42` / `F43`.

### Also

`tests/test_modes_and_auth.py::test_the_taught_workflow_runs_in_the_default_tier` sliced the taught
workflow on the literal string `"Three rules"`. Renumbering those rules silently widened the slice to
the whole document and reported an unrelated tool as a tiering bug. Bounded on the blank line that
ends the block instead — the docstring always claimed it derived from the text, and now the boundary
does too.

### The remediation track: one module's quotes made honest, and four findings from doing it

A dogfooding run took `antonkulaga/aggression_anger_snps` — one of the four modules `S54` measured —
and replaced its title-quotes with what the articles actually say, end to end through this surface,
publishing to the polygon as `test-sheep/test_aggression_anger_snps@1.0.0`. Only `provenance_quote`
was touched. The yield is **1 real quote from 69 rows**, and that is the honest number: 65 rows cite
a paper whose text names none of their variants, because the associations live in its supplementary
data, and 3 cite a paywalled paper whose abstract names no rsID. The three paywalled rows are named in
[`ROADMAP.md`](ROADMAP.md)'s `RM18`, along with everything else that needs a human.

- **`_NO_PASSAGE_NOTE` still carried the retired rule** and was corrected in the same pass as
  `fetch_fulltext`'s docstring should have been. The tool handed over the article, said in its
  description that quoting was legitimate, and said in the payload that it was not — the second one
  arriving attached to the text, at the moment the decision is made. `describe_table`'s
  `attestation_bearing` gloss and `discovery.py`'s module docstring carried the same claim. `F48`.
- **`find-evidence`** gains *what may honestly go in `provenance_quote`*: never the article's
  property, choose and state a grain, an empty cell is a result and there are two kinds, and record
  who located it — with the three places that record can go and what each survives.
- **`studies.md` and `literature.md`** carry the measurements as gotchas, so the rule travels with
  its evidence.
- **`F44`–`F47`** are the friction, `F44` first: `registry_check(literature=true)` returns
  byte-identical output for the remediated module and for a baseline whose every quote is the
  article title. The pre-flight we tell authors to run says nothing about the one column carrying
  the module's evidence, and the cheap detector — group `studies.csv` by `pmid`, count *distinct*
  quotes — needs no network at all.
- **Upstream `S56`, filed on discovery**, plus corrections to `S54` and `S55` from measurement: all
  four published modules ship `quotes_authored: 0` beside 3668 authored quotes, so the quote check
  never ran on any of them; and `provenance.json`, `logs/` and `authorship` *do* travel with a
  publish, which narrows what `S55` is actually asking for to the `(row, quote)` grain. `F42`, `F43`
  and `F49` record our side.
- **The decision list for whoever maintains those four modules is [`ROADMAP.md`](ROADMAP.md)'s
  `RM18`** — decisions, not a diff: the published versions are immutable, the modules met the rules
  that existed when they were written, and emptying the column is one of the defensible answers. It
  was written as a handoff document and moved to the roadmap when that document was deleted, because
  a decision nobody has taken belongs where open work is listed.

A second module, `big_five_personality`, was then remediated the same way and published as
`test-sheep/test_big_five_personality_snps@1.0.0` — 859 rows, 21 quoted, 21 distinct strings. It is
where the interesting cases live, because `aggression_anger` is 1:1 variant-to-row and hides them:

- **The yield is 2–3% and the relationship is inverse.** All 26 cited PMIDs were retrieved and every
  rsID in their text intersected with the rsIDs cited to them: 25 rows quotable, 300 read-and-not-
  found, 527 unchecked (abstract only), 7 unchecked (nothing retrievable). The more rows a paper
  grounds the less likely its text names any of them — the three biggest, at 298, 197 and 69 rows,
  yielded nothing.
- **Four rows cite an article that names their variant and reports a different trait.** A sociability
  GWAS cited for a neuroticism item, p-values orders of magnitude apart. Left empty and escalated,
  because attaching a real sentence to an assertion the article does not make is worse than an empty
  cell. Under the old rule they carried the title and were indistinguishable from the other 855 —
  which is the argument against simply emptying the column, and it only appeared because somebody
  went looking for the passage.
- **One article is free to read with no reuse grant**, so its rights are recorded UNKNOWN and the
  module's own `licensing.commercial_use` drops to `null` on the published card. `find-evidence` and
  `studies.md` carry all three cases, plus the table-row question: 15 of the 21 quotes are a
  flattened JATS table row, which is verbatim and varies per row but is not the "human-legible"
  passage the column documents.
- **`F51`** nearly cost a false status line: `uv run` answers about whichever repo you are standing
  in, both trees report `just-dna-format 0.6.1`, and a symbol check chained after a `cd` into the
  sibling reported an upstream field as installed. It is not.
- **Upstream accepted and fixed all three notes the same night** — `RM118` (`titles_as_quotes`),
  `RM119` (the sidecar comparison plus `quotes_unchecked`) and `RM120` (`StudyRow.curator`, our whole
  ask verbatim). **None of it is released**, so every mitigation and every honest limitation stated
  in the skills stays exactly as it is until `uv sync` carries them. `RM17` is unaffected either way:
  upstream's title check lives in the literature pass, and the modules that have the problem never
  ran it.

## Unreleased — refreshing a derived sidecar stops being a destructive manual sequence (2026-08-20)

New tool `refresh_sidecar`, extended tier, in a new `tools/refresh.py`. No floor moves and no upstream
version changes: format/compiler 0.6.1, enricher 0.6.4, registry 0.18.2. 204 tests green, `ruff check`
clean, `pyright` 0 errors. No version bump in this change.

### The only drift detector this format has was also its most destructive operation

Every derived sidecar is merge-not-clobber, which is what lets a hand-corrected number survive a
re-run and is exactly why a re-run refreshes nothing. So asking a source whether it still says what
`resolution.csv` says means **deleting the file first** — and that discards the author's rows with the
stale ones. `source="manual"` rows are the case that is not recoverable by re-running: nothing fetches
them, because a human worked them out. `module-refresh` teaches the sequence, and the sequence is
irreversible.

`refresh_sidecar` does it reversibly: copy the file to a durable location **outside** the spec
directory and read the copy back and hash it *before* deleting anything; re-derive by running the pass
(or passes) that own the table; classify every row; put back only what is provably the author's; report
the rest. `signature_moved` is the answer to read first — the fact signature is taken with the same
`integrity.<table>_signature` function the manifest publishes, so a moved signature with nothing
reapplied and no conflict is the source having changed its answer.

### What it refuses to do, which is most of the design

- **A conflict is not resolved — and RM15 checked whether that is physics or inherited policy.** A
  subject in both copies with differing facts is either a cell the author edited or a revision the
  source published, and the two values alone cannot separate those. It is physics *conditionally*: it
  is two data points because we keep no third, and a filled authoring log would settle it. `logs/` is
  empty, so the refusal is honest today and is explicitly **not permanent**. Neither
  side is preferred, nothing is merged, and `conflicts[].unresolvable` says so per entry. Where the
  captured row's `source` is a value no fresh row uses, `source_proves_authored` surfaces that per row
  — a real narrowing, and still **not acted on**: knowing who wrote a row does not settle which of two
  answers about the world is right.
- **A partial re-derivation is never classified against.** Unreachable source, a pass that did nothing,
  or an empty fresh table: the captured bytes go back verbatim and `restored` says so. Classifying
  against a table that was never filled would report every real row as one the source withdrew — the
  exact false negative the tool exists to prevent. `offline` refuses up front with nothing touched, for
  the same reason.
- **A sidecar with no verified capture is never deleted**, and a file that does not validate is never
  deleted either — a table this tool cannot classify is one it will not touch.
- **`licensing.csv` cannot be refreshed at all.** It is the one derived sidecar with no producer:
  licence rows are written as a side effect of a pass that *took* data, and a row copied out of a
  source by hand has no producer. Deleting it would discard the whole declaration the compile gate
  reads with nothing to rebuild it. Refused with that reason rather than attempted.

### Row identity is derived from the live models, and the half that is not published is filed

The fact half needed nothing written down: `integrity.fact_signature`, the eight public
`<table>_signature` functions and the eight `*_FACT_FIELDS` tuples are all public — the compiler's
`_resolution_signature` and its siblings are underscore-*aliased imports* of those, so **no private
symbol is reached for**. `source` sits outside every fact set except `sources.csv`'s (where it is the
subject rather than the provenance), which is why a hand-authored and a fetched row with identical
facts hash equal, and why `source` is the only column that can prove authorship.

The **subject** key has no public route: each pass keys its own `existing` dict on a local expression
(`(row.variant_key, row.population)` inside `enrich_frequencies`). It is derived as the fact columns
the row model marks required, reported on every call as `subject_fields`, exact on five of the eight
tables and coarse on two — and coarse reports *more* rows as conflicting, which repairs fewer. Filed
upstream the moment it was found as format-tree **`S51`**, tracked as **`F41`**.

### Three decisions worth keeping

- **Extended tier, on cost and not usefulness.** A refresh runs whichever pass owns the sidecar, up to
  the GWAS one measured at 382 requests for one real module. In essentials the default tier would reach
  an extended budget through a different door. `resolution.csv` alone would qualify as essentials by
  the cost rule, and splitting the tool per sidecar to get that is not worth a second `Mode` member.
- **`gene_metrics.csv` runs BOTH its producers.** `enrich_dosage_sensitivity` writes ClinGen's
  haploinsufficiency and triplosensitivity onto that same file rather than one of its own, so
  re-deriving with only the constraint pass would rebuild half a table and then report every dosage row
  as withdrawn. That is why `use` is required for this sidecar and for `gwas_effects.csv`, and why
  `declared_use_applied_to` names where it mattered.
- **`produced_by` is stamped, unlike the other directory answers.** `lint_rows` and `compile_module`
  are deliberately unstamped because they answer about a directory at a moment. This one *also* returns
  a generated schema answer — `fact_fields` and `subject_fields` are the identity it classified by — and
  a stale process would classify against an old fact set with exactly the same confidence. RM13's stamp
  travels with the derived facts, not with the file report.

### The measured thing that makes the headline case honest

For `resolution.csv`, an online run that reaches Ensembl writes a `status="not_found"` row for an rsID
it cannot resolve (`enrich`'s `elif genome_build == "GRCh38":` branch). So a `source="manual"` row for
that variant has its subject present in the fresh table and lands in `conflicts` — reported, not
reapplied — while one whose rsID no link was able to ask about has no fresh row at all and *is*
reapplied. The docstring says both, because a tool that claimed to have kept the row either way would
be laundering its own output.

### Also

- The refreshed file is moved back to **where the module kept it**. With the original deleted,
  `sidecar_write_path` creates the preferred spelling at the spec root — right for a fresh file, and
  wrong here, because a module keeping its sidecars under `derived/` would have its layout migrated by
  a refresh. `resolve_sidecar`'s `SidecarCollision` is caught and reported rather than raised.
- Reapplied rows keep their **cells as text**, appended with a `csv.DictWriter` and never re-serialized
  from the parsed model, so a value spelled `1.00` stays `1.00`. They land at the end of the file rather
  than in the pass's sort order, so `artifact.digest` may move on the next compile for a reason that is
  not a content change — the note says so, and the fact signature is order-independent.
- **The skill claim this makes stale:** `module-refresh` teaches delete-first as the only route, and
  says deleting each sidecar costs the hand-curated rows in it. Both are now conditional on the tier —
  extended has a reversible route. `skills/` is owned by a parallel session and was not touched.

## Unreleased — the sidecars an author reads are answerable, and three restated facts are generated (2026-08-20)

**RM10 and RM11**, shipped and moved to `ROADMAP_HISTORY.md`. No floor moves and no upstream version
changes: format/compiler 0.6.1, enricher 0.6.4, registry 0.18.2. 181 tests green, `ruff check` clean,
`pyright` 0 errors. No version bump in this change.

### `describe_machine_table` — "ask the tool, never memory" now covers the files you only read

`describe_table` gates on `draft.DRAFTABLE`, so `resolution.csv` and the six fact tables answered
*"Unknown table kind 'resolution.csv'"* — false twice over, since the file is known and is in every
enriched module. The new essentials-tier tool answers the live column list for all seven, projected
from `reference.authoring_reference()["models"][…]` so the column dicts are upstream's own assembly
rather than a second one of ours, with `produced_by` like every generated answer.

**The do-not-author signal is structural, not advisory**, which was the brief's real constraint. A
separate answer model rather than a flag on `TableDescription`, because extending it would have had
to fill `requirements`, `redundancy_bearing` and `attestation_bearing` — three fields whose whole
subject is authoring — with empty values, and an empty `requirements` reads as *no requirements*
rather than *the question does not apply*. Instead: no template, no linter and no requirements answer
exists for these tables; `MachineTableDescription.hand_authored` is `Literal[False]` where
`TableDescription`'s is now `Literal[True]`, so the difference is in the schema an agent reads before
calling; and the authoring routes redirect by name through `_shared.known_kind` instead of calling a
real file unknown. `refusal` says what a hand-written cell costs — the passes merge rather than
overwrite, so it survives every later run wearing the source's authority.

**`licensing.csv` is exempt, and the exemption is derived**: it is refused by the machine route under
both spellings with a pointer back to `describe_table`, because it is in `draft.DRAFTABLE` — the one
fact sidecar a human writes. Nothing has to remember that.

### Three answers that restated a schema fact now generate it

- **`list_tables().sidecars` was a literal four; the installed toolchain has seven.** It omitted the
  format-0.6 fact tables `gene_validity.csv`, `clinical_assertions.csv` and `gwas_effects.csv` while
  `authoring_reference` in the same module described all three. Derived now from
  `just_dna_registry.specfiles.FACT_CSVS` + `RESOLUTION_CSV` minus the draftable kinds — the public
  roster, because `compiler._FACT_TABLES` is the authoritative one and is private (`S47`). The
  `resource://just-dna/tables` prose restated the same list and is rendered from the same constant.
- **`keyed_on` for `copynumbers.csv` named `modifier_cn`**, whose own field description has read
  *DEPRECATED since 0.6, removed at 1.0* for two releases. Now `modifier_copy_number`. The key half
  stays hand-kept because nothing public derives it — `draft.natural_key` is row-level and the two
  name registries are private (`S48`) — so the drift class is closed by a test that resolves every
  token against `model_fields` and rejects one whose description opens with `DEPRECATED`. Run against
  the old map it flags six tokens; three of them were loose prose (`variant`, `a`/`b`/`trait`,
  `trait`) and are now real column names, since a token that does not resolve cannot be checked.
- **`studies.csv` was described in pre-RM47 terms.** Upstream relaxed
  `StudyRow.REQUIRED_ANY_OF` to `()` in 0.6: a paper grounding a bin threshold, a method or a
  population is a legal row naming no variant, and `variant_key` may be null. The subject said "the
  evidence for a variant", which would have an author drop exactly that row. `_COMPOSITION_NOTE` now
  adds that a binning module may carry `studies.csv` without `variants.csv`, checked by validating
  such a spec strict-green rather than by asserting prose.

### Three upstream notes, filed the day they were found

`S47` (no public `csv -> row model` map for the fact tables, so a consumer must hand-keep one —
**accepted and fixed in their tree the same hour** as `hints.derived_model_for`, which retires our map
the release it installs, and they declined to widen `describe_table` for the reason this change
assumed),
`S48` (a kind's natural-key *columns* are unobtainable — `natural_key` returns values, the registries
are private — which is how `modifier_cn` went stale here), and `S49` (`COMPANION_KINDS` pulls
`variants.csv` in behind `studies.csv` unconditionally, which RM47 made wrong for a binning module;
probe attached, strict-green). Tracked here as `F56` (renumbered from a duplicate `F38` on
2026-08-20), `F39` and `F40`.

### What was NOT edited, on purpose

`skills/` is owned by a parallel session this session, and about eight of its dossiers now claim the
opposite of what ships — each fact table's reference says `describe_table` refuses it and quotes the
old *"Unknown table kind"* wording, `module-tables/references/LAYOUT.md:194` restates the four-item
roster, and `create-module/SKILL.md`'s studies section still gives the pre-RM47 identity rule. The
list was reported rather than applied; a skill edited underneath its author is a worse outcome than a
stale line with a known owner.

## Unreleased — the GWAS Catalog pass is wrapped (2026-08-20)

**RM12**, shipped and moved to `ROADMAP_HISTORY.md`. No floor moves and no upstream version changes:
format/compiler 0.6.1, enricher 0.6.4. 165 tests green, `ruff check` clean, `pyright` 0 errors. No
version bump in this change.

### `gwas_effects.csv` was the last enricher pass with no route through this surface

`enrich_gwas_effects(spec_dir, strict=False, use="unstated", study_facts=True, offline=False)` in
`tools/passes.py`, registered in `register_extended_passes`, returning a new `GwasReport`. One row
per published **association**, not per variant. Before this an author driving the plugin had to shell
out to `just-dna-enricher gwas <dir>`, which the dossier documented as a gap.

**Extended, decided by cost.** `1 + 2N` requests for a variant with N associations, because `pmid`,
`trait`, `ancestry` and `study_accession` all sit behind `_links` — measured upstream at **382
requests and 0 cache hits** on one real module, since rs1800562's 189 associations each name their
own study. Sized by how much has been published, not by what the caller named.

### What the tool refuses to smooth over

- **`strict` fires on the usual answer.** It escalates on `unusable` and `p_value_underflows` and
  never on `missing`, because the Catalog holding nothing for a variant is a *fact* about the
  variant and true of most clinically authored ones — recorded as a `not_found` row.
  `reference_examples/hfe_hemochromatosis`, a shipped flagship, carries **six** p-values the Catalog
  publishes as `0.0`, so strict refuses it while nothing about it is wrong. The docstring says so,
  and the failure path repeats it on the result. It also escalates **after** the write, so a strict
  failure leaves the sidecar holding everything `best_effort` would have written — a fetch failure
  writes nothing, and upstream's verbatim message is what distinguishes them.
- **Published betas are not weights, and that is now readable rather than asserted.**
  `associations_without_effect_allele` and the sorted distinct `effect_units` are computed from the
  rows upstream returned. `not_found` rows are excluded from the first: their null `effect_allele`
  means *no association exists*, while a recorded association's null means *the study never
  established which allele carries the effect*, and counting them together reports the first as if
  it were the second. On one real module: **33 of 186** associations name no effect allele, and one
  variant carries **12 distinct `effect_unit` values**, several of them the Catalog's uninformative
  `unit`. There is no argument on this tool that could write `weight`.
- **`study_facts=false` is a sticky cut.** It saves two thirds of the budget and leaves
  `pmid`/`trait`/`trait_efo_id`/`ancestry`/`study_accession` null — and the merge is keyed on
  `association_id` alone, so a later run with study facts **on** skips those rows rather than
  backfilling them. Only deleting the file recovers them. Warned on the result, asserted in the
  test, and filed the same day as format-tree `S50` / our `F38` — a doc gap, since the code is the
  merge rule working correctly.
- **`use` gates nothing here and says so.** EMBL-EBI names no licence, so `commercial_use` is
  recorded **unknown** rather than permitted; the terms of the thousands of publications the Catalog
  summarizes are not settled by its terms page.

### Two decisions worth keeping

- **No `produced_by`.** RM13 stamps generated *schema* answers; this is a verdict about a directory
  at a moment, which RM13 explicitly left unstamped, and `SchemaVersions` carries the format and
  compiler versions where a pass answer would need the **enricher's**. A stamp naming the wrong
  package is worse than none.
- **No counter is coalesced to zero on a failure.** `rows`, `requests_made`, `requests_saved`,
  `p_value_underflows` and `unusable` are `int | None`, and the failure path passes `None` for all
  five. On a strict escalation `0` would be a *wrong* answer rather than a missing one: upstream's
  message names non-zero counts and the sidecar is already on disk. `rows` is `None` on an offline
  no-op too, because an existing file keeps every row it had and the pass never looked.
- **One `except` arm on purpose.** `GwasNotFound` is a subclass of `GwasError`, so an arm for it
  would have to come first — but it cannot arrive: `associations_for` catches the Catalog's 404 and
  returns the empty *answer* that becomes a `not_found` row, and `follow` catches it so an
  association whose study record moved keeps null study facts. An arm for a type that never arrives
  reads as if it did.

### The strict ladder has a test here, and still has none upstream

`strict` appears nowhere in `enricher/tests/test_gwas.py`, in either direction. Four tests drive the
real `enrich_gwas` with an injected transport (only the network is excluded) and assert what it
observably does: one underflowing association raises and the row is **on disk** when it raises;
`best_effort` on the same input reports the count and succeeds without duplicating the row; offline
is a no-op that says it did nothing; and `study_facts=false` costs exactly one request and does not
heal on a later run. `test_modes_and_auth.EXTENDED_ONLY` pins the tier.

## Unreleased — every generated schema answer names the toolchain that produced it (2026-08-20)

**RM13**, shipped and moved to `ROADMAP_HISTORY.md`. No floor moves and no upstream version changes:
format/compiler stay at 0.6.1. 161 tests green, `ruff check` clean, `pyright` 0 errors. No version
bump in this change.

### The rule was unreliable in exactly the case it exists for

Every skill says *ask the tool, never memory*, because every column list, vocabulary and requirement
is generated from the live pydantic models. A stale plugin cache breaks that silently: the cache at
0.7.0 was serving format 0.5.4, so `describe_table("activity_phenotype.csv")` answered **11 columns
where the installed 0.6.1 has 14** — a wrong answer, in the same shape and with the same confidence
as a right one, from the tool the rule points at. Nothing in the payload said which release produced
it, so a caller had no way to tell.

### What carries the stamp

`_shared.schema_versions()` is the one source, and `produced_by: SchemaVersions` (`format_version`,
`compiler_version`) is now a **required** field on `list_tables`, `describe_table`,
`table_requirements` and `get_template` — required so a schema tool added later cannot quietly omit
it. `authoring_reference` carries the same pair as a `produced_by` key inside its JSON, in the
summary and the `schemas=True` form alike, and `resource://just-dna/tables` ends with the same
sentence in prose.

**`server.INSTRUCTIONS` too, and that is the half that needs no tool call.** It opened with a
hardcoded `(format 0.5)` while the installed format was 0.6.1 — a literal version string, which §2
forbids for this precise failure, and stale by a minor release. It now names the live format and
compiler from the same helper. `F19` and `F26` both nominated the instructions as the *stronger* fix
because they are in front of an agent before the first call; both are updated with what this covers
and what it does not.

### Three decisions worth keeping

- **The compiler is stamped beside the format.** The table roster, requirement shapes, templates and
  the redundancy/attestation maps come from `just_dna_compiler.draft` / `hints` / `scaffold`, and
  since 0.6 the two packages no longer move in lockstep — so one version cannot describe these
  answers.
- **Read once at import, and that is correctness rather than speed.** RM13's own text said "at call
  time"; a per-call read would report the *new* distribution the moment anything upgrades the
  environment under a live stdio server, while the answers still came from the already-imported old
  code. The stamp has to describe the code that produced the answer or it is worse than absent.
- **`authoring_reference` keeps returning a JSON string.** Around thirty dossiers document
  `authoring_reference()["models"][...]`; a wrapper model would have broken all of them to add one
  field. The key goes into a shallow copy, and cannot collide in either form — the summary form's
  keys are fixed, the schemas form's are CamelCase model names.

### What is deliberately not stamped

`lint_rows`, `validate_module` and `compile_module` answer *about a directory at a moment*; they are
not schema knowledge an agent carries forward, and a compile is already stamped upstream inside
`manifest.json` (the catalog's one module still reads `just-dna-compiler 0.5.1` off that field).
`list_tables`' hardcoded `sidecars` literal and `_SUBJECTS` were left alone: they are **RM10**, still
open, and stamping a restated fact only dates the restatement.

## 0.10.2 — enricher 0.6.4: the drafter now names what it supersedes (2026-08-19)

Adopts **just-dna-enricher 0.6.4**, released hours after 0.10.1 shipped and carrying the fix for the
finding 0.10.1 filed. Format, compiler and registry are unchanged at 0.6.1 / 0.6.1 / 0.18.1. One
floor, three documents, no code. 153 tests green, `ruff` clean, `pyright` 0 errors.

### What we told an author yesterday stopped being true overnight

0.10.1 measured what a re-draft actually does to a module drafted before enricher 0.6.3 — recovers
every dropped ClinVar record, retracts none of the collapsed ones, 0 missing and 31 stale on `MLH1` —
and filed it as **S45**. The docstring we shipped with it ended: *"Nothing in the file distinguishes
them."* True of the file, and upstream accepted it and then removed the premise: **0.6.4's
`_superseded_rsid_rows` names those rows after the append**, counted and aggregated, because the
drafting run holds the one thing a file-level predicate cannot reconstruct — the set of rsIDs it is
deliberately writing by coordinate this time.

Verified through our own surface rather than read off their changelog: a real stale-then-re-draft
cycle driven through `draft_from_clinvar`, `added=65, already_present=965`, and the notice arriving in
`warnings` naming **31 rows**, five rsIDs and "and 26 more" —

> 31 row(s) already in variants.csv identify by rsID alone (rs1060500703, rs1553653237, …) — but this
> run writes those rsIDs with their full coordinate … This run has ADDED the coordinate-keyed rows
> beside them and has removed nothing: drafting never deletes an authored row, and yours may have
> been curated since.

`draft_from_clinvar`'s docstring, the skill and `references/SYMPTOMS.md` now say this. The framing
that matters is that **the warning is the safety net, not the plan**: a fresh directory reconciled
against the old module is still the cleaner remediation, and the notice is for the author who re-ran
in place — which is what the shorter instruction told them to do.

### Nothing deletes the stale rows, and that was upheld for our reason

We argued the drafter must name and never remove, because by re-draft time a drafted row is authored
material and a human may have curated its `genotype`, `state` and `conclusion` — deleting curated work
to repair a drafting defect is a trade only the author can make. Upstream took that and left the
deletion with the author. So the action lands in the checklist, not in a tool: **delete each named row
once the coordinate rows cover its records.**

### The correction to our suggestion is worth more than the fix

We proposed the fix belong in `append_partial_rows`, reasoning it has both halves at merge time. It
has the *file* but not the *predicate*: it is the compiler's generic drafting helper, shared by every
provider, and teaching it about rsIDs would put a source's identity rule into the tier that must not
carry one. It went into `clinvar_draft`, where the source convention already lives. Recorded in `F36`
because the lesson generalises to the next suggestion we write — **"it has the data" is not "it is the
right tier"**.

### Also

- **`F36` closed and moved** to `previous_issues.md`, prose intact. Filed, accepted, fixed, released
  and adopted inside one day.
- **Our ClinPGx contrast was independently re-run upstream** and confirmed — 18,691 stale rows
  re-drafting to 18,895 with 0 missing and 0 stale — and **`S44` skipped rows, `S41` wrote them under
  an identity that has since moved** is now the frame for the whole finding in their ENRICHER.md and
  changelog. That sentence is what stops the next reader generalising one remediation to both.
- **One thing left open on our side, by upstream's request.** Neither of us re-measured the downstream
  label errors — both established only that the rows carrying them survive a re-draft. A module
  drafted after 0.6.4 with its superseded rows deleted that *still* shows mislabelled expansions is a
  separate defect, and upstream wants it as its own item.
- **No test added, deliberately.** Reproducing this needs an upstream private predicate monkeypatched
  to manufacture the old behaviour — a fixture for someone else's regression, which would break the
  day they rename the function and would be testing their fix rather than our pass-through. Upstream
  carries three tests including the MLH1 measurement asserted as a relationship.

## 0.10.1 — enricher 0.6.3, registry 0.18.1, and a drafter that had been dropping rows (2026-08-19)

Adopts **just-dna-enricher 0.6.3** and **just-dna-registry 0.18.1**; `just-dna-format` and
`just-dna-compiler` stay at **0.6.1**, so this is the second partial cut in the 0.6 line and `uv sync`
now gives `0.6.1 / 0.6.1 / 0.6.3`. No tool was added or removed and no signature changed. 153 tests
green, `ruff` clean.

### The blocker in 0.10.0's own release note is gone

0.10.0 opened by saying every version-guarded registry call was refused, because both deployed
instances answered `format: 0.5.4` against our 0.6.1 client. **Both are now on `0.6.1`, and both are
serving registry 0.18.1.** Re-probed rather than assumed, and then driven end to end: the exact call
that came back `409 just-dna-format contract mismatch: server 0.5.4, client 0.6.1` — a
`download` of `eric-mods/lactose_tolerance@1.0.0` — now returns its manifest, and
`assert_compatible()` passes against production and the polygon alike.

Nothing in our code changed for this, which is the point: `targets.instance_note` is a suffix on an
existing `except RegistryError` arm, so it costs nothing while the contract agrees and is still there
if an instance is rolled back. Worth knowing for anyone reading that module's card: the artifact
itself is still stamped `just-dna-compiler 0.5.1`, which is the contract gap registry 0.18.0's
`upgrade` now detects on its own. That is an operator's sweep, not an author's problem.

### `draft_from_clinvar` had been silently dropping ClinVar records

Upstream **S41**. Below 0.6.3 `multi_allelic_rsids` keyed the site on `ref` and fired on more than one
alt *within* that group — which is not what its own docstring claimed. An ordinary ClinVar dup/del
mirror pair (`A>AT` beside `ATT>A` at one position, the same event written from either side) is two
groups of one alt each, so the rsID was never flagged as multi-allelic, both records reduced to the
same rsid-only identity, and the second was dropped as `already_present`. Upstream measured 725
records lost over five genes, **187 of them dropping the better-reviewed half**, because
`select_by_gene` orders by `ref` before `review_stars DESC` — so which record survived was decided by
allele spelling rather than by evidence.

The fix is entirely upstream's; ours is the floor and what we tell an author holding an
already-drafted module. Upstream said such modules "need a re-draft" and said plainly they had not
measured that end to end, so we did, on `MLH1` at 2★ against the local snapshot:

| | rows | distinct identities |
|---|---:|---:|
| drafted with the 0.6.2 predicate | 996 | — |
| drafted fresh on 0.6.3 | 1,030 | 882 |
| the first, re-drafted on 0.6.3 | 1,061 | 913 |

**A re-draft recovers every dropped record and retracts none of the collapsed ones** — 0 identities
missing, 31 present that a fresh draft does not contain, and 1,061 − 1,030 = 913 − 882 = 31 exactly.
Because drafting appends, the correct coordinate-keyed rows arrive *beside* the stale rsid-only rows
rather than replacing them, and the module then asserts both the right answer and the wrong one for
the same locus. Those 31 are precisely the rows carrying the downstream half of S41.

**And they cannot be found from inside the module.** The obvious predicate — an rsid-only row whose
rsID also appears on a coordinate row — finds 0 of 31, because a coordinate-identity row carries no
`rsid` at all. So `draft_from_clinvar`'s docstring and the skill now say to draft into a **fresh
directory** and reconcile against that, and say why re-running over the existing file looks like it
worked. Filed upstream as **S45** and tracked as **F36**; the candidate we offered is that
`append_partial_rows` *name* those rows on the draft report — it holds both halves at merge time —
and explicitly not that it delete them, since by re-draft time a human may have curated the
`genotype`, `state` and `conclusion` on a drafted row.

### `draft_from_clinpgx` was dropping rows too, and the repair is the opposite one

Upstream **S44**: the genotype gate took only the doubled single-base form, so `CTT/CTT` — already
separated by the source — and the bare haploid spelling ClinPGx uses for mtDNA were declined. That
cost **CFTR F508del** (its annotation carries a `del`-spelled genotype and a pure-nucleotide one under
one `annotation_id`, so skipping the annotation discarded the writable row with it) and **every
MT-RNR1 annotation**, 32 rows at evidence level 1A.

The remediation is not the same, and assuming it was is the trap. We ran the equivalent probe with a
stand-in old gate deliberately *broader* than 0.6.2's — 12,410 rows where the fix produces 18,895, so
it declined more than the real one and is therefore the harder case — and a plain re-draft into the
same directory landed on **18,895 rows, 0 stale, 0 missing**: exactly the fresh draft. S44 *skipped*
rows; S41 *wrote them under an identity that has since moved*. Only the second leaves anything behind.
Both docstrings now say which shape they are.

### The skill was teaching a version rule that stopped being true

`SKILL.md` said `module.version` must be quoted because *"unquoted 1 parses as an int and is rejected"*.
Measured on installed 0.6.1: `ModuleInfo(version=1).version` is `'1.0.0'` — accepted. That was the
**pre-0.6** behaviour, and format 0.6's RM17 widening at `mode="before"` is what fixed it, after 26 of
61 foreign modules refused on an unquoted integer.

Quoting is still right, so the checklist line stays — but for the two reasons that are actually true.
The unquoted **decimal** is the hazard, and it is refused with a good message (YAML reads `1.10` as
`1.1`, so the author's text is gone before any validator runs). The silent one is a **digitless**
version: `draft`, `TBD` and `abc` all coerce to `'0.0.0'`, which is a real version somebody could mean,
and it reaches `manifest.identity.version`. That is upstream's open **RM103** (our S42), filed rather
than fixed because refusing it would newly break specs that compile today. It is not invisible, though,
and the checklist now points at where it shows: `validate_module` warns *"module.version 'draft' was
read as SemVer '0.0.0'"*, confirmed through our own tool surface rather than read off their source.

### Also

- **Floors moved with their reasons.** `just-dna-enricher>=0.6.3` is load-bearing — a drafter that
  quietly writes fewer rows than the source has is the worst kind of floor to leave soft.
  `just-dna-registry>=0.18.1` is not: both 0.18.0 and 0.18.1 declare `Client surface: unchanged` and
  both check out. It moves anyway because 0.18.1 requires enricher 0.6.3 itself, so pinning it stops a
  resolver handing us the new enricher beside a registry built against the old one.
- **Nothing to do for S39, our own filing from 0.10.0.** 0.6.3 threads `load_dotenv_file` through the
  six cache resolvers, where it had been inert. We pass that flag nowhere, so the registry's rule for
  this release — *check the flags you already pass on a dependency bump, an inert argument becoming
  live is a behaviour change with no import to grep for* — was run and came back empty. `F35`'s
  `sys.modules` sweep stays: upstream confirmed our reproduction ran the default path, which the fix
  does not reach, and RM102 is open.
- **S43 needs nothing from us.** `likely_pathogenic` and `likely_benign` turn out to be unwritable
  rather than merely unwritten — parquet columns with no authored field behind them, a literal `False`
  since 0.1.0. Our surface never offered them (`describe_table` is generated from the model, which
  does not declare them) and `passes.py` already reads `clin_sig`. Recorded so nobody adds them.
- **Both fixtures re-verified on the new floor**, unchanged: `assets/fto_bmi` and
  `assets/longevity_2026` are literature-review modules, not ClinVar-drafted, so S41 does not reach
  them and no digest moved.

## 0.10.0 — format 0.6, and authoring gets an end (2026-08-18)

Adopts **just-dna-format 0.6.1**, **just-dna-compiler 0.6.1**, **just-dna-enricher 0.6.2** and
**just-dna-registry 0.17.0**. 0.6 is the first release where the three format-tier packages do *not*
move together — the enricher alone goes to 0.6.2, for RM101 — so the floors name three versions
rather than one.

### The thing to know before upgrading: the live registries are still on 0.5.4

`contract_compatible` treats a `0.x` **minor** as a breaking contract, in both directions. Both
deployed instances answer `format: 0.5.4` today, so on this release every version-guarded registry
call — publish, import, download, validate, check, is_published — is refused until the operator
upgrades them. Confirmed live rather than reasoned about: `registry_download` of
`eric-mods/lactose_tolerance@1.0.0` comes back `409 just-dna-format contract mismatch: server 0.5.4,
client 0.6.1`.

That is correct behaviour — a 0.6 artifact genuinely cannot be published to a 0.5 catalog — but
upstream's message names two version numbers beside the module the author was trying to publish, and
reads like something they did. `targets.instance_note` appends the sentence that says otherwise:
whose problem it is, that nothing about the spec will change the answer, and that recompiling will
not either.

It is a **suffix on the existing `except RegistryError` arm**, not a new `except` clause ahead of it.
Both mismatch types are `RegistryError` subclasses, so an arm for them placed after the parent would
be dead and silently so — the same trap the exception work below is about. There is no ordering to
get wrong if there is only ever one arm.

### `close_module` — the step 0.6 tells every author to take

A 0.6 compile warns on every module that records no closure, and told the author to run
`just-dna-compiler close`, which this surface did not wrap. A tier that teaches a step it cannot run
is the failure mode `CLAUDE.md` §5 already names, so it is wrapped.

Closing writes a `closure` into `verification.json` binding the statement to the hash of
`module_spec.yaml` plus the authored CSVs as they stand; edit one afterwards and the compiler drops
it. Deliberately not signed from here — `close --private-key` exists and a key that reaches a tool
argument has been logged, so that half stays CLI-only and the docstring says why.

Both committed fixtures are now closed, which is what makes `assets/fto_bmi` compile with **zero
warnings** for the first time. It had one under 0.5.4 — the `licensing.csv` orphan (`F21`/`S23`) —
and upstream has since fixed that, so the README line promising "expect one warning" was teaching a
warning that no longer exists.

### `licensing.csv`, and the two spellings that must never both exist

0.6 renames `sources.csv` to `licensing.csv`. Both read; only the new one is created; a module
carrying **both** is refused rather than merged, because two copies of a fact-hashed, hand-editable
table are two claims and preferring either discards somebody's curation silently.

`draft.DRAFTABLE` lists both names and backs them with one model, so `list_tables` would have
presented one table as two kinds. `TableKind` gains `deprecated` and `preferred`, both read from
`just_dna_format.layout` rather than restated, and `_SUBJECTS` carries the entry once under the
current spelling with the old one inheriting it — two entries would have answered "which table?"
twice differently the first time somebody edited one line.

`scaffold_module` now routes a deprecated spelling through `layout.sidecar_write_path`: **write to
the file you read**, and the preferred spelling when neither exists. Upstream's scaffold creates
whatever name it is handed, so asking for `sources.csv` on a fresh module used to create a file that
stops being read at format 1.0, in a module being written today. The swap is reported rather than
silent.

The rename stops at the CSV. `sources.parquet` and `manifest.sources` keep their names for the whole
`0.x` tail, so nothing here was renamed to match.

### An outage stops costing three passes their work

`enrich_facts` ran its passes inside no `try` at all, so a gnomAD 503 propagated out of the tool and
took `gene_metrics` and `dosage` with it, including whatever they had already written. Each pass now
gets its own `try`, and the report separates two verdicts that read identically before: `unreachable`
(the source was asked and never answered) from `failed` (the source answered; the problem is local).
`covered: []` beside `missing: []` cannot distinguish those, which is the whole reason the field
exists rather than a warning line. `success` is false when either is non-empty — a pass that never
reached its source did not complete.

This is what enricher 0.6.2 makes possible: every pass now raises its own type with unavailability as
a **subclass**. That is also the release's one real hazard, and it fails *silently* — a `*Unavailable`
arm written after its parent is dead, so `unreachable` comes back empty on exactly the run where a
source was down. `tests/test_passes.py` carries an AST walk that fails on any `except` clause an
earlier arm of the same `try` already catches, plus a self-test driving all three shapes, because a
guard reporting zero proves nothing until it is shown able to report one. Both were run against the
parent-first ordering and watched to fail; the walk names the line.

`_SOURCE_ERRORS` stays parents-only in one tuple, which upstream's upgrade table calls "keeps working
unchanged" — a parent and its subclass in one tuple is redundant, not dead.

### The RM44 counters, and `fully_resolved` stops being read alone

`compile_module` reports `resolution_subjects`, `positional_rows`, `positional_rows_placed`,
`expanded_keys` and `expanded_rows`. The first is the denominator `fully_resolved` quantifies over:
over an empty list that flag is `all()` over nothing, so `true` beside `0` says the module resolved
everything there was, which was nothing. All five are `int | None` and **null is never zero** — each
has a meaningful zero, so coalescing would report a module as having no positional rows where nothing
had counted them.

### The suite was not hermetic, and had not been for a while (`F35`, upstream `S39`)

`test_a_token_does_not_leak_between_sessions` was failing before any of this work — on 0.5.4 too —
and the reason was worth chasing. `just_dna_enricher.locations` calls `load_dotenv` while resolving a
cache path, which `build_server` reaches through `net.py`, and `load_dotenv(override=False)` skips a
key that is **present** — so `F24`'s fixture clearing the environment with `delenv` is precisely what
let the file win. Measured: `JMC_TEST_API_KEY` was `None` after the fixture and held a live
`mk_live_…` polygon token immediately after `build_server`. A session that had authenticated nothing
resolved a real credential, got past the auth check, and failed on the offline ceiling behind it.

The fixture now neutralizes the **loader**, by walking `sys.modules` — every module that did `from
dotenv import load_dotenv` holds its own binding, so patching `dotenv.load_dotenv` would reach none of
them. `setenv(VAR, "")` is not available as a blanket fix here and that is why `delenv` was chosen
originally: these variables reach typed fields, so `JMC_PORT=""` is a parse error rather than "unset".

Filed upstream the same day as format-tree `S39`, because a *library* path loading the caller's `.env`
surprises every consumer, not only this one.

### Also

- **`check_identifiers` still writes nothing, and that now costs something.** The enricher's
  `check-identifiers` / `check-acmg` **CLI commands** record that the question was put; the functions
  we call do not. So a module authored entirely here carries no attestation for those checks. Named
  in `tools/research.py` rather than left implied, and filed as **RM9** — the fix needs a policy
  decision about that module's read-only promise, not just code.
- **Digests re-measured and re-recorded.** `assets/fto_bmi` moved to
  `sha256:c3d633f0…` and `assets/longevity_2026` to `sha256:2df1276a…`; both `content_signature`s
  are unchanged, which is upstream's promise measured on our own fixtures. `README.md` and both
  fixture READMEs now say that a digest is reproducible **under one compiler version** and that
  `content_signature` is the one to compare across an upgrade.
- **Skill and references updated for 0.6**: the pipeline diagram gains `close`, `SYMPTOMS.md` gains
  the PMC-id refusal (RM50), the wrong-build coordinate error (RM48, an error in *both* modes), the
  sidecar collision, the deprecation and the closure warning; `CLI.md` gains `close`, `gene-validity`,
  `assertions`, `gwas` and `hint recover`, plus the `verify --require-marketplace` default that
  rejects every locally-compiled module; `TABLES.md` gains `licensing.csv` and the three new fact
  tables, with the warning that `gwas_effects.csv` deliberately does not fill `weight`.
- **RM93 and RM98 needed no mitigation** — both were 0.6.0 defects fixed in 0.6.1, which is our
  floor. Recorded so nobody builds a guard against them.

## Unreleased — Codex marketplace packaging

- Added a native `.codex-plugin` manifest with a Codex-compatible MCP declaration.
- Reused the existing `create-module` and `find-evidence` skills so they appear in
  Codex's skill and slash-command picker.
- Kept the MCP runtime checkout-relative through `${PLUGIN_ROOT}`; Codex and Claude
  now launch the same source package without duplicating the server implementation.

## 0.9.2 — the off-by-one gets a source and a check (2026-08-14)

Skill only; no code changed. `start` being the 1-based VCF position was already stated in three
places, and the shifted-module story was already told at length — but all of it was *downstream* of
the mistake. It said what goes wrong and what no gate catches. It did not say where the wrong number
comes from, or how to find out before writing the file.

- **A callout at the top of `SKILL.md`**, above everything, for anyone about to type a coordinate.
  Every gate passes on an off-by-one module; that belongs before step 1, not inside step 3.
- **Where the wrong number comes from.** Nobody decides to subtract one — it arrives with the source,
  and the dangerous sources use *both* conventions in different fields. UCSC's position box is
  1-based and its Table Browser `chromStart`/`txStart` columns are 0-based; `pysam`'s `record.pos` is
  1-based and `record.start` is 0-based. So the rule is not "know your source", it is **know which
  field**, and the failure is usually *not adding one back* rather than subtracting again.
- **The decoy in the other direction.** VCF anchors an indel on the base *before* it, so an insertion
  a paper puts at X appears at `POS` X−1 with the anchor base leading both `ref` and `alts`. That
  looks exactly like an unfixed off-by-one and must not be "repaired".
- **A one-call check that fires on row 1 instead of row 3,000.** Author one row, call
  `lookup_variant`, compare `start` — the signal is exact equality, and a difference of exactly 1 in
  a consistent direction is conversion rather than a typo. Run once per *source*. Verified against
  the real record while writing it: `rs4988235` → `2:135851076 G>A`, with the position arriving in
  `withheld` under `applied: false`. That is the point made twice — reading the number to check a
  convention is fine, pasting it is the vacuous-check mistake one section earlier.
- **A checklist line** gated on having authored a `start` at all, and a pointer from
  `references/SYMPTOMS.md`'s `ref mismatch` entry back to the source list, since that message is
  where an author meets this after the fact.

## 0.9.1 — a README for the person the plugin is for (2026-08-14)

Docs only; no code changed. The README had grown into a server manual — tool tiers, mode-switching
tables, auth resolution order, `pgrep` — and the first thing a prospective *module author* met was
`ToolAnnotations`. It is now user-first and short, and everything it used to carry moved rather than
being deleted.

- **`README.md`** — what a module is in four lines (the "rulebook" framing that landed on a real
  beginner), install, the seven steps, the four curation rules, a worked example you can actually
  run, and publishing. The DNA-reading misconception is corrected up front and unprompted, because
  every later step reads as nonsense against it.
- **`docs/FOR_DEVELOPERS.md`** — new. The full tool table, tiers, mode switching, reload semantics,
  auth, safety switches, deployment, layout, upstream.
- **`docs/BEYOND_BASICS.md`** — new. Pharmacogenomics and its no-sale licence trap, polygenic
  scores, binning tables, deeper evidence work, reading other people's modules, and what happens
  after a publish. It names capability areas and defers every column list to `describe_table`, so
  it cannot drift the way a restated schema does.

**The worked example is run, not written.** `assets/fto_bmi` — one rsID, one PMID — is verified end
to end before being documented: `scaffold_module` creates the three files, `lint_rows` reports the
six columns it leaves to the author, `validate_module(strict)` returns zero findings, and
`compile_module(strict)` reproduces `sha256:e52bd75…`, the digest the fixture's own README recorded
on 2026-08-11. The one expected compile warning is named in the README rather than hidden, so a
reader who runs it is not surprised by it.

## 0.9.0 — the card an author actually ships (2026-08-12)

Adopts `just-dna-registry` **0.14.0**. The floor moves to `>=0.14.0` and that is the load-bearing
part: 0.14.0 is the release that projects a spec-directory `README.md` onto the module card, so
**below it every module we publish has a blank catalog card** — which is the first thing a browsing
consumer sees. Our own pin was what kept us off the fix (`F33`).

Verified by importing the symbol from the installed package, per the rule: `amend_readme present:
True` on 0.14.0, `False` on 0.13.0.

**Their `Client surface: unchanged` line did its job.** `F15` asked for exactly this, and reading one
line replaced reading a release in full to establish that our eight-plus methods had not moved. Four
things were *added*, and all four turned out to matter here.

### `registry_amend_readme` — the one published-module write that spends nothing

The readme sits **outside `artifact.digest`**, deliberately, so prose cannot change a module's content
identity. That makes it the only thing about a published version that is repairable, which is why it
earned a wrapper rather than a note telling authors to shell out.

Two refusals, both tested, both about not making things worse:

- **A path is not prose.** Upstream disambiguates a file path from markdown *by type*, and every MCP
  argument arrives as a string — so one collapsed parameter would let `readme="spec/README.md"`
  publish the path itself as the card's text, on a module whose whole problem was an unreadable card.
  `spec_dir` and `readme_text` are separate, and both-at-once is refused.
- **An empty body is refused.** The field is last-publish-wins, so empty prose *replaces* what is
  there. A tool for fixing a blank card must not be able to make one.

Checks that need no credential run **before** `require_key`, matching `registry_publish`'s order:
sending an author to fetch a token for a call that could never succeed is a dead end. The first draft
had it backwards and the new tests caught it — they asserted refusals and got an unauthenticated
result instead.

**Run against the real waiting caller**, not a fixture: `test-sheep/longevity_2026@1.0.0` went from a
zero-length readme to 6860 characters, and the artifact digest afterwards was byte-identical to the
one `published.json` recorded at publish time. That is the tool's central claim, so it is worth
having actually run.

### A download now carries the authored CSVs (`include_inputs`)

`download(include_inputs=…)` is new, and upstream's default is `false` — which means the compiled
parquets and `manifest.json` arrive and the *authored spec does not*. Measured against
`eric-mods/lactose_tolerance@1.0.0`: 4 files without, 7 with, the three extra being
`module_spec.yaml`, `variants.csv` and `studies.csv`.

**Our `registry_download` defaults it to `true`**, and the docstring says it differs from the client
on purpose. This is an authoring surface; the published spec is the most instructive thing the
registry holds, and a "worked example" without the CSVs is not one. With the inputs present you
usually do not need `reverse_module` on a downloaded module — the spec arrived as itself.

`layout="split"` also shipped and is **not** exposed. It emits the enricher's files under `derived/`,
which is genuinely useful for seeing which files an author wrote — and a tree
`just-dna-compiler compile` refuses, because it wants the authored tables at the spec root. Offering
it from here would hand someone a directory they cannot rebuild.

### `available: true` that this surface still cannot act on

0.14.0 turned production's test-data ban into a **default** rather than an absolute:
`allow_test_data=true` is a documented way through, and the availability pre-flight gained
`requires_allow_test_data` and a `warnings` list to stop contradicting the claim it precedes.

Both are surfaced, and `requires_allow_test_data` is **null rather than false** when the instance did
not report it — "did not say" is not "does not require it", and the difference decides whether a name
that reads as free will actually be accepted. Confirmed live: production answers
`available: true, requires_allow_test_data: true` for `test-modules`.

**We do not expose the override**, and the refusal messages now say that the remaining refusal is
partly ours instead of claiming the server makes it impossible. Keeping it is the decision, for the
reason upstream gives for keeping the default: a mistyped namespace there spends a version number and
a global content hash that only an operator purge frees. An agent that can wave that through on an
author's behalf is what the polygon default exists to prevent.

### `README.md`, taught where an author will read it

The skill's directory layout listed `logo.png` as optional and mentioned no readme at all, so
following it produced a blank card. It now names `README.md` as the file that *becomes* the card, says
what belongs in it — what the module claims, which population the evidence came from, what it does not
cover — and records that `MODULE.md` is renamed on upload with a warning while any other spelling is
carried but never read.

### Filed upstream

- **registry `S8`** — their `specfiles.py` comment and changelog both attribute `MODULE.md` to
  "`just-module-creator`'s `write_module_md` tool". **That tool has never existed here**: no match in
  the tree, and `git log --all -S write_module_md` finds none in the history either. It lives in
  `just-dna-pipelines`, in a file named `module_creator.py` — a good enough reason for the mix-up, and
  it will only get more confusing with age. Their rename decision is unaffected and right; the cost is
  a wrong address for anyone who later wants the producer to emit `README.md` at the source.
- **registry `S9`** — `amend_readme` is on the client and not the CLI, while `amend-logo` and
  `amend-changelog` both are. Noticed because our `references/CLI.md` documents their CLI for authors
  who drive it directly, and now has to say the readme is the one amend they cannot do without our
  server.

## 0.8.0 — ask whether it would publish, and hermeticity stops being a promise (2026-08-12)

Two things: `RM8` — the registry client surface is wrapped — and `F24`, where the suite's
hermeticity was a convention that had quietly stopped holding.

### Ask whether it would publish, without spending a version number (RM8)

Four registry releases of `RegistryClient` had gone unwrapped since we adopted 0.12.0 for the
test/prod split. Registry 0.13.0 landing on PyPI yesterday was the precondition, because it
made `would_publish_module_level` a field to *wrap* rather than one to feature-detect.

Two gated pre-flights and two ungated reads:

- **`registry_check`** — the full dry run, and the reason this item mattered. It runs the
  server's own publish gates and **spends no version number**, which on production is the
  difference between a rehearsal and something irreversible.
- **`registry_validate`** — the same without the network tier. It still answers two things a
  local `validate_module` cannot: whether `module.name` matches the path, and whether identical
  authored data is already published under someone else's name.
- **`registry_is_published`** — ungated, uploads nothing. The content signature is computed
  locally, so an author can ask "is this data already out there, under any name" before they
  have a token at all.
- **`registry_health`** — reports the instance's own mode, so a rehearsal is *confirmed* rather
  than assumed. `expect_mode` already refuses a mismatch; this is how you see it beforehand.

**Where the work actually was: not letting a skip look like a verdict.** One
`PublishPreflight` carries *two*, deliberately.

`module_level_clear` is upstream's `would_publish_module_level`, renamed so nothing reads it as
a green light — it composes exactly three gates and excludes the network tier. `verdict` is the
whole dry run and is **null whenever that tier did not run**: on a bare validate, on
`skipped_reason`, and when no token was resolvable. Defaulting it to `false` would let "we could
not ask" arrive shaped like "would not publish", which is the same error as a skip producing a
pass with the sign flipped.

`rerun_rather_than_fix` carries `S20` all the way to the author's next action. A false verdict
beside unreachable rsIDs means **re-run**, not go and fix the spec: a strict publish against an
unreachable Ensembl really does refuse, while the variants may be perfectly findable. Telling an
author to fix that is how real rows get deleted. `unchecked` and `non_blocking` keep upstream's
other careful distinctions — a `clin_sig` check the operator has no snapshot for never blocks
and is never dropped either, and identifier findings never move the verdict because a publish
does not run that pass.

**Verified live against the polygon, not only in the suite.** A clean `assets/fto_bmi` returned
`verdict: true` in 1.3s; the same spec with one invalid `state` returned `verdict: null` with
`verdict_unavailable: "invalid_spec"` — null rather than false, which is the entire point.

**One RM8 bullet was already done and one is deliberately skipped.** `content_signature` was
listed, but `module_signature` has always called the same `just_dna_compiler` function the client
method wraps, so wrapping the client's would have been a second path to one answer.
`issue_jwt_token` returns 501 unless the deployment configures a signing secret and nothing here
consumes a JWT — a tool that is usually a 501 is worse than no tool.

### The suite's hermeticity was a promise, not a mechanism (F24)

`CLAUDE.md` §6 claimed no test could read a developer's `.env`. That held only for as long as
every construction remembered `_env_file=None`, and by today `.env` carried a live polygon token:

```
Settings(_env_file=None).test_api_key    : None         # hermetic, as documented
Settings().test_api_key                  : 'mk_live_…'  # the developer's REAL token
Settings().offline                       : False        # ← worse than the finding said
```

That last line is what the original note missed. A forgotten kwarg lost **both** properties, so a
test could reach the network *while holding a live credential* — passing locally, passing in CI
where `.env` is absent, and meaning something different on each machine.

Now an autouse fixture points `env_file` at a path that cannot exist and clears the ecosystem's
variables from `os.environ`, so forgetting the kwarg is harmless. `env_file` stays in
`model_config`: the product needs it, and breaking the product to protect the suite is the wrong
trade.

**The clear-list is derived from `Settings.model_fields`, not written** — and that mattered inside
the same change. The hand-written first draft covered the credentials and missed seven variables,
`JMC_API_KEY_HEADER`, `JMC_TRANSPORT` and `JMC_PORT` among them; an exported `JMC_API_KEY_HEADER`
changes what a test asserts as effectively as a token does and far less visibly. Only the four
upstream names stay hand-maintained, because no field of ours can name them.

### `assets/longevity_2026` — a second reference example, authored with no human in the loop

Thirteen longevity rsIDs, 19 authored rows, grounded in five papers that are all 2025 or 2026 — one
of them a bioRxiv preprint, cited by the PMID the NIH preprint pilot gives it. Written end to end by
an agent through the MCP surface, `authorship: [ai, agent]`, and rehearsed to
`test-sheep/longevity_2026@1.0.0` on the polygon, where the server's own recompile reproduced the
local `artifact_digest` exactly.

It complements `assets/fto_bmi` rather than repeating it. `fto_bmi` is the *triage* example — seven
offered claims, four of them fabricated gene/rsID pairings, one row surviving. This one is the
*grounding* example: nothing was fabricated and the interesting decisions are all about how much a
row may claim. Five variants named in the same papers were dropped for having no stated effect
allele, nine rare candidates carry `direction: unknown` and no weight because the preprint prioritises
them without a direction, and exactly one preprint variant is written `protective` — the *CGAS* one
with functional work behind it, at a deliberately small weight.

Two findings came out of authoring it, both in `docs/dogfooding.md`: **`F29`** (nothing can search for
a trait CURIE, so a correct `trait_efo_id` was reached only because a guess landed on a deprecated
term whose obsolescence pointer named the replacement) and a second, sharper instance of **`F26`** —
this session's server had none of the four registry tools listed above, while the repo, the manifest
and the skill were all 0.8.0. A build that has been reloaded once goes stale again at the next bump,
and the symptom this time was the skill teaching four steps the surface could not run.

`S7` was filed to the registry's intake: a `README.md` in the spec directory is uploaded by
`gather_spec_files` and never surfaces — the published card's `readme` stays empty, with no
`amend_readme` on the client and no documentation of what does populate it.

## 0.7.0 — six mitigations come out, and a target that verifies itself (2026-08-11)

Upstream shipped. `uv sync` now installs format/compiler/enricher **0.5.4** and
`just-dna-registry` **0.13.0**, and the floors say so. Between them they released every fix
this repo was holding a guard for, so this release is mostly *deletion of caution* — plus one
real behaviour change, which is why it is a minor.

**Every claim below was verified by importing the symbol from the installed package**, never
by reading the sibling checkout or a changelog. That is the rule this repo learned the hard
way: on 2026-08-11 every entry in `just-dna-format-pending-fixes.md` said "open upstream"
while all eight had been answered and six were already fixed in tree.

### The behaviour change: a declared target is now verified

`targets.client_for` is the single construction point for every `RegistryClient` in the
server, and it always passes `expect_mode=target`. Registry 0.13.0 reports `REGISTRY_MODE` on
`/health` and `/api/v1/version`, and the client raises `ModeMismatchError` before the first
call that could spend anything.

So the polygon/production split stopped being a convention. Our configuration records which
instance we *meant*; the server says which one *answered*; a publish aimed at the polygon that
would have landed on production now refuses instead of succeeding irreversibly. **A server
that reports no mode fails the check** — upstream's decision, and the right one: asking for
verification and getting silence is not a pass, and the remedy for that direction is a server
upgrade while the remedy for the other direction is nothing.

Passed uniformly rather than only where a guarded method is reached. The alternative is a
per-site judgement about which upstream method is guarded *today*, which is exactly the kind
of fact that goes stale in silence. A test scans the source so a stray `RegistryClient(...)`
anywhere else fails the suite — verified by adding one and watching it fail.

What we still do **not** do is infer a mode ourselves. Upstream's reply to `S3` says why both
halves belong: ours records the intent, the guard checks the answer.

### `lookup_citation` answers identity, not just existence (F9, closed)

`CitationHint` gained `title` / `journal` / `year` / `first_author`, all from the same
`esummary` response that answers existence, so they cost no extra request. `CitationLookup`
carries all four and the docstring now tells a caller to read the title and compare it against
the paper they meant — **a title that disagrees means the id is wrong however true
`pmid_exists` is.**

The working rule did not change, for a reason that was never about titles: a title checks an
id you already hold, and only a search finds the id you should be citing. "Take every PMID
from a `literature_search` result" stays in both skills and in `server.INSTRUCTIONS`.

### `check_identifiers` now catches the fabrication pattern (F23, closed)

The highest-value check in the triage workflow, and it used to require leaving the product.
`IdentifierReport` carries `gene_locus_conflicts` — rows whose `gene` sits on a different
chromosome than the row's own variant — and `gene_locus_check_skipped`, because an empty
conflict list otherwise says two opposite things: "compared everything, nothing disagreed" and
"never compared".

This is the pairing that separated the honest half of a machine-written source from the
fabricated half: four of seven rows named a real gene with an rsID on another chromosome, and
every other check passed on each half separately. Upstream's sentence is passed through
verbatim rather than reformatted — it already names both chromosomes and what to do, and a
second wording in front of one finding is how two answers to one question start.

`skills/create-module/SKILL.md`'s triage step 2 now names the tool instead of an
explicitly-labelled manual step.

### `sources.csv` is a table kind (F20, F21, closed)

Upstream put it in `draft.DRAFTABLE` with `(source, layer)` as its key and taught
`authoring_reference()` about `SourceRow`. **Our half had to move too, and with upstream's
alone it got worse**: `sources.csv` appeared as a table kind *and* under `sidecars` ("do not
hand-author"), telling an author two opposite things. The hardcoded sidecar literal is gone
and it has a `_SUBJECTS` entry, so all four schema tools answer for it.

`S23` also inverted the incentive back the right way: a `literature` row is no longer reported
as unused when `studies.csv` carries rows, and a source a fact table *does* cite with no row
now warns that its terms are unrecorded. Re-verified on `assets/fto_bmi`'s real rows —
compliance silent, omission warns, exactly the reverse of what shipped before. The skill's
rule is corrected to match; it previously told authors the opposite of what happened.

### Findings now carry the line an editor shows (F14, closed)

`LintFinding.line` exists and `to_findings` passes it through. **Never derived:** `row` is a
0-based data index and `line` is 1-based and header-inclusive, so computing one from the other
would bake in an offset that goes silently wrong the day upstream changes either convention.
`references/SYMPTOMS.md` gained the two entries this finding argued for — the boolean misparse
on a correctly-written column, and what to do when `row` and `line` disagree about one CSV.

### An unreachable Ensembl is unchecked, not absent (F17, closed)

Never mitigated here, and the fix vindicates that. `checked` now records the source on the
answered-empty path too — which is precisely the string the rejected workaround would have
keyed on, so `"ensembl-rest" not in checked` would have **inverted the day 0.5.4 landed**,
silently, with our tests green. Waiting cost nothing; building would have cost a wrong answer.

Nothing to adopt in code: `lookup_variant` is a pass-through and the new `warning` reaches a
caller unchanged. The guidance changed — triage step 1 says to read the finding and re-run on
the warning, rather than inferring unchecked-ness from a missing set element.

### `ATTESTATION_BEARING`, and the consequence that outlives it (S11)

`describe_table` reports `attestation_bearing` as a **subset** of `redundancy_bearing`, so the
sharper refusal reason reaches an agent instead of living only in `CLAUDE.md`. Upstream added
the constant *and* kept both provenance columns in `REDUNDANCY_BEARING`, because they qualify
under that map's own definition too.

The rule is unchanged in substance, and worth restating because a released constant can look
like a solved problem: once a fulltext has been read through `fetch_fulltext`, `quotes_found`
on that row is no longer independent evidence. It has degraded to a citation-pairing check —
still worth having, since it catches a quote filed against the wrong PMID — but nothing
establishes that a human ever looked.

### Kept on purpose

- **`ServiceGate`'s lock.** Upstream made `PacingGate` thread-safe (`S15`) *because* the
  injection API asks callers to share one. Two locks is harmless; none is a race. Registry
  0.13.0 adopted the same fix and corrected three comments that had claimed
  `enrich_max_concurrency = 1` was what made sharing a bundle correct — true through 0.5.3,
  wrong now. Ours never made that claim.
- **`compile_module`'s `resolve_with_ensembl=True` pin.** `S14`'s rename was **refused** with
  a reason — the compiler has no network branch, so a `--no-ensembl` flag would assert
  something false. That makes the pin permanent rather than interim.
- **`_module_card`'s defensive projection.** Upstream says it is safe to delete against a 0.13
  server, and the reference docs are now version-stamped, which was the condition `CLAUDE.md`
  set. Kept anyway, for a **narrower** reason than the one it was written for: `get_module` is
  not one of the six methods `assert_compatible` guards, so a self-hosted instance older than
  0.13 answers it with no compatibility check in front of it. Our floor pins the *client*; the
  server on the other end is someone else's deployment. The comment now says that instead.

### Where the findings went

`F9`, `F20`, `F21` and `F23` moved to [previous_issues.md](previous_issues.md) — moved, not
copied. `F14`, `F16`, `F17` and `F11`'s upstream half are closed in
[just-dna-format-pending-fixes.md](just-dna-format-pending-fixes.md). `F15` is partly answered:
per-release `Client surface:` lines and version-stamped reference docs shipped, and the
enumerated contract is open on their roadmap with the reason stated — it needs a contract
version of its own, which is a promise to hold it stable across package releases.

[RM8](ROADMAP.md) is **unblocked, not done**: `would_publish_module_level` is now a field to
wrap rather than one to feature-detect. Wrapping a new tool surface is a separate change from
adopting a version, which is why it is not in this one.

## 0.6.0 — a contact address that is somebody's, and asking before assuming (2026-08-11)

A minor rather than a patch: it adds a configuration variable and changes default network
behaviour. Unpaywall used to sit out every call on a fresh checkout for want of a contact
address; it now always participates.

### `JMC_USER_EMAIL`, and a default behind it

The polite-pool contact resolves in three steps, first hit wins:

1. **`JMC_USER_EMAIL`** — new, and ours. Named for the *user* because that is what the address
   means to the services reading it: NCBI's polite pool and Unpaywall both **meter and contact
   per address**, so it says whose rate-limit budget is being spent.
2. **`JUST_DNA_CONTACT_EMAIL`** — the enricher's own variable, so one `.env` still configures
   both surfaces. **Still inherited, not reimplemented**: `build_services` passes `email=None`
   when ours is unset and lets `EutilsSettings.__post_init__` do that read, because it only
   consults the environment when `email is None`. A change to upstream's precedence is followed
   rather than copied.
3. **`settings.DEFAULT_CONTACT_EMAIL`** — the project's own address, supplied by its owner.

**The default is not the "never fabricate a contact address" rule being bent.** An invented
address misattributes traffic to a stranger; this one attributes it to the people who ship the
tool, who accept that. What it costs is *attribution*, and the cost is real: an install that sets
nothing pools its budget with every other unconfigured install and sends any abuse report to the
project's inbox rather than the author's. So the default exists to stop a source sitting out a
call, **not** to make configuring one optional — `.env.template` asks for `JMC_USER_EMAIL` in its
own section, and `build_services` logs *which of the three steps answered*, because "project
default" is the state an operator wants to notice.

Since a contact is now always present, `contact_email()` returns `str`, and the two `if not
email:` branches went with it rather than being left to rot — including the one that made
Unpaywall report itself unavailable.

### The skill now asks, at the top, instead of assuming

Two questions once, before any authoring: **do you want to read the papers or only cite them**
(fulltext work is what makes `provenance_quote` honest, since those columns record a human having
read the paper — an author who will not read anything should learn that at step 0, not step 6),
and **may your email be used for lookups**. Asked **only when neither variable is set**, written
to `.env` as `JMC_USER_EMAIL` so it outlives the session, never asked twice, and "I would rather
not" is a complete answer because the default handles it.

**And never *inferred*** — not from `git config user.email`, not off a commit, not from the
registry account. An address the author did not offer is personal data volunteered on their
behalf, and a wrong guess misattributes traffic to a real stranger.

### Found while testing this

- **`F24`** — the suite's hermeticity is a convention with no guard. `Settings(_env_file=None)` is
  hermetic as documented, but a bare `Settings()` returns the developer's **real** polygon token,
  and nothing fails when a test forgets the kwarg — it just starts meaning something different on
  every machine. (`_load_env()` living inside the CLI's `_run()` rather than at import is what
  keeps the leak narrow, and is right.)
- **`F25`** — nothing reports the resolved contact or which step supplied it, so the skill's new
  "ask only when nothing is configured" precondition can only be established by reading `.env` off
  disk. The `F23` shape again.
- `test_a_contact_address_is_never_invented` changed rather than being deleted: the invariant is
  now that the contact is either operator-configured or the *documented constant*, never
  synthesised — which is what forbids a future default derived from a hostname or a git config.

## 0.5.3 — metaphors that survive a beginner, and triage for a source you were handed (2026-08-11)

Two skill additions, both drawn from an assisted session with a genuine non-specialist rather
than invented at a desk.

### `## Explaining this to someone who is not a geneticist`

The framings that were *observed* to work, not the ones that sound good. **A module is a
rulebook** — "if the DNA says X at spot Y it means Z, and here is who showed it" — did more
than everything else combined; the session visibly turned on it (*"a module is a rulebook,
you should've said so!"*). Alongside it: a variant as a **street address**, a genotype as
**which letters you have there**, a row as **a claim with a receipt**, a blank cell as
**"we don't know" and never "no"**, and the quote columns as **"a human read this and found
the sentence"** rather than "here is a relevant quote".

Two rules travel with the table. **Correct the DNA-reading misconception early and
unprompted** — a beginner's model is "point this at my DNA file and it tells me about me", and
every later step reads as nonsense against it, so they cannot tell you why they are lost. And
**never let a metaphor make a decision**: "rulebook" is right for explaining and wrong for
choosing a column, so the moment the question is what a cell may contain, ask the tool. A
metaphor that answers schema questions has become a second source of truth.

### `## 0 — Where a module comes from`

Where ideas come from — a catalog gap (`registry_search` reads prod, so it is a call and not a
guess), a source that publishes the table, a paper the author read, or **something the author
was told**. That last is the commonest in practice and the only one that begins by *removing*
claims, so it gets a procedure.

**Triaging a source you were handed** is the new content, and it is the run's main
methodological result. A summary is somebody's reading of evidence, and if a machine wrote it
the citations may be generated rather than recalled. Six steps: does the rsID resolve (re-run a
no-locus before believing it — `F17`); **is it on the same chromosome as the named gene**; does
the pairing appear in any paper (read `sources` before trusting an empty result); does the
cited paper say what is claimed (only a title settles identity); are two survivors the same
signal; does anything state the direction, and drop the row if not.

Real numbers, stated in the skill because they calibrate expectations: **seven offered rsIDs
became one authored row.** Four paired a real gene name with an rsID on a different
chromosome — the signature of a generated citation, and invisible to every other check because
both halves pass separately and only the relationship is false. One survivor was dropped as an
LD duplicate, one because no located paper said which allele carried the risk. A number the
summary offered turned out to be the paper's *rescue* factor reported as its deficit.

**Step 2 is labelled as requiring a lookup outside the toolchain**, because it does: nothing
verifies `gene` against the resolved locus (`F23`, upstream `S24` — filed with the argument
that the check belongs at chromosome granularity, since a variant legitimately names a distal
gene and an interval check would fire on correct rows until someone disabled it). Labelling it
is deliberate — a procedure that quietly requires leaving the product trains authors to skip
the step.

## 0.5.2 — and when it genuinely is good, advocate (2026-08-11)

The other half of 0.5.1, and shipped separately only because 0.5.1 was already tagged.
0.5.1 on its own biases toward *under*-publishing: an agent told never to raise production
unasked will also sit on a module that deserves it, and a good module nobody publishes helps
nobody. So the default is now stated as being against **assuming**, not against **advocating**.

The hard part is that "genuinely good" cannot be left to judgement — an agent asked whether
its own work is good will say yes. So both halves are written as checks:

- **The catalog is actually missing it** — `registry_search(gene=…)` / `registry_search(query=…)`
  read production by default, so this is a call with a result you can show the author, not a
  guess. An overlapping module means extend it or say why yours differs, never publish a
  near-duplicate.
- **The module clears every bar** — strict validate *and* strict compile, `fully_resolved`,
  a `resolution.csv` that was produced rather than authored, every PMID from a
  `literature_search` result whose title was read, a declared licence with `sources.csv`
  covering every source, **no `state` or `direction` settled by guessing** (having dropped
  rows for that reason counts in favour), a rehearsal published *and read back*, and enough
  breadth to be worth an immutable version.

**The last bar is the one that fails, and `assets/fto_bmi` is now the worked counter-example
in the skill.** It cleared everything else — strict, fully resolved, VRS minted, one
impeccable citation, honest blanks throughout — and `registry_search(gene="FTO")` returned
`total: 0`, so the gap was real. It was still right not to promote: one locus, no declared
licence, no readme, unsigned. **Underrepresented is necessary and nowhere near sufficient.**
An honest module and a module worth an immutable `1.0.0` are different standards, and
conflating them turns a thin catalog into a catalog of stubs — worse, because a stub occupies
the search result a real module would have had.

The permission is to *advocate*, with the search result and the passing checks as evidence.
It never skips the explicit yes on `registry_claim_namespace(target="prod")` or
`registry_publish(target="prod")`.

## 0.5.1 — the polygon is the default *answer*, not just the default argument (2026-08-11)

Guidance only. No tool signature, vocabulary, artifact or digest change — but it changes
what an agent should *say*, which for a plugin whose contract includes a skill is a
shipped change and not a docs tidy-up.

0.5.0 made every registry write default to `target="test"`. That fixed the mechanism and
left the conversation open. An agent helping a first-time author could still volunteer
`target="prod"` to be helpful, and the exposure is entirely in what a novice's words mean:
**"publish it", "put it online", "share it with my friends", "send it to your site" is not
a request for the immutable catalog** — it is somebody who does not yet know there are two
registries. Observed in an assisted dogfooding session where that last phrasing came up
verbatim, from a user who had been told a module is "a rulebook" ten minutes earlier.

`skills/create-module/SKILL.md` §7 and `server.INSTRUCTIONS` now both say: publish to the
polygon, **name it out loud**, say it is a rehearsal instance nobody installs from, and
stop. Promoting is a separate decision the author makes after seeing a clean run, and it
needs an explicit yes with the cost stated *in* the question — because neither
`registry_claim_namespace(target="prod")` nor `registry_publish(target="prod")` can be
undone by anyone, and production's content claim survives a `yank`, so a half-finished
first module spends the version number *and* the right to publish that data under any
other name.

One corollary, learned the same session by leaving litter: **prefix the module name as well
as the namespace on a first rehearsal** — `test_my_module` under `test-my-ns`. The
operator's `purge-test-data` sweep matches on both halves, so a bare `my_module` inside a
prefixed namespace is rubbish nobody collects, and a first-time author is exactly the
person who will not return to run `registry_delete_module`. The existing advice to rehearse
under the real name is still correct and still there — it is now explicitly *not* the
first-module default.

Recorded in `CLAUDE.md` §10 in the user's own words, because the reasoning ("this confuses
the crowd and we don't want half-baked test modules on prod") is what makes the rule
survive contact with an author who is impatient to share.

## 0.5.0 — two registries, and a publish you can rehearse (2026-08-11)

Adopts the test/prod split the registry shipped in its 0.12.0, and takes the client
from 0.9.1 to 0.12.0 with it — three releases of catch-up in one step.

### Why a rehearsal was impossible before, and is now the default

A published version is immutable *and* its authored rows are claimed by a
name-independent `content_hash` that `yank` does **not** release. On one instance that
makes every practice run permanent: it burns the version number and the right to
publish that data under any other name. Upstream measured it (publish to a sandbox
namespace → publish for real → `409 duplicate_content`, and yanking the sandbox copy
does not help), which is why a "test subtree" in production was never the answer and
the polygon exists instead.

So every registry tool now takes **`target="test" | "prod"`**:

- **The write tools default to `test`** — `registry_register`, `authenticate`,
  `registry_whoami`, `registry_namespace_available`, `registry_claim_namespace`,
  `registry_publish`. A forgotten argument on the polygon costs nothing; the same
  omission against production cannot be undone. Going live is an explicit
  `target="prod"`.
- **The catalog reads default to `prod`** — `registry_search`, `registry_get_module`,
  `registry_download` — because the question they ask is about the published world.
  The asymmetry is deliberate and `tests/test_registry_targets.py` pins both halves, so
  a new registry tool cannot inherit an endpoint by accident or flip a default quietly.
- **`registry_delete_version` / `registry_delete_module`** (new, gated, polygon-only)
  are what make a rehearsal repeatable: they free the version number *and* the content
  claim. Aimed at production they refuse **before sending anything** and name `yank` as
  what production offers instead — a 405 from the far end is a safe answer but not a
  useful one.

### Credentials are per instance, and never substitute

The two deployments keep separate databases, so an account minted on one does not exist
on the other. `JMC_API_KEY` / `REGISTRY_TOKEN` is the production token and
`JMC_TEST_API_KEY` / `REGISTRY_TEST_TOKEN` the polygon's; the HTTP path reads
`X-Registry-Token` and `X-Registry-Test-Token`; `SessionKeyStore` is keyed by
`(session, target)`. **Nothing falls back from one to the other** — a production key on
the polygon is a key for an account that is not there, so a fallback would report "the
registry rejected your token" when the truth is "you have not registered here yet". The
same install-id may be reused on both, and should be: one secret to protect, two
recognisably-yours accounts.

### Naming, checked before the round trip

Production refuses `test-`prefixed namespaces and `test_`prefixed module names with
`422 test_data_on_prod`. We check locally first and **before the credential**, because
telling an author to go and find a token for a call that could never succeed is the
dead end this surface keeps removing. The two prefixes are duplicated from upstream's
`config.Settings.test_data_prefix` and `services.purge.module_name_prefix` rather than
imported — both live outside the client's exported surface, and an import a future
client-only wheel drops would take the server down at load time — so a test asserts
they still match.

Not refused: a `test-` **account handle** on production. The self-register route does
not check it (only the namespace claim, the publish and `issue-key` do), so refusing it
here would invent a rule the server does not have. It is reported after the fact
instead, where it is true: the handle registers, its namespaces will not.

An unprefixed rehearsal on the polygon is likewise advised, never refused — publishing
under the name the module will really carry is the most faithful rehearsal there is.
The note says the consequence: `purge-test-data` sweeps by prefix and will not collect
it, so delete it yourself.

### Also

- **`registry_publish` gained a duplicate-content pre-flight** (`is_published`, new in
  client 0.11). The signature is computed locally from the authored rows — no upload,
  no recompile — and it is the same value the registry gates `409 duplicate_content` on.
  When the check itself fails it says so and the publish proceeds: a check that could
  not run is not a check that passed, and the server runs the authoritative one anyway.
- **`published.json` records the `target`**, and prior receipts are matched on version
  *and* target. A polygon rehearsal of 1.0.0 is not a prior publish of production's
  1.0.0; treating it as one would have hidden the identity the registry stamped on the
  real publish.
- **Every registry result carries `target`.** Nothing in a registry payload says which
  instance answered, so we say it — see `F16` for why that is not something we can
  verify against the server.
- The skill's §7 is rewritten as *rehearse, then promote*, with the two-instance table,
  and `references/CLI.md` now says the client has one URL and cannot tell you which
  instance it points at.

### Filed upstream while doing this

- **`S3`** (registry intake) — no endpoint reports `REGISTRY_MODE`, so a rehearsal
  cannot prove it is not on production. Tracked here as `F16`.
- **`S1` came back answered** the same day and is fixed in the registry's tree for
  0.13.0: the `would_publish` ceiling no longer applies offline, the 422 carries what it
  computed, and `/validate` gained `would_publish_module_level`. Not on PyPI, and
  production reports 0.12.0, so `F11` stays open here until the release lands.
- Measured while adopting: `module-marketplace.just-dna.life` is an alias of production,
  and `module-polygon.just-dna.life` resolves and terminates TLS but answers a bare 404 —
  DNS'd and fronted, not yet deployed. We ship the documented URL regardless, so it
  starts working the day it comes up.

## 0.4.0 — the essentials tier now runs the whole workflow (2026-08-11)

### The tier rule was wrong, not just one tool short of right

Dogfooding reported a narrow gap: the default tier could not verify a trait CURIE, because
`lookup_identifier` and `check_identifiers` were extended-only. `describe_table` would tell an
author that `trait_efo_id` takes an ontology CURIE and then offer nothing that checks one, so the
honest move was to leave the column blank and the tempting one was to write an id from memory —
which is precisely what rule 1 of the server instructions forbids.

Surveying before fixing turned up that the gap was a symptom. The stated rule — *essentials is
everything that only reads, plus the ClinVar draft* — did not describe the code **in either
direction**. `scaffold_module` and `compile_module` both write and were always essentials, while six
read-only tools sat behind the mode flag. And the worst case was not on anyone's list:
**`enrich_module` was extended-only while being step 6 of the order the server's own INSTRUCTIONS
teach**, so an agent following the default tier's instructions reached for a tool that was not there.

So the rule changed rather than the membership. **The tiers now split on cost, not usefulness:**

- **essentials** — everything whose work is bounded by what the caller named: one identifier, one
  paper, one spec directory. That is the whole taught workflow, scaffold through publish.
- **extended** — only what a *corpus* sizes (`paper_citations`, the PGx drafters, the bulk fact
  passes) or that reads back somebody else's compiled artifact (`reverse_module`,
  `registry_download`). Seven tools, down from sixteen.

Nine tools moved into essentials: `enrich_module`, `check_identifiers`, `lookup_identifier`,
`fetch_fulltext`, `lookup_open_access`, `authoring_reference`, `module_signature`, `verify_artifact`,
`registry_get_module`. Nothing left essentials, so this is additive for every existing caller —
`extended` still lists a strict superset.

Each landed beside its siblings rather than in a second closure: the schema dump and the integrity
pair in `authoring.py` (still network-free), the identifier and paper reads in `research.py` (still
writes nothing to a spec), and `enrich_module` in `passes.py` next to `draft_from_clinvar` — they are
the only two tools that fetch and then write into a spec directory, which is now what that module
means. `advanced.py` keeps the three that stayed.

### The guard is derived, not restated

`tests/test_modes_and_auth.py::test_the_taught_workflow_runs_in_the_default_tier` parses tool names
straight out of `server.INSTRUCTIONS` and asserts every one exists in essentials. It is written
against the text rather than a copy of it, so editing the taught order re-checks the tier for free.
Verified to bite: the parse yields `enrich_module`, which the pre-0.4.0 essentials tier did not have.
`test_extended_mode_is_a_superset` additionally pins `extended - essentials` to an exact set, so a
tool cannot drift between tiers unnoticed.

### Also

- **`authoring_reference` was unreachable from the tier that is told to call it.** `CLAUDE.md` §2 and
  the skill both instruct an agent to ask `describe_table` / `table_requirements` /
  `authoring_reference` rather than recall a schema fact — and the third was behind a mode flag. A
  rule pointing at a tool the default tier lacks is a rule that gets ignored.
- **README gained "Reloading after a change" and "Switching mode."** `/reload-plugins` does not
  re-exec a stdio MCP server — `/mcp` reconnect does — and stale servers accumulate. Mode has three
  launch paths that do not fall back to each other, and **editing `.env` cannot switch a
  plugin-launched server**: `plugin.json` exports `JMC_MODE` into the subprocess and `.env` loads with
  `override=False`, so the file is read and then ignored for that key, silently. Probed, not assumed.
- **The credential how-to moved into the skill.** It had been living in `docs/UX_TESTER.md`, where an
  author would never see it. `SKILL.md` §7 now also answers the account-*name* half: there is nothing
  to save, because `registry_whoami` reports it and re-registering with the same install-id returns
  the account that id owns while ignoring the `account` argument.

## 0.3.0 — registry onboarding (2026-08-11)

### A version bump touches two files, and the suite now knows it

`.claude-plugin/plugin.json` is JSON and cannot read `importlib.metadata`, so it is the one place
`CLAUDE.md` §2's "never hardcode a version string" cannot be obeyed — and it shipped this release
still declaring 0.2.0, caught in review rather than by anything automated. The drift is silent:
plugin loading is unaffected, so the only symptom is an installed plugin misreporting itself.

Fixed, and `tests/test_plugin_manifest.py` now fails on the mismatch, verified by reverting the
manifest and watching it fail rather than assuming it would. The same file pins the other
hand-maintained claims in the manifest: that its `mcpServers` command is still the console script
`[project.scripts]` installs and stays `${CLAUDE_PLUGIN_ROOT}`-relative, that the declared skills
directory holds the two skills the description promises, and that `marketplace.json` carries no
version of its own — one hand-maintained version string is the ceiling.

### You can get a registry account from inside the tool surface

Dogfooding hit the wall at step zero: every registry tool needed a token, and the only route to one
the surface named was `registry-client register`, a shell command in another package. The plugin
gated every registry action behind a credential nothing in it could mint, which made a one-command
install quietly cost a second toolchain. Recorded as `F12`/`F13`, both now in
[previous_issues.md](previous_issues.md).

Nothing upstream was owed. `RegistryClient.register` and `.namespace_available` are public in the
**published** 0.9.1; `POST /auth/register` needs no auth because it mints the token,
`allow_self_register` defaults true (no admin, no email, self-service by design), and
`generate_install_id()` grinds the proof-of-work locally in about a second. Two public APIs we had
never wrapped.

- **`registry_register(account, install_id=None, difficulty=None)`** — always on, in `auth.py`
  beside `authenticate`. The one registry write that cannot be token-gated, because it is what
  produces the token; `CLAUDE.md` §5 now names that exception and bounds it to a set of one. Not
  extended-only either — hiding the only route to a credential behind a mode flag is the same dead
  end in a different place. The minted token goes into the caller's own session slot, so registering
  leaves the session usable and no secret travels back through the transcript by hand.
- **Both secrets are returned, and the install-id carries its warning in the field description.** It
  is the account's only recovery path: re-registering it reissues a key for the *same* account,
  while registering again without it creates a different one and strands the first. `JMC_INSTALL_ID`
  was added so a later session can reuse it — a value we read and never write, because persisting a
  secret ourselves would widen the write surface. `account_taken` now says outright that retrying
  cannot help, since a key is only ever reissued to the install-id that created the account.
- **`registry_namespace_available(namespace)`** — essentials, read-only, no token. The pre-flight
  `registry_claim_namespace` demanded and did not offer. `valid` and `available` stay separate
  answers, which the live registry justifies immediately: it reports `test_modules` as
  `valid: false, available: true`. One boolean would have called an illegal name claimable.
- **The name rules are stated wherever they bite.** Accounts obey the *namespace* rule
  (`^[a-z0-9]+(-[a-z0-9]+)*$`), so `test_creator` was rejected before anything else could happen,
  while module names are the opposite (`^[a-z][a-z0-9_]*$`) — hence `my-ns/lactose_tolerance`. An
  illegal account name is refused locally, with the pattern quoted, before a round trip is spent.
  "Lowercase, hyphen-separated" was replaced everywhere it appeared: it read as a style preference
  rather than a hard reject.

Verified hermetically (name refused before any socket opens, offline ceiling holds for both tools,
install-id precedence and origin) and against the live registry read-only, including one real
failure path. Minting an account and claiming a namespace are left to the dogfooding side: a builder
who runs the irreversible probe has graded their own work.

### Upstream had answered every one of our findings, and our docs did not know

Checked `../just-dna-format/docs/CONSUMER_SUGGESTIONS_HISTORY.md` for the first time. The format
tree's inbox holds only *open* items — an answered `S<n>` moves out, prose byte-for-byte — so it has
been empty since 2026-08-11 with `S1`–`S18` all answered. Meanwhile every entry in our
[just-dna-format-pending-fixes.md](just-dna-format-pending-fixes.md) still said "open upstream". All
eight were answered; six are fixed **in tree for the unreleased 0.5.4**.

That distinction is now written down as three states rather than two — *accepted and filed* →
*fixed in tree* → *released* — because only the third lets a mitigation come out, and the middle one
is the easy mistake. PyPI's newest is compiler/enricher 0.5.3 and format 0.5.0, which is what we
install; confirmed by symbol rather than changelog (`hints.ATTESTATION_BEARING`,
`hints._report_ragged`, `Finding.line` are in the sibling checkout and absent from the installed
package — and `hints.py` lives in the **compiler**, not the enricher).

- `S11`, `S12`, `S15`, `S16`, `S17`, `S18` — accepted and fixed in tree. Every mitigation stays until
  0.5.4 ships. `S18` (our `F14`, filed the same day it was found) had both defects fixed the same
  day, which is the counter-example to `S14`'s lateness.
- `S10` — accepted, filed as upstream `RM46`; the granularity question is design work, not an
  unanswered report.
- `S14` — **settled, and half of it refused with a reason.** A `--no-ensembl` flag would assert
  something false, because the compiler has no branch that reaches the network at all; renaming a
  published parameter is major-only regardless. Our pin is therefore permanent rather than interim,
  and `F10` is closed. A refusal is an answer, and wording a guard as "until upstream fixes it" when
  upstream has declined is its own kind of stale.
- The registry's intake behaves the opposite way: no history file, and `S1` (our `F11`) genuinely
  still open. Absence of movement there means nothing has been answered.

`CLAUDE.md` §8 gained the history path, the id rule (`.claude/triage-state.sh --next` — ids are never
reused and the inbox being empty says nothing about what is taken; the next is `S19`), and the
instruction to re-read upstream's verdicts rather than trusting our own `Status:` lines, which go
stale silently because upstream answers in its own tree and nothing notifies us.

## 0.2.0 — literature discovery, drafting, and the fact passes (2026-08-11)

### Adopted just-dna-compiler / -enricher 0.5.3

- Upstream shipped `_check_positional_joinability`, which **partly closes S9/F5**: `validate` and
  `compile` now warn per positional table how many rows have no `chrom`+`start` **and how many of
  those the injected `resolution.csv` could place**. Verified reaching our surface unchanged on the
  one-row `pharm_variants` reproduction. That second count is the actionable half — it separates
  "never enriched" from "the coordinates exist and this tier does not apply them". The coordinates
  themselves are still not materialized; upstream defers that to RM43 because filling them breaks
  Principle 7 (`reverse_module` would return a derived coordinate as an authored one).
- `heteroplasmy.csv` joined the enricher's subject list upstream, so an rsid-authored heteroplasmy
  module now resolves at all.
- `just-dna-registry` 0.11.3 is **not adopted**: it is unpublished (PyPI has 0.9.1) and lives in the
  renamed `just-dna-marketplace` repo, so taking it would mean a local path dependency and the
  plugin's one-command install would stop working for anyone else.

### `registry_publish` now keeps the identity it is given

The registry is the authority on module identity — it stamps `namespace`, `owner`, `version` and
`canonical_id` on publish and overrides anything authored. We were returning that in a message and
dropping it, so nothing on disk recorded that a spec had ever been published, under what identity, or
against which digest. It now lands in a `published.json` receipt beside the spec, with the artifact
digest, the content signature and an ISO-8601 UTC timestamp. Not a cache and not a temp dir: a receipt
that does not survive the session is not a record. It cannot go into `module_spec.yaml` either —
`module:` is `extra="forbid"` and those exact keys are rejected there because the registry owns them
(upstream S1). An already-recorded version is never overwritten; a published version is immutable, so
a changed digest is reported for investigation rather than applied.

### Three documentation gaps filed upstream

Facts we had to establish by **experiment** rather than read, filed as `S15`–`S17`
in the format tree under their own "Documentation gaps" heading — nothing is
misbehaving, so they read as a separate category:

- **`PacingGate`'s concurrency contract is unstated, and it is not thread-safe.** We
  found this by demonstration (four threads overlap inside `wait()` on a frozen
  clock) and shipped a locked `ServiceGate` subclass. `ENRICHER.md` documents the
  class in nine places without a concurrency caveat, which matters because
  `LookupClients`' own docstring tells callers to hold and reuse one — exactly the
  arrangement that needs the answer.
- **Whether a spec directory may hold files the compiler does not know is
  unspecified.** It tolerates them; we tested, and `published.json` now relies on it.
- **`source` exists on only 4 of 16 row models, and all four are enricher-produced.**
  No authored table has one, so the `sources.csv` coverage check can only see sources
  a *pass* introduced — a hand-read source is structurally invisible, not merely easy
  to forget. Found by putting a `source` column on a `pharm_variants.csv` and getting
  `Extra inputs are not permitted`.

The rule behind them is now in `CLAUDE.md` §8: a fact you had to probe is a doc bug,
and the experiment is the argument for fixing it.

### Two upstream intakes, not one

The registry keeps its own `docs/CONSUMER_SUGGESTIONS.md` (created 2026-08-11, its own
`S<n>` series) at `../just-dna-marketplace/` — a stale directory name; the project and
package are `just-dna-registry`. Our
intake rule said one file served all four packages, which had stopped being true. The
`would_publish` note was written into the format tree by mistake and moved; a note in
the wrong file may as well not be filed.

### Docs swept for upstream gaps we had absorbed as our own

Three items were sitting in our roadmap or our skill as though the work were ours:

- **`would_publish`'s variant ceiling** (`422 too_many_variants` on a large module) had never been
  filed, and the idea book proposed building our own `check_publishable` to route around it. Filed as
  **S15**, tracked as **F11**, idea-book entry withdrawn — a parallel publishability check in a
  consumer is how two answers to one question start drifting.
- **RM7** (no `sources.csv` terms for any literature source) is upstream's granularity question. There
  was never work here for us: we report it and refuse to fill it. Removed from the roadmap, now **F8**
  in `just-dna-format-pending-fixes.md`.
- **F9** (`lookup_citation` cannot check identity) gained its upstream-blocked entry alongside the
  dogfooding one, since the mitigation is ours and the fix is not.

`docs/ROADMAP.md` now states the rule at the top: an item belongs there only if the work is ours.
**RM3** (signing) is deferred with its reason, and **RM4** was reclassified — it is a dogfooding probe,
not a deliverable, and now lives in `dogfooding.md`.

### New tools

- **`literature_search`** (essentials) — PubMed, Europe PMC, Semantic Scholar and the preprint
  index, merged. `pmids=[...]` reads titles back for ids you already have.
- **`lookup_open_access`**, **`fetch_fulltext`**, **`paper_citations`** (extended).
- **`draft_from_clinvar`** (essentials), **`draft_from_cpic`**, **`draft_from_clinpgx`** (extended)
  — closes F1/RM1, the hole in the middle of the taught workflow.
- **`enrich_facts`**, **`enrich_literature_pass`** (extended) — closes RM2.

### New skill

- `skills/find-evidence/` — search strategy, evidence appraisal, and the copyright rules that decide
  whether a module is publishable. `create-module` points at it from step 3 and stays the canonical
  authoring procedure.

### Why search is in the *essentials* tier

`CitationHint` carries no title, so `lookup_citation` can only prove a PMID **exists** — and PMIDs
are dense enough that a recalled one is usually a real record for a different paper. Both our skill
and the docstring told authors to "verify every PMID with `lookup_citation`", a rule the surface
could not enforce. Discovery is the missing half of an anti-fabrication promise the default tier had
already made. Filed upstream as `S12`; recorded as **F9**.

### Fixed

- `CitationLookup` was dropping `CitationHint.alterations` entirely, so the essentials tier was
  deleting the one refusal upstream hands it (the redundancy-bearing `doi`). Now carried, with
  `abstract_available`.
- `PacingGate` is not thread-safe and every tool here runs through `anyio.to_thread.run_sync`;
  `ServiceGate` adds the lock. One shared `LookupClients` per server replaces the per-call clients
  that were discarding rate-limit state.
- `lint_rows` documented refusals it never returns (F2/RM5) — narrowed to what it does return.
- `SKILL.md` and `DOMAIN.md` both claimed `draft --drug` refuses on multi-population pairs; upstream
  removed that in 0.5.1. RM1's rationale rested on the same removed behaviour.

### Owning sockets

`net.py` is now the only module permitted to open one, with retries on `tenacity` and upstream's own
`attempt_floor` stop so one deployment variable tunes our persistence and theirs together.
`JMC_LITERATURE_SOURCES` is a policy ceiling shaped like the offline one — a per-call `sources`
narrows it and can never widen it.

## Unreleased

### Adopted the house ruleset (2026-08-11)

- `AGENTS.md` is now a symlink to `CLAUDE.md`. They had been two different
  documents — a domain briefing and a code guide — so an agent's behaviour
  depended on which it happened to read.
- `CLAUDE.md` rewritten to the house template: must-reads in order, every
  prohibition inline, the `.claude`/`skills` assets named, and the authoring
  procedure left solely in the skill rather than restated beside it.
- Domain briefing moved to `docs/DOMAIN.md`.
- Adoption questionnaire answered and recorded: all four just-dna packages stay
  **hard dependencies** (no extras, no optional imports); this repo is an
  **application, not a published library** (no `__all__`, no re-export
  `__init__.py`); **no charter** — `just-dna-format`'s `CONSTITUTION.md` governs
  the format and ours would be a second charter about someone else's invariants.
- All inline imports hoisted to module top level.
- CLI now loads `.env` via `python-dotenv` (`override=False`) before reading
  configuration, so one `.env` serves both this server and the enricher it calls.
- Network transports print their URL before binding.
- `.env.example` → `.env.template`; removed the two placeholder values
  (`authors = "Your Name"`, `JMC_WORKSPACE=/path/to/your/modules`).
- Added the `assets/`, `data/{input,interim,output}` and `scripts/` layout with
  the ignore-all + allowlist rule on `data/`.

### The plugin (2026-08-11)

- Repo became a Claude Code plugin: `.claude-plugin/plugin.json` declares the MCP
  server inline using `${CLAUDE_PLUGIN_ROOT}` so it launches from the plugin
  directory rather than the user's cwd; `.claude-plugin/marketplace.json` makes
  `/plugin marketplace add ./` work.
- `skills/create-module/` — two independent authoring write-ups unified into one
  MCP-first skill, plus `references/{TABLES,SYMPTOMS,CLI}.md`. Removed the
  `.claude/skills/` copies they came from, which would otherwise have shadowed it
  with two same-named duplicates.
- Dropped 0.4-era history from the skill: this is a *new*-module creator, and that
  format version never reached production.

### The server (2026-08-11)

- Replaced the cake-demo FastMCP template with the just-dna authoring server.
  Package renamed `mcp_template` → `just_module_creator`; env prefix `CAKE_` →
  `JMC_`; Smithery removed (not applicable).
- `requires-python` raised to **≥3.13** — `just-dna-compiler` requires it. Ruff
  target, pyright version and the Docker base image moved with it.
- Added `just-dna-compiler`, `-format`, `-enricher`, `-registry`; bumped
  `fastmcp[tasks]` to ≥3.4.7.
- Tool tiers: **essentials** (the offline authoring loop plus the read-only
  lookups curation depends on), **extended** (enrichment as a background task,
  integrity, round-trip, registry reads), **gated** (registry writes, per-session
  token, never server-global).
- `JMC_OFFLINE` added as a hard network ceiling a per-call argument cannot
  override; `JMC_WORKSPACE` added as write containment for the HTTP transport.
- `compile_module` pins `resolve_with_ensembl=True`, so the wrapper cannot reach
  the branch that silently compiles every row with `chrom=None` and succeeds.

## Cross-repo

- **2026-08-11 — `just-dna-format`**: appended an independent corroboration to
  `docs/CONSUMER_SUGGESTIONS.md` **S9** (the non-SNP table families are
  materialized verbatim, so `resolution.csv` never reaches them). Reproduced here
  from the authoring surface with a `pharm_variants`-only module, twice — with and
  without a covering `resolution.csv` — which isolates the mechanism. Note left,
  not committed. No mitigation shipped on our side; the skill now tells authors to
  supply the rsID for those tables.
