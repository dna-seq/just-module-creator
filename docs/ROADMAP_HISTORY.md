# Roadmap history

Items no longer on [ROADMAP.md](ROADMAP.md) — **shipped**, or **deferred with a
reason**. Nothing is deleted; it is relocated. Newest first.

An item that left the roadmap because the work turned out not to be ours is not
here: it is filed upstream as an `S<n>` and tracked in
[just-dna-format-pending-fixes.md](just-dna-format-pending-fixes.md).

---

## RM185 — a module names its species and its build (compiler 0.14)

**State:** done in 0.48.63 (2026-12-26, tag `v0.48.63`), residuals: the ledgers' owed rows (`docs/adoption/INTEGRATION_0_14.md`, `REGISTRY_0_44.md`). The registry moved at 00:03 CET instead of 03:00, and the release followed at once: the 0.14 tag came early (2026-12-25), and the adoption is built on branch `adopt-0.14` (rm185-species merged with main, the PyPI trio 0.14.1, registry 0.44.0, the ledgers), released once the polygon serves registry 0.44 (03:00 CET; until then both servers refuse a 0.44 client). Earlier: built on branch `rm185-species` (pinned to the compiler's merged `0.14` branch, `e4e45ba6`): scaffold states species and build, `RsidStatus.replayed` read, human-only passes decline in one sentence, module-start asks species first. On main: the card's `genome_build` and field guard, `audit_module`'s `indels_not_left_aligned`. Since built there (2026-12-25): `check_variant_impact(use=)` and `sides`, close/enrich/check say what changes for another species, the routers (`create-module`, `module-101`) lead an animal module to `module-start`, `meta.csv`'s rule rows in its dossier, the species and build symptoms (`0bbe7d36`). Left: the 0.14 ledger at upstream's tag (about 2026-12-29), then floors, lock and merge · **Owner:** lead · **Opened** 2026-12-25, on the person's ask ("now we support multiple species in
modules, figure out if you need to update for it, talk with just-dna-lite lead")

Compiler 0.14 lets a module name its species (`species`, an NCBI taxon id; `species_name`, optional) and its
`genome_build`, and 0.14's early preview page (`docs/PREVIEW_0_14.md` in the compiler, at `99eb40de`) lists what the
module creator owes: ask for species and build when a module is created and write both every time (`9606` and the
build for a human one), because a 0.14 compile of a human module without them cannot be read by a 0.13 reader; for a
non-human module, never offer the human-only passes, asking `pass_species.require_species` and showing its reason;
offer builds by their exact spelling from `spelling.ASSEMBLIES`; run `close` again after a species is added to a
closed module; and offer `meta.csv` rule rows and `--use` on the variant impact check. Also before 0.14:
`research._module_card` must not drop `species` (the lead's notes). The preview reports version 0.13.0 on purpose,
so a release with its `[tool.uv.sources]` lines is never cut; the liaison's throwaway branch `liaison/preview-0.14`
(`27bf4895`) ran the suite on it (1703 pass, 4 fail, each an adoption item).

Build: on a preview branch from `242dc246` (the species round), then merged when 0.14 is on PyPI with its
`INTEGRATION_0_14.md` accounted for in `docs/adoption/` (D4). Asked of just-dna-lite's lead, 2026-12-25 (654830483):
which species and builds its genomes come in, how it joins a non-human module (position only, or rsID too), and
whether it reads preview modules. Their answer sets the defaults `scaffold_module` offers. **Answered** (654833439): one build
per species, the newest (their D11); join by position and reference first, rsID only for a row with no position;
indels written left-aligned; a manifest without `species` is read as human; build on the preview, release after
upstream's. The current build per taxon is not in the format, so the liaison asks the compiler for it (654833930).

## RM186 — wrap 0.14's new GWAS surfaces: the GWAS drafter and the summary-statistics table

**State:** done in 0.48.63 with RM185 (2026-12-26), residuals: the ledgers' owed rows (branch `adopt-0.14`; registry 0.44 is pinned there, so the eighth guard is green). Earlier: built on `rm185-species` (`b13aa3f2`, 2026-12-25): `draft_from_gwas`, `enrich_gwas_summary_stats`, the dossier, rosters, `CLI.md`, guides and tests; seven of the eight guards green. The eighth (`test_the_produced_roster_agrees_with_the_registry_that_recognises_the_same_files`) clears when registry 0.44 is pinned, which recognises `gwas_summary_stats.csv`; merges with RM185 at the 0.14 adoption · **Owner:** lead · **Opened** 2026-12-25, from the suite at the compiler's merged
`0.14` branch (`e4e45ba6`)

Eight parity guards go red at that pin, all on two new surfaces (CLAUDE.md §5, parity is the default):
`draft-gwas` (`gwas_draft.draft_from_gwas`, a drafter no tool exposes) and `gwas-summary-stats` with its derived
table `gwas_summary_stats.csv` (RM609: no dossier, no roster entry in `refresh_sidecar`, `compare_modules`,
`compare_to_published` or `list_tables`' produced roster). `CLI.md` also lacks `gtex-eqtl` and `gwas-catalog-build`
(upstream lists both under "not built"; map or abstain with that reason). Both GWAS passes are human-only
(`pass_species`), so each tool inherits RM185's decline sentence.

## RM184 — a drafted panel keeps a trace of the positions the drafter dropped

**State:** done in 0.48.59 (`draft_from_cpic`'s `dropped_positions` and its `logs/authoring.log` lines; `src/just_module_creator/tools/cpic_trace.py`, `tests/test_cpic_trace.py`), residuals: compiler RM669 (upstream's table of open positions supersedes the log line) · **Owner:** lead · **Opened** 2026-12-24, from [#19](https://github.com/dna-seq/just-module-creator/issues/19)

CPIC marks some haplotype positions with an IUPAC ambiguity code ("either base"). Upstream's CPIC drafter skips them,
because `HaplotypeRow.allele` takes plain bases only, and the matcher then reads the absent position as the reference
base: the opposite of what CPIC says. The representation is upstream's (compiler S259) and the matcher's is -lite's;
both are filed. Ours: once a draft is written, the module keeps no record of what it left out, so a later reader
cannot tell an "either base" gap from a position CPIC never listed. Build: `draft_from_cpic` (and any drafter whose
upstream report names dropped positions) appends each dropped haplotype position, with the code CPIC gave, to
`logs/authoring.log`, and the tool's result names the affected haplotypes. Checked 2026-12-24 against the installed enricher 0.13:
`CpicDefiningVariant.unusable` names the reason per position, but the draft's warnings aggregate per gene and show
three examples (`_unusable_warnings`), so the full list reaches us only if we read the defining variants ourselves
or upstream's draft report lists every one. Upstream answered S259 as RM669 (a minor proposed: a new optional table
of open positions, written by the CPIC drafter, every position listed), and called passing the skipped list through
right meanwhile; so no second note: read the per-position reasons from the source's public defining-variants call. Ends when RM669 ships and the drafter writes the positions
itself; then this log line is superseded.

---

## RM180 — adopt just-dna 0.13

**State:** done in 0.48.54 (2026-12-23, merge `d1248572`, bump `ed439304`), residuals: none; the compiler 0.13 and registry 0.40, 0.41, 0.42 ledgers exit 0 (RM183 carried the last three rows). Released at 20:30 CET after both instances reported registry 0.42 at 20:01 UTC. Before: urgent, release tonight: the registries deploy 0.40.1, 0.41.0 and 0.42.0 onto BOTH instances on 2026-12-24 03:00 CET, and 0.42's catalog sweep republishes every module under format 0.13 that night, so every released plugin loses catalog reads until ours ships (liaison 654405079, correcting the 12-26 date). Released right after the liaison reports both instances on 0.42. Lockstep both ways: a format-0.13 client gets HTTP 409 on guarded calls against a 0.12 server, and a 0.12 client the same against 0.42. Built on `adopt-0.13` (`6231322d`, pushed): everything listed before, plus RM612 (`853ffdf0`, `verify_caches` is upstream's `verify_lanes`), F191's `rsid_warnings` (`27744e29`), RM593 tested and RM640 checked live, the four `SYMPTOMS.md` entries (`6231322d`). Left: four ledgers (compiler 0.13; registry 0.40, 0.41, 0.42; drafting), the suite (running, scratch uv cache while `/data` hangs), merge, `scripts/release.sh` · **Owner:** lead · **Opened** 2026-12-23, the liaison's preview (654169501)

The compiler's note, [at v0.13.0](https://github.com/dna-seq/just-dna-compiler/blob/v0.13.0/docs/INTEGRATION_0_13.md), and the
registry's 0.42 note are the checklists (D4): two ledgers. 0.13.0's `DERIVATION_RECORDS` misses RM601 (fixed for 0.13.1): read
it from the note's "Corrected derivations", not from `needs_rederive`. RM647 part 1 is in 0.13.0, so `lookup_variant(rsid="12332")`
no longer lands on rs332's record once we adopt. Format first: a 0.12 format refuses
every 0.13 `VerificationRecord` (RM560's `drafted_copies`), so a module enriched under 0.13 reaches us unreadable until
we adopt. The liaison's probe: 1661 pass, 1 skip, 4 fail, all ours and all §3 items:
`test_variant_impact_names_an_rsid_only_row_it_never_looked_up_as_ambiguous` and its neighbour (RM630's `unplaced`
replaces our `absent_rsid_only`: take the field and `_absent_rsid_only` out), and two `test_write_quote.py` tests
(RM634 reworded the open-access note: match `citation_not_open_access` on the code). Also owed: the RM616
`GwasClient` stand-in, RM610 `plan_only`, RM611/615 `group_kinds` / `report`, RM612 `verify_lanes`; checks of RM593,
RM562 `repeated_in_batch` and RM640; a `SYMPTOMS.md` entry for each of the four new warning codes.
The release probe (`675d8e9`) adds two fails in `test_old_assembly.py`: our `C282Y` overlap stand-in has only
`id/start/end/alleles`, and RM646 requires `assembly_name`, `source` and `id` on every GRCh37 overlap feature; copy the
shape of the recorded reply `assets/grch37_replies/overlap_19_45411941.json`. Done on main (it holds under 0.12 too).

## RM183 — pyright clean against upstream's `py.typed` (RM544)

**State:** done in 6e7e3be6 (on `adopt-0.13`, released with RM180), residuals: none. pyright reported 46 errors (26 in `src/`, 20 in
`tests/`), almost all `reportPrivateImportUsage` now that format, compiler and enricher 0.13 ship `py.typed` (their
RM544); a few are type mismatches on the newly typed `Vocabulary`, `AuthoringReference` and `EuropePmcRecord`. Import
each name from the module that exports it (or from upstream's public re-export), type the rest; never `# type: ignore`
a name upstream keeps private: ask the liaison to file it. The 0.13 ledger's three RM544 rows are `owed: RM183`; the
release says "adopted" only once they are carried · **Owner:** lead · **Opened** 2026-12-23, the 0.13 ledger

Every name had a public home in the module that defines it, so none went to the liaison and nothing is `# type: ignore`d; pyright reports 0 errors and the three ledger rows are carried.

## RM179 — adopt just-dna-registry 0.40

**State:** superseded by RM180: the registry goes 0.39 -> 0.41 (2026-12-25 03:00 CET) -> 0.42 (2026-12-26 03:00 CET,
format 0.13), and our client moves 0.39 -> 0.42 in one step with RM180. Its work so far is on branch
`adopt-registry-0.41` (`40ca7f7`, pushed: the four new dry-run legs), to merge into RM180's branch. Only the `stale`
lane fix ships alone, in 0.48.53 before 2026-12-25 03:00 CET · **Owner:** lead · **Opened** 2026-12-23, the liaison's handoff (654188517)

0.40.0 is on PyPI since 2026-12-23 04:52 UTC; both instances served 0.39.3 at 05:03. Its note,
[INTEGRATION_0_40.md](https://github.com/dna-seq/just-dna-registry/blob/v0.40.0/docs/INTEGRATION_0_40.md), is the
checklist (D4); the ledger is `docs/adoption/REGISTRY_0_40.md`, ours to write. The liaison's probe of our suite on its
client: 1662 pass, 3 fail, all our own field guards. Owed, hardest first (sorted in `docs/UPSTREAM_REGISTRY.md`):

1. `registry_caches` counts only `present` as held, so a `stale` lane reads as unreachable and `stale_reason` is
   dropped. This breaks us the moment an instance serves 0.40.
2. The dry run reads clean where nothing was asked: `clin_sig_conflicts` without `clin_sig_comparison`; missed quotes
   counted out of `quotes_authored` where the server counts `quotes_found` out of `quotes_checked`;
   `frequencies.unanswered` unread; `missing_pmids` without the DOI-only counts.
3. Parity: four `/check` legs on `registry_check`, `hint_litvar`, `/hint/variant`'s rsID-history fields, ClinVar
   `panel_provenance` / `unjudged_links` on `remote_draft`, `hla_assignment` / `answer_usage`.

## RM182 — a written quote carries the figure its row states

**State:** unattended · **Owner:** just-module-creator/lead · **Opened** 2026-12-23, just-dna-curation's lead (654314917)

`write_provenance_quote` refuses a passage that is not verbatim in the paper or that is its title. It does not ask
whether the passage carries the row's own claim. just-dna-curation measured 10,036 quotes and found that length is no
signal: their shortest quotes are rows of a paper's results table (variant, allele, odds ratio, interval, p-value),
the best witnesses they hold. What separates a witness from a dud is whether the figure the row states (an effect
size, a frequency, a p-value) is printed in the quote. Build: when the row carries such a figure, the tool reports
whether the quote holds it, as three values (found, not found, no figure to look for), and never refuses on it.

## RM181 — a reversed spec records where it came from

**State:** unattended · **Owner:** just-module-creator/lead · **Opened** 2026-12-23, just-dna-curation's lead (654313074)

`reverse_module` says which check records the reverse lost, and nothing about the artifact it came from. just-dna-curation
built `seed/PULL.json` by hand for this, and a night of comparison found 3,705 cells where their own rewrites sat in a
column holding a guideline's words; a recorded origin would have made that a query. Build: the reversed spec's
`logs/authoring.log` (a recognized spec file, so it survives a rebuild, and it publishes) gets one entry naming the
source module, its version and its `content_signature`, never an absolute path. Test: reverse a reference artifact
and read the entry back; a second reverse into the same directory appends, never overwrites.

## RM148 — find variants by gene or region in the Ensembl snapshot

**State:** done in v0.48.46, residuals: none (closed 2026-12-22 by the lead: the state line still waited on the polygon serving 0.39, which it has since 2026-12-21, and its route ran live as RM156) · **Owner:** just-module-creator/lead · **Opened** 2026-11-29, from issue #7

The `ensembl` lane is the Hugging Face dataset `just-dna-seq/ensembl_variations_split`
(`just_dna_enricher.locations`), and it already backs the verification half of #7:
`lookup_variant` for one row, and `enrich_module` for a module (`ref_mismatches`,
`allele_mismatches`, `stale_rsids`). What no tool does is the other half: list the
Ensembl records in a GRCh38 window, or in a gene's span (`gene_spans.gene_span`, MANE).
The enricher's public reader, `resolver.lookup_loci`, answers only by rsID or exact
position, and the lane's parquet layout is upstream's, so building the range scan here
would reach into it (CLAUDE.md §2). Once the reader ships in what we install: a tool
taking `gene` or `chrom`/`start`/`end`, routed like `lookup_variant` (`LANES_FOR`), with a
row cap and `truncated`, its answer a list of candidates to check rather than cells to copy.

## RM158 — carry the release a registry instance holds for each lane

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead

`registry_caches`' rows carry the instance's lane state and reasons, never which release it holds
(`CacheLaneStatus.release`, and `release_unreadable` beside a present lane). An author comparing a local lane with
the deployment's cannot tell whether the two hold the same data. Residual of RM157; `proxy.LANE_LEFT_OUT` names
both fields until they are read.

## RM157 — carry registry 0.39's new hint, draft and D3 fields

**State:** done 2026-12-22 (lead), residuals: none. Run on the polygon (registry 0.39.0): `lookup_variant`'s registry route (`source`, `rsid_live_asked`; its `withheld` came back blank and was fixed, 6031a1f); `remote_draft` `withheld` for ClinVar and MITOMAP, `withheld_brackets` null and `{}`; D3 as `invalid_spec` with the compiler's sentence (SYMPTOMS updated). Not run there: an online hint (the polygon answers an anonymous one `401 online_hint_needs_a_token`, so `rsid_live_asked: true` and `populations` reach this route only with a token) and a remote `unreadable` lane (none was unreadable that day; tested only). `consider`, `service_error` and `starting_here` are carried on the direct calls, which never ask the hint (the item's "registry route" for them was stale) · **Owner:** lead

Registry 0.39 adds wire fields our tools do not yet carry (docs/UPSTREAM_REGISTRY.md, the 0.39.0 entry). Each is
read through or left out with a reason, the way `dryrun.ALWAYS_RUN_READ` does for `/check`:

- `/hint/variant(s)`: `source` and `rsid_live_asked` (lookup_variant's registry route, `tools/research.py`).
- `/hint/trait`: `consider` (search_trait_terms' registry route).
- `/hint/old-assembly`: `service_error` and `starting_here` (lookup_old_assembly when routed).
- `POST /drafts`' report: `withheld` (S40, F239; remote_draft).
- D3: a `pgs.csv` row naming a `model` with no `catalog_score_terms.csv` is `invalid_spec` at publish, check and
  `/derived`, and no route fetches the Catalog's terms: module-publish and the pgs dossier say the author uploads it
  (`enrich_module(use=)` fetches it locally), and SYMPTOMS carries the message.

- (Built since: `_reason` reads `unreadable_reason` first.) E1's remote `unreadable` lane state in `/caches`: `tools/proxy.py`'s `_reason` read `licence_skip` and
  `route_reason` only, so a remote `unreadable_reason` is dropped, and no test shows routing treats a remote
  `state="unreadable"` row as not held. (The local lane's `unreadable` is handled in `provisioning.py`.)

`rsid_warnings` on `/check` is done on build/adopt-0.12 (5f0ddd2, f32fee2).
Landed with build/adopt-0.12, merged before v0.48.46.

## RM178 — the auditor's findings on RM166, RM170 to RM177, fixed before the next cut

**State:** done 2026-12-22 (lead), residuals: none (finding 3's upstream half handed to the liaison, 653758436) · **Owner:** lead · **Opened** 2026-12-22, a fresh auditor (Opus, read-only) over
v0.48.49..483f7b5. Each finding was checked against the source by the auditor; re-check each before fixing.
Defects:
1. `check_variant_impact` (`tools/checks.py` `_run`) builds the Atlas client (`new_atlas_client` → a 30 s TLS
   handshake) before upstream computes `straddling` or applies `refinement_cap`, against the docstring's "before
   any request". Build it only when something straddles, or pass a client that connects on first use; the cap test
   runs offline and cannot see it.
2. `enrich_facts`: on frequencies' offline skip, `unanswered`/`uncovered` come back `[]` (upstream's defaults)
   though nothing was asked. Leave the three RM173 fields out for a pass in `skipped`.
Misleading text:
3. `check_variant_impact`'s no-snapshot reading says the AVI snapshot is "never fetched"; the enricher pulls it from
   the Hub. Name `provision_caches(lanes=["alphagenome_avi"])`. Upstream's skip warning carries the same stale
   sentence: hand it to the liaison.
4. `lookup_litvar_gene`'s reading says "ask again later" for `retired` too; branch on it (upgrade, not re-run).
5. `check_drug_labels` with `not_checked="nothing_to_check"` points at the `drug_labels` lane; give it its own sentence.
6. `check_variant_impact`'s "unplaced rows count once in `subjects`" sentence is said when `subjects == 0`.
7. RM172 asked for the groups "when a group is unknown **or asked for**"; only the refusal is built. Carry the list,
   or record why that half was dropped.
8. The changelog's "a test holds every field" overstates: `FACT_PASS_FIELDS`, `DRUG_LABEL_FIELDS` and
   `IMPACT_FIELDS` drive no code, so a dropped kwarg stays green. Build the reports from the maps, or reword.
Nits: the [Unreleased] changelog lines still say "still owed / still drops" beside the entries that close them
(RM173 to RM177); `frequency_differences_warning(from_disk=)` is unreachable from `refresh_sidecar`;
`check_drug_labels` lacks `record_unchanged`; RM170's `offline=false` advice omits the 500-subject online cap.

**Shipped:** each finding re-checked against the source and fixed, each fix's test red on HEAD (finding 8's two populated-result tests red on a mutation that drops `dataset`, since HEAD carried every field): defect 1 (dc434b3, an offline `write=False` probe before the client is built; the first version, 81d014f's lazy client, was withdrawn because a failed handshake then attested `ran` over an earlier refined record), defect 2 and finding 8's facts half (12d3679, the lists filled from `FACT_PASS_FIELDS`), finding 8's other two maps (1fcf5f2, a populated-result test per tool), 3 and 6 (d9afa3a), 5 and `record_unchanged` (18275d2), 4 (a9f63f2), 7 (8c4107d, the groups in `registry_health`), the cap and `from_disk` nits (6961c7a), and the changelog's stale lines in the commit that closes this. A second fresh auditor over 483f7b5..3c47f0f found one defect (the drug-label stale record on a module with no PGx table), two tests that needed a control, and nits; fixed in the commit after this line.

## RM177 — `refresh_sidecar` says what the frequencies pass found against stated model frequencies

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-22, residual of RM176: `refresh_sidecar` re-derives
`frequencies.csv` through the same `enrich_frequencies` call as `enrich_facts`, and drops
`model_frequency_differences`, so a re-derive that compares a score's stated `effect_allele_frequency` with gnomAD
says nothing about what differs. Carry it (a warning at least), from upstream's own result type in the test. Built: `SidecarPass.advisory`, set on `enrich_frequencies`; the warning's text is one function, `_shared.frequency_differences_warning`, shared with `enrich_facts`.

## RM176 — `enrich_facts` carries the rest of what the fact passes report

**State:** done 2026-12-22 (lead), residuals: RM177 · **Owner:** lead · **Opened** 2026-12-22, found while building RM173: `enrich_facts` still
drops `FrequencyResult.model_frequency_differences` and `sources`, `GeneMetricsResult.sources`, and ClinGen's
`dataset`. Build: read what each carries in the installed enricher, then carry it per pass or write the reason it
stays out; a test from upstream's own result types. Built: `FACT_PASS_FIELDS` / `FACT_PASS_LEFT_OUT` in `tools/passes.py`, held to the three dataclasses; `sources`, `model_frequency_differences`, `dataset` and `mode` reach `FactPassReport`; ClinGen's `source_row` stays out (the sources table carries it).

## RM175 — wrap the three enricher commands `cli_map` marks not yet: `clinpgx check-labels`, `alphagenome check`, `litvar gene`

**State:** done 2026-12-22 (lead), residuals: F305 (take `unplaced` out of `check_variant_impact` once compiler S242 is in our lock) · **Owner:** lead · **Opened** 2026-12-22, from the registry 0.39 ledger (V19, V50, §10.2):
`cli_map._NOT_YET` says "a gap rather than a decision" for all three, and no roadmap item held them. Before building,
read `docs/just-dna-format-pending-fixes.md`'s `alphagenome check` paragraph (it states a reason, no AVI lane, that
`cli_map` does not), and settle which text is current. Each a tool or a written reason, per CLAUDE.md §5. Built as three tools: `check_drug_labels`, `check_variant_impact`, `lookup_litvar_gene`; `cli_map._NOT_YET` is gone.

## RM174 — `lookup_variant` carries the enricher's rsID warning, release and history targets

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-22, from the registry 0.39 ledger (V13's local twin):
`routing.variant_fields` reads `state`, `current` and `live_asked` off the enricher's `RsidStatus` and drops
`warning` (with its code), `source_release` and `history_targets`, so a retracted-but-placed or a disagreeing
currency answer reaches the author as a bare state. Build: carry them on the local route; on the registry route they
stay null with V13 named until the registry carries them; `VARIANT_HINT_READ` and its test move with it. Built as worded; the warning's sentence was already in `findings`, so the new field is its code.

## RM173 — `enrich_facts` reports the alleles gnomAD answered with an error

**State:** done 2026-12-22 (lead), residuals: RM176 · **Owner:** lead · **Opened** 2026-12-22, from the registry 0.39 ledger (V4's local twin):
`enrich_facts` keeps `covered` and `missing` from `FrequencyResult` and drops `unanswered` ("never in `missing`",
upstream) and `uncovered`, so an allele whose lookup errored is in no list. Build: both, per pass, with a "re-run"
reading for `unanswered`; a test with a result carrying each. Built wider than worded: the gene twin `unconsulted` is carried too, and `refresh_sidecar` restores its capture on either, where it had read such a subject as withdrawn.

## RM166 — account for the registry's integration notes: a ledger for just-dna-registry 0.39

**State:** done 2026-12-22 (lead), residuals: RM173, RM174, RM175 (the ledger's owed rows) · **Owner:** lead · **Opened** 2026-12-21, writing the lead's receiver duty (kit D366, from agents-kit/builder): just-dna-registry publishes `docs/INTEGRATION_0_39.md` at `v0.39.0`, and this repository installs registry 0.39.0 with no ledger for it. Build: `docs/adoption/REGISTRY_0_39.md` (or the D4 ledger shape extended to name its upstream), `scripts/integration_ledger.py` taught to read the registry's doc at its tag, then the rows built as for the format's minors.

## RM170 — an offline `registry_check` does not call an unreadable lane a live-Ensembl outage

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-22, from the registry 0.39 ledger (V1, the registry's
verified gap, whose cause is upstream's): the installed enricher (0.12.0, `enrich/orchestration.py`
`snapshot_unreachable`) folds an offline rsID left over from an unreadable Ensembl core or a ClinVar-only batch into
`unreachable_rsids`. `dryrun.py`'s reading of that list says "live Ensembl did not answer ... Re-run", which sends an
offline author to re-run forever when the remedy is the lane (`verify_caches`, `provision_caches`). Build: branch the
sentence on whether the run was offline, naming the lane remedy offline; a test with an offline report.
Built as such, on `EnrichmentReport.offline`; the reading is the registry's `/check` report (`registry_check`), not a
local dry run, as the first ledger draft said.

## RM171 — `remote_derive` says what the frequencies pass charges for a bound score

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-22, from the registry 0.39 ledger (§5,
third bullet): `POST .../derived?passes=frequencies` charges each model term against the caller's gnomAD allowance
before anything runs (one lookup for a placed term, up to three for an unplaced one) and refuses a large score for
budget with nothing spent. `remote_derive`'s description says only "charged per upstream". Build: the line, beside
the corpus-cost rule (`test_the_corpus_sized_tools_say_what_they_cost`).

## RM172 — `registry_search` names the listing groups

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-22, from the registry 0.39 ledger
(`docs/adoption/REGISTRY_0_39.md`, the `groups` row): `registry_search` takes `group` and its description names only
`test`; `GET /modules/groups` (`RegistryClient.groups`) lists `all`, `featured`, `curated` and the rest with a
description each, and no tool reaches it. Build: the groups the instance defines, read from it, in what
`registry_search` answers when a `group` is unknown or asked for, never a hand-kept list.

## RM168 — the supplementary readers resolve their path like every other tool

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-21, seen building F295.

`read_supplementary` and `describe_supplementary` take `Path(path)` as given, never `_shared.resolve_dir`, so
`JMC_WORKSPACE` does not contain what they read (reads only; their writes already go to the resolved
`supplementary_cache_dir`). CLAUDE.md §2: every path resolves through `resolve_dir`. Build: resolve the path
through it (or `resolve_source`, as `draft_from_supplement` does), with a test that a path outside a set workspace
is refused.

**Shipped:** both readers resolve through `_shared.resolve_source`; a tool-level test reads a workbook inside the workspace and is refused the same workbook outside it, for each tool (red on HEAD).

## RM165 — a held snapshot lane the Hub has superseded: say so, and offer the re-pull

**State:** done 2026-12-22 (lead), residuals: the plan row's Hub comparison, owed upstream (handed to the liaison) · **Owner:** lead · **Opened** 2026-12-21, found building RM162 gap 7.

`provision_caches` reported this machine's `clinvar` lane `present` (`clinvar_2026-11-29`, built by enricher 0.9.0,
no assertion-method roles) and a `dry_run=false` leaves a held lane alone, while the Hub publishes
`clinvar_2026-12-08`, the release `draft_from_clinvar` needs to leave method-only citations out (RM495). Upstream's
`cache pull` re-pulls a pulled lane holding another release (RM420); our surface neither names the gap in the plan
nor offers that pull, so the route is a host CLI step (`module-draft` says so). Build: the plan's lane row says when
the Hub's release differs from a pulled lane's, and `provision_caches(dry_run=false, lanes=[...])` re-pulls it
through upstream's route, never a lane built on this machine.

**Shipped:** the re-pull already worked: `provision_caches(dry_run=false, lanes=["clinvar"])` hands a held lane to
upstream's `prepare_lane`, which follows the Hub's release for a lane it pulled (RM420, enricher 0.12.0). Measured on
a copy of this machine's lane, then on the lane itself: `clinvar_2026-11-29` re-pulled to `clinvar_2026-12-08`, the
original kept in `data/interim/rm165_cache/`. What was wrong was ours to say: the docstring said a held lane is left
alone, `module-draft` sent the re-pull to the host CLI, and `verify_caches` read upstream's "The hub publishes another
release than the one on disk" as an unrecorded lane. All three now name the re-pull; a test pins the named route and
upstream's line verbatim. The plan row's own comparison is not built: every reader of the Hub's label is private
upstream (`_FollowHub`, `_published_release_label`), and the reason is prose, not a constant.

## RM169 — the supplement drafter's build hint, applied: what was written, and what a re-run does

**State:** done 2026-12-22 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-22, a review of F302's fix (0.48.48).

F302's hint was run live only with `dry_run=true`. Applied, `next_step` is the hint alone: it does not say the stubs
were written, and it advises a re-run over a `model_terms.csv` that holds them. Build: measure an applied bound run
then an `ignore_columns` re-run on a scratch spec (replaced, duplicated or refused; which coordinates the stubs
carry), make the applied `next_step` say what was written and what the re-run does; pin the hint to the tool with a
tool-level test in both modes. Also: the packed-cell reader checks `lower <= estimate <= upper` (else unread, as
upstream's RM626 will), and `SYMPTOMS.md` / the `model_terms` dossier carry the build reading, not only
`SUPPLEMENTARY.md`.

**Shipped:** applied `next_step` names what was written and that the old rows go first; tool-level test both modes; the interval order check; SYMPTOMS and the dossier. No tool removes a model's rows when it is the file's only model (`prune_rows` refuses a trim that keeps nothing); the agent edits the file and logs it, as for any hand edit.

## RM167 — from a saved sheet to rows a drafter writes: packed estimates and long tables

**State:** done 2026-12-21 (lead), residuals: none · **Owner:** lead · **Opened** 2026-12-21, found running F295's fix on a real paper.

Bell 2021's Supplementary Data 2 (PMID 33536631), saved by `read_supplementary(save_from_row=8)`, reaches
`draft_from_supplement` whole (86 rows read) and writes nothing: 84 rows are `invalid coefficient`, because each
effect cell packs the estimate with its interval (`-0.12 (-0.14, -0.097)`), and the table is long (one row per
trait per variant, a `Phenotype` column), so a score for one trait also needs its rows selected or every repeat
is a `repeated locus`. Both are mechanical once the author names the column and the value: build the save step's
options for them (the leading estimate of a named column written to a column of its own, the interval kept
beside it; rows kept where a named column equals a value), each reported in the answer. Which column and which
trait stay the author's. Then offer upstream whether its reader should take a packed estimate itself.

**Shipped:** `read_supplementary`'s `save_estimate_column` and `save_keep_column` / `save_keep_values` (CHANGELOG, Unreleased). Live on Bell 2021, Ferritin, column `#4`: 0 terms before, 40 of 42 rows after. The rationale for doing it here: both are mechanical once the author names the column and the value, and upstream's reader refuses a packed cell correctly (a number read out of free text would be a guess); whether it should take one itself is offered through the liaison.

## RM163 — account for the 0.8 integration doc: build what its ledger owes

**State:** done 2026-12-21 (be94871), residuals: none · was unattended (D4; the person, 2026-12-21: "retro-check previous ones downto 0.8, backlog and build all the
missing parts") · **Owner:** lead

The list is the `owed:` rows of [`docs/adoption/INTEGRATION_0_8.md`](adoption/INTEGRATION_0_8.md) (upstream's doc
read at `v0.8.10`), not a copy here. Each row is one of: a surface upstream added that we do not wrap (the default is to
wrap it, §5, or write the reason not to in `just-dna-format-pending-fixes.md`), a skill or dossier line upstream's
release made stale, or an upstream message `SYMPTOMS.md` does not decode. Verify each against the installed package
before building (the finder's "checked" marks are its own reading), teach the current state only (§10,
`to_current_state`), and turn each row `carried` with its commit. Done when `scripts/integration_ledger.py 0.8`
exits 0.

## RM160 — account for the 0.10 integration doc: build what its ledger owes

**State:** done 2026-12-21 (f2208d0, ledger in f2c10c4), residuals: none · was unattended (D4; the person, 2026-12-21: "retro-check previous ones downto 0.8, backlog and build all the
missing parts") · **Owner:** lead

The list is the `owed:` rows of [`docs/adoption/INTEGRATION_0_10.md`](adoption/INTEGRATION_0_10.md) (upstream's doc
read at `v0.10.0`), not a copy here. Each row is one of: a surface upstream added that we do not wrap (the default is to
wrap it, §5, or write the reason not to in `just-dna-format-pending-fixes.md`), a skill or dossier line upstream's
release made stale, or an upstream message `SYMPTOMS.md` does not decode. Verify each against the installed package
before building (the finder's "checked" marks are its own reading), teach the current state only (§10,
`to_current_state`), and turn each row `carried` with its commit. Done when `scripts/integration_ledger.py 0.10`
exits 0.

## RM161 — account for the 0.11 integration doc: build what its ledger owes

**State:** done in 2f21773, residuals: none · was unattended (D4; the person, 2026-12-21: "retro-check previous ones downto 0.8, backlog and build all the
missing parts") · **Owner:** lead

The list is the `owed:` rows of [`docs/adoption/INTEGRATION_0_11.md`](adoption/INTEGRATION_0_11.md) (upstream's doc
read at `v0.11.0`), not a copy here. Each row is one of: a surface upstream added that we do not wrap (the default is to
wrap it, §5, or write the reason not to in `just-dna-format-pending-fixes.md`), a skill or dossier line upstream's
release made stale, or an upstream message `SYMPTOMS.md` does not decode. Verify each against the installed package
before building (the finder's "checked" marks are its own reading), teach the current state only (§10,
`to_current_state`), and turn each row `carried` with its commit. Done when `scripts/integration_ledger.py 0.11`
exits 0.

## RM162 — account for the 0.12 integration doc: build what its ledger owes

**State:** done in 2d51c75 (merged 2026-12-21; the gap commits are named in the ledger's rows), residuals: RM165, RM166 · was unattended (D4; the person, 2026-12-21: "retro-check previous ones downto 0.8, backlog and build all the
missing parts") · **Owner:** lead

The list is the `owed:` rows of [`docs/adoption/INTEGRATION_0_12.md`](adoption/INTEGRATION_0_12.md) (upstream's doc
read at `v0.12.1`), not a copy here. Each row is one of: a surface upstream added that we do not wrap (the default is to
wrap it, §5, or write the reason not to in `just-dna-format-pending-fixes.md`), a skill or dossier line upstream's
release made stale, or an upstream message `SYMPTOMS.md` does not decode. Verify each against the installed package
before building (the finder's "checked" marks are its own reading), teach the current state only (§10,
`to_current_state`), and turn each row `carried` with its commit. Done when `scripts/integration_ledger.py 0.12`
exits 0. Already known beside the finder's list: `pgs.md` never names `weight_coverage_floor` (0.12's replacement for `match_rate_floor`, a share of the model's weight); and `scaffold_module(kinds=["model_terms.csv"])` does not bring `meta.csv` although every model needs an outcome row there (upstream's `scaffold.companions_for`: a note for the liaison, not ours to build).

## RM156 — route variants_in_region through the registry's lane_range

**Ended:** 2026-12-21, done in v0.48.46, residuals: none. Run live on the polygon (a whole window of 96 rows and a cut page of 49, rows and `next_step` equal to the local lane). Was: until the polygon serves registry 0.39: built on build/adopt-0.12 (2026-12-21), the page cut measured
against a stub built as 0.39's `range_rows` builds its answer; then call one window and one cut page with
`JMC_SNAPSHOT_ROUTE=registry` against the polygon and compare with the local lane · **Owner:** lead

RM148's `variants_in_region` reads only this machine's `ensembl` lane: when the route sends the call
to the registry (no lane here, or `JMC_SNAPSHOT_ROUTE=registry`) it refuses. Registry client 0.39.0
(tagged 8de71f4, not on PyPI as of 2026-12-21) adds `RegistryClient.lane_range` (registry S37, our
F177), the range route that refusal names. Once 0.39 is in our lockfile: route the tool through it as
`lookup_variant` routes (`route_for`, `missed_at_registry`, `RouteInfo.answered_by`), keep the reply's
shape (the 1000-row cap, whole-position pages and `next_step`), check that the registry's page cut
matches the local one, and say the registry's spend in the docstring. Offline still answers locally or
refuses. The liaison's full read of 0.39 is in docs/UPSTREAM_REGISTRY.md at f2d963d.

## RM155 — DONE 2026-12-20 (unreleased) — name the haplotype sites that carry no reference base, and what they make unplaceable

**State:** done on main 2026-12-20, unreleased, residuals: the upstream half (with the liaison) · **Owner:** just-module-creator/lead · **Opened** 2026-12-20, from issue [#9](https://github.com/dna-seq/just-module-creator/issues/9)

A haplotype carries `ref` at any site of its gene that it does not list (format's rule, TABLES.md § haplotypes.csv,
their S118). A site whose `ref` is empty therefore makes every haplotype that does not list it unplaceable, and
every diplotype naming one of those is unreachable. Reproduced on 0.11 (`data/interim/issue9/`): in a CPIC-drafted
CYP2C9 copy, 12 of 88 sites have a null `ref` and 1 of 2,850 distinct pairs is reachable. `enrich_module` says
`unresolved: []`, the strict compile is green, and `registry_check(offline=true)` says `valid`. Ten of the twelve are
`resolution.csv` rows written `status=resolved` with empty `ref`/`alts`: four coordinate-only sites and six live
rsIDs the lanes price nothing for. The other two are indels authored at a start the resolution table spells
differently, which go null at the compiler's join.

Ours, by the sidecar rule (the empty `ref` is already in `resolution.csv`): `audit_module` gets a signal,
`haplotype_sites_without_ref`, offline. It names each site per gene, the defined haplotypes that do not list it,
and the distinct diplotype pairs naming one of them. `decide` when any site is found; `not_computed` with a reason
when there is no `haplotypes.csv` or no `resolution.csv`. It reads the sidecar, so the two compiler-join cases are
out of its scope and it says so. Step 4 of the plan goes with it: `positional_rows_placed` says that "placed"
means a coordinate, not a reference base.

Upstream's half (an enricher count of rows left without `ref`, after S127; a compile warning and a
reachable-diplotype stat under their own S118 rule) is with the liaison, handed 2026-12-20.

## RM154 — DONE 2026-12-19 (unreleased) — `registry_check` drops what the always-run tier says about placement and alleles

**State:** unattended (decided by the lead 2026-12-15, found building RM152) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

RM152 projected the five optional passes. The tier that always runs also returns fields our result never reads:
`allele_mismatches` (the source has the rsID, at alleles the genotype cannot sit on, with `strand_flip`),
`unanchored_rsids`, `non_nucleotide_rsids`, `reference_rejected_loci`, `placement` (`contested`, `withheld`,
`not_asked`), `spelling.findings`, `par_twins_dropped`, `vrs` and `sources`; from the validation half,
`format_advisory`. Under strict an author reads "N position(s) did not resolve" and not which remedy applies, though
the registry said: re-run, check the strand, or author the coordinate.

**Build:** each into `blocking`, `non_blocking` or `unchecked` by what the registry does with it, the reason beside the
unresolved count it explains, through upstream's typed models as `dryrun.py` does. Say which fields stay out and why.

**Done when** a report carrying each field yields its line, a test compares `EnrichmentReport.model_fields` with the
fields read plus a named list of those left out, and an unresolved position names its cause where the registry gave one.

**Done:** `dryrun.read_always_run`, typed on upstream's models, replaces the `getattr` block in `_preflight`. It adds no blocking line: upstream's `_would_publish` blocks on reference mismatches, withdrawn rsIDs and, under strict, any unresolved key, so the five answered causes (`allele_mismatch_other_strand`, `allele_mismatch`, `placement_withheld`, `non_nucleotide`, `reference_rejected`) ride with the unresolved line, each with the remedy upstream's `unresolved_hint` prints on the publish path; `unanchored` joins `unreachable` in `unchecked` and `rerun_rather_than_fix`. New `PublishPreflight.unresolved_causes` (cause -> rsIDs). No remainder is computed: `unresolved` holds variant keys and the causes rsIDs. `next_step` separates transient-only from mixed refusals. `placement.not_checked == "nothing_to_check"` is upstream's honest non-answer and lists nothing. Left out, each with its reason in `dryrun.py`: `mode`, `offline`, `sources`, `placement.compared`, `placement.notes`, `spelling.respelled`. Tests: the four models partitioned into read and left out, each field read yields a line alone, the recorded clean report lists no shortfall, the strand and transient cases. Proven on built reports and the recorded polygon answer, never on a live strict refusal.

## RM151 — DONE 2026-12-19 (unreleased) — an rsID's ClinGen allele ids, through upstream's LitVar client

**State:** unattended (decided by the lead 2026-12-15, F86's residual) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

F86's corroborated half shipped in 0.48.38: `lookup_allele_identity` returns the rsID the registry links to an
allele, so a name reaches an rsID. The other direction does not exist on our surface: given an rsID, which CAIDs
(one per ALT; BRAF `rs113488022` carries three) does it stand for. Upstream's `just_dna_enricher.litvar.LitvarClient`
does it (`node(id)`'s raw `clingen_ids`, plural; the parsed `LitvarNode` reads only the singular and returns `None`),
and nothing of ours calls it. Parity is the default (§5), and no reason to abstain has been written.

**Decided:** wrap the client, not the coverage pass (`check_literature_coverage` already wraps that), as a field on
an existing lookup rather than a new tool where one fits, through a `ServiceGate` in `net.build_services`. The
position node's `data_clinical_significance` is never surfaced as an allele's verdict (F86: position-level only,
and `clin_sig` is checked against ClinVar). Rejected: leaving it unwrapped with no reason.

**Done when** an rsID returns its CAIDs with the source named, a multi-allelic rsID returns each, an rsID LitVar does
not index returns an empty list distinct from "not asked" (`None`), and a test runs on a recorded LitVar answer.

**Done:** a field on `lookup_variant`, `allele_ids=true` → `clingen_alleles` (`alleles.litvar_allele_ids`), with
`source: "litvar"` and `route` left to the locus. Upstream's `LitvarClient` is built per call
(`NetworkServices.litvar()`: it caches every node for its lifetime) on a held connection with our User-Agent and a
gate at NCBI's keyless interval, read through public `EutilsSettings(api_key="")`; shared with E-utilities when that
is keyless too (`net.litvar_gate`). The ids come sorted, with `state` `listed`, `indexed_without_ids`, `not_indexed` or
`unchecked` (`offline`, `no_rsid`, `index_unreachable`, `index_retired`). Carries a refusal: `_matching_caids` takes a
recorded CAID found in this same list as the match without the registry, so a copied one would agree with itself.
`tests/test_allele_ids.py` replays upstream's recording (`assets/litvar_rsid_nodes/`, from tag v0.11.0) by exact URL;
the three tool-level tests fail against the previous `research.py`. Tried live 2026-12-19 through `build_services`:
BRAF rs113488022 lists CA123643, CA16602736, CA281998; the four recorded rsIDs answer as recorded.

---

## RM153 — DONE 2026-12-19 (unreleased) — stopping `enrich_expression_effects` stops the query

**State:** unattended (F259, point 4) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

A stopped task leaves its Atlas query running and its memory growing (5.3 to 8.9 GB in about 95 s, ended by SIGKILL).
The liaison found a way through the public client (zulip 650487384): `atlas_client.connect(key, gate=...)` waits on
the gate before every page, and an exception from its `wait()` leaves `score_interval` at once. Shown on a stub,
not on the live Atlas; whether upstream supports that use is asked in compiler S210. **Read S210's answer first.**

**Done when** a cancelled task stops at the next page, in both the interval and the rows form, with a test that fails
without the gate, and the tool's description drops its sentence saying a stop does not stop the query.

**Done:** compiler S210 answered "lean on it": the gate is waited on before every attempt, and what it raises is neither retried nor translated. `net.StoppableGate` refuses the next request once its `stop` is set, `net.new_atlas_client` builds upstream's client on it, and `passes._until_stopped` runs the pass on an abandoned worker thread and sets `stop` when the task is cancelled. Both forms inject that client (the rows form one client for every window). `test_a_cancelled_expression_pass_stops_at_the_next_page` runs upstream's `AtlasClient` over an endless stub of the list RPC: at most one page after the stop, nothing written; against the previous `passes.py` both forms ran all 400 pages. Not measured against the live Atlas.

---

## RM149 — DONE 2026-12-19 (unreleased) — write a located `provenance_quote` through a tool that checks and logs it

**State:** unattended (decided by the lead 2026-12-15, from F45; no fork: the shape is F45's own) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

The central authoring act on `studies.csv`, putting a located passage into `provenance_quote`, happens by hand:
no tool writes it, so nothing verifies it before it lands and the log entry `CLAUDE.md` §2 requires is typed, not
recorded (F45, measured on 69 cells). `record_override` logs a hand edit after the fact and `prune_rows` executes a
keep-list; neither checks a quote.

**Build:** one tool per decided move, not a cell writer: `write_provenance_quote(spec_dir, pmid, key, quote | null,
curator, reason)`. It fetches the article through the `fetch_fulltext` path, refuses a passage not verbatim in the
retrieved text (whitespace-normalised) or equal to the article's title, writes the cell and `curator` on the matching
row only, and appends its line to `logs/authoring.log` the way `record_override` does (no path, no transcript). A
null quote clears the cell, logged with its reason. Its description says the network cost (one fulltext read per
call) and that once it writes, `quotes_found` on that row is a citation-pairing check, not evidence (§2).

**Not built:** a general `write_cell`, which would put the same tooling behind `weight`, `clin_sig` and `conclusion`.

**Done when** a test writes a real passage into a copy of a reference example's `studies.csv` against a stubbed
fulltext, the title and a paraphrase are refused, the log line names the row, and `find-evidence` points at the tool
instead of a hand edit. F45 then moves to `previous_issues.md`.

**Shipped (2026-12-19, lead):** `write_provenance_quote` in `tools/provenance.py`, with the row matching, refusals and rewrite in `quotes.py`. The verbatim test is upstream's `quote_matches`, the one `quotes_found` runs; the title comes from `lookup_citation` and a piece of it is refused too, as is a title that could not be read. Beyond the spec: several rows for one variant and PMID (strata) are refused unless `all_matching=true`, a second `curator` joins the first rather than replacing it, and `studies.csv` is captured and verified before the rewrite. Tests: `tests/test_write_quote.py`, on HFE's `studies.csv` and the abstract of PMID 27518069. F45 moved to `previous_issues.md`.

---

## RM152 — DONE 2026-12-15 (unreleased) — `registry_check` says when the quotes repeat, and what every optional pass found

**Ended:** done in the commit that moved this section, residuals: RM154.

**The premise was wrong, and the item grew by it.** It was decided on a probe that read our result as the registry's:
"a pre-flight that silent". Asked raw, the polygon had named all three title-quoted papers; our projection read the
`identifiers` block of five and dropped the other four, so `literature`, `frequencies`, `acmg` and `pgx` each cost
egress and reported nothing. All five are projected now (`dryrun.py`), with a status each in `passes`. The finding
first decided is built too, from the local `studies.csv`, through the rule `validate_module` already had
(`authored_checks.repeated_quotes`; `audit_module` computes nothing about quotes), on `registry_validate` as well.

**Why it hid:** the tests fed the projection a hand-shaped `_Enrichment` carrying only the fields it read. They now
build upstream's `EnrichmentReport`, and a test compares its optional blocks with the passes projected.

### As it stood on the roadmap

**State:** unattended (decided by the lead 2026-12-15, on the tester's F44 probe) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

The tester ran `registry_check(literature=true)` on 0.48.38 over 69 rows whose quotes were article titles, 65 of them
on one title (50f1714): verdict true, with `blocking`, `non_blocking` and `unchecked` all empty. A pre-flight that
silent reads as quotes that were checked.

**Decided:** a `non_blocking` finding of ours, computed from the local `studies.csv` with no request, naming how many
rows share one quote. Never `blocking`: one passage can ground several rows. The same result should also say whether
the literature pass ran, which the probe could not tell. Look first at what `audit_module` already computes about
quotes, and share it rather than write a second rule.

**Done when** the probe's spec shape yields the finding, a spec with distinct quotes yields none, and the result
states whether the literature pass ran.

## RM150 — DONE 2026-12-15 (unreleased) — `compare_to_published` reads fact signatures from a scratch compile

**Ended:** done in the commit that moved this section, residuals: none.

This side's fact signatures come from one compile into a scratch folder (the workspace's, else the user
cache), read off its manifest the way the published ones are; `signature_source` says `compiled`, `replayed`
or `unavailable`. F261 went with it: an absent sidecar is no longer called removed, and a check record held
by one side only is no longer called different.

**One thing changed in building.** The item said to compile in the published manifest's mode. It compiles
best-effort always: `strict` only adds refusals, and on six specs (hfe, sirt6 run a, shox_par,
fto_bmi_atlas, longevity_2026, mt3243) no fact signature differed between the modes, so strict would have sent
every spec not yet enriched here to the replay. **Measured before building:** over 60 spec directories of
`assets/` and `data/interim`, 43 compiled in 0.06 to 10.8 s and the replay agreed with the compile on every
signature; 17 were refused, which is what the replay is kept for.

### As it stood on the roadmap

**State:** unattended (decided by the lead 2026-12-15, on format S201's answer) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

Since 0.48.35 (F230) `compare_to_published` replays the compile's view of each derived table with upstream's public
pieces (`apply_overrides`, `split_cited_literature`, each `*_FACT_FIELDS` signature), and answers `unknown` where it
cannot reach: `literature.csv` rows cited from a table other than `studies.csv`, and an overlay step a later compiler
changes. Our replay agrees with the compile because it reads the same functions, not because anything holds it to
the same arguments. S201 asked for a public `fact_signatures(spec_dir)`; upstream answered with the producer's own
path instead: compile into a scratch folder and read `manifest.json` (1.2 s on HFE, every signature a publish
carries, including the cross-table citations).

**Decided:** compile first, into a resolved cache path (never the spec directory), in the mode the published manifest
records (`--strict` for `resolution_mode: strict`), with `compile_module`'s `resolve_with_ensembl=True` pin. A spec
that does not compile, the common state mid-revision when an author compares, falls back to the replay, and the
result says so: the compile's refusal verbatim and each signature marked as replayed, never silent (§2: refuse, or
name the substitute). Rejected: compile only (a half-edited spec would lose the whole comparison) and replay only (the
drift S201 was about, and both `unknown`s stay).

**Done when** the literature case that answers `unknown` today gets a signature from the compile, a refusing spec
returns the replay with the refusal named, a test compares the compile's and the replay's signatures on a reference
example (two independent producers), and the docstring says what a call costs (one compile).

---

## RM31 — SHIPPED 0.48.14, 2026-11-18 — the provenance ledger

A host hook (Claude Code and Codex) records a session's searches, fetched articles by hash and table edits into `logs/trace/`; `trace_module` joins every row back to it (traced, contradicted, not_traceable) and reads stated decisions as anchored, declared or recalled; `record_decision` states what no edit shows; `module-check` carries the brief for an independent reviewer. Tried by hand first (`docs/DESIGN-traceability.md` §10), measured (§11), built in three parts, each probed by the tester; F161, F162 and F163 fixed before release. **Still open, as new items when taken up:** an author's decisions captured from the question tool (decision 4's approved paraphrase), and a live Codex run. The section as it stood follows.

### As it stood on the roadmap


**State:** waits until 2026-11-18: built and merged to main (`6d0aeee`): the hook, `trace_module`, `record_decision` and the reviewer brief; ships in 0.48.14, then moves to `ROADMAP_HISTORY.md`. Not yet: author decisions captured from the question tool (decision 4's approved paraphrase), and Codex measured live · **Owner:** just-module-creator/lead

**Severity:** medium · **Status:** open, designed 2026-10-05, nothing built · **Owner:** unassigned ·
**Opened** 2026-10-05 · **Upstream:** format-tree `S125` (`F116`) for the transport · **Rationale
and decisions in prose:** [DESIGN-traceability.md](DESIGN-traceability.md)

**The gap.** A finished module says which paper a row cites (`studies.csv.pmid`), the passage
(`provenance_quote`) and who located it (`curator`). It does not say how the paper was found, what
else was read and rejected, or why. The Agno chain answered that by dumping every step. Under a plugin
the host owns the loop, other servers (biomcp, WebFetch) are invisible to us, and a person edits CSVs
between sessions, so a transcript is neither available nor wanted: it is unstructured, it carries
prompts and paths (RM25 measured one), and nobody can query it.

**The decision behind the design, in the owner's words:** *"It remains unstructured & unqueryable
until somebody makes it, it's not a theoretical limitation, rather a format constraint/layer
problem."* Upstream's S82 / RM147 answer — an uncited `literature.csv` row, and no `logs/` writer — is
right for their layer and lossy for ours: it records *read, no row* and drops the reasoning between.
**That row is also a derived table** (`hints.DERIVED_TABLE_MODELS`; `LiteratureRow` is not an
`AuthoredModel` and has no column for a reason, a reader or a date). Recording that reasoning used to
cost a curator a hand-written lab journal; for an agent it costs nothing.

**The shape.**

1. **Ledger.** Per-session, append-only JSON Lines under `logs/trace/`, so it travels with the module
   and two sessions never write one file. Every line carries `"v"`. Paths are spec-relative only.
   **Files are named `*.log`** until `S125` is answered: the compile sweeps `*.log` and nothing else,
   and a `.jsonl` there compiles green and is dropped without a warning (measured, `F116`).
2. **Witness, by host hook, always on with a notice.** A `PostToolUse` hook in both manifests records
   an allowlist of tool kinds — our research tools, biomcp, WebFetch, Write/Edit on spec-directory
   files, and `AskUserQuestion` — as metadata: queries, IDs returned, fetched-text hash and length,
   row keys an edit touched, a question and its answer. Never fetched text, never dialogue. Calls are
   buffered outside the spec directory until the session binds to a module (a write into a spec
   directory, or one of our tools called with `spec_dir`), then flushed. **Post-processing decides what
   to drop as sensitive** before anything reaches `logs/`; `review_logs` reads `logs/trace/` too.
3. **Decisions through tools, not through skill reminders** — *"journaling in skills should be
   minimized and substituted by tooling where possible. llms forget stuff alright."* The author's
   answers come from the hook on `AskUserQuestion` and from the arguments of tools that already take a
   decision (`prune_rows`, `record_override`, the `audit_module` decisions). A paper read and not used
   goes through one tool that records the paper, the verdict and the reason **in the ledger only**.
   It writes no `literature.csv` row: that table is derived, and whether a ledger entry deserves a
   typed home upstream is upstream's call once the ledger exists. **Author decisions are paraphrased, in
   English**, as *"Author decided to …"*, and written only after approval, which is a gate inside a
   tool the agent already runs (`close_module`, or a `review_trace`), not a step a skill asks for.
4. **Retrace.** A join at audit time classifies every authored row: *traced* (a full chain exists),
   *contradicted* (PMID never returned by any search, quote not in the fetched text, quote equals the
   title), or *not_computed* with `why_not` (no receipt: a handed PDF, a human, a pre-ledger row).
   Every edge is labelled witnessed, computed or declared. **It never produces a pass.** A
   `trace_row(spec_dir, table, key)` reads one chain back.
5. **Critic.** A reviewer subagent on a fresh context — never the agent that wrote the rows — reads the
   module and the ledger and reports what the join cannot judge: reasoning that does not support its
   row, and rows from thin air (no receipt, no declared decision). Its output is a decision list. *Thin
   air* is a flag for the author, not a verdict.

**Why a narrated reason is not evidence.** Tool I/O is witnessed; an agent's stated *why* is
self-report and may be invented after the fact. Both are kept and labelled; only the first ever feeds
a classification.

**Cost, estimated.** Hooks plus ledger writer about a day; join plus `trace_row` about a day; the critic
and the decision tool about a day.

**Closes when** a real module authored end to end under the hook retraces every row it can, the
critic flags the rows it cannot, and `S125` has an answer we have acted on.

---

## RM28 — SHIPPED 0.48.13, 2026-11-17 — `search_trait_terms`

OLS4 search, current and obsolete kept apart, each obsolete hit with the successor upstream's `lookup_trait` reads; imported copies dropped (F156), a misspelt ontology refused and `limit` capped (F157). Live: "longevity" lists `EFO_0007796` beside the obsolete `EFO_0004300` → `OBA_VT0005372`. The tester verified both fixes. The section as it stood follows.

### As it stood on the roadmap


**State:** waits until 2026-11-17: ships in that release as `search_trait_terms` (built 2026-11-16, F156/F157 fixed; desk #203 withdrawn as no fork), then moves to `ROADMAP_HISTORY.md` · **Owner:** just-module-creator/lead

**Opened 2026-08-31** from `F79`, the one finding of the `a2` benchmark run that is a missing
capability rather than a defect. Deferred deliberately, with the reason written down rather than the
work started at the end of a long session.

**What happened.** An agent needed `trait_efo_id` for a longevity module. `lookup_identifier` verifies
a CURIE you name, and its own docstring says writing one from memory is the failure it exists to
prevent — while memory is the only place a candidate can come from. Four guesses:
`EFO_0007796` = "parental longevity" (**wrong trait, and it would have verified as `current`, which is
the dangerous half**), `EFO_0007797` = "language measurement", `HP_0025153` = "Transient". The one
that worked was the *obsolete* `EFO_0004300`, because its record names its successor —
`OBA_VT0005372`, "life span determination trait", which is what the module carries.

**So the verifier turns a wrong guess into a confident wrong answer**, which is worse than no tool:
`lookup_identifier` answered `current` for a CURIE naming a different trait, and nothing in that
answer could have said so. A search would have shown the candidates side by side with their labels.

**What it needs, and why it is not tonight's work.** A networked tool against OLS4 (which
`check_identifiers` already reaches), ranked results carrying label, ontology and obsoletion status,
a `toolbox.GROUPS` entry, a docstring saying what it costs, and tests. It is a new name on the tool
surface, so a minor, and it is `§11`'s "ours to build" case rather than anything to file upstream —
the ontologies are public and nobody else's schema is involved.

**One design note to carry forward, from the case above:** obsoletion is not a failure state here. The
obsolete record was the only one that led anywhere, so a search that hides obsolete terms would have
hidden the answer. Report the status; never filter on it.

---

## RM18 — DONE 2026-11-16 — a handout for the owner of the four published modules

**Drafted, not sent.** `docs/HANDOUT-antonkulaga-modules.md` asks one question, on two big-five rows whose trait and p-values differ from the cited paper's Table 1. Re-reading the published versions row by row showed they never carried the other four August findings; those were measured on another copy. Desk #205 was withdrawn as no fork under the 2026-11-16 base rule. Whether and how the handout reaches its reader stays the person's. The section as it stood follows.

### As it stood on the roadmap


**State:** done: handout drafted 2026-11-16 (`docs/HANDOUT-antonkulaga-modules.md`); sending it, or not, is the person's · **Owner:** the person

> **Re-checked 2026-11-16 against the published versions, row by row; corrected the same night.** The
> published modules never carried items 2-4 or the title-as-quote: `aggression_anger_snps@1.0.0` (2026-08-14)
> already has 28 study rows, no PMID 20585324, a real `population` and `authorship`; big-five's 1.0.0 already
> has 330 SNPs and dropped rs3742021 by its README. So the August measurement (69 and 859 rows) was of some other
> copy than the catalog's, and which is not recorded. Item 1 holds on the published big-five for two rows
> (rs4245154, rs527528): their p-values (9e-09, 4e-11) differ from the paper's sociability-score Table 1
> (7.17e-09, 4.02e-10), so whether `GCST012111` is the worry item alone decides it. The handout asks only that.
> The desk #205 update of 2026-11-14 ("every finding still applies") was not checked against rows and was wrong;
> so was this note's first version, which read the difference as a later fix.

**Severity:** medium · **Status:** open · **Owner:** **the repo owner, not an agent** · **Opened** 2026-08-20

> **Decided 2026-08-20, and it settles the output form.** *"It's not our item. Its output form is a
> handout with proposed solutions: reread articles to iron out discrepancy, get fulltexts, and so on.
> Each item has a more-or-less clear path."* So nothing below is work this repo schedules — the
> deliverable is **prose for Anton**, one item per row-set, each with its route attached. Three
> consequences, and none is optional:
>
> 1. **The skills get patched so nobody steps on the same landmine.** That is the half that *is* ours,
>    and it is where the real repair lives — `authorship` undeclared and title-as-quote both came from
>    a surface that never asked.
> 2. **Republished versions will carry `authorship`.** Whether to **yank** the old ones is Anton's
>    call and nobody else's; a published version is immutable and yank does not touch that.
> 3. **Expose yank in the toolset** — *"if an agent publishes and spots a grave error"*. Tracked as
>    `RM21` below; the client already has `yank`/`unyank` and we wrap neither.
>
> **The quote column, decided:** empty it, keep only the real quotes. The honest reading of a 2–3%
> yield — a sparse column that means something beats a full one that witnesses nothing. The visible
> cost is real and is accepted: coverage drops from apparently-complete to nearly empty.
>
> **`population`, decided:** it is the studied cohort's ancestry. And the follow-through is a
> **finding about us**, not about the module — the enricher already fetches ancestry and nothing here
> surfaces it. Tracked as `RM22`.

Carried out of `docs/HANDOFF-antonkulaga-quotes.md` before that file was deleted. **A published version
is immutable, so none of this is a repair** — each item is a decision about what a *next* version says,
or about whether one is worth cutting at all. Nothing below was touched.

**The rows, most specific first:**

1. **Four rows of `big_five_personality_snps` cite a paper that does not support them.**
   `rs34588274`, `rs3742021`, `rs4245154` and `rs527528` cite PMID `34054130` via GWAS Catalog
   `GCST012111` for `EFO_0009589` (a neuroticism item). The article names all four rsIDs — in a table of
   hits for **sociability**. So exactly one of three is wrong: the trait label, the accession, or the
   PMID. Settling it needs the `GCST012111` record. **This is the finding that justifies the whole
   attestation reversal**: under the retired rule those four rows carried the article's title and looked
   exactly like the other 855, and only going after the actual passage surfaced it.
2. **Three rows of `aggression_anger_snps` are behind a paywall.** `rs11838918`, `rs16891867`,
   `rs7950811` cite PMID `20585324`, whose abstract names only `C1QTNF7` and no rsID. Somebody with
   journal access settles all three in ten minutes; nobody without it can.
3. **`population` holds a citation label rather than a population** in every `aggression_anger_snps`
   row — *"Nagel M et al. — GWAS Catalog GCST006941"*. Flagged and not touched: it is an authored cell
   and the fix is a judgement about what the column is for.
4. **None of the four declares `authorship`.** They are AI-authored and say so nowhere, which is the one
   failure mode a later reviewer cannot detect from the artifact. A prose-only amend cannot fix it —
   `authorship` is inside the spec — so it costs a version.
5. **Whether a quote change is a version at all**, and **whether emptying the column beats leaving a
   title in it.** Both are defensible; the second is the honest reading of a 2–3% yield, and the cost is
   that a module goes from apparently-complete coverage to visibly sparse.

**The two untouched modules, with their budget:** `cognitive_intelligence` (2045 rows, 33 PMIDs) and
`risk_impulsivity` (695 rows, 19 PMIDs). Expect the **low** end of the 2–3% yield on both, because both
are dominated by papers cited for hundreds of variants at once — the three papers grounding the most
rows in the remediated pair named none of them.

**One positive result worth keeping**, and it is stated nowhere else: on all **18** rows where both were
available, every module p-value agreed with its paper's own table to one significant figure.

**The grain decision, if a later pass redoes this:** quote per `(pmid, rsid)`, not per `(pmid, trait)`.
The second degenerates on a single-trait module — every row shares the trait, so one quote covers the
whole file and you have rebuilt the defect under a better name.

---

## Owed to `just-dna-lite` — SHIPPED 2026-09-26 — the blanks, packaged as one document

**Done before it was marked.** The dossiers' `## Blanks for just-dna-lite` sections went to -lite as one
document, `docs/CONSUMER_HANDOFF_from_just-module-creator.md` in their tree (dated 2026-09-26, led by
`licensing.csv` as decided), and later sections there carry their answers. The roadmap still listed it as
not yet packaged; the lead seat moved it here at its first unattended pass, 2026-11-05. The section as it
stood follows.

### As it stood on the roadmap

Every one of the 24 dossiers carries a `## Blanks for just-dna-lite` section naming, with `path:line`,
each read site that exists and each that does not. **That set is the hand-off** — it turns "annotation
is behind the tables" into a list of individually small asks — and it has never been packaged as one.

Lead with `licensing.csv`: it is read properly, with tests, which is what shows the gap is *"nobody
asked for the other six"* rather than *"the consumer ignores everything"*.

> **Decided 2026-08-20: one document into their `docs/`, and no intake.** `just-dna-lite` has no
> `CONSUMER_SUGGESTIONS.md` and setting up a third repo's triage process is not ours to do — the
> split inbox works in the other two because their maintainers run a loop, and nobody has agreed to
> run one here. The cost is accepted: no numbered series, so a reply has nowhere structured to land
> and follow-up happens by conversation.
>
> **Note the count before quoting it.** `CLAUDE.md` says 24 dossiers; **25** files carry a
> `## Blanks for just-dna-lite` section, `LAYOUT.md` among them. State the rule and run the grep
> rather than repeating either number.

---

## RM30 — SHIPPED 0.31.0, 2026-09-11 — the two-way client

**Shipped as described, with one deliberate residual and one thing that is not ours.** The residual
is `expression_effects.csv`: in the compiler's rosters and in none of the registry's, so a rebuild
drops it — filed as registry-tree `S22` and tracked as `F92`, and until it is answered the table has
no dossier and no refresh entry, because a table a publish drops is not one to route an author at.
The thing that is not ours is the release: `just-dna-registry` 0.25.0 is gated on format 0.7 reaching
both instances first, which is our own `S20` argued from their side. The code ships on `main` behind a
symbol probe and refuses with a sentence naming the release until then.

**What the round taught that was not in the plan.**

*A capability probe has two halves and the second one is a whole module.* The registry client half
was expected. `just_dna_enricher.caches` is a module 0.6.6 does not ship, so an unguarded import does
not fail as a missing attribute — it takes the server down on every install that has not upgraded.
That forced local lane presence to be **three-valued**: `()` means *cannot ask*, never *no lanes*, and
`auto` on that toolchain routes local with the reason stated rather than routing out on a probe that
could not run.

*The right unit for a remote form is "does it need an argument the local one lacks".* The plan said
`via=` on three drafters. `draft()` needs a `source`, and each local tool **is** a source — so
`remote_draft` is one tool, and the payoff is that four of its seven sources have no local tool here
at all. The discriminator generalises: `remote_derive` needs `namespace`/`name`, so it is a tool too.

*A description budget is a real constraint and it bites at the end.* A rule 7 for
`server.INSTRUCTIONS` was written and taken back out: the host keeps 2048 characters, the constant
sits at 2012, and 254 more pushed the *registry* rules off the tail — which is precisely what gets
dropped without an error. The measurement is now a comment above the constant so the next attempt
starts from it rather than from the same idea.

The item's own decisions and the producer's four measurements are preserved below, as filed.

## RM30 — the two-way client: thick where the snapshots are, thin where they are not

**Opened 2026-09-11**, and it is the largest single capability this plugin has been handed since
publishing. `just-dna-registry` 0.25.0 (unreleased, `format-0.7-adoption`) turns that service into a
**caching proxy**, and its changelog names this plugin as the consumer it was built for: *"it has the
enricher package — it calls these drafters as a Python API already — and what it does not reliably
have is the snapshots."* The enricher's lanes are fourteen multi-gigabyte artifacts and the Ensembl
one alone is ~14 GB, so the whole authoring half of the ecosystem has been available only to whoever
had already downloaded them.

**Nine client methods, four surfaces:**

| surface | route | client method | auth |
|---|---|---|---|
| lane presence | `GET /api/v1/caches` | `cache_status()` | anonymous |
| lookups | six `/hint/*` | `hint_variant`, `hint_variants`, `hint_citation`, `hint_gene`, `hint_trait`, `hint_old_assembly` | anonymous when `offline=true` |
| drafting | `POST /drafts?source=…` | `draft()` | bearer |
| the derived tree | `POST /modules/{ns}/{name}/derived` | `derived()` | bearer |

**Decided 2026-09-11 with the owner, four answers, so none of these is re-litigated:**

1. **Auto per-lane, with an env override.** Not a global mode: *"thick client (with some or all
   caches)"* is the real world, and a box holding 3 of 14 lanes must not have to pick one wrong
   answer for everything. A lane we hold is answered locally; a lane we lack goes to the proxy.
   `JMC_TRANSPORT=thick|thin|auto` forces it. **The cost is accepted and is the plumbing**: every
   answer names who answered it, which is § 2's *never silently fall back* at a new grain — a
   caller cannot see that the source differed.
2. **Lands on `main`, guarded by a capability probe.** Our registry floor is `>=0.18.1` with no
   ceiling, so the thin path activates by itself the day 0.25.0 reaches PyPI, and refuses with a
   named reason until then. **Never a hidden tool**: the surface must not teach a step it cannot
   run, which is the defect the tier axis cost us four times.
3. **Remote derive captures first and surfaces the collision.** `refresh_sidecar`'s rule
   generalises — copy out, read the copy back, hash it, and only then act — and a hand-curated
   `source="manual"` row the remote tree would drop is a **decision**, never a silent apply.
4. **No `target` in a proxy signature.** Measured by the producer at our asking: none of
   `routers/{drafts,hints,caches}.py` or `services/{drafting,hints,derived}.py` reads
   `is_test_instance` or `settings.mode`. These routes write nothing to a catalog, claim no
   identifier and spend no version, so a `test` draft is the same bytes as a `prod` one given the
   same snapshots. The bearer on `/drafts` is an access bound on licence-gated snapshots, not an
   instance selector.

**Four things the producer measured for us, to build in rather than retrofit.**

- **Batch, never a loop.** `POST /hint/variants` runs the offline pass over every key at zero cost
  and goes online only for misses; a single online lookup egresses *unconditionally*, because dbSNP
  merge status has no snapshot in that tree. Caps: offline 256, online 20, and `frequencies` is
  refused in a batch outright (six seconds per key will not finish inside a request).
- **`cost.charged` is on every answer including when it is empty**, and the empty map is the product:
  without it *"you are being throttled"* has two opposite histories with opposite remedies.
- **The hint models are theirs, not the enricher's**, so a translation layer is owed and is not
  optional: `rsid_status` is flattened to `rsid_state` + `rsid_current`, `checked` (absolute
  snapshot paths) becomes `cost.served_from` lane names, `ambiguous` is a `@property` upstream and a
  real field there, and `findings`/`alterations` keep their names as plain objects.
- **`applied=false` + `refusal` survives the proxy and must survive us.** Almost every fact on that
  surface is cross-examined later by a check that only works because the author wrote the value
  independently, so auto-filling turns the check into a tautology — § 2's redundancy rule, arriving
  from a new direction.

**Measured state of the world, 2026-09-11: there is no instance anywhere.** Both live boxes answer
`format: 0.6.1`; nothing is listening locally. These routes have never been exercised over a
network, only through `TestClient`. So this is built against their fixtures
(`tests/test_hint_proxy.py`, `test_draft_api.py`, `test_derived_api.py`, `test_caches_api.py`, two
of which drive a real ClinVar/Ensembl snapshot on this box) and **that is said out loud** rather
than implied. Deployment is gated on the same sequencing as our `S20`: format 0.7 on both instances
*before* 0.25.0 reaches PyPI.

---

## RM29 — SHIPPED 0.31.0, 2026-09-11 — the 0.7 authored surface reaches the dossiers

**Shipped in full.** Sixteen authored fields taught, two new dossiers (`overrides.md` and the
concordance pair as one, because the join is the point), `module-curate` gained *the third option*
which is the step `F88` said was owed, five counted claims became the calls that answer them, and
four SYMPTOMS entries. `F88` closed; `expression_effects.csv` became `F92` and registry-tree `S22`.

**The generalisable part: read the key as `first_seen`, not `since`.** `since("0.7.0")` is the helper
that *writes* the marker, so a walk looking for a `since` key returns zero fields and reads as a
clean release. Upstream hit the same trap minutes before we did, independently, which is what makes
it worth writing down rather than remembering.

**And a per-table sweep cannot find a non-CSV authored field.** `ModuleSpecConfig.authority_precedence`
is authored in `module_spec.yaml` and belongs to no dossier; walking the models found it and walking
the dossiers would not have. Any future adoption pass walks the *models*, then decides where each
field lands.

The item as filed follows.

## RM29 — the 0.7 authored surface, and the three derived tables nothing here has heard of

**Opened 2026-09-11.** Format 0.7 is bumped and uncut; our `preview-0.7` branch installs it
editable from the sibling checkout, and the suite named the gap on the first run: three failures,
all of them un-defer triggers rather than regressions.

**The measurement, not the changelog.** Walking `json_schema_extra["first_seen"]` over every model
in `just_dna_format.{spec,pgx,binning,pgs,sources,overrides,...}` returns **53** fields stamped
`0.7.0`, of which **16 are authored**:

| model | fields |
|---|---|
| `StudyRow` | `statistical_test`, `confidence`, `confidence_unit` |
| `HaplotypeRow` | `requires_callable` |
| `PharmVariantRow` | `requires_callable`, `pmid` |
| `OverrideRow` | all nine — `table`, `subject`, `member`, `field`, `operation`, `value`, `reason`, `decided_by`, `decided_at` |
| `ModuleSpecConfig` | `authority_precedence` |

**Read the key as `first_seen`, not `since`.** `since("0.7.0")` is the helper that *writes* the
marker; reading for a `since` key returns zero fields and looks like a clean release. Upstream hit
that two minutes before we did.

`authority_precedence` is the one a per-table sweep cannot find: it is authored in
`module_spec.yaml`, so it belongs to `module_spec.md` and to no dossier at all. The other 37 fields
are three new **derived** row models — `ClinSigConcordanceRow`, `ClinSigAuthorityCallRow`,
`ExpressionEffectRow` — plus `VerificationRecord.producer`.

**What the suite is already failing on, and why each is the trigger and not the bug.**

1. `test_the_overlay_is_still_a_file_a_republish_would_drop` — registry `S19` has landed:
   `overrides.csv` is in `RECOGNIZED_SPEC_FILES` **and** in `SIGNATURE_INPUTS`, so the overlay is
   safe to publish and hashes by its value cells. `F88`'s un-defer trigger, fired.
2. `test_the_produced_roster_agrees_with_the_registry_that_recognises_the_same_files` and
   `test_the_roster_covers_every_public_sidecar_or_says_why_not` — `FACT_CSVS` gained
   `clin_sig_concordance.csv` and `clin_sig_authority_calls.csv`, and `refresh.ROSTER` is the one
   roster here still paired by hand.

**`expression_effects.csv` is deliberately left out, and the reason is filed rather than assumed.**
It is in `hints.DERIVED_TABLE_MODELS` and its parquet is in `ARTIFACT_PARQUETS` (**23**, not the 22
`INTEGRATION_0_7.md` § 2.2 states — the AlphaGenome round landed after that count), and it is in
**none** of the registry's three rosters. A server-side rebuild therefore drops it, which is the
`licensing.csv`-before-0.16.2 failure exactly. Registry-tree `S22`, filed 2026-09-11. Until it is
answered the table gets no dossier and no refresh entry, because a table a publish drops is not one
to route an author at.

**Scope.** Four new dossiers (`overrides.md` authored; `clin_sig_concordance.md` and
`clin_sig_authority_calls.md` derived), edits to `studies.md`, `pharm_variants.md`, `haplotypes.md`,
`module_spec.md`, `verification.md` and `LAYOUT.md`, the two rosters in `GUIDE.md`, the roster in
`refresh.py`, and a step in `module-curate` for the overlay. **`overrides.csv` is the one that is
not merely a column list** — it is an authoring *mechanism* this plugin has code for
(`overrides.py`, `record_override`) and teaches nowhere.

---

## RM26 — an audit surface: the offline arithmetic both runs had to write by hand

**Severity:** high · **Status: CLOSED 2026-08-24 — shipped as `audit_module` in 0.20.0.**
· **Opened** 2026-08-22

Two independent unattended runs found every real defect by writing Python over the CSVs,
while five tools answered *"will this build?"* in different words. `F60` and `F61` carry the
measurements. The scope decision taken 2026-08-22 was to fix the surfaces and discovery in
that pass and roadmap this, because it is new product rather than a surface repair.

**The bar this has to clear is that every signal is computable offline from files the
plugin already reads.** That is what makes it buildable rather than a wish, and it is also
the boundary: anything needing a live source is a check and belongs in the check pass.

Candidate signals, each already measured by hand in one of the two runs:

- **Weight cells with no declared scale.** `weight` populated on N rows and no `weighting:`
  block. Also the opposite sign, which run 2 hit: `weight` empty on *every* row and no
  `weighting:` — so "the author authors none deliberately" and "the author forgot" are the
  same bytes, which is the distinction `weighting:` exists to carry.
- **Checks that have never run.** `verification.json` read for records that are absent, or
  present with `skipped` set, or present with `subjects: 0`. Run 1 measured the reference-base
  check at zero of eight modules, and the three states read very differently: a `skipped`
  record and a record that ran over nothing are both not-a-pass, and only one of them says so.
- **A record that counts findings and does not keep them.** Run 2 found 52 unresolved ClinVar
  disagreements across two modules with `detail: null` and no sidecar naming the rows. The
  rollup is ours even though the retention is upstream's.
- **`effect_measure` disagreeing with its own p-value.** Compare `effect_size` against
  `-Φ⁻¹(p/2)` per row. This is arithmetic on two authored columns and needs nothing external.
- **Per-column fill counts.** Run 2's ask, and the cheapest item here: one pass over rows the
  validator has already loaded turns "what is there to curate" from a question into a table.
  Five of its six curated modules had `category` empty on every row, reported as `categories:
  []` and treated as unremarkable.
- **A module with no `studies.csv` beside rows that make clinical claims.** The rule exists in
  `module-status` and is scoped to `variants.csv`, so a 1,482-row PGx module falls outside it
  and nothing fires.

**Two design constraints that are not negotiable.** First, this reports and never repairs: a
disagreement is not a defect report, and several of these signals have honest explanations —
run 1 retracted two of its own three findings, and nothing in the toolchain contributed to
either retraction. Second, the output is a **decision list**, not a findings dump: if a human
must choose, it goes in the list; if nothing must be chosen, it does not appear. An old module
is out of date, not defective.

**Where it should live is an open question.** A separate `audit_module` is the obvious shape.
The alternative worth weighing first is carrying the voice into the success path of tools that
already run — a green `validate_module` on a module whose reference-base check has never run
should say so. Both runs independently observed that this surface says difficult things well
and mostly says them when something breaks, and that a green result is a tool call while the
caveat is prose. That argues for the second shape, or for both.

`review_queue` is part of this entry rather than a separate one: `F61` is the same defect
seen from the far end, and widening it to emit `unknown` entries for fields whose archive
answer is not in the module is a smaller change than a new tool.

> **Shipped: `src/just_module_creator/audit.py` plus one essentials tool, `audit_module`, with 27
> tests.** Five signals and a fill table, all offline, all bounded by one spec directory — which is
> the tier line, cost rather than usefulness.
>
> **The shape question was settled as BOTH, and the recommendation in the entry above was the right
> one.** `audit_module` is the separate tool, because a decision list is a different artifact from a
> build verdict and burying it inside `validate_module`'s success path would make it a footnote on
> the answer nobody was asking. But the entry's alternative was also acted on: `validate_module`'s
> docstring now says out loud that a green answer means the module builds and nothing more, and
> names where the other question is asked. Discovery is the whole risk with a new tool, so it is
> named in `module-check` (before the checks, as the thing that needs no source) and in
> `module-status` (first, on a module you did not create). It is **not** in `server.INSTRUCTIONS`:
> that string has 49 characters of headroom under its 2048 ceiling and a truncated rule is worse
> than an absent one.
>
> **Every signal was validated against the corpora that produced the complaint**, not against
> fixtures. Over the eight modules in `modules_dogfooding/work/` and the ten in
> `just-dna-lite/data/interim/v1_port/`, it reproduces the measurements in `F60` and run 2's
> report: `superhuman`'s 190 rows with an empty `weight` and no `weighting:`; the six curated
> modules carrying weights with no declared scale; **20 + 32 = the 52 findings with `detail: null`
> across `cancer` and `pathogenic`**, exactly as reported; and `clinical_significance` recorded at
> `subjects: 0` on all eight of the first corpus.
>
> **It also found something the correction pass missed, which is the argument for the tool in one
> line.** `big_five_personality_snps` was hand-repaired by a script that relabelled `effect_measure`
> only where *every* studies row for an rsID agreed. Seven rows survived that rule and are still
> labelled `beta` while carrying the Z of their own p-value — `rs1729951`, 7.389 against a Z of
> 7.441. Across both corpora the discriminator is clean: **573 genuine betas do not match, 8 do, no
> OR matches, and all 296 rows already labelled `Z` do** — so the rule is essentially never fired by
> a real effect size. Two rows minimum before it becomes a decision, because one coincidence is a
> coincidence.
>
> **Three design constraints held, and each cost something worth recording.**
>
> 1. **Three states, never two.** `decisions` / `clear` / `not_computed`, and the third carries
>    `why_not`. Folding "the file this reads is not here" into "nothing to decide" is `F61`'s exact
>    shape, and a test asserts the three lists partition the signal roster.
> 2. **Reports, never repairs; a decision list, not a findings dump.** Fill counts are *data* and
>    live in their own field rather than in the list, because nobody has to decide anything about a
>    count. A module raising a signal is out of date or undeclared, never broken.
> 3. **The column names are the one hardcoded schema fact and they have a test, not a comment.**
>    Which *tables* carry each column is generated from `draft.DRAFTABLE`, so
>    `clinical_claims_without_studies` covers `diplotypes.csv` and the four other binning kinds
>    without anybody maintaining a roster — which is what made the old `variants.csv`-scoped
>    wording miss a 1,482-row PGx module.
>
> **What was deliberately NOT built.** A roster of which checks *should* have run: there is no
> public one, and inventing it is the hand-kept schema fact this repo has already paid for twice.
> So the signal reads the records present and says, in its own detail, that a check with no record
> is invisible to it. Under-claiming beats a list that goes stale the next time upstream adds a
> check.
>
> **The `review_queue` half of this entry was a misdiagnosis, and it is worth saying plainly.** The
> remedy proposed above — "widening it to emit `unknown` entries for fields whose archive answer is
> not in the module" — describes behaviour the tool already had. The real defect was a codec whose
> writer and reader disagreed about what a `source_name` may contain; fixed separately, and `F61`
> now carries the corrected cause.
>
> **One thing was filed rather than built**: `compiler._load_yaml` is private and nothing public
> returns a `ModuleSpecConfig`, so `audit.read_spec` parses `module_spec.yaml` itself and reads
> three top-level keys with no defaults folding. Format-tree **`S74`**, filed the day it was found.
> `pyyaml` is now a declared dependency for the same reason `httpx` is — `compare.py` was already
> calling it transitively, which was its own small drift.
>
> **Reversal recipe:** delete `src/just_module_creator/audit.py`, `tests/test_audit.py`, the
> `audit_module` tool block and the `audit` import in `tools/authoring.py`, and `AuditSignal` /
> `ColumnFill` / `AuditReport` from `models.py`; restore the paragraph in
> `validate_module`'s docstring, the section in `skills/module-check/SKILL.md` and the section plus
> the widened absence rule in `skills/module-status/SKILL.md`. `pyyaml` stays declared either way —
> `compare.py` still calls it. Nothing here is written to any artifact, so no module carries a
> trace of it.


---

## RM27 — check the conclusion against the row it sits on

**Severity:** medium · **Status: CLOSED 2026-08-24 — shipped, both rules, and the measurement
reproduces exactly.** · **Opened** 2026-08-22

`conclusion` is the sentence a person reads about themselves, it is `required: true`, and
nothing checks it against anything — including the other cells on its own row. `lint_rows`
was given twelve real rows in run 2 and returned zero errors and zero warnings while four of
them said something that contradicts the row they are on: a homozygous-alt row opening with
the reference homozygote's sentence, a `risk` state under prose reading *"is not
increased"*, and two rows whose conclusions are byte-identical under different genotypes.

**This proposal is unusually well founded for a roadmap entry, because that run implemented
it and measured it.** Over 1,418 rows in six modules, the rule "the conclusion names a
genotype token built from alleles that appear at **this rsID's own locus**" found 20 rows,
of which roughly twelve are real and six severe — one module has the `C/C` and `A/A`
conclusions swapped at a locus where all three rows carry `state: neutral, weight: 0.0`,
and another scores `T/T` as `protective, +1.2` under text saying `GG` is protective. Measured
precision about 60%, **which is why the recommendation is `warning` and not `error`**. The
locus constraint is what makes it usable: an earlier version flagged `"TG"` inside *"raised
plasma triglyceride (TG) levels"*, and requiring the token to be built from alleles at that
site excludes it by construction.

A second rule — two rows at one rsID carrying identical conclusions under different
`state`/`weight` — found 492 groups, 480 of them in one GWAS port where a heterozygote and a
homozygote share one sentence and differ only in dose. **That one is a question rather than a
defect**, and the point is that nothing raises it and the author has no way to record having
decided it. File it as a hint, not a warning.

`module-curate` names the conclusion as a cell only a pilot may settle, which is right and
is not in tension with this: "only a human may write it" is not "nothing may check it", and
the plugin currently treats them as the same.

> **Shipped in `authored_checks.py`, surfaced through `lint_rows("variants.csv", …)` and
> `validate_module`'s `authored_findings`.** Both entry points were already plumbed for the
> repeated-quote rule from `RM17`; this widened them from `studies.csv` to both tables.
>
> **The measurement was reproduced before the rule was believed.** The six curated modules
> are still on disk in `just-dna-lite/data/interim/v1_port/`, so the implementation was run
> over the same 1,418 rows rather than written from the prose: **20 rows on rule 1 and 492
> groups on rule 2, per module identical to the published table.** That is what makes the
> quoted ~60% precision a property of *this* code rather than of a script nobody kept.
>
> **One thing the run's numbers taught that its prose did not.** A first pass here also matched
> the *slashed* spelling — `C/A`, the one `genotype` itself uses — and got 24 instead of 20. All
> four extras were the same sentence: `"rs2943634 C/A single nucleotide polymorphism"`,
> `"Two SNPs, rs1042718 (C/A) and rs1042719 (G/C)"`. In prose the slashed form names *the SNP's
> alleles*; only a doubled bare letter is unambiguously a claim about somebody's genotype. So the
> matcher is bare-token-only, and the reason is in its docstring — the count is the evidence, not
> the authority.
>
> **Levels are as the roadmap specified and for its stated reason.** Rule 1 is a `warning`
> because precision is ~60% and a rule right six times in ten belongs in front of a reviewer,
> not in front of a compile; rule 2 is `info` and aggregated into **one** finding for the table,
> because 480 of its 492 groups were one module and a finding per group is the spam aggregation
> exists to prevent. Rule 1 aggregates per rsID: a swapped pair is one decision, not two.
>
> **The third rule from `D14` — `state: risk` under prose containing a negation — was NOT
> built.** It is cited as motivation in both the finding and this entry, and it was never
> implemented and never measured. Adding it on the strength of four hand-read rows would put an
> unmeasured precision behind a rule whose sibling needed its precision measured to pick a level.
>
> **`module-curate` said "Nothing checks a conclusion" and now says what the two rules do and do
> not reach**, in the same commit — an enforcement claim with its surface named, per §8.
>
> **Reversal recipe**, if the warning turns out to be noise in the field: delete
> `conclusion_genotype_findings` / `shared_conclusion_findings` and their constants from
> `authored_checks.py`, restore `findings_for_csv_text` and `findings_for_spec_dir` to
> `studies.csv` only, drop the `RM27` block from `tests/test_authored_checks.py`, and restore the
> two paragraphs in `skills/module-curate/SKILL.md` and the `lint_rows` docstring. Nothing else
> reads them, and no artifact carries them: these are findings, never cells.


---

## RM23 — five literature sources where twenty-five exist

**Severity:** medium · **Status: CLOSED 2026-08-20 — shipped in 0.14.0 as a PORT, not a dependency
and not a fork.**

> **Two sources, 5 → 7, and none of the three costs the other options carried.** OpenAlex and Crossref
> are now in `discovery.py` and in `SEARCHABLE`, written against `ServiceGate`, `HttpService` and
> `LiteratureCandidate`. `NOTICE` carries the MIT text **byte-identical to their `LICENSE`**, and a
> test pins the attribution — attribution that lives only in a comment is one refactor from vanishing,
> and its disappearance is a licence violation rather than an untidiness.
>
> **What was taken is API knowledge**: endpoints, parameter names, the response shapes, and OpenAlex's
> inverted-index abstract encoding. Not the code — every call of theirs goes out through `requests`
> with a hardcoded contact, and both are rules here.
>
> **Two upstream defects were fixed in the port rather than inherited**, and a test forbids the first
> coming back:
> - `openags@example.com` / `paper-search@example.org` as polite-pool contacts. Ours resolve through
>   the three-step chain; the captured fixtures were fetched with a real address.
> - `Paper.citations: int = 0`, which types "not reported" as zero. Ours is `int | None`, and
>   Crossref's absent open-access verdict is `None` rather than `False` — it says nothing about OA,
>   so `False` would be a claim it never made.
>
> **One defect found by using the parser, not by reading it:** Crossref carries HTML entities in
> `container-title` as well as in titles, so a real fixture record's venue arrived as
> `http://isrctn.org/&gt;`. Fixed by routing it through `_title`, the same decoder the Europe PMC
> parser already used, and a test asserts the fixture really contains entities so it cannot pass
> vacuously.
>
> **Fixtures are real captured responses** to the request `Discovery` actually makes, contact
> included: `assets/literature/openalex_works.json` and `crossref_works.json`, both on
> `lactase persistence`. Eight tests. Suite 443 → 452.
>
> **What we gave up, stated rather than glossed:** seven further sources (CORE, DOAJ, Zenodo, HAL,
> OpenAIRE, BASE, dblp), and two clients are now ours to maintain. Their tests covered neither of the
> two we took, so those were ours to write either way.
>
> **`RM24` is answered by construction** — a ported client goes through our gate, so there is no
> unpaced third-party transport to reconcile. It stays deferred only for the sources we did not take.
>
> **The Sci-Hub question stopped existing rather than being managed**, which was the whole argument
> for this shape over the other two.

<details>
<summary>The item as it stood on the roadmap</summary>

VENDOR TWO.** Licence confirmed MIT in both the PyPI field and the README. · **Owner:** unassigned ·
**Opened** 2026-08-20

> **Take OpenAlex and Crossref only, vendored with MIT attribution. Not the dependency, not the
> fork.** Measured on a clone of `main` that is byte-identical to `v0.1.4` for the package tree.
>
> **The haul is small at the size that matters.** Package total 10,058 lines. All nine sources we
> lack: 4,050. **OpenAlex + Crossref + the substrate they need: 661 lines (519 SLOC.)** Substrate is
> tiny — `paper.py` 58, `base.py` 54, `config.py` 82, `utils.py` 8.
>
> **Vendoring is clean, and that is a measurement rather than a hope.**
> `academic_platforms/__init__.py` is **0 lines**, so importing one platform pulls no sibling, and
> there are **zero `sci.?hub` matches across all ten platform files and all four substrate files**
> — verified independently. OpenAlex and Crossref need only `requests`, so none of the
> `beautifulsoup4` / `lxml` / `pypdf` / `feedparser` bloat comes with them; `lxml` is declared and
> imported nowhere at all.
>
> **The fact that settles the dependency option: `download_with_fallback(..., use_scihub: bool =
> True)` at `server.py:763` — the default is ON**, contradicting the project's own README, which says
> Sci-Hub is for "users who explicitly choose to enable it". Verified. There is no extra and no env
> var; `[project.optional-dependencies]` is `dev` only. A plain `import paper_search_mcp` does not
> reach it, but **running the server does**, and a wheel ships the whole package regardless.
>
> **Three defects we would inherit and that we must fix anyway**, each of which a vendored copy lets
> us fix and a dependency does not:
> - **Fabricated polite-pool contacts.** `openalex.py:21` sends `mailto:openags@example.com` and
>   `crossref.py:19/57/278` send `paper-search@example.org`. Verified. §5 forbids exactly this — an
>   invented address misattributes the traffic — and our three-step contact chain is the fix.
> - **`__init__.py` calls `load_env_file()` at import**, mutating `os.environ`. That is our `F35`
>   arriving from a new direction, and it is the specific thing that once made the suite silently
>   non-hermetic.
> - **`Paper.citations: int = 0`** writes the `F6` tri-state loss into the type: "not reported"
>   becomes zero.
>
> **The legal picture, and it is research informing a risk decision rather than legal advice.** Both
> US judgments are **defaults**, so neither is precedent. **No court anywhere has ordered a software
> distributor to stop shipping Sci-Hub client code**; GitHub's DMCA archive holds zero Sci-Hub
> notices and PyPI has never removed such a package. Enforcement has landed on app stores, one blog
> post and a website host — never on code distribution. Doctrinally **Cox v. Sony (25 March 2026,
> unanimous)** now requires **inducement or tailoring**, and knowledge alone is not enough; a
> 25-source client is not tailored, which makes the whole question turn on defaults and framing —
> and `use_scihub=True` is precisely the framing fact. The most adverse document is the **ACS
> injunction as amended 28 March 2018**, which added "and other service or software providers", a
> phrase absent from the 2017 order that secondary coverage quotes.
>
> **Why vendoring two still wins even though the legal risk reads low.** It is the only option where
> the question **stops existing** rather than being managed, and it takes the split NCBI budget, the
> second HTTP stack, the import-time `.env` mutation, the fabricated contacts and the `F6` tri-state
> loss out with it. `RM24`'s pacing problem also disappears, because a vendored client is one we
> rewrite onto `ServiceGate`.
>
> **What we give up, stated plainly:** seven further sources (CORE, DOAJ, Zenodo, HAL, OpenAIRE,
> BASE, dblp), and the maintenance of two clients becomes ours. Their tests do not cover OpenAlex,
> so we would be writing those either way.
>
> Full evaluation, 1010 lines, in the session scratchpad as `paper-search-mcp-evaluation.md`.

`discovery.py` reaches PubMed, Europe PMC, Semantic Scholar, arXiv and Unpaywall.
[`paper-search-mcp`](https://github.com/openags/paper-search-mcp) (MIT per its README, 2.5k stars,
active, with tests) reaches 25+ — and the ones we lack are not exotic: **OpenAlex** and **Crossref**
above all, then CORE, DOAJ, Zenodo, HAL, OpenAIRE, BASE, dblp. All official APIs.

**The objection against bundling, corrected 2026-08-20 — the first draft of this entry led with the
wrong one.**

*It led with `JMC_OFFLINE`*: a second process has no offline concept, so `JMC_OFFLINE=1` would
silence our tools while it kept fetching. True, and **not worth what it was being used for**. The
owner's ruling: *"air-gapped stuff is a very niche usecase, we're handicapping 99.9 in favour of 0.1;
this is not a security tool"* — and the sharper half, *"offline makes sense annotation-time, not
author-time."* That is right and it generalises: offline belongs to `just-dna-lite`, where somebody's
**genome** is being read and privacy is the whole point. Authoring is networked by nature — literature
search, rsID resolution, identifier checks and publishing are all network steps, and a module cannot
be written without them. If a genuinely offline authoring build is ever wanted it ships as a separate
`-offline` entity rather than shaping this one.

The flag itself stays and costs nobody anything: it is **off by default**, and the suite's socket
ceiling is built on it (`offline_settings()`, seven test files). What it must not do again is **veto
a broad improvement on behalf of a niche one**, which is what it was doing here.

**The objection that actually stands, on its own:**

- **The NCBI budget would split.** Ours is one budget because `ServiceGate` shares the *same*
  `PacingGate` instance with the enricher's `EutilsClient`. Two processes is two budgets against one
  contact address, which overspends somebody's allowance rather than doubling it. That server also
  declares no contact address at all, where our three-step chain exists so the traffic is
  attributable to whoever is spending it.

It also ships an optional **Sci-Hub** fallback, which is the thing settled the same day: shipping the
code is the act, and vendoring somebody else's is the same act at one remove.

**The shape to build instead: depend on the library, not the server.** `academic_platforms/` is one
module per source, separate from `server.py`, so the clients are importable plainly. Called from
inside our own tools they inherit our `LiteratureCandidate`, our per-source rank and the
`results=null` + `rate_limited=true` tri-state that `F6` exists to preserve — which is the reason
that survives the correction above, because it is about what an author is told rather than about a
switch nobody sets. **PubMed and
Europe PMC stay ours** — that is what keeps the NCBI budget whole — and theirs are used only for
sources we lack.

**Costs to settle before adding it**, none of them disqualifying and none of them ignorable: it is
**v0.1.4**; PyPI carries **no license metadata** while the README says MIT, which wants resolving
before we depend on it; and it brings `beautifulsoup4`, `lxml`, `requests`, `pypdf` and `feedparser`
— a second HTTP stack beside `httpx`, against an install story that is one `uv sync`.

**Fallback if the imports turn out entangled with their config layer:** fork, and move Sci-Hub behind
a `[scihub]` extra so the install is a user decision that carries its own liability. Deliberately the
second option — a fork is a 25-client maintenance commitment.

**Blocked on a decision, not on work.** Adding a dependency is the owner's call.

</details>

---

## RM22 — the enricher fetches the ancestry that `population` wants, and nothing here surfaces it

**Severity:** low · **Status: CLOSED 2026-08-20 — shipped in 0.13.0 as `study_facts`.**

> The finding was ours, by the rule that decided it: *"file an item into the enricher if it doesn't
> provide ancestry data by id; if it provides but is not wired in our tool, it's our bug."* **It
> provides** — `gwas.py::_study_facts` reads `ancestries` from the Catalog study payload and
> `GwasEffectRow.ancestry` carries it — and nothing here surfaced it.
>
> So an author writing `studies.csv` had the answer sitting in their own module, one file over, with
> no route to it. The measured consequence is a published module carrying *"Nagel M et al. — GWAS
> Catalog GCST006941"* in every `population` cell: a citation label in a column that wanted a cohort.
>
> **Surfaced, never filled.** `population` is not in `hints.REDUNDANCY_BEARING`, so filling it would
> make no check vacuous — that was never the reason. The reason is that the Catalog frequently
> answers with several cohorts at once (*"African American or Afro-Caribbean, European, Hispanic or
> Latin American"* is a real value from the HFE corpus), so which applies to a row is a judgement.
> Tests are measured on that corpus for exactly that property. `find-evidence` now says where the
> answer is, which is the half that would have prevented the original mistake.

<details>
<summary>The item as it stood on the roadmap</summary>

Opened out of `RM18` item 3, where `population` in every `aggression_anger_snps` row holds a citation
label rather than a population. The owner's rule decided where it lands: *"file an item into the
enricher if it doesn't provide ancestry data by id; if it provides but is not wired in our tool, it's
our bug to fix in MCP + skills."* **It provides.** So this is ours.

**Measured.** `GwasEffectRow.ancestry` exists and is populated — `gwas.py::_study_facts` reads
`ancestries` out of the GWAS Catalog study payload and `gwas_effect_row` writes it, whenever
`study_facts` is on. Its description: *"The study population, free text as the Catalog records it
('European', 'East Asian', 'Hispanic or Latin American')"*, deliberately free rather than a
vocabulary. `StudyRow.population` is the authored twin, `str | None`, described only as *"Study
population"*. Nothing in `src/just_module_creator/` joins them; our four mentions of ancestry are all
docstrings warning that `--no-study-facts` nulls it.

**So an author writing `studies.csv` after a GWAS pass has the answer sitting in their own module,
in a derived sidecar, and no surface offers it.** The join is `pmid` or `study_accession`, both of
which sit on `GwasEffectRow` and `pmid` on `StudyRow`.

**Surface it; do not fill it.** `population` is **not** in `hints.REDUNDANCY_BEARING` (checked), so
filling it would not be vacuous — but a study carries several ancestries and `ancestry` is a joined
string, so the grain is a judgement and the discriminator says surface. Offer the value, name where
it came from, let the pilot take it.

**The skill half is the other deliverable**, and it is the one that would have prevented `RM18`
item 3: `find-evidence`'s *"Population is where modules overreach"* section tells an author what the
column is not, and cannot yet tell them where the answer already is.

</details>

---

## RM21 — a publish that turns out to be wrong has no route back

**Severity:** medium · **Status: CLOSED 2026-08-20 — shipped in 0.13.0.**

> `registry_yank` and `registry_unyank`. Nothing upstream was missing: the client had both and we
> wrapped neither, so an agent that published a mistake had no route back and the bad version stayed
> at `latest` — the `F12` shape, where the only fix lives outside the surface that created the need.
>
> Token-gated like every registry write, and **defaulting to the polygon like every other write**: an
> unaimed yank that silently delisted a production version would be the same class of mistake the
> tool exists to recover from, committed by the tool itself. A test pins that default.
>
> **The wording is the load-bearing part** and a test asserts it: yank stops a version being
> recommended, **corrects nothing**, does not release the content claim, and the fixed publish is a
> separate act that still has to happen. An agent must not report a yank as though the mistake were
> undone.

<details>
<summary>The item as it stood on the roadmap</summary>

*"Expose the yank feature to the toolset if an agent publishes and spots a grave error."* Opened out
of `RM18`, where the question *"does Anton yank the four?"* had no tool behind it either way.

**Nothing upstream is missing.** `RegistryClient.yank` and `.unyank` both exist and we wrap neither.
The semantics are already the right ones for this: yank *"drops the version from default listings and
`latest`, keeps it fetchable"* — so anyone who already installed it keeps verifying, which is exactly
what an immutable registry should do. It is **not** `delete_version`, which is test-instance-only and
does not release the name-independent content claim.

**Why it matters more here than a wrapper usually would.** An agent that publishes is an agent that
can publish a mistake, and right now the discovery of a grave error ends at a dead end with the bad
version still sitting at `latest`. That is `F12`'s shape — the only route to a fix existing outside
the surface that created the need for it.

**Tier and gating:** a registry write, so token-gated, tagged `registry_write`, listed in
`auth.GATED_TOOLS` — no exception applies, since the token is not its output.

**Care to take in the skill, not in the tool.** Yank is not a correction and never repairs anything;
it stops recommending a version. Publishing the fixed version is a separate act, and an agent must not
present a yank as having undone the mistake.

</details>

---

## RM20 — two questions about the skill surface that nobody has answered

**Severity:** low · **Status: CLOSED 2026-08-20 — both questions answered, and the answers shipped.**

> **1. `find-evidence` keeps its name, and the principle inverted.** The test is *does this task
> exist without a module?* Searching literature, verifying a PMID and reading a paper all do; nothing
> else in the set does. So the inconsistency is the naming working rather than failing. One
> borderline recorded rather than decided: `module-consumer` documents the far side of the seam, but
> its own description also says *"what an author can do to make a module readable"*, which is what
> keeps the prefix.
>
> **2. Eight commands, not sixteen** — `module-101`, `module-start`, `find-evidence`,
> `module-tables`, `module-check`, `module-compile`, `module-publish`, `module-revise`. A command is
> what somebody deliberately types to start something, never a stage an agent walks through. The one
> judgement call: `/module-compile` took the last slot over `/module-diff`; swap it without argument
> if it reads wrong in use. Two tests hold the line — one pins the set, one keeps a command thin
> enough to stay a router.
>
> **Two meta-skills shipped with them**, and both answer a question a *stuck* person asks where the
> only previous route was already knowing which skill to load: `module-status` (*where is this module
> and what is the next decision*, output as a decision list) and `module-symptom` (the door to
> `SYMPTOMS.md`). A `module-doctor` was considered and rejected for overlapping `module-check`.

<details>
<summary>The item as it stood on the roadmap</summary>

Carried out of `docs/HANDOFF-skills-split.md`. Both are cheap, both are reversible, and neither should be
decided by an agent on its own — they are about what the surface *is*, not about what it says.

1. **Does `find-evidence` become `module-evidence`?** Fifteen of the sixteen skills share a `module-`
   prefix and this one does not. Against renaming: the name is the clearest trigger in the set and it
   predates the family. For: an agent scanning a listing groups by prefix.
2. **Do the stage skills also become slash commands (`commands/`)?** This was *the original ask that
   started the split*, and nothing has been added to either manifest. The scaffolds were written
   command-shaped, so the cost is low; the question is whether sixteen commands help or crowd the
   picker.

> **Both answered 2026-08-20.**
>
> **1. `find-evidence` keeps its name, and the principle is inverted.** *"Keep it as find-evidence and
> actually revisit the rest, in terms of not having module-spam."* Applied, the test is **does this
> task exist without a module?** — searching literature, verifying a PMID and reading a paper all do.
> Nothing else in the set passes: eight are lifecycle stages, three are second-pass kinds, and
> `module-101` / `module-tables` / `module-weights` are a module's map, structure and columns. So the
> inconsistency is the naming working. **One borderline recorded rather than decided:**
> `module-consumer` documents the far side of the seam — the join contract, the unobservable-allele
> marker, float32 comparison — and its subject is the consumer's obligations; its own description
> also says *"what an author can do to make a module readable"*, which is what keeps the prefix.
>
> **2. Commands: eight, not sixteen.** *"Up to 8 — find-evidence can be user-requested during the
> creative process; place yourself in user shoes, but keep the surface clean."* A command is what
> somebody **deliberately types to start something**, never a stage an agent walks through:
> `/module-101`, `/module-start`, `/find-evidence`, `/module-tables`, `/module-check`,
> `/module-compile`, `/module-publish`, `/module-revise`. The eight left out — `draft`, `curate`,
> `enrich`, `close`, `refresh`, `diff`, `weights`, `consumer` — are reached from inside a session by
> an agent that already knows where it is. **The one judgement call:** `/module-compile` took the
> last slot over `/module-diff`; compile is usually an agent step between check and publish, while
> diff answers a question a user asks out loud. Swap without argument if it reads wrong in use.
>
> **3. Two meta-skills to add**, both proposed and both answering a question a *stuck* user asks,
> where today the only route is already knowing which skill to load:
> - **`module-status`** — point it at a spec directory, get *where is this module now and what is the
>   next decision*. The lifecycle is spread across eight stage skills and nothing answers it; an agent
>   resuming somebody else's module infers it from which files exist. Its output is the **decision
>   list** §10 asks for, not a diff and not a findings dump.
> - **`module-symptom`** — paste the message, get cause and action. `references/SYMPTOMS.md` already
>   holds the mapping and the only door to it is `module-101` plus knowing to look.
>
> A `module-doctor` was considered and **rejected**: it would overlap `module-check` and split one
> job across two surfaces.

**A third question from the same file is answered and recorded**: `create-module` did not survive as a
thin index — it was deleted, and `CLAUDE.md` says why.

</details>

---

## RM19 — build `compare_modules` and `compare_to_published`

**Severity:** medium · **Status: CLOSED 2026-08-20 — both halves shipped.** `compare_modules` in the
night run, `compare_to_published` in 0.13.0.

> **`compare_to_published` is manifest-only**: `resolve_version` when the version is `latest`, then
> the manifest, and nothing else. It never downloads, and it **hands over** rather than escalating —
> the result names the `registry_download` + `compare_modules` pair for row detail.
>
> **A defect the design carried, found by testing rather than by reading.** The study specified
> `compiler.file_entries` for the per-file layer. The publisher hashes through
> `authored_input_entries`, which **normalizes newlines**. Measured on the HFE reference example the
> two disagree on **two of three files**, so the first implementation would have reported a byte
> difference on every module authored on a machine whose newlines differ, forever. Upstream states
> the reason that function is public: *"two tiers must agree on it byte for byte."* The lesson
> generalises past this tool — a design that names an upstream function has named an assumption, and
> the assumption is testable.
>
> The ordering the design insisted on holds in the output: `content` first and governing, per-file
> digests as a pointer to where to look and never as a content claim. A reordered row moves the file
> digest and leaves `content_signature` untouched, and there is a test that says so.

<details>
<summary>The item as it stood on the roadmap</summary>

> **Shipped: `compare_modules`.** `src/just_module_creator/compare.py` plus `tools/comparison.py`,
> essentials, offline, with 15 tests built on the `hfe_hemochromatosis` reference example rather than on
> synthetic rows — the design's decisions were measured on that corpus and invented tables would not
> reproduce them.
>
> The cases where the naive answer is wrong all behave as specified, verified against the real module:
> a **row reorder** reports `content: same` and 13 unchanged rows; a **licence edit** reports
> `content: same` with the change under `identity_scope: sources.signature`; a **retyped rsID** reports
> one added and one removed and **zero changed**; a **changed `genome_build`** reports `frame: moved`
> with the note that the clean row counts beneath it are *not comparable*; and the deprecated
> `sources.csv` spelling compares as the same table as `licensing.csv`, reporting each side's spelling.
>
> **One defect found by using it rather than by testing it**: an example whose two cells differ past
> the truncation point rendered as two identical strings, which reads as *the row did not really
> change*. The window is now centred on the first character where the two diverge.
>
> **Still open: `compare_to_published`** — manifest-only, one or two bounded GETs, no download. The
> design specifies it fully; it was not started rather than half-built.

[DESIGN-version-compare.md](DESIGN-version-compare.md) is a completed design study, 699 lines, and its
recommendation is **build it now**. This entry exists because the study had no roadmap item, so its
ranking lived only in a primer that has been deleted.

**Both essentials**, because both are bounded by what the caller named. `compare_modules(left_dir,
right_dir)` is a pure function of two local spec directories — no network, no compile, no parquet;
measured at 0.18 s on the largest reference example. `compare_to_published(spec_dir)` is manifest-only:
one or two bounded GETs and no download, ending by **handing over** the `registry_download` +
`compare_modules` pair rather than escalating to a tier of its own.

**Build `compare_modules` first** — it is useful alone, and the other without it is a signature
comparison with no way to look inside.

Output is a three-level ladder — signature, then table, then rows **grouped by the set of columns that
changed** — with eight named refusals and a three-valued verdict per axis. **Read `genome_build` before
any row count**: when the declared builds differ the comparison is *not comparable* rather than clean,
and the reassuring answer is the dangerous one.

**Nothing waits on an upstream release.** The in-tree additions the study names (`hints.key_fields`,
`hints.DERIVED_TABLE_MODELS`, registry 0.19's per-version `content_signature`) are symbol-gated
improvements, not prerequisites.

**Why it matters beyond convenience:** `module-diff` currently teaches a two-command download-and-diff
recipe that an author in a chat session cannot run without shelling out, and
`test_the_taught_workflow_runs_in_the_default_tier` exists precisely because a tier that teaches a step
it cannot run is the failure mode to watch for.

</details>

---

## RM9 — a module authored only through this server carries no check attestation

**Severity:** medium · **Status: CLOSED 2026-08-20 — shipped in 0.13.0.**

> **The policy question was answered by moving the tools, not by narrowing the promise.**
> `tools/research.py` opens with *"no tool in this module writes to a spec directory"*. The
> alternative was to soften it to "writes no authored cell" — upstream's own wording, and the
> narrower claim that arguably matters — and it was **rejected**: a module whose opening line is a
> literal claim keeps it literal, and a boundary a reader can rely on beats one qualified by an
> exception. `tools/checks.py` now holds `check_identifiers`, writes the attestation, and says so in
> its first line. Nothing about the tiers moved with it; the tier line is cost, not
> read-versus-write.
>
> **Three rules taken from the enricher's CLI rather than invented:** no record where the check does
> not **apply** (a module with no `variants.csv` has no gene or trait to have an opinion about, and
> writing one would mine a nonce onto a module that never asked); a record **on the outage path**,
> because that is the run whose report is empty and an empty report with no record reads exactly like
> a clean one; and **one call for every record**, since the proof-of-work binds the whole document.
>
> `check_genes` / `check_traits` became arguments and are recorded, so narrowing a run narrows what
> the record claims rather than making the unasked half look passed.
>
> **Reversal recipe**, unchanged from the decision: if the split ever reads as ceremony, narrow the
> promise and move them back. What must not happen either way is the promise quietly becoming false
> while the sentence stays.

<details>
<summary>The item as it stood on the roadmap</summary>

Format 0.6 made `verification.json` a real surface: the registry projects a
`verification` block onto the module page, and a record says *the question was put*
rather than *the answer was clean*. The enricher writes those records from its
**CLI commands** — `check-identifiers` and `check-acmg` do it unconditionally, with
no flag, precisely so that "not run" and "ran and found nothing" stop reading alike.

The underlying functions do not, and the functions are what we call. So `close_module`
is the only thing on this surface that writes into `verification.json`, and a module
authored entirely through these tools shows nothing where a CLI-driven author's module
shows two records. That is the `F33` shape again — our own pin being what keeps an
author off a surface that exists.

It is not a missing upstream API: `identifiers.verification_records()` and
`verification.merge_records()` are both public, and `close_module` already proves the
write path works from here. What has to be decided first is a policy question, because
`tools/research.py` opens by promising that **no tool in it writes to a spec directory**
— a line that is currently true and load-bearing for how the read-only tier is
understood.

> **Decided 2026-08-20: the check tools move out.** Not the narrowed promise. A module whose
> opening sentence is a literal claim keeps it literal, and the boundary then means something a
> reader can rely on rather than something qualified by an exception. The tier line is cost, not
> read-versus-write, so nothing about the tiers moves with them — they stay essentials.
>
> **Reversal recipe:** if the split ever reads as ceremony, narrow the promise to "writes no
> authored cell" (upstream's own wording) and move them back. What must not happen either way is
> the promise quietly becoming false while the sentence stays.

---

## Idea book

Freeform, unscheduled, no commitment implied.

- A `module_diff` tool: two spec directories in, the authored rows that differ
  out. `module_signature` answers *whether* two specs differ but not *where*, and
  "diff the tables" is the standing advice whenever a digest moves without an
  intended content change.
- Surfacing `hints.REDUNDANCY_BEARING` as a resource rather than only as a field
  on `describe_table`, so an agent can read the whole list once instead of per table.

</details>

---

## RM6 — two literature parsers have no fixture, so nothing tests them

**Severity:** medium · **Status: CLOSED 2026-08-20 — both fixtures captured, both parsers tested,
and the premise turned out to be stale.** · **Owner:** unassigned

> **The block was real in February and gone by August, and nobody re-probed.** This item rested on
> *"both services answer HTTP 429 to this machine's IP regardless of user-agent or pacing — arXiv on
> a first request with no prior traffic, confirmed with plain curl."* Re-measured through
> `Discovery` itself, using the exact endpoint, params and pacing the client uses:
>
> - **arXiv answers 200.** Six requests, no throttling, no special headers needed. arXiv had a
>   genuine rate-limit incident starting ~25 February 2026 which its maintainers acknowledged and
>   fixed; we measured during that window and kept the conclusion for six months.
> - **Semantic Scholar's 429 is intermittent and endpoint-specific**, not an IP block. `paper/search`
>   is shed under shared-pool pressure (roughly one attempt in four succeeds); `paper/{id}` answers
>   reliably. The throttle sends **no `Retry-After` and no `X-RateLimit-*`**, so a client cannot pace
>   against it — only blind backoff works, which is what the capture used: it succeeded on attempt 2
>   at 25-second spacing.
>
> **Captured, and both are real responses to the request `Discovery` actually makes** — not curl
> approximations:
>
> - `assets/literature/arxiv_query.xml` — `all:population genetics selection`, 5 entries, **3 with
>   `arxiv:doi` and 2 without**, so the published-preprint DOI branch is exercised in both
>   directions. That branch matters because a DOI is the only handle that reaches Unpaywall.
> - `assets/literature/semanticscholar_search.json` — `lactase persistence`, 3 records, captured with
>   the **full `_S2_FIELDS` list** so `authors`, `venue`, `abstract`, `citationCount`, `isOpenAccess`
>   and `openAccessPdf` are all present. Real PMIDs (40063818, 41278663, 40880079) on the trait this
>   repo already uses for its other fixtures.
>
> Six tests in `tests/test_discovery.py`, ground truth computed from each payload rather than pasted.
> Suite 385 → 391.
>
> **The standing lesson is the re-probe, not the block.** An environmental verdict is a measurement
> with a date on it, and this one had no expiry — it hardened into a premise and then into a roadmap
> item. `F6` in `dogfooding.md` keeps the entry, because the tri-state result it was really about
> (`results=null` + `rate_limited=true` reading as *unchecked*, never as *no preprints exist*) is
> unaffected and still the best evidence that design earns its keep.
>
> **Still worth doing, and not blocking:** request a Semantic Scholar API key. It gives 1 RPS
> dedicated instead of a globally shared unauthenticated pool, the client already sends
> `x-api-key` when `settings.semantic_scholar_key()` is set, and the form is human-only with a
> historically ~1-month backlog. Insurance for live use, not a prerequisite for anything.

<details>
<summary>The item as it stood on the roadmap</summary>

**Severity:** medium · **Status:** open · **Owner:** unassigned

`parse_semantic_scholar` and `parse_arxiv` are exercised by nothing. Every other
parser has a real captured payload under `assets/literature/`; these two do not,
because both services answer HTTP 429 to this machine's IP regardless of
user-agent or pacing — arXiv on a first request with no prior traffic, confirmed
with plain `curl` outside the client.

The block itself is not a defect anywhere and not ours to fix. **The untested
parser is ours**, and a parser with no test breaks silently when the API shape
moves.

> **Decided 2026-08-20.** Take the `S2_API_KEY` route for the Semantic Scholar half, and
> **research the block itself** before conceding the arXiv half — the 429 shape has never been
> investigated, only worked around. A hand-written payload is not on the table: §2 forbids a
> fabricated example value in committed code, and every other parser here has a real captured one.

Two ways out, not exclusive: capture the fixtures from a host that is not
blocked, or set `S2_API_KEY` — Semantic Scholar's keyed pool is not the one being
throttled — and capture at least that half. Recorded as **F6** in
[dogfooding.md](dogfooding.md).

</details>

---

## RM15 — we absorbed the format layer's philosophy wholesale, and it is load-bearing in 19 files

**Severity: HIGH** · **Status: CLOSED 2026-08-20** — every "done when" condition met, and the last
loose thread reproduced and dismissed the same night. · **Owner:** agent A · **Opened** 2026-08-20

> **The loose thread, settled.** This item was held open for one unreproduced report of
> `describe_table` returning a 0.5 shape under format 0.6.1. **Reproduced, and it is not a
> `describe_table` defect.** The plugin cache holds two stale servers — `0.2.0` running format
> **0.5.0** and `0.7.0` running format **0.5.4** — while the workspace venv runs **0.6.1**. So a 0.5
> server answered while the caller believed they were on 0.6.1; the shape was correct for the code
> that produced it. It is the same cause `RM13` shipped the fix for, and that fix is live:
> `produced_by: SchemaVersions` is a **required** field on all five schema tools, so a payload now
> names the release that made it.
>
> **The standing lesson, which is workspace-shaped rather than code-shaped:** *ask the tool, never
> memory* only beats memory when the tool is current, and a plugin-cache server is a second install
> that upgrades on its own schedule. Check `produced_by` before trusting a schema answer that looks
> wrong.

<details>
<summary>The item as it stood on the roadmap</summary>

**Severity: HIGH** · **Status:** audit complete; narrowed to the residue below · **Owner:** agent A · **Opened** 2026-08-20

> **Done, 2026-08-20 night run.** All three "done when" conditions are met for every surface this item
> named. `server.INSTRUCTIONS` rewritten (rule 2 replaced; a new rule 3 carries the lag hazard) and it
> agrees with `CLAUDE.md` §2. All sixteen §2 domain bullets judged — thirteen stand, "never widen the
> write surface" split, the `provenance_quote` prohibition reversed. Code surfaces re-justified
> (`models.py`, `_shared.py`, `research.py`, `authoring.py`); `refresh.py` audited as *conditional*
> physics — it is two data points because we keep no third, and a filled log settles it. Skills swept:
> `module-101` realigned, the ten scaffold seeds disarmed, `create-module`'s last prohibition removed,
> seven slogan sites and five "a human read it" sites corrected. **§1's questionnaire ran with the
> owner; the attestation contradiction is settled and recorded in §10 — do not re-open it.** Filed
> upstream as `S54`/`S55`, tracked as `F42`/`F43`.
>
> **The residue is closed, 2026-08-20 later the same night.**
> `docs/DESIGN-version-compare.md` — the one surface this item named that had not been read — has had
> the pass. Two sites: §3.6's heading was the retired stance, and the reason a comparator refuses is
> its own (**pairing two rows is an assertion** that two directory listings cannot support); and the
> changelog refusal argued by analogy to a machine-located quote, which is now the legitimate act. The
> refusal survives on a sharper distinction — a located quote is a found passage a check can test, a
> generated changelog sentence is a claim about **motive** that nothing can test.
>
> Three of the four "create-module is stale" dossier claims were resolved when that skill was
> dismantled: two described a pre-0.6 claim already corrected, and the third is now carried as a
> ROADWORKS in `module-curate`. **`RM15` may be closed.** The one unreproduced report of
> `describe_table` returning a 0.5 shape under 0.6.1 still stands and is not this item's.
>
> The three delegated files landed and were then swept against the same stance grep: `find-evidence`
> and `studies.md` were already correct, `literature.md` still carried the reversed proposition live
> and is fixed. The six contradicted dossier banners are all fixed; of the four "create-module is
> stale" claims, one was checked and was largely a false alarm, three remain. One unreproduced report
> of `describe_table` returning a 0.5 shape under 0.6.1 stands.
>
> The **discriminator** this item was blocking is now specified in part: `INSTRUCTIONS` rule 3 and §2
> state it, upstream `S52` is the mask's schema half, and what remains is the record — RM16's capture.
> The auto-correct rulebook stays unpopulated on purpose; it is built from real transcripts, not
> designed.

> **Progress, 2026-08-20.** `server.INSTRUCTIONS` rewritten (rule 2 replaced, a new rule 3 for the
> lag hazard). All sixteen `CLAUDE.md` §2 bullets judged — thirteen stand, "never widen the write
> surface" split, the `provenance_quote` prohibition reversed. Code surfaces re-justified
> (`models.py`, `_shared.py`, `research.py`, `authoring.py`'s `_MACHINE_REFUSAL`), `refresh.py`
> audited as *conditional* physics. **§1's questionnaire ran with the owner and the attestation
> contradiction is settled** — recorded in §10; do not re-open it. Filed upstream as `S54`/`S55`,
> tracked as `F42`/`F43`. The skills sweep landed too, and the verdicts that guided it are absorbed
> into this entry, `CLAUDE.md` §2/§10/§11 and `CHANGELOG.md`; the relay file they were written in is
> retired, and stays readable in `git log`.

**This is an audit item, not a code change.** Nothing here is known to be wrong yet. What is known is
that a stance was adopted without ever being tested against this layer's own purpose, and it then
propagated into the surface an agent reads first.

### What happened

`report, never repair` is `just-dna-format`'s stance and is **correct for that layer**: the compiler
cannot record who decided a value, so writing one would launder a machine's guess as an author's
judgement. This repo adopted it as a **non-negotiable of its own** — §2, `server.INSTRUCTIONS` rule 2,
and from there into fourteen skills and four table dossiers.

The user's correction, 2026-08-20: *"report-never-repair is format's stance, correct for that layer:
they delegate business decision to us here; we're more high-level user-facing app level, we have a
counterstance."* §2 now states the counterstance — we may write, every authoring move is logged, and
the agent is owed a discriminator.

**Flipping one bullet does not undo the propagation.** The stance is quoted, argued and built on
across the surface, and each instance has to be read on its own terms.

### The test to apply to each instance

For every rule, refusal and piece of prose below, decide which of three it is:

1. **Physics** — true at any layer, keep. *A check that could not run is not a check that passed.*
   *A determinism gate is not a correctness gate.* `None` is not `False`.
2. **Format's policy, correctly ours too** — keep, but say **why it is ours**, not "because upstream
   does it". A rule whose only justification is another layer's stance is the defect this item is about.
3. **Format's policy that we should NOT hold** — replace with the counterstance, and follow it through
   to the tool behaviour, not just the prose.

**And the deeper correction the pivot came with, which changes what "safe" means.** The vacuity
argument — *fill `clin_sig` from ClinVar, then a check compares the two and agrees with itself* — is
true but shallow, and reading only it is how the stance survived unexamined. The real hazard is that
**the source lags the edge**: an article is retracted, meta-research refutes the conclusion. So *"your
row disagrees with ClinVar"* is not a defect report; it may be the module being right and current while
the archive is stale, and an agent that silently conforms the row **degrades** the module while the
check reports green. Every instance below should be re-read against *that* hazard, which several of
them do not mention at all.

### Surfaces to read, most load-bearing first

- **`src/just_module_creator/server.py` — `INSTRUCTIONS` rule 2.** *"Lookups show you a value and
  refuse to write it into an authored cell… Those refusals are the feature."* This is the **first thing
  an agent reads**, before any tool call, and it now contradicts §2.
- **`CLAUDE.md` §2, "the domain rules this server exists to enforce".** Every bullet, against the
  three-way test. Named individually because they are not all the same kind:
  - *never fill a value from the same source that checks it* — the vacuity rule. Physics or policy?
  - *never let a tool write a checked value from a lookup* — already flipped in §2; check that the
    flip is coherent with the rest of the section.
  - *never extract a passage from a document a tool fetched* — **see the contradiction below.**
  - *never collapse unknown into a boolean*, *never treat a determinism gate as a correctness gate*,
    *never silently fall back* — these look like physics; confirm rather than assume.
- **Fourteen skills and four dossiers** carry the stance as instruction to an author or an agent:
  `module-101`, `create-module`, `module-check`, `module-close`, `module-compile`, `module-consumer`,
  `module-curate`, `module-draft`, `module-enrich`, `module-publish`, `module-start`, `module-weights`,
  plus `module-tables/references/{studies,gwas_effects,pharm_variants,repeat_alleles}.md`. Several
  frame a refusal as a **feature**, which is exactly the framing under review.
- **`models.py` field descriptions and every lookup tool's docstring.** An agent reads these as the
  contract. A description that says a tool refuses on principle is a behavioural claim.
- **`tools/refresh.py`** — written 2026-08-20 *from a brief that cited the old stance*, so it inherited
  it by construction rather than by decision.

### The contradiction this audit must resolve, and it needs §1

**§2 forbids extracting a passage from a fetched document; §10 records the user saying the opposite
about who can read a paper.**

- §2: *"Never extract a passage from a document a tool fetched… a machine-located quote asserts a
  reading that never happened, which is a false claim of provenance."*
- §10: *"Here you kinda ask v2 work from a wrong person"* — asking a gardener for a
  `provenance_quote` is a reviewer's job and a different person's — and, flatly, **"AI totaly can
  read articles."**

Under the pivot these cannot both stand as written. If the agent is a legitimate reader, a located
quote is a reading that *did* happen, and the attestation question becomes *whose* reading was
recorded rather than whether one occurred. **Run §1's questionnaire; do not resolve this by
inference** — it is the highest-stakes instance of exactly the absorption this item is about, and
`hints.ATTESTATION_BEARING` shipped upstream on the argument now in question.

### What this unblocks

The **discriminator** (§2 part 3) cannot be specified until this read is done — it is the thing that
tells an evident auto-correction from a judgement call, and its shape depends on which refusals
survive. The auto-correct rulebook (§10, *to-populate-later*) waits on the same answer.

### Done when

Every surface above carries a rule that is justified **from this layer's own purpose**, with no
prohibition standing only on "upstream does it that way"; `server.INSTRUCTIONS` and §2 agree; the
§1 questionnaire on the attestation contradiction has been run and its answer recorded in §10.

---

</details>

---

## RM17 — nothing on the authored side can see that one quote is repeated across every row citing a paper

**Severity:** high · **Status:** SHIPPED 2026-08-20 (night run) · **Owner:** agent B · **Opened** 2026-08-20

The measured case is `F44`. `registry_check(target="test", literature=true, strict=true)` returns
byte-identical output — `verdict: true`, every finding list empty — for a module whose 69
`provenance_quote` cells are all the article's title and for the same module remediated. `lint_rows`
on three rows carrying the same title string reports `0 errors, 0 warnings`. `validate_module` and
`compile_module` say nothing either. Four published modules reached production through this workflow
carrying 3668 title-quotes.

**Why waiting for upstream is not the plan.** `S54` asks the compiler to compare a quote against
`CitationHint.title` inside `_study_quote_found`. That is the right fix for their layer and it will
not fire on the modules that motivated it, because `S56` established that the quote check never ran
on any of them. Ours is a different check in a different place.

### What to build

A finding over `studies.csv` alone, offline, no pass and no network:

> group the rows by `pmid`; for any `pmid` with more than one row, count the **distinct** non-empty
> `provenance_quote` values. One distinct value across many rows is reported.

`warning` level, aggregated by reason with a count (never one per row), in **both** `lint_rows` and
`validate_module`, beside the other authored-table findings. The message should name the PMID, the
row count and the quote's first few words, because the author needs to recognise which paper it is.

The title comparison is a *second*, stronger signal and needs a network call
(`lookup_citation(pmid).title`), so it does not belong in the offline linter. It fits
`registry_check`, where a round trip is already being paid for.

### Decisions already taken, so they are not re-argued

- **Warning, never error.** One quote per PMID is legitimate when a module cites a paper for one
  row, and a deliberate trait-level grain is a defensible authoring choice — see `find-evidence`'s
  *what may honestly go in `provenance_quote`*. The signal is one quote across *many* rows.
- **The grain is the shape, not the string.** A rule that only catches the title would miss the next
  variant of this, which is one real sentence pasted onto 2000 rows.
- **It reads the authored file directly.** It must not depend on `literature.csv`, whose counters
  are stale on every module that has the problem (`F49` / `S56`).

### The one thing to settle before writing code, and it is why this was not built the night it was found

**Whose finding is it, in a tool that transports upstream's verbatim?** `validate_module`'s
`warnings` are upstream's own, carried across the MCP boundary field-for-field by
`_shared.to_findings` precisely so `error`/`warning`/`info` and `None`-means-unchecked survive.
Mixing a finding **we** computed into that same list makes it impossible for a caller to tell which
layer said what — which is the distinction §2 exists to protect, one level up.

Three shapes, none obviously right:

1. **A separate field** — `authored_findings`, beside `warnings`. Honest and additive; costs every
   caller a second list to read, and invites a second one after it.
2. **A `source` on `LintFinding`** — `upstream` vs `just-module-creator`. Preserves the ladder and
   the distinction in one list; changes a model every tool returns.
3. **`lint_rows` only, and never `validate_module`.** `lint_rows` is already ours end to end, so
   nothing blurs. Costs the check its reach: the pre-publish path an author actually runs is
   `validate_module`, and a linter you have to remember to call is the one that does not get called.

The third is tempting and is probably wrong for exactly the reason `F44` exists. Run §1 rather than
picking one.

### Done when

`lint_rows` and `validate_module` both report it — with the layer that computed it legible — a test
builds the failing shape from a real module copy and watches the finding appear, and
`find-evidence` + `studies.md` point at the tool instead of at a hand-written group-by.

### How the open question was settled, and how to reverse it if that was wrong

`RM17` said to run §1 rather than pick one of the three shapes. The owner was unreachable — the night
brief was explicit that a defensible decision written down beats a blocked night — so it was decided
and this is the reasoning.

**None of the three shapes was taken whole, because the two surfaces cannot express the same thing.**
`LintResult.findings` is a list of `LintFinding`; `ValidationReport.warnings` is a list of **bare
strings**. Option 2 (a `source` on the finding) is unavailable on validate; option 1 (a separate
field) is redundant on lint; option 3 gives up the surface an author actually runs before publishing,
which is the reason `F44` happened at all.

So the rule is stated once and each surface expresses it in the only way it can:

> **Upstream's own strings stay in `errors` / `warnings` / `info`, untouched. Anything this layer
> computed is a `LintFinding` carrying `source`.**

On `lint_rows` that means our findings append to `findings` with `source="just-module-creator"`; on
`validate_module` it means a new `authored_findings` list, because appending a string to `warnings`
would be irreversible — a caller could never separate the layers again.

**To reverse:** the whole decision is one field on `LintFinding` and one on `ValidationReport`. Moving
to option 3 is deleting the `validate_module` line in `tools/authoring.py`; moving to option 1
everywhere is adding a second list to `LintResult`. Nothing else depends on the shape.

### Measured against the corpus that motivated it, 2026-08-20

Run over the five externally authored modules in
`../just-dna-format/data/output/corrected_modules/`:

| Module | studies rows | rows quoted | distinct PMIDs | distinct quotes | flagged |
|---|---|---|---|---|---|
| `aggression_anger` | 69 | 69 | 3 | **3** | 2 |
| `big_five_personality` | 859 | 859 | 26 | **26** | 24 |
| `cognitive_intelligence` | 2045 | 2045 | 33 | **33** | 28 |
| `risk_impulsivity` | 695 | 695 | 19 | **19** | 14 |
| `muscle_lean_mass` | 11 | 0 | 0 | 0 | 0 |

**One distinct quote per PMID, exactly, on all four** — the `F42` signature, reproduced by counting
rather than by trusting the earlier measurement. The check flags **68 of the 81** PMIDs; the thirteen
it does not are cited on a **single row each**, which is legitimately one quote and is the decision
`RM17` recorded in advance.

**`muscle_lean_mass`'s zero is not a discrimination** and should not be read as one: its `studies.csv`
has no `provenance_quote` column at all. It is the same module that was immune to the coordinate-shift
class, for the same reason — it authors the least it can get away with.

### Shipped

`src/just_module_creator/authored_checks.py`, wired into `lint_rows` and `validate_module`, with
`tests/test_authored_checks.py` — twelve tests including the discrimination the whole item exists for:
the honest `studies.csv` and the repeated-quote one produce the same `valid` and a different
`authored_findings`, which is exactly the pair `registry_check` returned byte-identically.

Left for the network surface, as the item specified: comparing the repeated string against
`lookup_citation(pmid).title` inside `registry_check`, where a round trip is already paid for. Upstream
`S54` may also land it in `_study_quote_found`; check before duplicating.

---

## RM14 — `provenance.json` is recognised by the registry and by nothing here

**Absorbed into RM16 on 2026-08-20, the same day it was opened. Not shipped, not dropped —
re-scoped, because it had been read from the wrong end.**

Opened as a low-severity tidiness item: `provenance.json` is in the registry's
`RECOGNIZED_SPEC_FILES`, survives a storage round-trip, and no tool or dossier here writes or reads
one. True, and the wrong frame.

What it actually is: the **missing half of the counterstance**. §2 was corrected the same day to say we
may write and revise, with the agent owed a discriminator for when editing against a source is right —
and the hazard there is not vacuity but that **the source lags the edge** (a retraction, a refuting
meta-analysis). An override may be the module being more current than the archive, and nothing recorded
that judgement anywhere. `ProvenanceItem.rationale` is exactly the freeform record such a judgement
needs, and it already exists upstream, AI-aware, unread by any check.

So the item is not "write a file nobody reads". It is "capture the reason an authored value outranks a
source, at the moment of the override". Re-opened at **high** severity as `RM16`, with the contract half
— whether a check downgrades a mismatch to INFO when a record exists — filed upstream as `S52`.

## RM12 — `enrich_gwas` is wrapped by no MCP tool

**Shipped:** 2026-08-20, in tree after 0.10.2 (no version bump in that change)

**What shipped.** `enrich_gwas_effects(spec_dir, strict, use, study_facts, offline)` in
`tools/passes.py`, registered in `register_extended_passes`, returning a new
`GwasReport`. `gwas_effects.csv` was the last enricher pass an author driving this plugin
had to shell out for, and the shelling-out was documented as a gap in
`skills/module-tables/references/gwas_effects.md`.

**Extended, and the cost rule decides it cleanly.** The budget is `1 + 2N` requests for
a variant with N published associations, because `pmid`, `trait`, `ancestry` and
`study_accession` all sit behind `_links` — measured upstream at **382 requests and 0
cache hits** for one real module, since rs1800562's 189 associations each name their own
study. The size is set by how much has been published about the variant, not by anything
the caller named, which is the definition CLAUDE.md §5 gives. It sits beside
`enrich_facts` and `enrich_literature_pass`, and `test_modes_and_auth.EXTENDED_ONLY`
pins it there.

**Three upstream facts the wrapper had to carry rather than smooth over.**

- **`strict` fires on the usual answer.** It escalates on `unusable` and
  `p_value_underflows` — never on `missing`, because the Catalog holding nothing for a
  variant is a fact about the variant and true of most clinically authored ones.
  `reference_examples/hfe_hemochromatosis`, a shipped flagship, carries **six** p-values
  the Catalog publishes as `0.0`, so strict refuses it while nothing about it is wrong.
  The docstring says that in those words, and the failure path says it again on the
  result. It also escalates *after* the write, so a strict failure leaves the sidecar
  holding everything `best_effort` would have written — which is the difference between
  an escalation and a fetch failure, and the message is what tells them apart.
- **Published betas are not weights, and the tool makes that readable rather than
  asserted.** `associations_without_effect_allele` and the sorted distinct `effect_units`
  are computed from the rows upstream returned: `not_found` rows are excluded from the
  first, because their null `effect_allele` means *no association exists* while a
  recorded association's null means *the study never established which allele carries
  the effect*. On one real module those come out at 33 of 186 and 12 distinct units for a
  single variant. There is no argument on this tool that could write `weight`.
- **`study_facts=false` is a sticky cut.** It drops two thirds of the budget and leaves
  `pmid`/`trait`/`trait_efo_id`/`ancestry`/`study_accession` null — and the merge is keyed
  on `association_id` alone, so a later run with study facts **on** skips those rows
  rather than backfilling them. Only deleting the file recovers them. Warned on the
  result and asserted in the test; filed upstream as a doc gap.

**No counter is coalesced to zero.** The five numeric fields are `int | None` and the failure path
passes `None` for every one. On a strict escalation `0` would be wrong rather than merely absent —
upstream's message names non-zero counts and the sidecar is already written — and `rows` is `None` on
an offline no-op as well, since an existing file keeps what it held and nothing counted it.

**No `produced_by`.** RM13 stamps *generated schema answers*; this is a verdict about a
directory at a moment, which that item explicitly left unstamped, and `SchemaVersions`
carries the format and compiler versions where a pass answer would need the **enricher's**
— a stamp naming the wrong package is worse than none.

**One `except` arm on purpose.** `GwasNotFound` is a subclass of `GwasError`, so an arm
for it would have to come first, but it cannot arrive: `associations_for` catches the
Catalog's 404 and returns the empty *answer* that becomes a `not_found` row, and `follow`
catches it so an association whose study record moved keeps null study facts. An arm for
a type that never arrives reads as if it did.

**The strict ladder now has a test, which upstream still does not have.** `strict`
appears nowhere in `enricher/tests/test_gwas.py` in either direction, so
`test_the_gwas_strict_ladder_escalates_on_the_catalogs_shape_after_writing` drives the
real `enrich_gwas` with an injected transport and asserts what it observably does: one
underflowing association raises, the row is on disk when it raises, and `best_effort` on
the same input reports the count and succeeds.

## RM10 — three tool answers restated a schema fact instead of generating it

**Shipped:** 2026-08-20, in tree after 0.10.2 (no version bump in that change)

**Why it was worth a roadmap item at all.** Every one of the three was a *hardcoded schema
fact*, which §2 forbids — and all three had already gone stale, which is the argument for the
rule rather than a coincidence.

**1. `keyed_on` named a deprecated column.** `_SUBJECTS["copynumbers.csv"]` said
`(gene, modifier_gene, modifier_cn)`, and `modifier_cn`'s own field description has read
*DEPRECATED since 0.6, removed at 1.0 — use modifier_copy_number* since format 0.6 landed. So the
one surface that tells an author what an append collides on was pointing at a column upstream
removes at 1.0, while `modifier_copy_number` — which holds the fractional dosages VCF 4.4 §7.2
allows — went unmentioned.

**The key half stays in `_SUBJECTS`, and that is the decision worth recording.** The
subject half is the documented exception ("which table?" is about intent, and the schema cannot
answer it); a key is structure, so the obvious move was to derive it. Nothing public derives it:
`draft.natural_key` is **row-level** — an instance in, key *values* out, never column names — and
returns `None` for the four binning kinds on purpose. The two registries that hold the names,
`compiler._TABLE_DUPE_KEYS` and `MeasureBinRow._KEY_FIELDS`, are both private, one of them as
lambdas. Removing the field was the other option and it is worse: "what will an append collide on"
is a real question, and answering it nowhere sends an author to memory.

So the string stays and the drift class is closed by a **test** instead: every token is now an
exact model field name, and
`test_every_documented_key_column_is_a_live_undeprecated_field` resolves each one against
`model_fields` (accepting a property, because `StudyRow.variant_key` is derived rather than
authored) and fails if any is missing or opens its description with `DEPRECATED`. Run against the
old map it flags six tokens: `modifier_cn`, plus `variant`, `a`, `b` and two `trait`s that were
loose prose rather than column names — which is why they were corrected too, since a token that
does not resolve cannot be checked. Filed upstream as **`S48`**, asking for a public
`key_fields(csv_name)`.

**2. `list_tables().sidecars` was a literal four and the toolchain has seven.** It named
`resolution.csv` and the three 0.5 fact tables, so the three format-0.6 ones —
`gene_validity.csv`, `clinical_assertions.csv`, `gwas_effects.csv` — were missing from the one
answer that claims to say what a machine writes, while `authoring_reference` in the same module
described all of them. Now derived from `just_dna_registry.specfiles.FACT_CSVS` + `RESOLUTION_CSV`,
minus the draftable kinds.

**Why the registry's public roster and not the compiler's authoritative one.**
`compiler._FACT_TABLES` is the tuple the compiler actually loads and carries the row model too,
which is exactly what RM11 needed — and it is private. The registry publishes the same roster
because it has to recognise every file the compiler reads. The cost is real and recorded in the
code: the roster now comes from a different package than the loader it describes, so a registry
release lagging a compiler release makes the answer lag too. Filed upstream as **`S47`**. When a
fact table is added upstream, `sidecars` grows with no edit here; `describe_machine_table` refuses
the new name explicitly (real, undescribable by this build) and
`test_the_produced_roster_and_its_models_agree` fails, which is the intended sequence.

**`S47` was answered and fixed in tree within the hour** (their RM112): `hints.DERIVED_TABLE_MODELS`
and `hints.derived_model_for` are public in their checkout and retire both the map and the
cross-package roster — in the change that raises our compiler floor, because compiler 0.6.1 is what
we install and has neither symbol. Answered is not installable; the mitigation stays until it is.

**The `licensing.csv` carve-out is derived, not special-cased.** It is a fact sidecar that a human
writes, and it is in `draft.DRAFTABLE`; subtracting the draftable kinds removes it from the roster
and leaves it a table kind with a template and a linter. A table upstream makes hand-authorable
moves surface with no edit here. It is deliberately **not** listed under `sidecars` even though
`FACT_CSVS` names it: that field means *do not hand-finish this*, and licensing is the one you do.

**3. `studies.csv` was described in pre-RM47 terms.** Upstream's RM47 relaxed
`StudyRow.REQUIRED_ANY_OF` from `({rsid}, {chrom})` to `()`: a paper grounding a bin threshold, a
method or a population is a legal row with no variant identity at all, and `variant_key` may be
`None`. Our subject read "the evidence for a variant", which would have an author drop exactly the
row the relaxation was for. The subject now names the relaxation, `_COMPOSITION_NOTE` says a
binning module may carry `studies.csv` without `variants.csv`, and a test validates such a spec
strict-green rather than asserting the prose. `create-module/SKILL.md`'s studies section carries the
same pre-RM47 claim and was **not** edited here — a parallel session owns `skills/`, and it is
reported to them rather than changed underneath them.

**One upstream defect surfaced by the same probe**: `scaffold.COMPANION_KINDS` still pulls
`variants.csv` in behind `studies.csv` unconditionally, so a binning module doing the right thing is
told it owes an empty `variants.csv`. Passed through rather than patched — it is upstream's answer —
and filed as **`S49`**.

**The resource was fixed in the same change**, since it restated the same roster in prose and read
`_SUBJECTS` with a bare `.get`, so `sources.csv` rendered two em-dashes in the table an author reads
to choose a kind.

---

## RM11 — no route answered a machine-produced table's columns

**Shipped:** 2026-08-20, in tree after 0.10.2 (no version bump in that change)

**The hole.** `describe_table` gates on `draft.DRAFTABLE`, which is authored kinds only, so
`resolution.csv` and the six fact tables answered *"Unknown table kind 'resolution.csv'"* — a
sentence that is false twice: the file is known, and it is in every enriched module. Meanwhile every
skill on this surface says *ask the tool, never memory*. The rule therefore had a hole exactly where
an author is looking at a produced file and deciding whether to touch it, and the only answer was
prose in a dossier, which is the thing that drifts.

**What shipped: `describe_machine_table`, essentials tier.** One name in, the live column list out —
type, category, description, vocabulary and pick-list — for `resolution.csv`, `frequencies.csv`,
`gene_metrics.csv`, `literature.csv`, `gene_validity.csv`, `clinical_assertions.csv` and
`gwas_effects.csv`. Essentials by the cost rule: one table named, pure model reflection, no network.
It carries `produced_by: SchemaVersions` like every other generated answer (RM13).

**The columns come from upstream's own assembly, not a second one of ours.**
`reference.authoring_reference()["models"][ModelName]` already describes every derived model in the
same shape `hints.describe_table` produces for an authored kind, so the tool projects that rather
than re-deriving type/category/vocabulary — the drift upstream's own D1-4 was. `vocabulary_notes` is
merged per column for parity, a no-op today because no produced model carries a noted vocabulary.

**A separate tool rather than a flag on `describe_table`, and this is the design decision.** The
brief asked for the do-not-author signal to be *structural rather than advisory*. Extending
`describe_table` would have had to answer three fields whose entire subject is authoring —
`requirements` (what you must supply), `redundancy_bearing` and `attestation_bearing` (which cells
you must reason out independently) — with empty values, and an empty `requirements` reads as *no
requirements* rather than as *the question does not apply*. Worse, `redundancy_bearing` is a global
map narrowed to a table's columns, so a produced table carrying `chrom` would have been told to
hand-author it, which is the opposite of true.

So the separation is the signal, in four places at once: a produced table has no template, no
linter and no requirements answer; its answer model carries `hand_authored: Literal[False]` where
`TableDescription` now carries `Literal[True]`, so the distinction is in the *schema* an agent reads
before calling; and the four authoring routes (`describe_table`, `table_requirements`,
`get_template`, `lint_rows`, plus `scaffold_module`) redirect by name instead of calling the file
unknown. `refusal` states what a hand-written cell costs: the passes merge rather than overwrite, so
it survives every later run wearing the source's authority, and no check asks where a value came
from.

**`licensing.csv` gets none of that treatment, and the exemption is derived.** It is refused by
`describe_machine_table` — under both spellings — with a pointer back to `describe_table`, because
it is a fact sidecar that a human writes. The rule is `in the produced roster AND in
draft.DRAFTABLE`, computed, so nothing has to remember it.

**Deliberately not built.** No write path, no template, no linter for these tables, and no
`table_requirements` equivalent: requiredness is a question about authoring. Nothing was added to
`hints`-style refusal wording upstream either — the redirect is ours, in `_shared.known_kind`, which
every authoring route already funnels through.

**The dossiers in `skills/` now claim the opposite in about eight places** (each fact table's
reference says `describe_table` refuses it and quotes the old wording). A parallel session owns
`skills/`; the list was handed to them rather than edited here.

---

## RM13 — every generated schema answer names the toolchain that produced it

**Shipped:** 2026-08-20, in tree after 0.10.2 (no version bump in that change)

**Why it was high.** A stale plugin cache serves a stale toolchain silently, and every
skill on this surface tells an agent to *ask the tool, never memory*. Measured: the
cache at 0.7.0 was serving format 0.5.4, so `describe_table("activity_phenotype.csv")`
answered with 11 columns where the installed 0.6.1 has 14 — a wrong answer, delivered
with the same confidence as a right one, from the tool the rule points at. Nothing in
the payload distinguished the two, so the rule was unreliable in exactly the case it
exists for.

**What shipped.** `_shared.schema_versions()` — one source for the whole surface, read
from `importlib.metadata` — and a `produced_by: SchemaVersions` field carrying
`format_version` and `compiler_version` on `list_tables`, `describe_table`,
`table_requirements` and `get_template`. `authoring_reference` carries the same pair as
a `produced_by` key inside its JSON, in both the summary and the `schemas=True` form.
The `resource://just-dna/tables` resource ends with the same line in prose.

**The compiler is stamped beside the format, and that is not padding.** The table
roster, the requirement shapes, the templates and the redundancy/attestation maps all
come from `just_dna_compiler.draft` / `hints` / `scaffold` — the compiler's projection
of the format's models. Since 0.6 the two no longer move in lockstep, so a skew in
either package moves these answers and one version cannot describe them.

**Read once at import, and the cache is correctness rather than speed.** A running
process keeps the modules it already imported; re-reading package metadata per call
would report the *new* distribution the moment anything upgrades the environment under
a live stdio server, while the answers still came from the old imported code. Reading at
import makes the stamp describe the code that actually produced the answer, which is the
only thing worth stamping. The RM13 text said "at call time"; that would have made the
stamp lie in precisely the scenario it is for.

**`authoring_reference` keeps returning a JSON string.** Around thirty dossiers document
the access path `authoring_reference()["models"][...]`, so a wrapper model would have
broken every one of them to add a field. The stamp goes in as a top-level key of a
shallow copy — upstream's dict is not ours to mutate — and cannot collide in either
form: the summary form's keys are fixed, and the `schemas=True` form's are CamelCase
model names.

**`server.INSTRUCTIONS` was fixed in the same change**, because it hardcoded
`(format 0.5)` while the installed format was 0.6.1 — a literal version, which §2
forbids for this exact reason, and the candidate fix `F19` and `F26` both named as the
*stronger* one: instructions are in front of an agent before the first call, where a tool field has
to be asked for. It now names the live format and compiler from the same helper.

**What was deliberately left unstamped.** `lint_rows`, `validate_module` and
`compile_module` are verdicts about a directory at a moment, not schema knowledge an
agent carries forward, and a compile is already stamped upstream inside `manifest.json`
— the catalog's one module still reads `just-dna-compiler 0.5.1` off exactly that field.
`list_tables`' hardcoded `sidecars` literal and `_SUBJECTS` were left alone too: they are
**RM10**, still open, and a stamp on a restated fact would only date the restatement.

## RM8 — the registry client surface is wrapped

**Shipped:** 2026-08-12 in 0.8.0

Four releases of `RegistryClient` had gone unwrapped since we adopted 0.12.0 for the
test/prod split. The precondition was registry 0.13.0 on PyPI, so
`would_publish_module_level` could be *wrapped* rather than feature-detected; it landed
2026-08-11 and this followed.

**What shipped, and the shape it took.** Two gated pre-flights and two ungated reads:

- **`registry_validate`** — the server's own module-level gates, including the two a
  local `validate_module` cannot know: whether `module.name` matches the path, and
  whether identical authored data is already published under some other name.
- **`registry_check`** — the full dry run, `F11`'s other half. This is what turns
  "rehearse the publish" into "ask whether it would publish" **without spending a
  version number**, which on production is irreversible.
- **`registry_is_published`** — ungated and needs no upload: the content signature is
  computed locally, so an author can ask "is this data already out there, under any
  name" before they have a token.
- **`registry_health`** — reports the instance's own mode, so a rehearsal can be
  *confirmed* rather than assumed. `expect_mode` (shipped in 0.7.0) already refuses a
  mismatch; this is how you see it before it matters.

**One bullet turned out to be already done.** RM8 listed `content_signature`, but
`module_signature` has always called `just_dna_compiler.compiler.content_signature` —
the same function the client method wraps. Wrapping the client's would have been a
second path to one answer, so `registry_is_published` calls the compiler directly and
sends only the resulting signature.

**One bullet is deliberately not done.** `issue_jwt_token` returns 501 unless the
deployment configures a signing secret, and nothing in this surface consumes a JWT —
every call authenticates with the registry token. A tool that is usually a 501 and
useful to nobody here is worse than no tool.

**Where the design work actually was: not letting a skip look like a verdict.** Both
pre-flights return one `PublishPreflight`, and it carries *two* verdicts on purpose:

- `module_level_clear` is upstream's `would_publish_module_level`, renamed so nothing
  reads it as a green light — it composes exactly three gates and excludes the network
  tier entirely.
- `verdict` is the whole dry run, and it is **`None` whenever the tier did not run** —
  on a bare validate, on `skipped_reason`, and when no token was resolvable. Defaulting
  it to `False` would let "we could not ask" arrive shaped like "would not publish",
  which is the same error as a skip producing a pass, one sign flipped.

`rerun_rather_than_fix` carries the `S20` distinction all the way to the author's next
action: a false verdict beside unreachable rsIDs means *re-run*, not *go fix your
spec*, because a strict publish against an unreachable Ensembl really does refuse while
the variants may be perfectly findable. Telling an author to fix that is how real rows
get deleted.

`unchecked` and `non_blocking` keep the distinctions upstream is careful about — a
`clin_sig` check the operator has no snapshot for never blocks and is never dropped
either, and identifier findings never move the verdict because a publish does not run
that pass, so a finding predicts nothing about one.

**Verified live against the polygon**, not just in the suite: a clean `assets/fto_bmi`
returned `verdict: true` in 1.3s, and the same spec with one invalid `state` returned
`verdict: null` with `verdict_unavailable: "invalid_spec"` — null rather than false,
which is the whole point.

## The essentials tier was defined by the wrong axis

**Shipped:** 2026-08-11 in 0.4.0 · *"If you find essentials surface lacking
before I even started, maybe reconsider the essential stack?"*

Never a numbered roadmap item — it arrived as a dogfooding observation (the
default tier could not verify a trait CURIE) and was widened into a rule change
because the survey found the observation was a symptom.

The old rule, *essentials = everything that only reads, plus the ClinVar draft*,
was false in both directions: `scaffold_module` and `compile_module` write and
were always in it, and six read-only tools were not. The decisive case was
`enrich_module` — extended-only while being step 6 of the workflow the server's
own `INSTRUCTIONS` teach. **A tier that teaches a step it cannot run is the
failure mode**, and it is now asserted rather than remembered: a test parses the
tool names out of that instruction text and requires all of them in essentials.

The replacement axis is **cost**: essentials is everything bounded by what the
caller named (one identifier, one paper, one spec directory); extended is what a
corpus sizes, plus reading back somebody else's artifact. Nine tools moved in,
none moved out.

**The scope decision was the user's**, and it went wider than the recommendation.
The proposal was the three tools that closed the gap; the answer was "6 +
fulltexts + lookup_openaccess + enrich which can be useful for common snip
modules" — reading the tier from the perspective of the module people actually
write first, which is what surfaced `enrich_module` as the real defect.

## RM3 — signing is unwrapped

**Deferred:** 2026-08-11 · *"signing thing is a prototype rather than a real
thing. Currently the registry is the authority and gives out identity keys."*

`keygen` / `sign` stay CLI-only, and not for the key-hygiene reason this item
originally gave. The reason is that **module identity is the registry's**: it
stamps `namespace`, `owner`, `version` and `canonical_id` on publish and
overrides anything authored (upstream `S1` documents this). Ed25519 signing sits
beside that as a prototype of a second, author-held identity scheme, and wrapping
a prototype would give it a durability its design has not earned.

`keygen` writing an unencrypted PKCS#8 key remains true and remains a reason not
to have an agent generate one on its own initiative, but it is now the second
argument rather than the first.

**What came out of this instead**, because it is the half that mattered: the
registry hands back the authoritative identity on publish and `registry_publish`
was returning it in a message and dropping it. It now writes a `published.json`
receipt beside the spec — the identity keys, the digest, the content signature and
an ISO-8601 UTC timestamp — because a receipt that does not survive the session is
not a record, and it cannot live in `module_spec.yaml` where `extra="forbid"`
rejects those exact keys.

**Reopens if** author-held signing stops being a prototype.

## RM4 — nothing verifies `enrich_module` or `registry_publish` end to end

**Reclassified:** 2026-08-11 · *"RM4 is a dogfooding run."*

Correct, and it was mis-filed. This was never a thing to build — it is a probe to
run, and a probe belongs in [dogfooding.md](dogfooding.md) under "Probes not yet
run", where it now is. Keeping it on the roadmap implied a deliverable and made
the roadmap look longer than the work.

The substance is unchanged: the offline ceiling keeps the suite hermetic, so
neither tool can be a normal test. What fits is a marked, opt-in integration run
plus authoring a small real module all the way through.

---

## RM1 — the drafting path is unwrapped, so the authoring loop has a hole in the middle

**Shipped:** 2026-08-11 · `draft_from_clinvar` (essentials), `draft_from_cpic` and
`draft_from_clinpgx` (extended), in `tools/passes.py`.

The skill taught `scaffold -> draft -> curate -> ...` and `draft` was CLI-only, so
an agent left the tool surface at step 2 and came back at step 4.

**Its stated difficulty was stale and is worth recording as such.** RM1 said
wrapping was hard because `draft` "refuses and lists the choices when a
`(phenotype, drug)` pair spans several populations". Upstream removed that in
0.5.1: `DiplotypeRow.clinical_context` keeps the settings as distinct rows and
the consumer picks at query time, so `population` is now a plain filter. Our own
`SKILL.md` and `DOMAIN.md` still claimed the old behaviour and were corrected in
the same change.

What *did* constrain the design was licensing, and that part held: `use` is
required with no default on all three tools, enforced at the schema layer, and a
licence refusal comes back as `skipped=true` with its reason rather than as a
failure — because a failure invites retrying with a different `use`, which is
fabricating a licence position to get data.

Three tools rather than one with a `source` argument: the upstream signatures
share almost nothing, and a merged tool would carry twelve arguments most of
which are inapplicable per source. `lookup_identifier(kind=...)` merges because
both kinds take the same pair; these do not.

## RM2 — the fact passes are unwrapped

**Shipped:** 2026-08-11 · `enrich_facts` (frequencies, gene_metrics, dosage) and
`enrich_literature_pass`, both extended and both background tasks.

One tool for the three sidecar passes because they share a shape — spec in,
sidecar out — and `dosage` writes onto `gene_metrics.csv` rather than a file of
its own. `use` applies only to `dosage`, so the result names where it landed in
`declared_use_applied_to` rather than letting the argument look universally
meaningful. That remains the softest seam in the design.

`enrich_literature_pass` stayed separate: it is keyed on `studies.csv` rather
than on variants, and its answer is a coverage sentence rather than a row count.

## RM5 — `lint_rows` promises refusals it does not currently produce

**Shipped:** 2026-08-11 · docstring and field description narrowed.

Resolved by narrowing the promise rather than by synthesizing alterations
upstream never made: `to_alterations` exists to carry upstream's distinctions
field-for-field, not to fabricate them. The docstring now says where the
redundancy-bearing columns actually appear on this tool — as `info` findings —
and that refusals come from the lookup tools.

Recorded as **F2**, now in [previous_issues.md](previous_issues.md).

## RM159 — account for the 0.9 integration doc: build what its ledger owes
**Ended:** 2026-12-21 · done in dc347c8, residuals: none

**State:** unattended (D4; the person, 2026-12-21: "retro-check previous ones downto 0.8, backlog and build all the
missing parts") · **Owner:** lead

The list is the `owed:` rows of [`docs/adoption/INTEGRATION_0_9.md`](adoption/INTEGRATION_0_9.md) (upstream's doc
read at `v0.9.0`), not a copy here. Each row is one of: a surface upstream added that we do not wrap (the default is to
wrap it, §5, or write the reason not to in `just-dna-format-pending-fixes.md`), a skill or dossier line upstream's
release made stale, or an upstream message `SYMPTOMS.md` does not decode. Verify each against the installed package
before building (the finder's "checked" marks are its own reading), teach the current state only (§10,
`to_current_state`), and turn each row `carried` with its commit. Done when `scripts/integration_ledger.py 0.9`
exits 0.


## RM187 — adopt just-dna 0.15 and registry 0.45 whole (D4)
**Ended:** 2026-12-27 · done in v0.48.67, residuals: none (both ledgers exit 0)

**State:** building, lead (october), branch `adopt-0.15` · **Owner:** lead · **Opened** 2026-12-27, from the
handoff after 0.48.66 (the floors without the ledgers). Each owed row of `docs/adoption/INTEGRATION_0_15.md` and
`docs/adoption/REGISTRY_0_45.md` names this item; the release says "adopted" once both ledgers exit 0. ETA the night
of 2026-12-27.

---

