# Findings blocked on an upstream change

Findings that need a change in `just-dna-format` / `-compiler` / `-enricher` /
`-registry` before they can close here. Each notes the defensive mitigation
already in place on our side.

A finding legitimately appears both here and in [dogfooding.md](dogfooding.md)
when we have mitigated it but upstream still owes the fix.

**Intake — two files, and a note belongs where the fix would land.** Format,
compiler and enricher findings go to `../just-dna-format/docs/CONSUMER_SUGGESTIONS.md`;
registry and pipelines findings go to `../just-dna-marketplace/docs/CONSUMER_SUGGESTIONS.md`
(a stale directory name — the project and package are `just-dna-registry`). Each
keeps its own `S<n>` series. **Both intakes now work the same way**: the registry
adopted the split inbox/history convention on 2026-08-11, so an answered `S<n>`
moves to `../just-dna-marketplace/docs/CONSUMER_SUGGESTIONS_HISTORY.md` there too,
and its next id comes from `.claude/triage-state.py --next` in that repo — **`.py`, not the
`.sh` this file named until 2026-08-20** (it answered `S14` on 2026-08-20, after ours; never
trust a number written here). Check there before filing — a second consumer hitting a known
one appends a corroboration rather than opening a new number. Write the note and
stop; never commit in that repo.

**Read the answered half too.** The format tree's inbox holds only *open* items; an
answered `S<n>` moves to `../just-dna-format/docs/CONSUMER_SUGGESTIONS_HISTORY.md`,
whose index table carries the verdict and where the fix landed. Its inbox has been
empty since 2026-08-11 — every one of `S1`–`S18` is answered — so an entry of ours
that has vanished from it was replied to, not dropped. The registry's intake gained
the same two-file split on 2026-08-11 and **its history file is now populated** — `S1`-`S12`
are archived there, answered across their 0.13.0-0.16.0 releases. So read both halves the same
way in both trees; the earlier advice to read `**Status —**` paragraphs in the registry's inbox
no longer applies.

**Number a new one with the triage script, never from what the inbox shows** — it is
empty, ids are never reused. **The script is `.claude/triage-state.py` in the format
tree as of 2026-08-18**, not the `.sh` this file used to name; run whichever one is
there. **These numbers go stale within hours** — this line has said `S25`, `S27` and
`S29` on three different days, and one of those sessions filed a duplicate because it
trusted the number instead of the script. Compute it, every time.

**Three states, not two, and only the third releases a guard.** *accepted and
filed* (an upstream `RMn`, still open) → *fixed in tree* (the symbol exists in
`../just-dna-format`, not in what we install) → *released* (on PyPI, in our
lockfile). Every status line below names both halves, because "open upstream" said
neither and was wrong on every entry in this file until 2026-08-11.

**Format 0.6.6 / compiler 0.6.6 / enricher 0.6.6 RELEASED and adopted on 2026-08-21**, with the
registry at 0.18.2. `uv sync` installs those and the floors say so. The three moved back into lockstep
at 0.6.5, which is the aligned number (schema, compiler and enricher all moved in it); 0.6.6 is the
patch round that followed. Verified by symbol in the **installed** packages, not the sibling checkout:
`StudyRow.curator`, `hints.DERIVED_TABLE_MODELS`, `hints.key_fields`, `hints.REDUNDANCY_BEARING_TABLES`,
`compiler.compiler.spec_tables`, `compiler.compiler.module_stats`, `scaffold.companions_for` — note
`scaffold` lives in the **compiler**, not in format. That release retired nine entries in this file at
once. The paragraph below is the previous adoption and is kept as the record of it.

**Format 0.6.1 / enricher 0.6.2 / registry 0.17.0 RELEASED and adopted on 2026-08-18.**
`uv sync` installs those, and the floors say so. 0.6 is the first release where the
three do **not** move in lockstep: format and compiler stop at 0.6.1 and the enricher
alone goes to 0.6.2, for RM101. Verified by symbol: `just_dna_format.layout`,
`compiler.ARTIFACT_PARQUETS`, `compiler.close_module`,
`frequencies.FrequencyUnavailable`. The paragraph below is the previous adoption and
is kept as the record of it.

**0.5.4 and registry 0.13.0 both RELEASED and adopted on 2026-08-11.** `uv sync` now
installs format/compiler/enricher **0.5.4** and `just-dna-registry` **0.13.0**, and the
floors in `pyproject.toml` say so. Verified by symbol rather than changelog:
`hints.ATTESTATION_BEARING`, `hints._report_ragged`, `Finding.line`,
`CitationHint.title`, `IdentifierReport.gene_loci` and
`RegistryClient(expect_mode=…)` are all present in the *installed* packages.

That released six mitigations at once. **The entries below have been re-verified against
the installed packages, not the sibling checkouts** — which is the check this file
exists to force, and the reason its status lines name both halves.


**In our lock from 2026-11-12: format, compiler and enricher 0.8.4, registry 0.30.0** (0.48.7, `adopt-0.8` merged as `d2032a4`). Every row below that read *0.8.x only* now reads *in our lock, not re-run*: the fix is installed, and the entry closes once its reproduction passes on the installed package (CLAUDE.md §8). Re-running them is the liaison's open item.

**Against 0.8.0 (the liaison, 2026-11-07).** Each format-side entry's upstream item, read from the
compiler's `RM_TOC_*` status lines on their `main` at `911a2fd`, against what `uv.lock` installs (format
0.7.1, compiler 0.7.2, enricher 0.7.3; capped `<0.8`). *In our lock* means the fix is released and installed,
so the entry is a candidate to close once its reproduction passes on the installed package (CLAUDE.md §8);
each row was re-run on 2026-11-07 and says what of ours can come out, and whose that is. *0.8.0 only* means released and not installed: the
mitigation stays until the 0.8 adoption. The registry-side entries (F87, F88, F92) are read in
`docs/UPSTREAM_REGISTRY.md`. This table is the liaison's reading on that day; each entry's own text keeps
its history.

| Entry | Upstream | Fix | Where it is |
|---|---|---|---|
| F287 | S224 | answered 2026-12-20 (`5a9b77d4`): **RM610**, a minor proposed (their pm sizes it) | Filed by the liaison on the lead's 0.12 adoption (`5240d88`): `enrich_expression` has no plan-only path, so our dry run (a client returning no pages) gets "the Atlas attributed no scored variant"; asked a plan entry point or `dry_run`. Our half: the dry run drops that warning by its exact prefix, pinned by a test, on `build/adopt-0.12` |
| F288 | S225, S228 | S225 answered 2026-12-20 (`5a9b77d4`): **RM611**, a minor proposed; worse than reported, a supplement that now differs from the file also reads "0 terms added"; stopgap: compare `model_terms.csv` coefficients with the supplement. S228 filed 2026-12-21 (the lead's `c47c320`): `groups` mixes written, refused, dropped and noted kinds; asked public name sets or per-kind counts. S228 answered 2026-12-21 (`8b2841be`): **RM615**, a minor proposed for 0.13 (folding with RM611 their pm's call): a kind for every group name written where the group is written, counts derived from it; `groups` unchanged; reproduced a noted indel listed under both `flipped` and the note. Interim: keep our hand-named split; `zero coefficients dropped` and `indel event needs review` keep their spelling; ENRICHER.md states the four kinds now | Filed by the liaison on the lead's 0.12 adoption (`e64e1c4`): `draft_model_terms` keeps only `added` from `append_partial_rows`' report, so a re-run reads like a first run and `differs`/`invalid` rows are unseen; asked the report on `SupplementDraftResult` |
| F289 | S226 | **RM612's patch half released in 0.12.1** (PyPI 2026-12-21, tag `6be71aa0`; its `verify_lanes` public call in 0.13), not in our lock. Before: answered 2026-12-20 (`5a9b77d4`): the sentence held; their probe found `cache verify` skips the `.env` `cache status` reads (a lane named only there verifies `absent`, exit 0): **RM612**, a patch, the public call its minor half. **Our half done** on `build/adopt-0.12` (`e885751`: `verify_caches` hands each lane `lane.resolve()`'s directory, so `.env` never decides; `cli_map` no longer abstains) | Filed by the liaison on the lead's 0.12 adoption (`e64e1c4`): `cache verify` locates lanes through the private `caches._ladder_dir`; `lane_status(lanes=[lane], locations={lane.name: None})[0].looked_in` reads as the same directory by the code, not by any doc; asked a sentence or a public call. Our half: `cli_map` marks `cache verify` not wrapped |
| F291 | S229 | filed 2026-12-21; taken the same night (653378548): reproduced on their main `f289a96a`, answered in their history (`b2a6694e`): **RM616**, a patch for 0.12.2 that stops reading the client's private state; the public counter and a typed `client` protocol are its minor half, sized into 0.13 (their `189866b8`). Unreleased. **Not blocking us:** registry client 0.39 floors only format, so our lock keeps compiler and enricher at 0.12.0; the lead pinned `just-dna-enricher!=0.12.1` (`cebf88f`, in v0.48.46). Lift the `!=` when 0.12.2 is on PyPI (tell the lead; issue #11 closes then) | Found by the liaison trying 0.12.1 on `build/adopt-0.12` (`972fd27`): RM606 makes `enrich_gwas` read `GwasCatalogClient._page_requests` off the client it is handed, so a substitute client raises `AttributeError`; our four injected-client tests in `tests/test_passes.py` fail, production (a real client or `None`) does not. Asked: a public `page_requests` beside `size_refusals`, or a default read with `requests_made=None`. Our side: nothing in code; upstream asks us not to carry the private name in a fake, so the adoption waits for their patch rather than taking it (lead told). Their list adds `study_ancestries_url`, which our fake in `tests/test_passes.py` already has |
| F292 | S230 | answered 2026-12-21 (`1836006e`): **RM618**, a patch proposed, our option 1: a column check when the snapshot is opened raises `EnsemblReferenceError` (`ClinVarReferenceError` for ClinVar, same gap). Wider than reported: a parquet snapshot directory leaks the same way, and `resolver.lookup_loci` too. Interim: catch `duckdb.Error` beside it, or keep the generic error. Release not named | Found by the lead building RM148 on `build/adopt-0.12`, reproduced by the liaison on enricher 0.12.1: `resolver.variants_in_region` on a `.duckdb` core whose `ensembl_variations` lacks a column raises a raw `duckdb.BinderException` from `_region_lookback`, where its docstring promises `EnsemblReferenceUnavailable` (a core with no such table raises `EnsemblReferenceError`). Asked: the typed error, or a docstring that says so. Our side: RM148's tool catches `EnsemblReferenceError` and lets the DuckDB error through as a generic tool error; no DuckDB import |
| F293 | S231 | CLOSED 2026-12-22 by the lead's re-run on 0.12.3 (`f44513f`, 653814101): `scaffold_module(kinds=[model_terms.csv])` creates `meta.csv` with its warning; RM619 in our lock (compiler 0.12.3), ships to authors in 0.48.52. Before: answered 2026-12-21 (`c0777e9d`): **RM619**, fixed on their main (`2a0ce6c6`), in the next compiler patch: `companions_for` gives `meta.csv` (an outcome row) beside `model_terms.csv`, and `model_terms.csv` plus `meta.csv` beside `score_references.csv`. Interim: scaffold `meta.csv` by hand as an outcome row. Unreleased | Found by the lead probing HIrisPlex on 0.12 (`docs/adoption/INTEGRATION_0_12.md`, RM162): `scaffold.companions_for(["model_terms.csv"])` (and `score_references.csv`) returns `[]`, while `compiler/scoring.py` refuses a model with no `meta.csv` outcome row, so the first validate after `scaffold_module` fails. Asked: a companion entry, or companions derived from `scoring`'s rule. Our side: nothing in code; `scaffold_module` passes through what `companions_for` says |
| F294 | S232 | answered 2026-12-21 (`c0777e9d`): **RM620**, a minor proposed; no class-model drafter yet, and their drafter docs now say a class model is authored by hand, so `module-start`'s current behaviour is right | Found by the lead probing HIrisPlex on 0.12 (`docs/adoption/INTEGRATION_0_12.md` gap 12): no drafter reads a class (`multinomial_logit`) model; `prs_supplement_draft` drafts one additive score. Asked: a class-model drafter or a sentence that none exists. Our side: `module-start` no longer offers `draft_from_supplement` for a class model (`build/integration-ledger`) |
| F295 | S233 | CLOSED upstream half 2026-12-22: RM622 in our lock (enricher 0.12.3); in the lead's live re-run on 0.12.3 (`f44513f`, 653818238) our own F295 refusal answers a workbook first, so upstream's message is not reached through our surface (both may stay, their word). Before: answered 2026-12-21 (`615e0746`): **RM622**, fixed on their main (`c2846d3e`), in the next enricher patch: before decoding, `draft-model-terms` reads the first 8 bytes (decompressed for `.gz`) and refuses a ZIP (`.xlsx`/`.ods`) or OLE2 (`.xls`) container by name, saying it reads a UTF-8 tab- or comma-delimited text table, optionally gzipped; the bytes decide, not the suffix. Docstring, CLI help and ENRICHER.md state the format. Unreleased | The tester's (`docs/dogfooding.md`): `prs_supplement_draft` opened a workbook `fetch_supplementary` saved as UTF-8 text and the decoder answered. Our half (a suffix check and a sheet-to-text step in `draft_from_supplement`) stays with the lead; upstream says both can stay |
| F312 (labelled F298 until 2026-12-22: that id is the tester's `compiled_by` finding, claimed nine minutes earlier) | S234 | CLOSED 2026-12-22 by the lead's live re-run on 0.12.3 (`f44513f`, 653818238): `validate_module(strict)` on a copy of hfe whose two rs1800562 rows say "compared with people who carry <other>" no longer fires `conclusion_names_other_genotype`; the control (another genotype, no comparison words) still fires. RM621 in our lock (compiler 0.12.3); #14 closes at 0.48.52. Before: **RM621 fixed on their main** (`b708f754`, a patch), in their next compiler patch, unreleased: close #14 and re-run the reporter's case when it is in our lock | answered 2026-12-21 (653603338, `f6b4373c`): our option 1, per token: a genotype that `compared with`/`to`, `relative to`, `versus`, `vs` or `than` introduces earlier in its clause (within 64 characters) is no longer another genotype, but still counts as the row naming itself; `against` left out. Same 10 real findings over 874,939 rows before and after; the warning's code and text unchanged. Options 2 (skip a baseline genotype) and 3 (per-row opt-out) declined, reasons in their history. Our issue [#14](https://github.com/dna-seq/just-module-creator/issues/14), filed by a module repository's seat, reproduced by the liaison on compiler 0.12.0 (trunk `2a0ce6c6` identical): `conclusion_names_other_genotype` (`conclusion._named_genotypes`) fires on a sentence naming the comparison group a row's figure is measured against ("compared with people who carry C/C"), 24 of 24 false on the reporter's module. Asked: a comparison-language context exclusion beside `haplotype`, or skip a baseline genotype, or a per-row opt-out. Our side: nothing in code; the warning is advisory, the reporter told to keep the sentences (`record_override` if wanted). Close #14 when the narrowing is in our lock |
| F297 | S245 | answered 2026-12-22 (their `227b1d70`, `6d8dbd85`): docstring half on their main for the next enricher patch; a per-id `replayed` field filed as **RM633**, a minor; sized by their pm 2026-12-22 (`35e66b19`): **0.14, candidate 1** (a new public field). `True` stays meaning dbSNP answered this run (option 1 refused: `_hint_status` reads it). Our `8dfc63c` wording confirmed right | Lead-sorted (653785233): `RsidStatus.live_asked` is True for a dbSNP batch the answer store replayed (`identifiers.py:882` at `v0.12.3`; the store sits inside `EutilsClient`, below the batch). Asked: a value for a replay, or a docstring that says True includes one. Our half: `rsid_live_asked`'s description points at `answer_usage` (`8dfc63c`, until 0.48.52). Finding in previous_issues.md |
| F290 | S246 | answered 2026-12-22 (their `6d8dbd85`): **RM634**, a minor; sized by their pm 2026-12-22 (`35e66b19`): **0.13, candidate 1**: the reword and a code `citation_not_open_access` in one release, so `quotes.NOT_OPEN_ACCESS`'s exact match stays valid until then and moves once, to the code | Lead-sorted (653785233): `lookup._check_availability` adds "a quote can only be checked against the abstract" as a finding (`lookup.py:1521` at `v0.12.3`), a prediction about the caller, wrong when it reaches PMC BioC. Asked: say what Europe PMC reported, and give it a code. Our half: our line replaces it when more than the abstract was read, matched by `quotes.NOT_OPEN_ACCESS` (`8dfc63c`, until 0.48.52). Finding in previous_issues.md |
| #15 (a request, no F: not our finding) | S248 | answered 2026-12-23 (their `e1a0828c`, 654164036): **RM648**, a minor proposed, for an even minor (0.14 or 0.16), unsized: an optional authored `heritability.csv`, one row per kind, closed `kind` and `status` (estimated, not estimated, not applicable), `low`/`high` both or neither, `pmid`/`doi`, `note`; an absent table states nothing. `ModuleInfo` refused: it sits outside `content_signature` | antonkulaga for just-dna-curation: no field for a trait's heritability (`ModuleInfo`, `ModuleSpecConfig` forbid extra keys), so a report cannot show it beside an odds ratio. Ours when it ships: parity (describe and voice). Close #15 when a release carrying it is in our lock |
| #16 (a question, no F) | S249 | answered 2026-12-23 (their `05f4c7b4`, 654169371): **reading (a)**, "the same claim" means the same finding; a lay wording may give a prescriber's action as a referral. Both `ConclusionRegisters` descriptions and SCHEMAS.md say so; ships with the next format patch. Our `module-voice` stands. Close #16 when that patch is in our lock | antonkulaga for just-dna-curation: may `conclusion_lay` ("the same claim") route a prescriber's dose instruction to the prescriber? Our `module-voice` drug row already teaches that; asked for the description to say which reading it means. Relay the answer on #16; if (b), our guide's drug row changes (the lead's) |
| #17 (a request, no F) | S250 | answered 2026-12-23 (their `55d9a293`, 654338273): **RM652**, a minor proposed: optional `species` (taxon id + binomial) on spec and manifest, a refusal where it contradicts a known assembly, a warning for an unknown build; absent-species reading is their pm's fork. Our candidate (refuse every non-GRCh38 build) refused, Principle 3. Correction: a non-GRCh38 build is declined (coordinate keys, resolution fill skipped, `fully_resolved` False), not resolved as GRCh38; what holds is that nothing refuses (`genome_build: banana` validates) | antonkulaga: a module cannot state its species. Ours: pass the field through once `describe_table` returns it; close #17 when a release carrying RM652 is in our lock |
| F326 (our half) | S48 (registry) | **Our half released in v0.48.61** (`f56323f8`, lead 654829910): `remote_derive`'s plan says split past the instance's cap and its argument refusals are not called spec failures. **S48 answered in the 0.44 preview** (`36f1858`, 654851790): `would_refuse` on each `check.json` pass entry carries the error a `planned` pass would get without `plan_only`, else `null`; `status` unchanged. Adopt with 0.44. Earlier: S48 committed by the registry 2026-12-24 (`13c29b1`, 654797498): confirmed by reading; an additive field or status, patch-sized; their pm places it. Before: filed 2026-12-24. Not blocking. | Tester `cb341d37` (654795727): on the polygon at 0.43.6, `POST .../derived?plan_only` answers `status: "planned"` for a 20,001 bp interval and names the 20,000 bp cap only in `detail`'s prose; the same call without `plan_only` is `422 expression_interval_too_large`. Asked: the plan carries the refusal it would get in a typed field, or a distinct status. Ours: F326 (how `remote_derive` reports the plan), the lead's |
| F316 | S46 (registry), S257 (compiler) | **S46 (a) DONE: the alphagenome leg reads `open: true` on both instances** (`GET /caches` 2026-12-24 10:40 UTC, registry 0.43.4 with the `atlas` extra; their correspondence 654636545 calls S46/F316 closed). **Residual: compiler RM665** (the lost `plan_only` estimate, 0.14), the only thing this row still tracks. Before: **CLOSED 2026-12-24 (the symptom), by the tester's live re-check on v0.48.59 against polygon 0.43.1** (`511bbc64`, 654552875): `registry_caches` reads the alphagenome leg `open: false` with `closed_because`, and `remote_derive` answers the pass `skipped` with the same sentence. The leg went closed with the instance's 0.43 upgrade; the reason text arrived with 0.48.59. **Residual: compiler RM665** (the lost `plan_only` estimate, 0.14), tracked here until it ships. Registry S46 answered in their history (`d06672a`, 654614428): (a), installing the `atlas` extra on the boxes, is placed for their lead's next patch, polygon first; they tell us when the leg reads open. Before: registry half live and in our release: both instances serve registry 0.43.1 (read 2026-12-24 03:09 UTC); v0.48.59 (`d5add7d9`) floors the registry at 0.43.0 and the lead saw `closed_because` on both closed polygon legs at 02:25 UTC; the tester re-probes it (654546435). Released in 0.43.0 (PyPI 2026-12-23 22:46 UTC): `GET /caches` reads `open: false` with `closed_because` where the server lacks the Atlas client, and the pass is `skipped` with that sentence. Half (a), installing `[atlas]`, their pm weighs (654490169). Compiler half RM665 open. Before: **both answered 2026-12-23.** Registry S46 committed (`e9808ed`, 654469552): no `[atlas]` extra is installed on purpose, so installing it is a deployment choice to reopen; making `proxy_live_legs` and `_expression` say open-but-unusable is theirs, their pm places it. Compiler S257 (`b449ce15`, 654470204): the plan refusing what the run refuses is deliberate (RM610, pinned by a test); the lost estimate is the defect, filed **RM665**, **sized 2026-12-24 into 0.14**, candidate 1: `ExpressionError` gets an optional `.result` with the estimate. Meanwhile a host prices a window as `(end - start + 1) * 3` SNVs at 1,091 SNVs/s. | The polygon lists the alphagenome live leg open (`REGISTRY_PROXY_ALPHAGENOME`) while every `alphagenome expression` derive fails "no Atlas client", `plan_only` and `live=true` alike (tester, `assets/remote_derive_plan_only`, 0.48.54). The 0.42 `planned` answer is unmeasurable on any instance we may probe. Ours: nothing; outcomes pass through verbatim |
| (the lead's, no F) | S258 (compiler), S47 (registry) | **CLOSED 2026-12-24: the maintainer answered [desk #972](https://github.com/fogbank-isles/desk/issues/972) with option 2 ("A: 2"), recorded as our D7 (`c9e77f64`): odd minors stay as they are and our one-minor pins stay; S47 withdrawn in the registry inbox the same day.** Before: S258 answered 2026-12-24 (`d2f37a93`, 654490294): both facts confirmed; the rule conflicts with their D24, so it is the maintainer's, asked on [desk #972](https://github.com/fogbank-isles/desk/issues/972) (odd minors contract-stable with a CI check / as now / even-minor readers tolerating the next odd minor's optional fields, their recommendation, 0.14 with 0.15 at the earliest). On silence nothing changes: keep our one-minor pins (D6). S47 committed (`a3bdd1c`), waits on S258. Before: filed 2026-12-23 by the lead, unanswered | Tic/tac: is an odd minor contract-stable against the even one before it? 0.13 was not (a 0.12 reader refuses its `VerificationRecord`). S47, contingent on S258: `contract_compatible` would treat 0.(2k) and 0.(2k+1) as one contract. The maintainer wants consumers pinned even-to-even; today's check makes that pin a 409 window at every odd release. Tracked against our D6 (format/compiler/enricher pinned to one minor, registry floored uncapped) |
| (issue #19, no F) | S259 (compiler), -lite handoff 2026-12-24 | **S259 answered 2026-12-24** (`514d71dc`, 654502680): confirmed, filed **RM669** (a minor, proposed): on their CPIC snapshot 53 ambiguity positions in 21 haplotypes of 5 genes, both cases reproduced. Recommended: a new optional table of open positions (haplotype, position, allowed bases decoded from the code), written by the CPIC drafter where it skips today, the matcher contract beside `requires_callable`'s. Widening `HaplotypeRow.allele` to R/Y refused (a 0.13 reader would match `R` literally and stop calling `*2`). Ours: **RM184 released in v0.48.59** (`d5add7d9`): `draft_from_cpic` returns `dropped_positions` and logs each once to `logs/authoring.log` (CYP2C19 `*2`: rs12769205, rs58973490, rs3758581); residual RM669. -lite handoff unanswered. Before: filed 2026-12-24, unanswered | CPIC IUPAC positions (`R`, `Y`) on a star allele are skipped by the enricher's CPIC drafter (`HaplotypeRow.allele` takes plain bases) and the module carries nothing there; just-dna-lite's `phenotype_caller._allele_at` reads an unlisted site as reference (at `bb14ee7`), so "either base" is matched as "reference". Filer's sweep: 8 of 162 CPIC haplotypes, 31 positions (CYP2C19 `*2`, SLCO1B1 `*45` at rs4149056). Asked: a way to state an unconstrained or allowed-set position; the drafter writing it; -lite honouring it. Ours: nothing; `draft_from_cpic` passes `skipped` through |
| (the lead's, no F) | S253 (compiler; filed by just-dna-registry's correspondence seat) | **RM658, a minor, decided 0.14** (their pm 2026-12-23): a field, not a finding kind: one outcome per scored allele (`above` / `below` from the snapshot, `straddles` while unresolved, the Atlas's side once refined), each with the tier that answered and its number (the snapshot's PHRED interval, the refined PHRED under `declared_use`); an allele the Atlas could not be asked about stays `straddles`. Not in our lock | With `threshold` set, `check_variant_impact` puts every scored variant in `decided` whatever its side, and `_refine` keeps the Atlas's label and drops the PHRED it returned, so a caller learns how many variants were scored and never on which side; a refinement spends the caller's key for an answer that is discarded. Ours: since v0.48.59 (`839cb367`) `VariantImpactReport.refined` no longer says "resolved" and its description names RM658; adopt the field at 0.14 |
| (upstream's own, no F) | RM754, RM753 (compiler, theirs) | CLOSED 2026-12-28: enricher 0.15.1 in our lock and the guard out, both in v0.48.68 (`09c10531`); the tester rechecks F333 on the installed copy. Before: **Released in enricher 0.15.1** (PyPI 2026-12-27 20:47 UTC, tag `v0.15.1`; format and compiler stay 0.15.0), **not in our lock** (0.48.67 installs enricher 0.15.0). A CPIC row keyed on CYP2C9 and HLA-B now drafts no drug row and names HLA-B as partner; new public `CpicClient.recommendation_scope` / `CpicSnapshotClient.recommendation_scope`; the `cpic` snapshot is rebuilt and republished after the patch, so a released enricher reading it stops drafting the bad rows too. Close when 0.15.1 is in our lock and the guard is out (the lead's); the tester re-drafts the rehearsal (all seven versions yanked by the lead, 655558916). Before: **Open, high** (655433523, 655432509; 2026-12-27): RM754, a CPIC draft counts a recommendation's genes from `phenotypes`, which omits HLA genes, so CYP2C9 phenytoin/fosphenytoin rows keyed on CYP2C9 and HLA-B pass as CYP2C9 alone ("No adjustments needed", strong) and HLA-B*15:02 "do not use" is dropped; the published `cpic` snapshot has it too. RM753: CPIC's live API returns `implications` as a string on 513 rows and enricher 0.14.4 refuses it (73 of 109 drugs fail live). Both ship in 0.15.1, right after 0.15.0. Answered: our only such module is the polygon rehearsal `test-sheep/test_clawbio_pgx_cyp2c9@0.1.0` (12 rows, no HLA-positive row; 655433793). Lead told (655433814). | None in code: `draft_from_cpic` passes upstream's rows through. Until 0.15.1 is in our lock, draft and publish no phenytoin or fosphenytoin rows from CPIC; a skill warning is the lead's call. |
| F330 (upstream half) | S277 | CLOSED 2026-12-28: the corrected docstring is in enricher 0.15.1, our lock from v0.48.68. Before: **Fixed on their main 2026-12-25** (`2486b4e0`, 654917358), ships with their next patch; docstring only, nothing of ours waits. Before: filed 2026-12-25: `LaneVerification`'s docstring says only a failed lookup leaves `looked_in` unknown, while `verify_lanes` names the ladder directory even when the lookup fails (every lane error is an `OSError`). Docs fix asked; our half fixed by the lead (`ea6af177`). Low. | Tester `621e1306`, asset `assets/verify_caches_unknown_directory`; lead 654901476. |
| (lead, polars deprecation) | S280 | CLOSED 2026-12-28: released in enricher 0.14.3, our lock holds 0.15.1 from v0.48.68 and both `.explode` calls name `empty_as_null`. Before: Confirmed 655132731. Filed 2026-12-26 (liaison, from the lead's 655131365): `gwas_catalog_build._ancestry` calls `.explode(_CATEGORY)` without `empty_as_null`, so polars 1.x raises a DeprecationWarning in our suite. By our reading the output does not move under 2.x. Low priority, nothing filtered on our side. |
| F337 (upstream halves) | S50 (registry), S287 (compiler, filed by the registry's correspondence seat) | **S50 DEPLOYED 2026-12-28: registry 0.45.2 on both servers** and measured on the polygon by the tester the same evening (655875095): a PNG named `.jpg` is `422 invalid_logo`, an aligned PNG is accepted. RM764 still open. Before: **S50 filed 2026-12-28** (655810912), **answered and fixed on their main the same day** (`fd28fe4`), for registry 0.45.2: bytes that are not the image the name says are `422 invalid_logo` (a JPEG named `.png` too), and the part is bounded by `max_upload_bytes`, `413`. A spec's own logo at publish they leave to the compiler. **S287 = RM764**, a minor, decided: a warning in 0.16, a refusal at 1.0 (655818418): `ancillary_errors` checks a logo's extension only, so text named `logo.png` compiles under `strict`. Our half (`registry_amend_version` reads the bytes first) is released in v0.48.69 (`8ecf9931`). Close S50 when both servers refuse such bytes; RM764 with 0.16. | Tester `b34ae739`, asset `assets/logo_amend_any_bytes`. |
| F341 (upstream half) | S51 (registry) | **S51 answered 2026-12-29** (`5c86b0f`): confirmed, sized into registry **0.46**, no date (656379640). **It also moves a rule our texts state:** from 0.46 production refuses a new organisation's or account's own `test-` handle unless `allow_test_data` is sent, so `registry_create_org`'s note (F339), `registry_register`'s and `module-publish`'s row (F341) change with that adoption; the organisation's claim gets the personal claim's rule, with `allow_test_data` on the body and on `RegistryClient.create_org_namespace`. When it ships, ours may pass the flag through. They measured both ways out: a publish with `allow_test_data=true` and a rename (the old name stays an alias for good). As filed: in production mode `POST /orgs/{org}/namespaces` grants a `test-` namespace (`201`) that the personal claim refuses (`422 test_data_on_prod`), and a plain publish into it is then refused. Reproduced in process on their `v0.45.2-9-g7c53945`, not on production. Our half: `registry_create_org_namespace` refuses the name for production before the call, and stays whichever way they decide. Close when the fix is deployed. | Lead (655988715), read in 0.45.2 while fixing F341. |
| F343 (upstream half) | S52 (registry) | **DONE: released in registry 0.45.3 and served by both instances as of 2026-12-31 23:27 CET** (read in their source at the tag; not driven here). **S52 filed 2026-12-29**, low, answered 2026-12-30 (`f593073`): the rename of an account or a namespace into `test-` warns, dry run included, and refuses nothing. They correct our reading: modules in the account's unprefixed namespaces are kept unless the operator passes `--include-prod-namespaces`. As filed: on the polygon an account rename into `test-` answers `warnings: []`, though `purge-test-data` then deletes that account with its keys and every namespace it owns. Production refuses the same rename and says why. Asked for a warning, never a refusal, on a test instance. Our half (the rename tool's description, `module-publish`'s prefixing rule) is the lead's and waits on nothing. | Tester `a29d927d`, asset `assets/rename_dry_runs_polygon`. |
| F346 | S53 (registry) | **DONE: released in registry 0.45.3 and served by both instances as of 2026-12-31 23:27 CET; the tester's two probe cards read right on the polygon** (`test_card_older_line` 0.2.0 is CC-BY-4.0, `test_card_after_yank` 0.1.0 is CC-BY-SA-4.0), corrected by the server's start, and the tester's fresh publishes, deletes, yank and unyank of 2027-01-01 all hold (`68ac9300`). **S53 filed 2026-12-30**, medium, answered the same day (`68cc114`, 656570150): the card follows `latest_version` through publish, yank, unyank and delete; the readme changes only with a publish or an amend of the latest version, so after a yank or a delete of it the readme is amended by hand. `module-revise`'s "published last" line (`e59a0d32`) is now out of date, the lead's to change. As filed: publishing a patch to an older line rewrites the module card (title, description, licence, README) from that patch while `latest_version` stays, and deleting the patch does not restore it, so search lists the current version under another version's licence. A yank of the newest version does the same (measured, `7c40db02`, added to S53): the version people fall back to is listed under the withdrawn one's licence. Cause read at their `3bb908f`: `upsert_module` writes the card from the manifest last published, `recompute_latest` moves only the version. Asked that the card follow the version `recompute_latest` picks. Our half (`module-revise` says the card comes from the newest spec) is the lead's and waits on nothing. | Tester `97c6a507`, asset `assets/older_line_rewrites_card`. |
| F334 (upstream half) | S285 | CLOSED 2026-12-28: enricher 0.15.2 is in our lock from v0.48.69, and on that lock a fake key records `skipped: no_credential` with no finding. Before: **Accepted 2026-12-27 as RM756, sized: the next enricher patch after 0.15.1, ETA 2026-12-31** (655604613). **Released 2026-12-28 in 0.15.2, with RM760 (a restricted key; a disabled one may still read as a refusal), not in our lock yet.** Measured on a trial lock the same day: a fake key records `skipped: no_credential`, `subjects: 0, findings: 0` (compiler `f7c0edbd`/`49b36a01`, 655580111). (a) No: a rejected key returns gRPC `INVALID_ARGUMENT` "API key not valid", typed `AtlasRefused` like a one-variant refusal; its trailer's `google.rpc.ErrorInfo` `API_KEY_INVALID` is what the fix keys on. (b) Yes, `no_credential` widened (same remedy, no new member, no old-reader break): stop at the first rejection, write `skipped: no_credential`, no `refused` finding. Their correction: arm 3's `subjects: 1` is the snapshot leg's local comparison, not nothing. Unreleased. Before: filed 2026-12-27 (655578562): a key the Atlas rejects records `skipped: null` and one `refused` finding per row; no skip member fits by its gloss. | Tester `ecb8a56f`/`9b998aeb`/`98da6035`, assets `assets/avi_refused_key`, `assets/surface_0_48_67`. Our half (the `next_step` sentence) fixed in v0.48.67. Close when RM756 is in our lock and the record reads `no_credential`. |
| (tester question) | S271 | CLOSED 2026-12-27: RM689 released in 0.15.0, in our lock from v0.48.66; the tester measured `skipped: "no_credential"` on the installed 0.48.66 with an empty key (655554841, `570cae11`), so our verbatim pass-through is now the honest record, nothing to take out. Its sequel, a key the Atlas *rejects* recording `skipped: null` with one finding per row, is filed as S285 (2026-12-27; our half F334). Before: **Accepted 2026-12-25 as RM689, placed in 0.15** (compiler `6a3adccd`, pm `1244da4a`; 654832759, 654860262), recommending a member such as `no_credential`; our interim (pass the record through verbatim) confirmed. The rider is done: ENRICHER.md now says `rsid_currency`'s release is null by design. Before: filed 2026-12-25: a run with egress and no `ALPHAGENOME_API_KEY` writes `skipped: "offline"`, whose gloss says the run had no egress; RM242 chose `offline` deliberately, the note weighs `not_permitted`'s precedent and asks a member, a fixed gloss or a doc line. Carries the rider: `rsid_currency`'s `release` null by design, said only in a code comment. Low; nothing of ours blocked. | Tester `88d1a65e`/`ed9876a7` (654823581, 654824833), asset `assets/avi_knot_straddle`. S256's `variant_impact` `ran()` half stays unverified (needs a key). |
| F315 | S256 | **CLOSED 2026-12-24: released in 0.13.1, in our lock and in v0.48.60** (`a9d4e803`). The tester's online re-run (`7623f644`, 11:42-12:00 UTC, both lane states, `assets/dbsnp_withdrawn_rsid/f315_0_48_60.json`): the `rsid_currency` record's `detail` names `rs2152382691`, *"1 merged: rs332 → rs121909001; 1 withdrawn: rs2152382691"* with the `dbsnp_history` lane and *"… 1 rsid_served_without_placement: rs2152382691"* without it; the 0.48.59 control in the same hour still reads `null`. The record's `release` stays null on purpose (enricher `verification_records.py`, the rsID-currency arm: dbSNP has no service-wide release to name). Before: **RELEASED in 0.13.1 and in our lock on main** (the lead's `d07c0ca1`, 2026-12-24, merging the probe). Open only for the online re-run of our asset; the tester's. Before: **RELEASED in 0.13.1** (PyPI 2026-12-24 07:44 UTC, tag `v0.13.1`), not yet in our lock: probe `liaison/upstream-0.13.1` `99ae4982`, handed to the lead; the online re-run of our asset follows the lock. Before: **fixed on their main as RM662 (`5f806cea`), unreleased: a patch for enricher 0.13.1**, our (a): the online `rsid_currency` record names its rsIDs in `detail`, grouped by dbSNP state (for our asset: `1 withdrawn: rs2152382691`); `variant_impact` got the same fix; a guard fails on any `ran()` without `detail=`; no digest moves; the compile sentence unchanged; records written before 0.13.1 keep null until the next online enrich (654442893). Before: filed 2026-12-23, unanswered | `compile_module`'s `verification_findings_recorded` says *"Read the record's `detail` for which rows"*, and the online `rsid_currency` record is written `detail: null` (every other record carries one; its own offline record does). Enricher `enrich/verification_records.py` (the `ran` arm) and compiler `compiler/manifest.py` (the sentence), unchanged at their `main` `b1de55d7`. Asked: a `detail` through `verification.examples` (preferred), or a sentence naming `resolution.csv`'s `rsid_status`. Ours: nothing; the warning passes through verbatim |
| (the lead's, no F) | S252 | accepted as RM656, a minor, proposed (not yet placed) | `symbolic_deletion_spellable` (RM601) reaches only the log: `_warn_spellable_deletions` returns nothing and `EnrichmentResult` has no field for it, so `enrich_module` cannot show or count it (the lead 654421622; filed by just-dna-registry's correspondence seat, same ask: a result field as `rsid_warnings` was done). Ours: `SYMPTOMS.md` says server log only until it ships |
| (the lead's, no F) | S255 | **CLOSED 2026-12-24: released in 0.13.1 and in our lock on main**; the lead's `d07c0ca1` re-pins both tests to 63. Before: **RELEASED in 0.13.1** (PyPI 2026-12-24 07:44 UTC), not yet in our lock: on the probe `99ae4982` exactly our two pins fail as foretold (`test_an_interval_dry_run_prices_and_asks_nothing`, `..._hears_the_min_score_it_was_given`: 63, not 60). Before: **fixed on their main as RM659 (`5431e51c`), unreleased: a patch for enricher 0.13.1** (654420042: the plan now counts `end - start + 1`; HFE plans 63, a one-base window 3). Our pin 60 goes to 63 when 0.13.1 is in our lock; they say when it is on PyPI. Before: filed 2026-12-23, unanswered | enricher 0.13 `enrich_expression(plan_only=True)` prices a window as `end - start` (HFE 6:26092903-26092923 plans 60 SNVs; the live Atlas query answered 63, 21 inclusive bases; a one-base window plans 0). Ours: RM180 takes upstream's plan; `test_an_interval_dry_run_prices_and_asks_nothing` pins 60 and goes red at their fix, then re-pin |
| F301 | S238 | **correction 2026-12-24** (`374b9660`, 654503805): HLA `*57:01` is not refused by the format (`hla_allele_refusal` accepts IPD-IMGT/HLA names of two to four fields; `*5701` or `*58` is what it refuses); RM625 (0.14) writes accepted HLA names as `allele_function` rows. Before: answered 2026-12-21 (their `aeb68424`): RM625; **sized 2026-12-21 into 0.14** (the even minor after 0.12, candidate 1, their `07eab543`), not built; ask 3 (names with a space: `A- 202A_376G`, `B (reference)`, the `rsN reference (C)` names) goes to their 0.14 interview (their desk #909; the pm's default drops the space, `B (reference)` → `B(reference)`). Recommended rule: verbatim when the name fits the pattern and holds no `/ , ; \| &` and no `≥`; measured there: G6PD 138 function rows, 142 haplotype rows, 9,591 diplotype pairs, compiles `--strict`, no reference allele (`B (reference)` has a space); CFTR gains up to 102 legacy names. Meanwhile hand-authoring stands | Found by the lead (measured 2026-12-21, `30a3c87`'s notes), reproduced by the liaison on enricher 0.12.0 with the provisioned CPIC lane: `just-dna-enricher draft --gene G6PD --use non-commercial --offline` writes no table (567 per-allele skips, 17,578 diplotypes skipped as legacy or alias names, 187 haploid calls under RM269). 138 of G6PD's 187 CPIC names already match `HAPLOTYPE_NAME_PATTERN` as written (`Aachen`, `A`, `202G>A_376A>G_1264C>G`); RM253's reason (alias lists, where `&` would claim a compound) covers only part of the 49 with whitespace. Asked: write a name the pattern accepts verbatim, any gene; else say which names are wrong and why; size the whitespace spellings separately. Our side: `allele_function.md` tells the author to hand-author G6PD from CPIC's table (`e657588`); nothing in code |
| F300 | S236 | text fix on their main (`acdd42ab`, docs only, uncut): closes when a release carrying it is in our lock | answered 2026-12-21 (653597766): by design, `enrich` writes `authority=dbsnp` on two rows (`enrich/orchestration.py`: `from_unsupported or src == "dbsnp"`): a live placement over the history lane's withdrawal (`source=dbsnp`, release withheld) and the history lane's own placement of an id dbSNP archived as unsupported (`source=cache`, `dbsnp_history_release` named, offline too); ENRICHER.md already said so, only `INTEGRATION_0_12.md` said "live", and its RM519 bullet and step 3 now name both and say `source` tells them apart. Our `resolution.md` names the second row correctly; whether it names the first too is the lead's (RM162, ledger gap 9). Found by the lead (`9d93da0`), reproduced by the liaison on enricher 0.12.0: `INTEGRATION_0_12.md` (RM519 bullet, consumer step 3) says `authority=dbsnp` marks a live placement over the history lane's withdrawal, but an offline `enrich` writes `authority=dbsnp`, `source=cache`, `rsid_status=withdrawn`, `source_release=dbsnp_157` for rs2152382691 (`assets/dbsnp_withdrawn_rsid`). Asked: the doc names both producers, or says `source` tells them apart. Our side: nothing in code; anything here branching on `authority` must read `source` too |
| F303 | S240 | CLOSED 2026-12-22 by the lead's live re-run on 0.12.3 (`f44513f`, 653818238): Cho 2024 ST3 with `columns=["start="]` accepted, "fields left unread: 1 (start)"; RM627 in our lock (enricher 0.12.3). Our `ignore_columns` stays: it drops any column, not only a bound field. Before: answered 2026-12-21 (their `78b0a13c`, reproduced at `189866b8`): **RM627**, **sized a patch** (their `d7d2678c`, 2026-12-22; release not named): `--column FIELD=` means "not read, by alias either", every refusal kept, the result naming fields left unread beside `columns dropped`. Unmeasured, noted in RM627: with no `--column`, `Position` binds `start` while `Chromosome` binds no `chrom`, so a GRCh37 start is written alone. Our `ignore_columns` stands meanwhile | Upstream half of F303 (resolved here, `docs/previous_issues.md`). `prs_supplement_draft._columns` binds an unnamed field by `_ALIASES` and refuses an empty `--column start=`, so a GRCh37 `Position` cannot be left unread: Cho 2024 (PMID 38658550) Supplementary Data 3, 267 of 270 stubbed `prs_supplement_locus_mismatch`. Asked: accept `--column FIELD=` as "not read, even by alias" (refused for `effect_allele` and `coefficient`). Our side: `draft_from_supplement(ignore_columns=)` drafts a trimmed copy (`7ef65f6`): 179 forward. Asset `assets/supplement_strand_and_build` |
| F304 | S241 | answered 2026-12-21 (their `1f0f65ea`): **RM628**, **sized into 0.14**, candidate 1 (their `d7d2678c`, 2026-12-22): a public `published_release(lane) -> str \| None` (could-not-ask raised) and a closed `cause` on `CacheFileVerification` carrying the Hub's label on another-release rows. Caution: the reason fires when the listed `release.json` digest moves, not the label. Meanwhile our re-pull advice stands, the sentence unmatched | Found by the lead in RM165 (`31be1f2`), measured on enricher 0.12.0 against this machine's `clinvar_2026-11-29` lane (26 of 26 files `cannot_say` with "The hub publishes another release than the one on disk."); confirmed by the liaison in the installed package and on their main `331412e1`. Asked: (1) a public reader of the release the Hub publishes for a lane (today only `download._published_release_label` / `_FollowHub`, private), so `provision_caches`' dry-run plan can say a held pulled lane differs without pulling; (2) that reason as data (a constant or a field), not prose. Our side: the plan row does no comparison; `verify_caches`' step names the re-pull beside every `cannot_say` reading without matching the text |
| F305 | S242 | **Parts 1 and 3 released in 0.12.3, in our lock** (placement from `resolution.csv`, the rsID label); **part 2 (`unplaced`) open, in their 0.13**. Our side again (the lead's `0df75b2`, 653821816): upstream 0.12.3 still answers an rsID-only row it cannot place `absent_from_snapshot`, so `check_variant_impact` reports it as `absent_rsid_only` and says it cannot tell looked-up-absent from never-looked-up; a test on an unresolved row goes red when 0.13's reason lands. Before: answered 2026-12-22 (their `61a6267a`, reproduced at `40b02f63`): **RM630**. Reading placement from `resolution.csv` plus the overlay (as `identifiers._variant_chromosomes` does) and an rsID label: **a patch proposed**; an `unplaced` reason: **a minor proposed** (a new reason member). **Sized by their pm 2026-12-22 (`65e84ad1`): parts 1 and 3 (placement from `resolution.csv`, the label) a patch on their main, release not named; part 2 (`unplaced`) into 0.13.** Correspondence names the releases. Correction: `subjects` counts variants, not rows, so 12 is right here (rs1800562's two genotype rows are one subject). Not a regression; does not block 0.12 | Found by the lead building RM175's `check_variant_impact` wrapper, confirmed by the liaison in the installed enricher 0.12.0 and unchanged on their main `855f08ce`: `alphagenome_check.read_local_scores` skips a row without authored `chrom`/`start`/`ref`/`alts` and never reads `resolution.csv`, so on `hfe_hemochromatosis` (13 rows, 11 rsID-only, 12 placed by `resolution.csv`) 2 are decided and 11 come back `absent_from_snapshot` though never looked up, all under one label `None:None >`, so `subjects`=3 is attested for 13 rows. Asked: placement from `resolution.csv`, a distinct reason for an unplaced row, a label that keeps rows apart. Our side: the tool's report states the limit; no workaround |
| F306 | S243 | CLOSED 2026-12-22 by the lead's live re-run on 0.12.3 (`f44513f`, 653818238): `enrich_facts(passes=["frequencies"])` on a copy of `metaprs_cad`, 7861 rows, 688 covered, 293 missing, nothing `unreachable`; RM631 in our lock (enricher 0.12.3), reaches authors in 0.48.52. Before: **merged on their main `a5c18c3f` for enricher 0.12.3** (correspondence 653766068, 2026-12-22; not on PyPI yet; the frequency and constraint passes still raise on the message). Before: answered 2026-12-22 (their `440fea92`, reproduced live at `35193d67`): **RM631, a patch proposed, high** (no workaround on 0.12.x; a one-rsID call for rs334 raises too). Both our repairs refuted by probe: pathless errors come back out of alias order, and matching it as an absence would record rs334 `not_found` silently. Their fix: a batch carrying a pathless "Multiple variants found" sends every unanswered null node to `variant_search`. Their lead places the release. Meanwhile our `unreachable` reading is the honest one | Found by the lead building RM176, confirmed by the liaison in the installed enricher 0.12.0 and unchanged on their main `35193d67`: gnomAD now answers a multi-allelic rsID (`rs334`) with a **pathless** "Multiple variants found", which `gnomad._errors_by_alias` files as fatal, so `resolve_rsids` raises `GnomadError` before its `variant_search` reroute runs and the batch's good rsIDs go with it. Through our surface: `enrich_facts(passes=["frequencies"])` on a copy of `metaprs_cad` (510 rsID-only model terms) reports the pass `unreachable` (`FrequencyUnavailable`), an outage where nothing was asked. Asked: classify that message per subject (by alias order, or by message) and a test on a pathless reply. Our side: nothing changes until it is in our lock |
| F307 | S244 | answered and fixed on their main 2026-12-22 (`fe88d003`), a patch for the next enricher release, not on PyPI: the warning names `cache pull --only alphagenome_avi` first, keeps `alphagenome build --input` for a holder of the source; the sentence is the skip record's `detail`, so no digest moves | Found by the lead auditing RM178 (finding 3), confirmed by the liaison in the installed enricher 0.12.0 and unchanged on their main `591360bc`: `check_variant_impact`'s `no_reference` warning says the AVI snapshot "is never fetched" and names only `alphagenome build --input`, while `ensure_alphagenome_avi_snapshot` (RM198) pulls the built snapshot from the Hub (`cache pull --only alphagenome_avi`); only the 88.5 GB source is behind the sign-in. Asked: name the pull in that sentence. Our side: our reading names `provision_caches(lanes=["alphagenome_avi"])` since `d9afa3a`, and our next step calls upstream's sentence the older one, so nothing of ours turns red when it changes; nothing comes out |
| RM167 | S239 | **U+2212 fold released in 0.12.3, in our lock**: in the lead's live re-run on 0.12.3 (`f44513f`, 653818238) Bell 2021 SD2 Ferritin with U+2212 drafts 40 terms (22 forward, 18 stubs), the same as ASCII. **Packed-coefficient half open**: 0.14 as `--packed FIELD`; our `save_estimate_column` stays until it ships. Before: answered 2026-12-21 (their `78b0a13c`, reproduced at `189866b8`): **RM626**; sized (their `d7d2678c`, 2026-12-22): the U+2212 fold a patch, the packed-coefficient half 0.14 as `--packed FIELD`; release not named. The U+2212 fold is a patch proposed (every numeric cell the drafter reads: `coefficient`, `frequency`, `start`; U+2212 only, a leading en dash stays refused as a range separator). The packed cell, our shape 1, is its minor half for their pm to size, adding `lower ≤ estimate ≤ upper`; the interval is checked, then dropped (`ModelTermRow` has no column for it). Our `save_estimate_column` stands meanwhile | `prs_supplement_draft` refuses a coefficient packed with its interval (`-0.12 (-0.14, -0.097)`) and a typeset minus (U+2212), both `float_parsing` on `ModelTermRow` (measured on enricher 0.12.0). Bell 2021 (PMID 33536631) Supplementary Data 2: 84 of 86 `invalid coefficient`. Asked: an explicit packed-column option under a stated grammar (not a lenient parse), and folding U+2212. Our side: `read_supplementary(save_estimate_column=, save_keep_column=, save_keep_values=)` (`2623773`): Ferritin, 0 to 40 terms of 42. Asset `assets/supplement_draft_workbook` |
| F284 | S220 | **RM584 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM584, sized 2026-12-20 by their pm (`0522ac3f`) for **0.13**, not a patch, because we and the registry carry the sentence verbatim (new words listed in `INTEGRATION_0_13`; the pinned phrase and the warning code stay): one remedy per case, corrected 2026-12-19 (`01d094a1`) from two cases to seven readings: no table read (no `resolution.csv`, `--no-resolve`, a non-GRCh38 build, the call sites to pass which), a table with no row for the key (allele rejection, disputed placement, an unreachable link, a row newer than the run; the aggregate points to `enrich --strict`), and a row the compiler rejects (points to strict's locus refusal); `ensembl_cache=` gone; candidate 1 (a row or status for a rejected rsID) refused under their *answered-is-not-absent* rule; the phrase `have unresolved genomic positions after resolution` and the `unresolved_positions` code stay pinned | answered 2026-12-19 (`ae96a4d4`); `enrich --strict` already refuses such a row in the right words (pinned since 0.8). Filed 2026-12-19 by the liaison, on the lead's handoff (`c32091c`): strict's `unplaced_refusal` prescribes `ensembl_cache=` or no-strict for every unplaced row, including one enrich diagnosed as an allele mismatch and wrote no row for, so the compiler cannot tell it apart. Reproduced offline with their enrich and compile CLIs on 0.11.0 (`rs429358 A/G`). Asked: name the remedy by cause; else make it conditional; at least drop the deprecated `ensembl_cache=`. Our half (a blocking line under the refusal in `registry_check`) on main |
| F285 | S221 | **RM592, RM595, RM596 released in 0.12.1** (PyPI 2026-12-21 ~01:00 UTC, tag `6be71aa0`), not in our lock (adoption waits on registry 0.39); RM593 and RM592's counter, RM594 still open. RM595 as shipped differs from the interim below: the drafter copies each site's base from the one allele that states every site of the gene (CYP2C19: `*38`), not from `*1`, leaves `ref` empty with one warning when none or several qualify, and appends without touching older rows, so a module drafted before 0.12.1 keeps its nulls until re-drafted; RM596's phase check then fires on CYP2C9's `*1/*71` against `*10/*12`. Before: answered 2026-12-20 (`f8a62f4f`, one line corrected in `4b80e220`, placed in `896ca73f`), on their main, nothing on PyPI: first patch after 0.12.0 carries RM592's `detail` sentence (the enricher's reference-allele record names rows with no base), RM595 (the CPIC drafter writes CPIC's own base into `ref`; a seqrepo fill was refused) and RM596 (their phase-ambiguity check reads only an authored `ref`, so it is blind on any CPIC draft: `*1/*71` against `*10/*12`); RM593 (compile warning per null-`ref` site) in 0.13; RM592's typed counter and RM594 (reachable pairs in the manifest) in the even minor after 0.12. Corrections: the six live-rsID rows do carry a REF in their Ensembl lane, so S127's split does not sort the ten; rs9332131 is a silent several-loci branch they reproduced alone. Interim (theirs): copy each site's `*1` base into `haplotypes.csv` `ref` at every site, not only the null ones (89 of 89 verified against GRCh38 on main; untried on 0.11.0). Re-run when the patch is in our lock | Our issue #9 (an author's report), on the lead's handoff: a `haplotypes.csv` site with a null `ref` makes every haplotype not listing it unplaceable under S118's unlisted-site-is-`ref` rule, and enrich, strict compile and `registry_check` all read green. Reproduced on 0.11.0: CYP2C9 in the statin module, 12 of 88 sites null (ten resolved rows with no base, two indels whose authored start did not join their resolution row), 1 of 93 alleles placeable, 1 of 2,850 pairs reachable; `cyp2c19_star_alleles` plus one invented coordinate-only site, 1 of 595. Asked: the enricher counts and names rows left without a base (after S127); the compiler warns per null-`ref` site with the haplotypes and diplotypes it strands (not S118's declined warning), including the indel case; a reachable-diplotypes stat. Evidence in `data/interim/issue9/`. Our half: RM155 (`audit_module` names the sites) |
| F280 | S216 | **RM582 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM582, a patch, proposed (their pm sizes it; the reader keys through the drafter's translation, the drafter's spelling stays); unreleased, ships no earlier than 0.12.0 | answered 2026-12-19 (`ff3b9211`): reproduced offline on their main; stopgap in the reply. Filed 2026-12-19 by the liaison: `pgx_draft` strips the space in CPIC's `c.1905+1G>A (*2A)`, so `_read_cpic` cannot match the drafter's own row (14 DPYD alleles). Our half (the shortfall in `next_step`) released in 0.48.41 |
| F281 | S217 | **RM580 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM580, a patch, proposed (the text half; the leg's shape open, three candidates); unreleased | answered 2026-12-19 (`ff3b9211`): measurement widened, DPYD by variant adds 81, 517 comparable alleles, none differs; the GeneFocus sentence verbatim at PMC7769975. Filed 2026-12-19 by the liaison: `pgx.py` calls PharmVar independent of CPIC and builds the tautology skip on it; PharmVar's GeneFocus (PMID 32602114) says it shows CPIC's function, 528 alleles identical. Our half (the texts say one opinion) released in 0.48.41 |
| F282 | S218 | **RM581 released in 0.12.0** (PyPI 2026-12-20, the re-cut); **rerun by the lead on `build/adopt-0.12` (`5240d88`): holds**; closes when the adoption is released. Before: RM581, a patch, proposed (PharmVar's absence read as `None`, an unknown word withheld with a note); unreleased | answered 2026-12-19 (`ff3b9211`); on 0.48.41 their `verification.json` still counts CYP3A4 *22 as a finding (the tester): the check to rerun when 0.12.0 is in our lock. Filed 2026-12-19 by the liaison: `_read_pharmvar` reads "function not assigned" as a value, so an ungraded allele is a conflict and a finding. Our half (`unassigned`) released in 0.48.41 |
| F277 | registry S43 | **CLOSED 2026-12-26: released in v0.48.64** (`3be3414a`, the lead's 655136153): registry 0.44 serves each source's licence as `licence` on the lane routes, and `registry_lane_lookup` reads it as `source_licences`. Before: `terms` documented as the declared-use gate in registry 0.38.6 (deployed on both instances 2026-12-19); the licence itself waits on compiler RM583 (their S219), sized 2026-12-20 by the compiler's pm as candidate 1 (a `CacheLane` field of licence keys, served beside `terms`) for the even minor after 0.12; the registry serves it in the release adopting that minor (their correspondence, 653331537) | answered 2026-12-19 (`a89816f`): their S29 answer was wrong; `titles_as_quotes` wording taken as written. Until RM583 ships, `terms: null` on a lane says nothing about its licence. Filed 2026-12-19 by the liaison: `/lanes` serves `CacheLane.terms` (the declared-use gate) as the licence, so CC BY and public-domain lanes read `terms: null`; also asks `titles_as_quotes`' description to say it holds only where text was retrieved (the lead's note). Our half (the texts) on main since 2026-12-16 |
| F278 | registry S44 | CLOSED 2026-12-21: the tester's recheck on the polygon (registry 0.39, plugin 0.48.46, `2bc4178`) found `mitomap-mmutation` and `-rtmutation` keyed by `gene, allele` and no `start`; moved to `previous_issues.md`. Before: `start` no longer listed as a key on a table with no `chrom`: **fixed in registry 0.38.6, deployed on both instances; checked 2026-12-19, `mitomap-mmutation` and `-rtmutation` key on `gene, allele`** (server-side, nothing for our lock); answering `start` alone is a roadmap minor | answered 2026-12-19 (`a89816f`). Filed 2026-12-19 by the liaison: two MITOMAP tables list `start` as a key and refuse every use of it |
| F268 | S212 | CLOSED 2026-12-21: the tester measured RM569 on enricher 0.12.0 in our lock (`2b5263a`): a `source=manual` row survives an offline `enrich_module`, the others are dropped and named; moved to `previous_issues.md`. RM597's residual (the licence row a kept manual placement names) is in 0.12.1, which we exclude, and reaches us with 0.12.2. Our own stale wording is F299, ours. Before: **RM597 (RM569's residual: a full `--rederive` keeps the licence row only a kept `source=manual` placement names) released in 0.12.1** (PyPI 2026-12-21). **RM569 and the text fix released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: text fix on their main (`a6dfc55c`, unreleased); RM569 (proposed: say it in enrich's output, keep `manual` rows, which they recommend) | answered 2026-12-15: the warning and ENRICHING.md now say the next enrich drops such rows and to copy out a manual row worth keeping; match on "no table in this module names". Filed by the liaison, reproduced with their CLIs on 0.11.0, offline and online: `enrich` drops `resolution.csv` rows for variants no table names, `source=manual` included, and says nothing, while `validate` says "no run removes them". Asks to report the drop, correct the sentence, and decide whether a manual row survives. Answered: the sentence fixed on their `main` (text only), the report and keeping `manual` rows are RM569, a patch, proposed; none released. Our half done 2026-12-19 (unreleased): `enrich_module` names each dropped row in `resolution_rows_dropped` and prints a manual one whole; the `note` and `cli_map.py`'s sentence corrected |
| F262 | S211 | text fix on their main (`48f29ab3`, unreleased) | answered 2026-12-15 as asked: one scoped sentence in `describe_table` and lint, never null; on `doi` it adds that the literature pass asks Crossref about a DOI cited with `pmid=NONE` (RM349), which our rewrite does not say. Match on "does not read" if matching. Filed by the liaison, reproduced on 0.11.0: `hints.describe_table` prints `REDUNDANCY_BEARING`'s reason unscoped, so 13 (table, column) pairs name a checker that does not read the table (S59's other surface). Our half (`_scoped_redundancy`, `fc87859`) comes out when theirs is in our lock |
| F259 | S210 | **RM566 repair 1 released in 0.12.0** (PyPI 2026-12-20, the re-cut); **rerun by the lead on `build/adopt-0.12` (`5240d88`): holds**; closes when the adoption is released. Before: RM566 repair 1 (a patch, on their main `156b6386`, unreleased); a public `iter_interval` a minor, proposed | answered 2026-12-15: `enrich_expression` reads page by page and refuses at the page that passes `max_rows` ("at least N rows would be written"); a raising gate is supported, documented on `connect` and pinned by a test. A direct `score_interval` still holds everything. Filed by the liaison: `score_interval` collects every page before `enrich_expression` filters or tests `max_rows`, so a gene over the cap pays for the whole query and the pages stay in memory; asks for a per-page iterator. Stopping a sent query needs no upstream change: `connect(gate=...)` takes a `PacingGate` waited on before every page, and one that raises ends the walk; supported per the answer, and used since RM153 (unreleased, 2026-12-19). |
| — | registry S42 | fixed in 0.38.4: on the polygon the dry runs count the caller's own account's versions, as publish does; `published_as` still lists every copy | answered 2026-12-15 (`943a91f`); server-side, live on both instances. Filed by the liaison (the lead's reading for F257): on the polygon `/validate` and `/check` count every account's versions as duplicates while publish counts the publisher's own. Reproduced in their app in-process: validate and check false, publish 201; on prod all three agree (409). Nothing of ours mitigates it |
| F258 | S209 | CLOSED 2026-12-23: the tester measured it gone on installed 0.48.52 (format trio 0.12.3), with two controls showing the `derived_row_orphan` arms still fire (654377337, 654381170); to move in dogfooding.md (the lead's). Before: **RM564 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM564 (a patch, on their main, unreleased) | answered 2026-12-15, our first option taken: the orphan arms are withheld while a locus table has a rejected row. Re-run when it is in our lock. Filed by the liaison, reproduced with their CLI on 0.11.0: a `variants.csv` row that fails to load is read as a variant the module dropped, so `derived_row_orphan` says to delete its `resolution.csv` row (`validate` marks a table unreadable only when it loaded no row). Asks to withhold the orphan arms, or leave out the rejected rows' identities, while a locus table has load errors. Nothing of ours mitigates it |
| F34 | registry S41 | fixed in 0.38.4 (PyPI and both servers): the server stores only files a rebuild or the manifest names, and the client stops sending `published.json` | answered 2026-12-15 (`943a91f`). Closes when 0.38.4 or later is in our lock (the 2026-12-22 bump; we hold 0.38.3). Filed by the liaison: `gather_spec_files` uploads our `published.json` receipt on every publish (their own S7 answer noticed it in 2026-08, nothing filed); it is outside `RECOGNIZED_SPEC_FILES`, so a rebuild drops it. Asks to upload only what a rebuild keeps, or skip `published.json` by name. Nothing of ours mitigates it |
| F253 | S208 | text fix on their main (`54878039`, uncut); RM563 (a minor proposed: the run says so when a hand row is dropped) | answered 2026-12-15: `authority` now documents `clinvar|pubmind` only (pinned to `clinical.AUTHORITY_ORDER` by a test), and says both concordance tables are rewritten whole, the judgement going to `overrides.csv`. Our half released in 0.48.38. Filed by the liaison: `ClinSigAuthorityCallRow.authority` documents `manual` on a table `write_concordance_tables` rewrites whole, so a hand row is erased by the next enrich; asks to drop it or say so. Our half (`_MACHINE_REFUSAL`'s one text for every sidecar) is the lead's |
| F252 | S207 | **RM562 repair 1 released in 0.12.0** (PyPI 2026-12-20, the re-cut; the minor halves stay in 0.13), not in our lock: re-run when the adoption lands. Before: RM562 (a minor proposed; the text a patch half) | answered 2026-12-15: every repeat differs. On CIViC VHL all 229 repeats are other evidence items on the same variant (id, level, significance in `conclusion`), and only the first in sort order is written; online 272 of 476 collapse; ClinVar drafts have none. Filed as a question by the liaison: `append_partial_rows` counts a batch's own repeated key as `already_present` without comparing cells (CIViC VHL into an empty spec: 218 of 338); asks whether repeats can differ, and to count them apart if so. Our half (the descriptions and skills) is the lead's |
| F228 | S205 | **RM560 repair 2 released in 0.12.0** (PyPI 2026-12-20, the re-cut; the minor halves stay in 0.13), not in our lock: re-run when the adoption lands. Before: RM560 (a minor proposed: a per-row record of the drafter's projection, which gives both asks) | answered 2026-12-15, reproduced (ClinPGx CFTR, 261 for 1). Filed by the liaison: after one edited cell on a drafted module, `drafted_unchanged`'s whole-table digest reruns the leg over every row and the record counts the drafter's copies as compared (ClinPGx 309/1, CPIC 5/1, ClinVar 45/0); asks a per-row skip or a `drafted_copies` count. Our half (the `next_step` sentence) released in 0.48.34 (`3632756`) |
| — | S206 | **RM561 repairs 1 and 2 released in 0.12.0** (PyPI 2026-12-20; the minor half stays in 0.13), not in our lock. Before: RM561 (a minor proposed, two patch halves: the note states the `built_at`/`builder_version` it read and says rebuild only below builder 0.7.3; the lane names its label) | answered 2026-12-15: "predates 2026-09-27" is the wrong test (a lane built 2026-09-27T00:27Z by builder 0.7.2 predates the fix). Filed by the liaison: `mitomap_draft`'s note dates the `mitomap_miss` lane ("predates 2026-09-27"), no status surface shows its `built_at` (blank release, no top-level `dataset`; `acmg` the same). Nothing of ours to mitigate |
| F249 | S203 | RM558 (a minor proposed, with a patch half: the text names the `consider` candidates) | CLOSED 2026-12-21: RM558's `consider` reaches us through the 0.39 hint and `lookup_identifier(kind="trait")` carries it (`d9bad7c`, released in v0.48.46); the interim's text stands as plain guidance. Before: filed 2026-12-15 by the lead in the liaison's stead, answered the same day (`3b0fd055`), reproduced live. Our interim (field description and `next_step` send the author to the record) released in 0.48.37; it stays until a half is in our lock |
| F248 | S204 | **RM559 (text and `place_unknown`) released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM559: the text half on their main (`a212d9a9`, a patch, unreleased), saying GRCh37 has no such place and, for `chrM`/`M`, that hg19's is NC_001807; the distinct `place_unknown` outcome in 0.13 | filed 2026-12-15 by the lead in the liaison's stead, answered the same day (`3b0fd055`). Our interim (`lookup_old_assembly` says a none may be a place GRCh37 lacks, `6272631`) released in 0.48.37 |
| F234 | S200 | **RM556 released in 0.12.0** (PyPI 2026-12-20, the re-cut); **rerun by the lead on `build/adopt-0.12` (`5240d88`): holds**; closes when the adoption is released. Before: RM556 (a minor proposed; asking the resolved rsID would be a declared correction) | filed by the lead in the liaison's stead, answered 2026-12-15 (`7c24c734`), reproduced (10 of 11 HFE loci); a module authored wholly by coordinate publishes `nothing_to_check`, covered. Our half (`not_asked`, `f27adef`) released in 0.48.36 |
| F230 | S201 | nothing filed | answered 2026-12-15 (`7c24c734`): possible today, compile into a scratch folder and read its `manifest.json` (1.2 s on HFE, `--strict` when the published one was); they file the public call if compile time or a refused compile blocks a real module. Whether `compare_to_published` moves to that is the lead's |
| F239 | registry S40 | the registry's next minor | CLOSED 2026-12-21: registry S40 shipped in 0.39.0 (`withheld`, `withheld_brackets`, `offline: true`), client 0.39 in our lock with v0.48.46, and `remote_draft` carries `withheld` (RM157). Before: answered 2026-12-15 (`a91108a`): `withheld` in `draft-report.json` accepted, a remote caller told "offline: true" with a `next_step` instead of "re-run online"; a server-side Allele Registry lookup declined. Our half (`remote_draft` keeps the warnings, `2fb711d`) released in 0.48.37 |
| F220 | S196 | **re-run on a later day** (2026-12-23): RM540 is in our lock (0.12.3) but both runs read `clingen_dosage_23 Dec,2026`; the tester's `data/interim/r89_f215` is the day-0 baseline. Before: **RM540 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM540 (a patch, built on their main 2026-12-13 `9f26ca38`, not published) | answered 2026-12-12 (`6f1ec417`), reproduced on their main: candidate (a) taken, a gene whose newest ClinGen row has the same ratings counts as covered, changed ratings still add a row. Meanwhile: keep the newest row per gene, and run the dosage pass only to take a new export. Filed: the ClinGen dosage pass reads the export's date line as a release and skips a gene only for a row of this run's dataset, so a re-run after the line moves (11 Dec → 12 Dec within one day; ClinGen's listing shows all four curation files regenerated at one minute) adds an identical row per gene, and RM373 blanks the `annotation` licence label. Asked: skip unchanged ratings, key by content, or say each export is a release. Our half, a warning on a pass that adds a row for a gene already carried, is the lead's |
| F215 | S194 | CLOSED 2026-12-23: the tester measured it gone on installed 0.48.52 (0.12.3), control a fresh copy with `passes=["dosage"]` then `["gene_metrics"]` (654381170); to move in dogfooding.md (the lead's). Before: **RM534 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM534 (a patch, on their main `c961ad60`, ships in 0.12.0) | answered 2026-12-12 (`a117005f`): the pass will label only gnomAD rows; until it ships, removing nothing by hand stays right (after it: delete a stray `clingen`/`gene_metrics` row and re-run). Filed: a second `gene_metrics` pass records ClinGen at layer `gene_metrics`, because it passes the merged table's sources to `record_table_sources`; `clingen.py` guards the same for itself. Asked: record only what the pass consulted. Our `rows_written` half is the lead's (F216) |
| F218 | S195 | **RM535 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM535 (a patch, on their main `c961ad60`, ships in 0.12.0) | answered 2026-12-12 (`a117005f`), reproduced on FMR1 (0 lint vs 9 loader errors): one shared cell normaliser, so lint reads cells as the loader does. Filed: `hints._validate_row` drops empty cells so the model default fills them, while the compile's loader keeps `None`: `lint_rows` passes blank defaulted cells (`repeat_alleles.csv`) that `validate_module` refuses with 9 type errors. Nothing of ours to carry |
| F214 | S193 | **RM533 (b) and (c); (a), the rows half, stays for 0.13 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM533 (a patch for (b) and (c), on their main `c961ad60`, ships in 0.12.0; (a) for the even minor after 0.12) | answered 2026-12-12 (`1ddf7da`): the skip will name its rsIDs with a count each and say "a deletion whose length ClinPGx does not state"; drafting the carrier rows (a) is their pm's to size, since no spelling (`<DEL:3>` or a padded one) has been compiled. Filed: `clinpgx_draft` skips F508del's `CTT/del`, `del/del`. Our docstring half shipped (`4d08849`) |
| F213 | S192 | **RM532 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM532 (a patch, on their main `c961ad60`, ships in 0.12.0) | answered 2026-12-12: (a) name the skipped record and its alleles, a possible strand flip, and (b) the indel sentence only for indels, taken; (c), the skipped records as data, a minor left to their pm. Filed: `recover_rsid`'s `none` note reads every allele miss as an indel anchor miss. Our `next_step` half is the lead's (F213 in dogfooding.md) |
| F212 | S190 | **RM531 (folded in from 0.13) released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM531 (a minor, placed in 0.13) | answered 2026-12-12 (`6ee78e2`): the notice as data is new public surface, so a minor. Meanwhile the fact is public: `read_manifest(<artifact>/manifest.json).verification` holds the closure and checks, and `REVERSE_MANIFEST_EXCLUDED["verification"]` says reverse drops it; only the remedy text is private until RM531. Filed: `reverse_module` returns a bare `Path`, its loss notice only `logger.warning`. Our half is the lead's (F212 in dogfooding.md), told the public route |
| — | S191 | text fix on their main (`46de9455`, uncut) | answered 2026-12-12: the frequency and clinical-assertion `variant_key` descriptions now name the join (chrom/start/ref/alt, or `vrs_id` where both carry one; 16 of 16 on HFE), the GWAS one fixed the other way; (b), re-keying, declined: a coordinate-authored indel's weights key is `chrom:start:ref:alts`. Nothing of ours depends on it; closes when a release carrying the text is in our lock |
| F191 | S186, S254 | **CLOSED 2026-12-23: shipped in v0.48.54** (`ed439304`, lead 654447531; F191 moved to resolved; tester re-probes online without the lane). Before: **upstream half settled 2026-12-23** (S254 answered, their `56577e3c`, 654401158): not reproduced; with the lane absent upstream writes `live` as RM515 decided and warns three ways (log `rsid_served_without_placement`, `EnrichmentResult.rsid_warnings`, `verification.json`'s `rsid_currency` record). The eutils empty-placement reading was measured and refused in RM515's record (200 of 200 sampled current ids off GRCh38 contigs are placement-less too). **Ours fixed, unreleased:** `enrich_module` now carries `rsid_warnings` in upstream's words (the lead's `27744e29` on `adopt-0.13`, red on HEAD), shipped with RM180 in v0.48.54. The compile does surface the `rsid_currency` record, identically with and without the lane, and points at a `detail` that record leaves null: that is F315 / S256 (tester 654421732). Before: **open, narrowed (2026-12-23):** RM515 works where the `dbsnp_history` lane is held; with the lane absent, online `enrich` writes `rsid_status=live` with no warning while `lookup` warns `rsid_served_without_placement` (tester 654381170, installed 0.48.52 / 0.12.3). Filed as **S254** (uncommitted in their inbox): the eutils empty-placement half of RM515, or the lookup's coded warning carried into `enrich`. Before: **RM515 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM515 (a minor, placed in 0.12 by their pm, `2e0dbc21`) | answered 2026-12-10 (`f6050328`); RM515 reads a placement-less eutils record in `dbsnp_history`: listed unsupported gives withdrawn, otherwise live plus a coded warning naming both readings; wider than the lookup: eutils serves the id with `merged_sort` 0 but empty `chrpos`/`spdi`/`snp_class`, `classify_rsid` reads only the first two, so online `enrich` keeps the row live and it compiles too; RM515 reads the empty placement and the lane. Filed: `lookup._check_rsid_currency` asks eutils alone, which answers a dbSNP-unsupported rsID `live`, while 0.11's offline `enrich` writes it `withdrawn` from the `dbsnp_history` lane; asks the lookup to read the lane. Nothing of ours to mitigate (a merge would make us a second producer) |
| F192 | registry S38, S39 | — | S38 answered 2026-12-10 (`14e05da`, docs only, released in registry 0.37.0; currency from `dbsnp_history` waits on S186, the lane arriving with their 0.11 adoption in 0.38). S39 filed 2026-12-10, fixed the same day (`6d538d5`) and released in registry 0.37.0 (PyPI 17:34 UTC); **in our lock from 2026-12-12**, once both instances served registry 0.37.0 (read 2026-12-12 ~22:00 CET), and nothing comes out (the lead, 2026-12-13): S39 never had a mitigation in code, since `lookup_variant(frequencies=true)` took the 422 through the generic catch that also catches 503s and misses and stays; with 0.37.0 the registry's answer simply arrives. The `tests/conftest.py` mitigation belongs to the format tree's S39 (F35, `just_dna_enricher.locations` calling `load_dotenv`), not to this one. The defect: `RegistryClient.hint_variant` sends unset `chrom`/`start` as empty strings (httpx encodes `None` as `''`), so an rsID-only call is a 422 and our frequencies path always falls back. S38 was a doc gap: `hint_variants`' three docstrings say a batch goes online for misses, without saying that needs `offline=False` and a token, while the client defaults offline. Our half (`research.py` never passes `offline=False`) is the lead's F192 |
| F196 | S188 | **RM517 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM517 (a minor, placed in 0.12 by their pm, `833223d4`) | answered 2026-12-10 (`bc000bdb`, text only, on their main): today the block means "no row of any source or significance", and the field description, SCHEMAS.md and ENRICHER.md say so; our wording now gives that (the lead's `fe42287`). Counting only rows whose `clin_sig` is under `significance` is RM517, `panel_unmatched_has_rows` narrowed with it; by-source has nothing per row to read. Filed: `panel_provenance.genes_unmatched` counts any `variants.csv` row of a gene (the field's description and `_record_unmatched`), while their design record of 2026-11-28 says the genes that drafted no row; a hand-authored FTO row hid a ClinVar draft that gave FTO nothing under the block's predicate. Asked which the published block means. Our wording half is the lead's (F196 in `docs/dogfooding.md`) |
| F198 | S189 (corroborates S120, beyond RM270) | **RM518 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM518, on their main `3243c03a` (uncut; 0.11.1 will not be published, so it ships in 0.12.0; not in our lock) | answered 2026-12-10 (`4bb2b290`): reproduced on their snapshot. Half of our (b) already ships: `EnrichmentResult.clin_sig_comparison` (`ClinSigComparison`: `compared`, `no_record`, `conflicts`, `subjects`) carries the miss in both modes since RM73; the code comment that said otherwise is fixed on their main. **That half is ours**: `enrich_module`'s result keeps only `clin_sig_conflicts` and `clin_sig_not_checked` (`models.py`), so it dropped `compared` and `no_record`: fixed on main by the lead in `aa38e4e` (unreleased, 2026-12-10; `clin_sig_compared` and `clin_sig_no_record` carried, a warning when rows had no ClinVar record), also merged into `adopt-0.11`; released in 0.48.31. The upstream half, RM518, landed on their main 2026-12-11 (`3243c03a`): `enrich()`'s cross-check and the assertions pass ask a right-shifted indel at its leftmost spelling, a row with no readable reference is warned and never counted as compared, and `verification.json` names the values not compared. A corrected derivation: once 0.11.1 is in our lock, re-run enrich and the assertions pass on F198's asset, then close. RM518 part 1 names the misses in `verification.json`'s `clinical_significance` detail; part 2 asks both lookups at the leftmost spelling when `left_aligned` is false, authored cells unchanged. Filed: an authored right-shifted indel (CFTR F508del, `7:117559591 TCTT>T`, `left_aligned=false`) misses ClinVar in `clinical_assertions` (`not_found`; the left-aligned spelling finds variation 7105) and in the `clin_sig` cross-check, whose `ClinSigComparison.no_record` never reaches `EnrichmentResult`, so a wrong `clin_sig` there reads as checked and agreed. Asked: look up at the leftmost spelling or `vrs_id` when the verdict is false; at least carry `no_record` and count it as not checked. We pass upstream's fields through |
| F188 | S183 | RM504 (a patch) | answered 2026-12-08, a gap (`78fdf10f`); **built on their `main` 2026-12-10 (`1ef1ead0`), not cut**: online, a contig the FASTA does not bind is read from seqrepo, the `reference_allele` witness naming `fasta`, `seqrepo` or `fasta+seqrepo`; `--offline` reads the file alone. Ships in the next enricher patch. Filed 2026-12-07: online, a local FASTA replaces the remote reference on every contig, so an unbound contig is read from nowhere (asks a remote fallback, or the doc saying so); ours resolved in 0.48.29 (`0d13fc5`) |
| F186 | S179, S180 | RM500 (a patch); S180 docs only | S179 released in 0.11.0 (PyPI 2026-12-10), not in our lock (caps `<0.11`); S180 fixed in ENRICHING.md (`0f33cb34`), no package moves; its cause filed as S184, answered 2026-12-10 (`4749cf90`, text only: the 99 IUPAC codes are the whole difference); ours resolved in 0.48.28 (`574e749`) |
| F184 | S173, S174 | **RM495 released in 0.12.0** (PyPI 2026-12-20, the re-cut), not in our lock: re-run when the adoption lands. Before: RM494 (a patch); RM495 (a minor, 0.12) | RM494 in our lock since 0.48.27 (0.10.0), the warning seen on the tester's recheck 2026-12-07 (`bb0db02`); RM495 (the `AssertionMethod` route) answered 2026-12-03, placed in 0.12, not built |
| F185 | S172 | RM493 (text only) | CLOSED 2026-12-07 (in our lock since 0.48.27; the tester's recheck `bb0db02` reads the new wording; the per-ALT verdict recorded upstream, not placed) |
| F183 | S171 | RM492 (wording) | CLOSED 2026-12-07 (in our lock since 0.48.27; recheck `bb0db02`; our leftover fixed in 0.48.28, `574e749`) |
| F180 | S170 | RM491 (a patch) | CLOSED 2026-12-07 (in our lock since 0.48.27; recheck `bb0db02`) |
| F179 | S169 | RM490 (a patch) | CLOSED 2026-12-15 by the lead (`f950c77`): both residuals settled upstream (a position key's empty loci is RM125 by design; a per-question `checked` declined by their pm), re-run on enricher 0.11 offline with the same four answers. Earlier: CLOSED 2026-12-07 (in our lock since 0.48.27, ClinVar's call by coordinate on recheck `bb0db02`; our interim warning removed, `cad9cd8`). Residuals: `checked` per question (upstream's recorded minor, not placed); a coordinate key returns `loci: []` and `rsid: null` (not filed, the lead's call) |
| F177 | S168; registry S37 | **RM489 (`variants_in_region`) released in 0.12.0** (PyPI 2026-12-20, the re-cut); **used by RM148's `variants_in_region` tool on `build/rm148` (`c9bc8dc`, cut from `build/adopt-0.12`), local lane only**: the format half rides our 0.12 release. Registry S37 shipped as D10 in tag `v0.39.0` (2026-12-21; `RegistryClient.lane_range`, not yet on PyPI); the tool refuses without a local `ensembl` lane until we wrap it. Before: their RM489 (a minor), registry's pm (a minor); ours RM148 | CLOSED 2026-12-21: both halves in our lock with v0.48.46 (`variants_in_region` local and through `RegistryClient.lane_range`, RM156, checked live on the polygon by the lead); registry S37 confirmed shipped by their correspondence (653541750). Before: answered 2026-11-29; the registry places S37 in its release that floors upstream at 0.12, with RM489, not the 0.10 adoption |
| F146 | S143 | RM428 | CLOSED 2026-11-12 (run live on 0.8.4) |
| F146 | S144 | RM429 | parked upstream (a minor); our interim on main since 0.48.7 |
| F132 | S142 | RM427 | patch half passes on 0.8.4; remedy key (minor) open |
| F135 | S141 | RM426 | patch half passes on 0.8.4; minor half open |
| F142 | S140 | RM425 | CLOSED 2026-11-12 (passes on 0.8.4) |
| F139 | S139 | RM423 | patch half passes on 0.8.4, our audit signal removed (c14cee2); minor half open |
| F137 | S138 | RM422 | CLOSED 2026-11-12 (passes on 0.8.4); our audit signal stays |
| F130 | S136 | RM414 | CLOSED 2026-11-12 (passes on 0.8.4) |
| F131 | S137 | RM415 | CLOSED 2026-11-12 (passes on 0.8.4) |
| F127 | S135 | RM253 | CLOSED 2026-11-12 (emitting path read on 0.8.4) |
| F115 | S124 | RM301 | CLOSED 2026-11-12; cache resolvers' export is RM102, settled |
| F118 | S127 | (b); RM340 | CLOSED 2026-11-12 (passes on 0.8.4) |
| F113 | S113 | RM262, RM263 | CLOSED 2026-11-12; our Crossref read is out (7ff1fdc) |
| F108 | S110 | RM257, RM258 | in our lock; 0.8 joins table cells, so our reader stays (the lead) |
| F105 | S112 | RM259 | CLOSED 2026-11-12 (wrapped, released in 0.48.8) |
| F116 | S125 | RM337, RM338 | CLOSED 2026-11-12; desk #204 (RM31) is the lead's |
| F85 | S85 | RM154; RM382 reverses part | CLOSED 2026-11-13 (RM382 passes on 0.8.5) |
| F94 | S97 | RM229 | CLOSED 2026-11-18: our lane-size table out, every lane priced from `approx_mb` (`3934432`, released in 0.48.15) |
| F93 | S96 | RM224 | CLOSED 2026-11-18: our table-key map out, `sidecar_write_path` asked directly (`43a36f5`, released in 0.48.15) |
| F89 | S87 | RM180 | in our lock (0.7.0); reproduction passes 2026-11-07, nothing to remove |
| F90 | S88 | RM183 | in our lock (0.7.0); reproduction passes 2026-11-07, nothing to remove |
| F91 | S89 | RM184 | in our lock (0.7.0); reproduction passes 2026-11-07, nothing to remove |
| F63 | S66 | RM128 | CLOSED 2026-11-18: our in-process claim kept on purpose beside `enrich()`'s flock, as the first and clearer refusal (`18c3319`, `f974123`) |
| F112 | S67, S68 | shipped; RM131 | in our lock (0.7.0); adopted, nothing to remove |
| F59 | S64 | justified; RM133 | in our lock (0.7.0); closed on main: `registry_set_subtitle` wraps `set_short_description` (`0395250`, released in 0.48.11) |
| F98 | S100 | RM234, RM235 | in our lock (0.7 line); adopted, nothing to remove |
| F53 | S57 | RM121 | in our lock (0.6.6); passes, nothing to remove |
| F55 | S59 | RM123 | in our lock (0.6.6); nothing of ours to lift |
| F58 | S63 | shipped | in our lock; passes, nothing to remove |
| F67 | S74 | shipped `load_spec` | CLOSED 2026-11-18: our `yaml.safe_load` kept on purpose, since `load_spec` raises on an incomplete spec that audit and compare must read; a test pins both sides (`e0ea8d4`) |
| F99 | S101 | doc fixed | upstream docs, nothing to install |
| F54 | S58 | RM122 | open upstream, parked |

## F214 — `clinpgx_draft` skips F508del's carrier genotypes as lengthless structural alleles (format `S193`)

Filed 2026-12-12 on the tester's probe (`assets/clinpgx_f508del_carriers`, `c275dc1`). `_symbolic_types` matches the
token `del` whatever stands beside it, so `CTT/del` and `del/del` (a 3-base deletion) skip as an SV whose length
ClinPGx does not publish; `PharmVariantRow` accepts `<DEL:3>/CTT` on 0.10.0 (whether the compiler applies it is
theirs). The warning counts and names no rsID. The same on their `main`. Ours meanwhile: nothing added by hand; the
docstring's "recovered F508del" is the lead's to narrow. Closes when a release drafting the carrier rows, or
naming them in the skip, is in our lock.

## F213 — `recover_rsid` reads a strand-flipped SNV as an indel anchor miss (format `S192`)

Filed 2026-12-12 on the tester's probe (`assets/old_assembly_strand_flip_hfe`, `afe9cf2`). Asked at its position
with complemented alleles, an SNV whose record starts there answers `none` with *"none starting at it with the
alleles given. An indel is recorded at one anchor only: retry at a neighbouring anchor"*; the record's alleles are
never named, and the base one right recovers a different variant. The same on their `main`. Asked: name the
skipped record and its alleles, say a complement as a possible strand flip, keep the indel sentence to indels, and
optionally carry those records as data. Not asked: complementing and recovering by itself. Ours meanwhile: our
`next_step` repeats the indel advice with a base to try, which is the lead's to fix. Closes when a release carrying
the note is in our lock and the asset's complement rows read as a strand flip.

## F212 — `reverse_module` drops the notice that the reversed spec loses its attestation and closure (format `S190`)

Filed 2026-12-12 on the tester's probe (`assets/reverse_drops_attestation_hfe`, `f8559bb`). Upstream's `reverse_module`
knows it drops `verification` (closure and checks) and says so in the private `_verification_loss_notice`, but only to
`logger.warning`; it returns a bare `Path`, the same on their `main`. Asked: the notice as data, preferably a report
return. Ours meanwhile: nothing in place; passing it through once it is data is the lead's. Closes when a release
carrying it is in our lock and our tool's answer carries the notice.

## F191 — `lookup_variant` says `live` for an rsID 0.11's `enrich` writes `withdrawn` (format `S186`)

**State: answered 2026-12-10 as RM515, a minor proposed (`f6050328`); not built.** Their reproduction widens it: eutils serves rs2152382691 with `merged_sort` 0 and empty `chrpos`, `spdi` and `snp_class`, and `classify_rsid` reads only the id and `merged_sort`, so online `enrich` keeps the row live and it compiles while offline refuses. RM515 proposes reading the empty placement, and our ask. Filed: rs2152382691 (dbSNP: `unsupported_snapshot_data`, build 157): the lookup's
currency leg, `lookup._check_rsid_currency`, asks `identifiers.check_rsids` over eutils, which answers `live`; the
`dbsnp_history` lane that classifies it is read only by offline `enrich` (RM501), which writes `withdrawn` and makes
the row refuse in both modes. Asked: let the lookup read the lane when present and prefer its classification, or name
both sources. Found by the tester (`docs/dogfooding.md` F191, `209b6ca`; evidence `assets/lookup_route_divergence`,
`adb376b`). Ours: nothing to carry; F190 (the lead's, on `adopt-0.11`) makes `enrich_module` name each withdrawn rsID.

## F192 — the registry batch hint stays offline unless asked, which its docs do not say (registry `S38`)

**State: S38 answered 2026-12-10 (`14e05da`, docs only), released in registry 0.37.0. S39 filed the same day, fixed (`6d538d5`) and released in 0.37.0 (PyPI 2026-12-10 17:34 UTC); in our lock from 2026-12-12, both instances serving 0.37.0, so the lead's local fallback may come out (the lead's call):** the lead found `hint_variant(rsid=..., frequencies=True, offline=False)` refused with 422 `int_parsing` on `start=''`; the client puts unset keys in `params` as `None`, which httpx 0.29 sends as empty strings. S38 was a documentation gap: `RegistryClient.hint_variants`, the `POST /hint/variants`
route docstring and `API-REFERENCE.md` say a batch *"goes online only for the misses"*; `offline` defaults to `True`
on both route and client, and the online tier needs a token (`_resolve_offline`). Our `research.py` followed the
docstring and never passed `offline=False`, so a key-only `lookup_variant(offline=false)` with no local lanes was asked
offline; that half is ours, the lead's (F192 in `docs/dogfooding.md`). The tester's first reading blamed the registry;
reading `routers/hints.py` showed the server did what its parameters said.

## F188 — online, a `sequence_uri` FASTA replaces the remote reference, so its unbound contigs cost rows (format `S183`)

**State: answered 2026-12-08, built on their `main` 2026-12-10 (`1ef1ead0`, not cut; the next enricher patch).** The witness for `reference_allele` names `fasta`, `seqrepo` or `fasta+seqrepo`. Their reading (`78fdf10f`) agrees, a gap (RM385 decided offline only); filed as RM504, a patch: online, a contig the FASTA does not bind falls through to seqrepo and the reports name both sources. Until it is in our lock, an online run does better without a partial FASTA. Filed 2026-12-07. Found by the tester (`docs/dogfooding.md` F188, `095f5fd`). Online with Ensembl's GRCh38 primary assembly, `enrich_module` on `assets/cftr_shifted_indel` loses the indel's VRS id and every ref check (`ref_checked` 2 → 0), and `draft_from_civic(VHL)` drafts 170 rows against 204 with no FASTA, all 34 missing rows indels. `SequenceProxy.proxy()` builds `FastaReference` for a FASTA URI and `create_dataproxy` only otherwise, so a networked run given a FASTA reads nothing remote. S183 asks either an online fallback to the remote reference for an unbound contig, or ENRICHING.md saying that online a FASTA replaces the remote on every contig. Ours resolved in 0.48.29 (`0d13fc5`): online, `passes._unread_contigs` now says the FASTA was read in place of the remote reference and to pass only a FASTA binding all of GRCh38.

## F186 — a draft given a FASTA that does not bind says only that the reference could not be read (format `S179`, `S180`)

**State: answered 2026-12-07; S179 released in 0.11.0 (PyPI 2026-12-10), not in our lock until the 0.11 adoption; S184 answered 2026-12-10.** S179 accepted as RM500, built on their `main` (`c223305d`: the CPIC withhold appends `local_read_problem`'s sentences after its fixed text), in `v0.11.0`. **S184** (2026-12-10, `4749cf90`, text only, no RM): with NCBI's 99 IUPAC codes read as N, Ensembl's `primary_assembly.fa` equals NCBI's `GCF_000001405.40` on all 25 contigs and UCSC's `hg38.fa` on all 24 nuclear ones, so the spelling is the whole difference; ENRICHING.md and ENRICHER.md say so on their `main`. S180 accepted, fixed in `docs/ENRICHING.md` on `main` (`0f33cb34`: Ensembl's primary assembly and UCSC's `hg38.fa` named as binding 10 of 25; cause not established, so none given). Closes when RM500 is in our lock. Filed 2026-12-07. Found by the tester (`docs/previous_issues.md` F186, `4658fc5`, `cc9601c`); ours resolved in 0.48.28 (`574e749`: `enrich_module` and both drafts name the contigs a `sequence_uri` FASTA does not bind). Two upstream halves, handed by the lead: **S179**, `draft_from_cpic` on Ensembl's GRCh38 primary assembly gives the same withhold as with no FASTA, *"offline, an unreachable sequence service, or a contig with no refget accession"* (`cpic_notation.NOT_SPELLED_EXPLANATION`), never the digest mismatch `SequenceProxy.local_read_problem` already words; the CIViC drafter appends that sentence (read in code, not run). **S180**, `docs/ENRICHING.md` names NCBI's `GCF_000001405.40` as binding all 25 but indexes an Ensembl-named file in its example and never says Ensembl's whole-genome file binds 10 (15 fail here: 1, 2, 3, 6, 7, 9, 10, 12, 13, 16, 17, 21, 22, X, Y; the registry's S165 saw the same 10); cause unchecked (IUPAC codes is our guess). Text only.

## F184 — `draft_from_clinvar` drafts the ACMG interpretation guideline as a study for the variant (format `S173`)

**State: answered 2026-12-01 as their RM494, built on their main 2026-12-02 (`d7a8390e`), released in 0.10.0 (PyPI 2026-12-06), in our lock since 0.48.27 (2026-12-07); see the index row for what closed.** As sized: `citations_for` orders a variation's PMIDs narrowest first, and one aggregated finding names the broad PMIDs (linked to 10,000 or more variations) it still drafted; reported, never dropped, since `studies.csv` is mandatory grounding. Their triage says the reorder moves no SHOX row: all 34 ACMG/Karbassi rows sit on variations with nothing narrower, so a SHOX re-draft shows the warning, not fewer rows. Not placed: reading ClinVar's `AssertionMethod` marker (a minor) to drop them on the source's word; it unparks if a real draft still keeps a methods citation after the reorder, and their triage names SHOX as that kind of case. **S174, filed 2026-12-03 at the lead's request**: ClinVar's VCV XML for two SHOX variations (VCV000933226, VCV001807413) holds the drafted PMID only under `Attribute Type="AssertionMethod"` (`ACMG Guidelines, 2015`; `Athena Diagnostics Criteria`), and no other variant-level PubMed id. Asked: place the route, and either leave such a citation out and report the variant left with no study (our lean), or keep it marked as the method. **Answered 2026-12-03 as their RM495, a minor placed in 0.12 beside RM489, nothing built**: bulk XML release first, then a three-state column per (variation, PMID) on the citations parquet, then the drafter reads it; (a) or (b) is decided at their 0.12 interview. Their pilot of ten records agreed and found a lab criteria paper (24033266, on variation 162841) far below RM494's 10,000 line. They also note grounding is checked per table, not per variant: a variant with no `studies.csv` row compiles today without a word. F184 stays open until RM495 is released and in our lock. Filed 2026-12-01. Found by the tester (`docs/dogfooding.md` F184, `4f3639a`); the lead decided it
is upstream's, not filtered here, since which citations are assertion-method papers is the drafter's knowledge. Counted
by the liaison: the SHOX draft (`data/interim/test_shox_par_draft`) has 29 of 60 rows citing 25741868 (ACMG/AMP 2015)
and 5 citing 26467025 (Karbassi 2016); upstream's `hfe_hemochromatosis/studies.csv` has 25741868 on 7 of 33. Asked:
draft evidence citations only, or drop and count classification-method PMIDs, or at least warn. **Ours meanwhile:
nothing.**

## F185 — `placement_verdict` reads `unplaced` on every multi-allelic row, though the witness holds the authored allele (format `S172`)

**State: answered 2026-12-01 as their RM493, on their main, released in 0.10.0 (PyPI 2026-12-06), in our lock since 0.48.27 (2026-12-07); see the index row for what closed.** Text only: the vocabulary and field description now say the verdict is over every ALT; a per-ALT verdict is recorded and not placed. Their correction: RM449's mirrored-indel fill does read the cell. Filed 2026-12-01. Found by the tester (`docs/dogfooding.md` F185, `4f3639a`). Read by the
liaison in the installed enricher 0.9.0: `placement.compare_placements` writes `same_event` only when every ALT at the
locus was placed by a witness, so a multi-allelic site reads `unplaced`, while `vocab.py` and
`ResolutionRow.placement_verdict` say `unplaced` means the witness holds no placement "of this allele". In upstream's
`hfe_hemochromatosis/resolution.csv` all four multi-ALT rows read `unplaced`, rs1800562 among them. Asked: judge the
authored alleles, or align the vocabulary's sentence with the code. Narrowed 2026-12-01 by the tester's control, appended to S172: a
multi-ALT row whose every ALT the witness holds reads `same_event` (rs421016); only an un-held ALT the module may not
author turns it `unplaced`. **Ours meanwhile: nothing**; nothing gates on it.

## F183 — a pseudoautosomal variant authored on Y is `different_event` and a "reference disagreement" (format `S171`)

**State: answered 2026-12-01 as their RM492, on their main, released in 0.10.0 (PyPI 2026-12-06), in our lock since 0.48.27 (2026-12-07); see the index row for what closed.** The refusal and `different_event` stay; every sentence (strict, positional, the enricher's hedge, `lookup_variant`, lint's duplicate line) now names the Y coordinate as the X locus's pseudoautosomal twin and says to author X. Filed 2026-12-01. Found by the tester (`docs/dogfooding.md` F183, `4f3639a`); the strict
refusal reproduced by the liaison on a copy of `data/interim/test_shox_par_y` (compiler 0.9.0). Read in the enricher:
`events.authored_event` compares contigs by `normalize_chrom` and asks `names_event` over the X locus with
`chrom="Y"`, never `vrs.in_pseudoautosomal_region`, so the Y twin reads as another variant. The refusal is right (X is
what a VCF carries), the reason false, and nothing names the X spelling as the fix. Asked: a PAR verdict or sentence
of its own. **Ours meanwhile: nothing**; `different_events` passes the verdict through, and our `SYMPTOMS.md` has no
entry for the case (the lead's).

## F180 — a `heteroplasmy.csv` naming no variant compiles strict, and its warning says it joins by an rsID it lacks (format `S170`)

**State: fixed on their main 2026-11-30 as RM491 (a patch), released in 0.10.0 (PyPI 2026-12-06), in our lock since 0.48.27 (2026-12-07); see the index row for what closed.** Rows naming no variant get their own clause ("name no variant: no VCF record selects them ... give each row the variant it is about"), no enrich advice; same code. Their reply: `fully_resolved` counts `VariantRow`s only, and `any_of: []` is the model's truth. Filed 2026-11-30. Found by the tester (`docs/dogfooding.md` F180, `6f4cf53`); reproduced by
the liaison through our tools on format/compiler 0.9.0, offline, on a copy of `data/interim/test_mt3243_noid`:
`table_requirements` gives `any_of: []`, lint is silent, strict compile succeeds with `positional_rows: 3`,
`positional_rows_placed: 0`, `fully_resolved: true`, and `positional_rows_unjoinable` says the table "joins by rsID
only" and to run enrich, neither of which fits a row with no rsID and no position. `HeteroplasmyRow` makes identity
optional on purpose (0.5.1); what a variant-less bin does in the artifact is unsaid. Asked: its own sentence without
the enrich remedy, and a word on whether such a row can join at all. **Ours meanwhile: nothing**; the heteroplasmy
dossier says a coordinate makes a row joinable, not that a row without one compiles silently (a gap for the lead to weigh).

## F179 — `lookup_variant` by coordinate lists `clinvar` in `checked` and returns no ClinVar call (format `S169`)

**State: fixed on their main 2026-11-30 as RM490 (a patch), released in 0.10.0 (PyPI 2026-12-06), in our lock since 0.48.27 (2026-12-07); see the index row for what closed.** A coordinate key now gets ClinVar's call at the authored allele, or says `clin_sig unchecked: no allele to ask ClinVar at` / `ClinVar holds no record at`; `checked` stays (a per-question field is a minor residual). Their interim advice matches ours. Filed 2026-11-30. Found by the tester (`docs/dogfooding.md` F179, `e2435db`); reproduced
by the liaison on the installed enricher 0.9.0, offline: `rsid="rs1800562"` gives ClinVar's pathogenic call and
`checked={ensembl}`; `chrom="6", start=26092913, ref="G", alts="A"` gives no call, no locus,
`checked={clinvar, ensembl}` and `rsid_candidates=[rs1800562]`; both keys together give the call. Same pattern at
m.3243A>G. Read in their `lookup.py`: a position key fills `rsid_candidates`, never `loci` (RM125, by design), and
`_lookup_clin_sig` asks only alleles from `loci`, so it returns silently while the ClinVar loci link has already
added its label to `checked`. Asked: read ClinVar at the authored allele for a position key, or at least say
`clin_sig` was not asked and name the candidate. **Ours meanwhile (the lead, `d75f458`, unreleased):** no
pivot; a coordinate key with no `rsid`, an empty `clin_sig` and an `rsid_candidates` entry carries a
just-module-creator warning naming the rsID to re-ask by (released in 0.48.25). It comes out when S169's fix is in our lock.

## F177 — no public reader lists the Ensembl lane by region, so issue #7's gene or region search cannot be built (format `S168`, registry `S37`)

**State: CLOSED 2026-12-21: both halves released and in our lock with v0.48.46 (format RM489 in 0.12.0, registry S37 in 0.39.0; our `variants_in_region` reads either).** Before: answered 2026-11-29 in both, accepted as minors, neither placed in a release. Format: `S168` became their RM489 (a public reader beside `lookup_loci`), our candidate taken as the entry; open there: one row per ALT or per record, and whether a span bound refuses. Registry: `S37` confirmed at 0.35.0 and filed for their pm (a new route and client method); their proxy rule allows a bounded window on `ensembl` and would refuse restricted lanes; it reads through the enricher's reader, so it waits on RM489. Filed 2026-11-29. Handed by the lead for RM148 (issue #7: search the
`ensembl` lane, `just-dna-seq/ensembl_variations_split`, by gene or GRCh38 region). Read on what we install
(enricher 0.9.0, registry 0.35.0): `resolver.lookup_loci` answers by rsID or exact `(chrom, start, ref, alt)`
only, and the registry's keyed lane lookup compares the lane's `id`, `chrom` and `start` exactly
(`key_compare.KEY_COMPARES`), so neither side can list a window. Asked: format `S168`, a public
`variants_in_region(reference, chrom, start, end, *, limit)` beside `lookup_loci` that says when the limit
cut it; registry `S37`, a range route over the lane on that reader. A gene stays ours (`gene_spans.gene_span`,
then the window). **Ours meanwhile: nothing.** Building the scan here would read the lane's parquet layout,
which is theirs (CLAUDE.md §2); verification by rsID and position is unaffected. Closes when both ship, are in
our lock and serving on both instances, and RM148 lands.

## Registry `S35` — an outside reviewer's edit can turn an owner's pinned critique into `curated` (no F#: the tester's S33 check)

**Closed 2026-11-26.** Both instances serve registry 0.34.4 (read 21:40 UTC), and the tester's check passed on the polygon the same evening (their notes `dbdc115`): on `sheep`'s own review a verdict change cleared the highlight, a rating-and-notes-only re-post kept it, the review deleted after. Server-side, so no client release of ours carries it. Before: released in registry 0.33.0 (on PyPI 2026-11-18, read in the wheel's `db/repository.py`), served by neither instance until 0.34.4. **State: answered 2026-11-17 within the hour (their `1ca4bb8`), confirmed in source, opened by 0.32's verified-only rule; both candidates filed for their pm as a minor, undecided (clearing the highlight on a verdict change needs no schema change and covers stored rows; a dated highlight needs timestamps the table lacks); also filed: rewritten notes keep the pin. Meanwhile our descriptions may say an edit keeps the pin (told the lead).** **Decided 2026-11-17 for their 0.33:** a re-post whose verdict changes clears the owner's highlight; an edit of notes or rating alone keeps it (their pm accepted that). Unreleased; our description's "an edit keeps the pin" turns half-true when 0.33 deploys (verdict edits stop keeping it). Filed 2026-11-17. On 0.32.0 a re-posted review keeps the owner's `highlighted` flag (`upsert_review` leaves it alone, by its docstring), so an outside `concerns` review the owner pinned can be re-posted `verified` and the card turns `curated` without the owner acting. Observed with one account on the polygon by the tester (`58741df`); the outside-account case read in their source, not run. Asked: a verdict change clears the highlight, or `curated` counts only a highlight newer than the last verdict change; or a sentence saying editing carries the endorsement. Ours: `registry_review`'s description follows whichever they choose (the lead's).

## F153 — an owner can review and highlight their own module, and the card reads `curated: true` (registry `S33`)

**CLOSED 2026-11-18: released in 0.48.14 (`v0.48.14`, `7e6d673`; registry floor 0.32.0, both instances serving 0.32.0), `registry_review`/`registry_reviews` say `curated` counts a highlighted `verified` review from outside the namespace; 0.48.12's "whatever its verdict" is gone.** **Released in registry 0.32.0 (on PyPI 2026-11-16), served by no instance yet (2026-11-16): `curated` counts only outside `verified` highlights (corroboration below); own stars unchanged.** **State: answered 2026-11-14, accepted (contradicts their 0.8.0 rule that curation comes from outside the namespace); on their roadmap, the fix undecided between refusing it and counting only outside reviewers; own stars ride with it; the DELETE asymmetry stays as documented. Our wording judged accurate. Filed 2026-11-14.** Found by the tester on the polygon (`docs/dogfooding.md`, F153): the
owner's own "verified" review, highlighted by the owner, raises `curated` exactly as a third party's would, and an
owner may star their own module. Read in the registry's tree at the time: neither `upsert_review` nor
`highlight_review` compares the reviewer with the namespace's owner, while its docs describe the highlight as
accepting someone else's answer. Asked: refuse it, or allow it, say so and let the card tell it apart. Also noted
there: a highlight of a missing review 404s while its removal answers 200. Ours meanwhile (the lead): the
description says an owner's highlight of their own review is self-curation the card does not tell apart, and our
messages stop claiming an act the registry did not perform. Nothing of ours refuses.

**Corroborated 2026-11-15 (F154, the tester):** a highlighted review raises `curated` whatever its verdict (a highlighted `concerns` audit read `curated: true` on the polygon), so S33's "outside reviewers only" would still let an outside `rejected` audit read as curated. Appended to the registry's inbox as a corroboration on S33, not a new S; asked: the card names the verdict, or `curated` counts `verified` only. Answered the same hour (their `1903722`): confirmed on their 0.32 branch, both candidates on their roadmap for their pm, undecided; our descriptions judged accurate. Our side released in 0.48.12: `registry_review`/`registry_reviews` say `curated` counts a highlight whatever its verdict. **Both candidates taken in registry 0.32.0** (on PyPI 2026-11-16): `curated` counts a highlight only from a reviewer with no role on the namespace and with verdict `verified`, read at query time. Our 0.48.12 sentence turns false on each instance as it deploys 0.32, so for a while it holds on one and not the other; the lead words it per instance or drops it then.

## F152 — `recover_rsid` says "records nothing here" for F508del as VCF spells it; its docstring names the wrong cause (format `S155`)

**State: answered 2026-11-14 as RM444, a patch, text only (their `f65c2a04`, unpushed): all four rows reproduce; the `none` headline, the docstring's anchor and `ref`/`alts` in `__str__` taken, plus "with the alleles given" when none were and the position-only advice to author the anchor SNV. A separate outcome declined (a minor). Our wording stands. Released in enricher 0.8.7 (tag `v0.8.7`, on PyPI 2026-11-15), **in our lock** (`37caadb`, the lead): our `next_step` dropped what RM444's text now says; released in 0.48.12 (`v0.48.12`, 2026-11-16).** Found by the tester through
`lookup_old_assembly` (`docs/dogfooding.md`, F152). Ensembl's GRCh37 record for rs113993960 is padded at
117199645, one base right of the left-aligned VCF spelling at 117199644, so the docstring's "padded against
unpadded" is not the cause. Filed: the `none` headline is false when records overlap, an indel's VCF position
without alleles comes back as the anchor base's SNV, and `__str__` names CLI flags (`--ref/--alts`) for library
callers. The anchored match itself is right and stays. Ours meanwhile (the lead): the tool's description and a
`none`-with-overlaps message saying retry, not absence.

## Registry client calls not wrapped, and why (CLAUDE.md §5; no F#)

**State: written 2026-11-14 from the lead's parity sweep** (`docs/seats/LEAD_NOTES.md`, "The registry parity
sweep", `f76d0af`), measured against the installed client 0.31.0 with reads probed on both instances the same day
by the lead. The calls this sweep wraps are the lead's to build; these are the ones that stay unwrapped. Each
reason is one of §5's grounds or a covering tool; a row with a trigger is wrapped once the trigger holds.

| Client calls | Reason | Wrap when |
|---|---|---|
| `hint_citation`, `hint_gene`, `hint_trait` | Covered: `lookup_citation` (by PMID, DOI or PMCID; the PMCID form since the lead's `d5ceaef`, released in 0.48.11) and `lookup_identifier` ask the same sources directly. No snapshot lane stands behind these hints, so routing them through the registry adds a third party and spends its budget with no miss to justify it. | a hint gains a lane our direct call cannot reach |
| `logs`, `get_tarball` | Covered: `registry_download` fetches the logs (`download(include_logs=True)`); a tarball is the same version in another container. | |
| `versions` | Covered while measured: `get_module` returned every version of every module on both instances (longest history 6). | a module passes 20 versions, the client's page size |
| `lookup_by_digest` | Covered: `registry_is_published` asks by `content_signature`, which survives a compiler change; an artifact digest moves with the build. | |
| `lookup_by_digests`, `lookup_by_signatures` | An operator's sweep: the batch forms classify a corpus. | |
| `pubkey` | Both instances answer `None`: nothing is signed to check against. | an instance signs; then pin its key in `registry_download` |
| `import_module` | A spec archive goes through `registry_publish`; the legacy parquet-only form carries no spec for any check here to read before a permanent publish. | |
| `admin_rename_account`, `merge_accounts`, `runs`, `run_log`, `deploy_status`, `deploy` (0.34.0) | Only a deployment calls them: site admins only (the saved polygon account answers `site_admin: false`). | |
| `assert_compatible`, `issue_jwt_token` | Transport: the client calls the first on every connection itself; the second is a web session's token exchange, and a static token serves every call. | |

`set_short_description` is not an abstention: `registry_set_subtitle` wraps it (`0395250`), closing F59 on our side.
`upgrade_status` (new in registry 0.32.0) is not one either: `registry_upgrade_status` wraps it, released in 0.48.14.
`rotate_key` (new in registry 0.34.1) is not one either: `registry_rotate_key` wraps it (the lead's `b862f69`, 2026-11-26, released in 0.48.22, `v0.48.22` `8b2f724`), refusing unsent below registry 0.34.1 and swapping the new key into the saved account through the backed-up write, read back; both instances serve 0.34.4.

## Compiler and enricher surfaces not wrapped, and why (CLAUDE.md §5; no F#)

**State: written 2026-12-21 from the lead's 0.9 ledger** (RM159, `docs/adoption/INTEGRATION_0_9.md`, `dc347c8`), at
the lead's handoff (653651452). Each row is a surface 0.9 added that we leave unwrapped, with the ground §5 accepts;
the ledger row holds the detail.

| Surface | Reason | Wrap when |
|---|---|---|
| Ensembl column groups: `ensure_snapshot(groups=)`, `cache pull --only ensembl --groups` (0.9, RM437) | Only a deployment needs them: no authoring pass in the enricher, compiler or format reads a group; only just-dna-lite's annotation pipelines do. `references/CLI.md` names the pull as a host step. Guarded by a test in `tests/test_cli_map.py` on upstream's readers (`3cf01cb`). | an authoring pass reads a group; the guard test fails then |
| `enrich(rsid_index=)` | Deliberately not passed: a given path is the only place `enrich` looks, so passing one would bypass `JUST_DNA_ENSEMBL_RSID_INDEX_CACHE` and the provisioned lane (`43f7dec`). The environment default applies. | |
| `RemoteSnapshots` / `LookupClients.snapshots` (0.9, RM430) | Unwired under desk #928's default: our routing (`routing.route_for`, the registry's hint and lane routes, each answer labelled `answered_by`) is the remote half here. A holder's proxy would be a second path to the same registry, and its Hugging Face read adds an outside answerer and sends an `HF_TOKEN` from the environment, which is the person's call. Reversal recipe in the ledger's gap-4 row. | the person decides Hugging Face may answer for this plugin |

## Registry `S32` — the variant catalog matches a key's spelling exactly (no F#: the lead's 0.31 reads)

**CLOSED 2026-11-18: released in 0.48.14 (`v0.48.14`, `7e6d673`; registry floor 0.32.0, both instances serving 0.32.0), `registry_claims` reports `spellings` and `matched`; the gene-symbol guard came out with the quoting client.** **State: answered 2026-11-14 (their `f4eca0b`), all three readings confirmed; on their roadmap, undecided.** **Released in registry 0.32.0 (tagged 2026-11-15, on PyPI 2026-11-16); served by no instance yet (2026-11-16: production 0.31.0, polygon 0.30.0); our lock 0.31.0.** Folding, `matched` and `haplotype` are server-side and reach our 0.31 client as fields; `gene_claims`' quoting needs the 0.32 client in our lock. 0.31's
`/variants?key=` answers empty for `RS429358`, `chr19:44908684:T:C` or `19-44908684-T-C`, a variant five production
modules cover (measured by the lead). A patch would fold rsID case, a leading `chr` and `-` onto the stored alias
forms, and quote the symbol in `gene_claims`' path; a minor would say whether the key matched any spelling and carry
a haplotype claim's name. Ours (`registry_claims`, `319765c`) passes the reply through, and its message says an empty
answer is about the spelling asked; no folding of our own. The folding is server-side, so
those sentences come out when an instance we read serves it (`/api/v1/version`), not when our lock moves; only
`gene_claims`' quoting comes with the client. The liaison tells the lead either way. Filed by the lead.

## Registry `S31` — `whoami` lists only owned namespaces; no call lists the caller's orgs (no F#: the lead's account tools)

**CLOSED 2026-11-18: released in 0.48.14 (`v0.48.14`, `7e6d673`; registry floor 0.32.0, both instances serving 0.32.0), the account check keeps an org-owned namespace from `whoami`'s `member_of`; `registry_create_org_namespace` no longer warns it will be forgotten.** **State: accepted as a reporting gap, filed for their next minor, undecided (answered 2026-11-13, their `56c515f`).** **Released in registry 0.32.0 (tagged 2026-11-15, on PyPI 2026-11-16); served by no instance yet (2026-11-16: production 0.31.0, polygon 0.30.0); our lock 0.31.0.** Shipped as filed: `member_of` (`via` `member` or `org:<name>`) and `orgs`, on `whoami` and `register`; a raw dict, so the picker can read them once an instance serves 0.32.
Authorization already reads memberships and the org cascade (`effective_role()`); only `whoami`'s report is short,
so a namespace reached through an org (`create_org_namespace`) or a membership (`add_member`) is in no account's
`whoami().namespaces`, and our token picker finds no account for it. Their filed shape is ours, additive: `member_of`
with `via`, and `orgs` with the role; `namespaces` keeps its meaning. Meanwhile our org-namespace tool records the
namespace on the saved account after the claim and says the next account refresh drops it (the lead, in progress);
that note comes out when the minor ships and the picker reads `member_of`. Filed by the lead.

## F150 — a live pass asked of `derived` is skipped by the deployment's `enrich_offline`, and the skip says to ask live (registry `S30`)

**CLOSED 2026-11-17: re-run on the polygon (registry 0.32.0, format 0.8.6), in-process on main (F107's driver, not the host wire, whose server was stale): `remote_derive` of `data/interim/recheck_08/fto_remote` with `passes=["gwas"]`, `live=true`, dry run, reads `passes_report` `[{"command": "gwas", "status": "ran", "detail": "223 association(s); 1 variant(s) covered, 0 with none"}]`, where 0.30.0 said `skipped`. The 223 match the lead's local run on enricher 0.8.4 (F146). Nothing written.** **2026-11-17 02:40 CET: both instances serve registry 0.32.0 (format 0.8.6). The polygon's `proxy_live_legs` reads gnomAD closed (`REGISTRY_HINT_ALLOW_GNOMAD`; `frequencies`, `gene-metrics`) and AlphaGenome open (`alphagenome expression`), so a skip is now named before a run; the live re-run of `passes=` with `offline=false` is still owed (deferred while the account's 7-day quota is past 90%).** **0.32.0 (on PyPI 2026-11-16) adds the field asked for: `GET /caches`' `proxy_live_legs` says which operator-gated live legs run. The polygon will likely go from 0.30.0 straight to 0.32.x; re-run there then, and read `proxy_live_legs` in the same run.** **State: released in registry 0.30.1 (on PyPI 2026-11-13, carries `dac4ccf`); not yet deployed: at 2026-11-13 both
instances still serve 0.30.0, so it reproduces until the next deploy, when the liaison re-runs it on the polygon.** The proxy now takes the caller's `offline`, and `enrich_offline` governs only the box's own
publish, so the skip's advice is true again. Saying up front which live legs run is a new field in their roadmap,
undecided. Our half (`_passes_from`) is fixed on main (`2a4b421`, the lead). Filed 2026-11-12 by the liaison, on the
tester's report. The
registry half only; our `_passes_from` dropping the list is the lead's. On registry 0.30.0 the live leg runs only
when neither the caller's `offline` nor the deployment's `enrich_offline` (default `True`) is set, and the polygon
runs at the default, so `remote_derive(passes=["gwas"], live=true)` comes back `skipped` with "ask with
offline=false". Read in their 0.30.0 source (`publish.py`, `derived.py`, `passes.py`, `config.py`). Asked for: the
skip names which side was offline, `/caches` or `/version` says whether live legs run, and the reference says the
deployment outranks the caller.

## F148 — the registry's keyed lane lookup serves lanes its `/caches` refuses to redistribute (registry `S29`)

**CLOSED 2026-11-18: released in 0.48.14 (`v0.48.14`, `7e6d673`; registry floor 0.32.0, both instances serving 0.32.0), `registry_lane_lookup` takes the lane's licence from the registry's own `terms` and names its source (`terms_from`), falling back to the installed catalogue only for an older registry.** **State: answered within the hour, by design (a refusal for the lookup, settled).** Their maintainer ruled on 2026-11-11 that a keyed subslice is a derivative and that serving means the whole snapshot, so every held lane answers keyed lookups and `/caches`' refusal covers only the whole snapshot; the ruling now stands in their API-REFERENCE.md (endpoints 46-47). Candidate (2), the lane's terms on each answer, is a new field (a minor) in their roadmap, undecided. Meanwhile `GET /caches` gives each lane's `remote_reason` to attach, which is our half: **done (`d9651d1`, released in 0.48.11, the lead)**, `registry_lane_lookup` carries the lane's `remote_reason` plus `licence`, `licence_notice` and `licence_url` from upstream's lane catalogue at no extra request; it drops out when their per-answer terms ship. **They ship in registry 0.32.0** (`terms` and `unpublished` on `lane_tables`/`lane_rows`, verbatim from the enricher's lane registry; `terms: null` means none stated); served by no instance yet (2026-11-16), and our 0.31 client passes them through once one does. Filed 2026-11-12 by the liaison, on the tester's report (`docs/dogfooding.md` F148). Registry
0.30's `lane_rows` answers `pharmvar` (CYP2C19*2, production and polygon; re-run here on production with no key),
`pubmind` (36 rows at APOE rs429358) and `mane` anonymously, while `/caches` records redistribution of the first two
as refused (PharmVar's terms §2; CC BY-NC-ND) and the third as unestablished. Whether a keyed read is redistribution
is the registry's and its maintainer's. Asked for: refuse such lanes in the lookup, or carry their terms on every
answer. Our half (the lane's terms travelling with `registry_lane_lookup`'s rows) is the lead's.

## F146 — the GWAS pass asks the Catalog v2 for a page of 1000 and is refused, so it fails on every module (format `S143`)

**State: CLOSED 2026-11-12 for `S143`; `S144` stays open (RM429, parked).** RM428 is installed (enricher 0.8.4, release 0.48.7), and the pass ran live on it: the lead's run on `fto_bmi` returned rs1421085's 223 associations in 218 requests, and the tester's in-process recheck matched (223 rows). The shipped plugin's 0.7 failure (v1's 410) is gone with 0.7.

**Follow-up `S144` (2026-11-11, the lead's reading, verified on 0.8.4):** the pass counts `size_refusals` but only logs them; `GwasResult` has no field for it, so an MCP caller never learns the Catalog's ceiling moved. Asked for a `size_refusals` field. **Answered as RM429, a minor** (the next minor branch); parked as of 2026-11-11. Their interim on 0.8.4: pass our own `client=GwasCatalogClient()` to `enrich_gwas` and read `client.size_refusals` after the run, a public attribute. **Our mitigation, on `adopt-0.8` (`d478756`, the lead):** `enrich_gwas_effects` builds its own client (none offline), reads `size_refusals` after the pass and warns when it is non-zero. It comes out when RM429 ships: read the result field and drop `_gwas_catalog_client`.

**State: released in 0.8.4 (on PyPI 2026-11-11); their step after upgrading: re-run the GWAS pass on any module it ran on 0.8.0 to 0.8.3 since the Catalog's change, since those filled no row. Before that: fixed in their tree (`f0433de5`); no 0.7.4 (their maintainer's decision), so the released plugin gets the GWAS pass back only by moving to 0.8.4.** The pass asks 500 per page; on a 400 to the first request it asks once more with no size and warns once per run; a live guard test checks the page size. Answered within the hour: RM428, high. Ask 1 (`_PAGE_SIZE = 500`) is a patch after 0.8.3; the guard (an opt-in live test) and a fallback page go to their pm. The Catalog moved, not the code: `size=1000` worked on 2026-11-04 (their RM354). A 0.7.x patch reading v2 would be `v0.7.4` off `v0.7.3` carrying RM354 and RM428 (done once before, 0.7.2); that is RM428's ask 4, for their pm and lead to put to the person. Filed 2026-11-10 by the liaison, on the tester's report (`docs/dogfooding.md` F146).
Enricher 0.8.3 and their `main`: `gwas.py`'s `_PAGE_SIZE = 1000` is sent as `size` to `/associations`, which
answers 400 above 500, so `enrich_gwas_effects` returns no rows for any rsID. Reproduced by curl (1000 → 400,
500 → 200). **Main is down too (the tester's correction, reproduced 22:59 UTC):** the Catalog retired the v1 REST API that
enricher 0.7.3 calls, which now answers 410, so the shipped plugin's GWAS pass returns nothing on any module.
The way back is an 0.8 carrying the fix (or a 0.7.x patch reading v2, asked in S143's correction). No
mitigation of ours. Asked for: `_PAGE_SIZE = 500` and a test bounding it; a retry with a smaller page weighed.

## F143 — a namespace cannot be renamed; `rename_account` renames the handle only (registry `S28`)

**State: reversed and released in registry 0.29.0 (2026-11-11), on PyPI; the polygon serves it (format 0.8.3).** `rename_namespace` (client, `registry-client rename-namespace`) moves every version, amends `identity.namespace` and `canonical_id` outside the digest, `content_signature` and signature, and keeps the old name as a permanent alias (`X-Namespace-Current`). `rename_account` now also moves the handle-spelled namespace. 0.29 floors `just-dna-format>=0.8.3`, so a tool for it belongs to `adopt-0.8`. **Earlier:** declined by design, the same evening. `ns/name@version` is a published identity: the manifest's `canonical_id`, what consumers pin; a re-publish under a new namespace is refused as `409 duplicate_content`, since each version's data is claimed by `(test-sheep, name)`. The documentation half (`rename_account`'s docstring, the CLI help, CLIENT.md) shipped in 0.28.6. Their route on the polygon: claim the new namespace, `delete_module` each module under `test-sheep`, republish; that waits on the person's go. Filed 2026-11-10 by the lead. The person asked to move the polygon namespace `test-sheep`
(44 rehearsal versions) to a new `test-`-prefixed name. The registry client 0.28.5 offers `rename_account`,
`admin_rename_account` and `merge_accounts`, and nothing that names a namespace: its docstring says the old handle
stays reserved and "nothing published changes identity", and the lead's dry run listed every version still under
`test-sheep/`. Nothing was applied. Asked for: a namespace rename or transfer with an alias for the old name, a
dry run and a per-version report, or, if a published `namespace/name` is deliberately fixed, saying so in the
docstring and CLI help. No mitigation of ours; a tool follows once upstream has the call.

**Parity gap beside it (ours, not upstream's): closed in 0.48.11 (`6ba23f6`, the lead).**
`registry_rename_account`, `registry_create_org` and `registry_create_org_namespace` wrap the client's calls, beside
`registry_rename_namespace`. Not wrapped, with the reason (CLAUDE.md §5, "only a deployment calls it"; the whole list is under "Registry client calls not wrapped" above):
`merge_accounts` and `admin_rename_account`, site-admin calls only; the saved polygon account answers
`site_admin: false`, so neither could be tried here. An org namespace recorded on the saved account is dropped
again by the start-up check until registry `S31` ships (entry above).

## F130 — the repeat-count warnings name `RUC`/`CIRUC` over a declared `source_field=FORMAT/REPCN` (format `S136`)

**State: CLOSED 2026-11-12.** Re-run on the installed compiler 0.8.4: `validate --strict assets/htt_cag_repeats` gives both repeat-count warnings naming the module's own field ("the field this module names (FORMAT/REPCN) is not one this format can type", "a caller's own field (FORMAT/REPCN) may come with an interval of its own"), with VCF 4.4's `RUC` kept beside it as the format's reference.

**State: answered and fixed in tree the same hour (RM414, their `89610c38`), not released; ships with their
next patch, which reaches us only with the 0.8 adoption.** When every bin names a `source_field` that is not
VCF's own, both warnings name that field; the fractional one says the format cannot type it and keeps VCF 4.4's
typing of `RUC` beside it. Codes and published phrases unchanged. Filed 2026-11-07 by the liaison, on the
tester's report; reproduced on compiler 0.7.2 and 0.8.0. No mitigation: the warnings pass through.

On `assets/htt_cag_repeats` (`validate_module`, strict), every bin declares `source_field=FORMAT/REPCN`,
`source_element=largest` (ExpansionHunter, a whole number), yet two warnings reason about VCF `RUC`
(a Float) and `CIRUC`: `binning._VCF_MEASURE_FIELDS` keys on `measure_kind` alone and never reads
`source_field`. The fractional warning does not apply to an integer field; the spanning one does in substance
(ExpansionHunter reports `REPCI`) but names a field the author does not use.

## F132 — the ClinVar-pass skip names `clinvar pull`, which no command registers; and a remedy key (format `S142`)

**Patch half re-run 2026-11-12 on the installed enricher 0.8.4:** no installed source quotes `` `clinvar pull` ``; `assertions.py` and `cli/pass_commands.py` both name `cache pull --only clinvar`. Ask 3 (a remedy key, a minor) is still open, so the entry stays.

**State: answered the same hour: RM427. Asks 1 and 2 are a patch, ask 3 a minor for their pm.** Filed
2026-11-10 by the liaison, on the lead's hand-off. Our half is resolved (`docs/previous_issues.md` F132, `58ea0dc`,
shipped in 0.48.5): `cli_map.on_this_surface` maps every command the two typer apps register and returns nothing
for `clinvar pull`. Triage: keep it abstaining until RM427 ships.

**Our walk missed a second site.** The CLI's own skip line moved to `cli/pass_commands.py` on 0.8.2 and still says
*"provision one with `clinvar pull`"*, unprefixed, so a walk keyed on `just-dna-*` could not see it. Their guard
walks unprefixed spans too. **On ask 3, the validate/compile channel already has a key:** RM131's warning codes,
one per remediation, are in format 0.7.1's `vocab.VALID_WARNING_CODES` (`module_not_closed` among them), so that
channel can map by code today. The gap the minor would close is the enricher's log lines, which carry no code.

`assertions.py`'s no-snapshot skip says *"Provision one with `just-dna-enricher clinvar pull`"* on enricher 0.7.3,
0.8.2 and their `main`. On 0.8.2 `clinvar` has `build`, `publish` and `citations`, and the fetch is `cache pull`. Our
walk of every quoted `just-dna-* …` command in the 0.8.2 sources found no other prefixed one. Asked for: (1) the wording, (2) that walk as a guard test in their tree, and (3) weighed rather
than pressed: a structured `remedy` key on `hints.Finding` and the validate/compile warnings, so our map stops
reading their text. We also named the reason against (3): most remedies are log text that never becomes a
`Finding`.

## F135 — `GeneLocusConflict`'s message guesses the rsID is the invented half (format `S141`)

**Patch half re-run 2026-11-12 on the installed enricher 0.8.4:** `identifiers.py` carries "Either half may be the wrong one", and the old guess is in no installed source. The minor half is still open, so the entry stays.

**State: answered the same hour: RM426, with their pm to size.** Naming both readings is a patch; naming the
gene the rsID sits in (read from `consequences.csv` when its pass ran; `resolution.csv` carries no gene) needs a new
field on the public `GeneLocusConflict`, so a minor. Filed 2026-11-09 by the liaison, on the lead's hand-off. Our half is
resolved (`docs/previous_issues.md` F135, `a924b2d`): `check_identifiers` names `enrich_module` when the
comparison is skipped.

`GeneLocusConflict.__str__` (enricher 0.7.3 and their `main`) ends *"a real symbol beside an invented rsID is
what a machine-written summary produces"*. On the probe's rs1801394 both halves were real: the rsID is MTRR's, on
chromosome 5, and the summary paired it with MTHFR. Asked for: a message naming both cases, and where a sidecar
on disk already names the gene the variant sits in, that gene.

## F142 — `ExpressionEffectRow.effect_size` is described as an aggregate; it is one track's value (format `S140`)

**State: CLOSED 2026-11-12, upstream half.** Re-run on the installed format 0.8.4: `ExpressionEffectRow.effect_size`'s description (`just_dna_format.expression`) now reads "The single strongest of the scorer's tissue tracks ..., not an aggregate over the tracks", and no installed source carries "aggregated over the scorer". Our half shipped in 0.48.4 and stays as written.

**State: answered the same hour: RM425, a patch, wording only.** Filed 2026-11-09 by the liaison, on the
tester's report. Our half
(the same sentence in `enrich_expression_effects` and `top_expression_effects`) shipped in 0.48.4.

The field's description (format 0.7.1 and their `main`) says *"aggregated over the scorer's tissue tracks"*. The
enricher's `_summarise` keeps the single strongest track with its sign and takes the majority sign for
`effect_direction`, as its docstring and their `docs/SCHEMAS.md` say; so the two disagree in about one row in six
of the tester's Atlas runs (128 of 819, 24 of 126), and the values are right.

## F139 — `record_verification` re-signs records of checks it did not re-run over new authored bytes (format `S139`)

**Patch half re-run 2026-11-12 on the installed enricher 0.8.4, passes:** over a copy of `assets/mthfr_folate` (13 records), with `studies.csv` edited, `record_verification` given one fresh `reference_allele` record wrote that record alone and logged "verification.json held 12 record(s) put over different authored bytes, not re-signed over these: ..."; a second call with the bytes unchanged kept both records (RM45 intact). The per-record binding (a minor) is open, so the entry stays. `audit_module`'s `checks_older_than_the_last_edit` came out on main (`c14cee2`, the lead, 2026-11-13).

**State: patch half released in 0.8.3 (2026-11-10), not in our lock (`<0.8`); the per-record binding (a minor) is open.** Answered the same hour: RM423, high, with their pm to size. Candidate 1 (drop carried records when the
binding moved, logged) is the patch half; a per-record binding is a minor. They call our interim (a record older
than the newest authoring edit read as not current) sound. Filed 2026-11-09 by the liaison, on the tester's report. **Our mitigation
shipped in 0.48.4:** `audit_module`'s `checks_older_than_the_last_edit` (`docs/previous_issues.md` F139). It is a
heuristic over our own log; whether it comes out once RM423 is in our lock is the lead's call.

Reproduced on enricher 0.7.3 and 0.8.2 with a script over a copy of `assets/fto_bmi`: a `gene_locus_agreement`
record written, a `variants.csv` row added, a second check recorded. The file's `module_hash` is then the
current bytes and the old record rides along with its old `checked_at`; validate raises no staleness and
reports its finding as the module's. The cause, read in the code: `merge_records` keeps records for checks
absent from the run whatever `existing_still_binds` says, and `attest` signs them under the new binding,
while the closure beside them is dropped in the same case. Asked for: drop carried records when the binding
moved (interim), or a per-record binding read per check (the fix).

## F137 — a `resolution.csv` row for a variant the author removed compiles silently and publishes (format `S138`)

**State: CLOSED 2026-11-12, upstream half.** Re-run on the installed compiler 0.8.4 over a copy of `assets/mthfr_folate` with a `resolution.csv` row for rs1801394 added: `validate --strict` exits 0 with "warning: resolution.csv places 1 identity(ies) no table in this module names: ['rs1801394']. Delete those rows ...". Our audit signal stays, as written below (offline, names the repair).

**State: released in 0.8.3 (2026-11-10), not in our lock (`<0.8`).** Answered the same hour: RM422, a patch, with their pm to size. One more arm of the existing
`derived_row_orphan` warning, over `resolution.csv`, in both modes; the subject set is every authored table.
The `clin_sig_*` pair already has its arm, reading `variants.csv` only by design, which is why our probe (no
`variants.csv`) could not show it. Filed 2026-11-09 by the liaison, on the tester's report. The upstream half only. **Our
mitigation shipped in 0.48.4:** `audit_module`'s `sidecar_rows_nothing_authors` signal and `refresh_sidecar`'s
`no_longer_authored` (`docs/previous_issues.md` F137, F138). It stays after RM422 lands: the audit is offline and
names the repair.

Reproduced on compiler 0.7.2 (installed) and 0.8.2, `compile --strict`, both exit 0: a spec whose authored
tables name rs1801133 and rs1801131, beside a `resolution.csv` that also places rs1801394 (5:7870860 A>G,
GRCh38), the variant the author dropped. No warning names it, and `manifest.derived` lists `resolution.csv`, so
a publish ships it. `git log v0.8.2..origin/main -- compiler/src` was empty on the day, so trunk is the same.
The row never reaches a parquet (the tester measured equal `artifact_digest` and `content_signature` with and
without it); what ships is the sidecar file. Asked for: a warning per sidecar naming the rows whose subject no
authored table names. The `clin_sig_*`
sidecars raise the same question; the probe's were header-only, so it is unreproduced there.

## F131 — `bins_ungrounded` says "no bin pmid" when one bin carries one (format `S137`)

**State: CLOSED 2026-11-12.** Re-run on the installed compiler 0.8.4 over `assets/htt_cag_repeats`: `bins_ungrounded` reads "3 of 4 bin(s) ... carry no grounding evidence of their own (no bin pmid, and no studies.csv rows; 1 other bin(s) do cite one)".

**State: answered and fixed in tree the same hour (RM415, their `89610c38`), not released; ships with their
next patch.** The clause is chosen by whether any bin cites: here *"3 of 4 … carry no grounding evidence of
their own (…; 1 other bin(s) do cite one)"*. Filed 2026-11-07 by the liaison, on the tester's report. No
mitigation.

Same module, no `studies.csv`, the `36-39` bin carries `pmid=27335115`: *"3 of 4 bin(s) state a threshold and
the module records no grounding evidence at all (no studies.csv rows, no bin pmid)"*. The count is right; the
clause is fixed text written for the all-ungrounded case, so here it is false.

## F127 — a CPIC draft's skipped-allele warning names `TA(8)` on a gene that has none (format `S135`)

**State: CLOSED 2026-11-12.** Read on the installed enricher 0.8.4 along the path that emits the warning, not by grep: `cpic.py` no longer reports a `"notation"` skip (its comment at the old reason says DEL/INS/repeat notations are now drafted as VCF-anchored indels), so no skip line can carry the fixed example list. Not re-run live: a CPIC draft needs the network; upstream's own run on 0.8.1 drafted TPMT `*42` and `*47`.

**State: answered the same hour: already fixed in 0.8.0 (RM253), not in our lock.** The 0.8 drafter spells
DEL/INS/repeat notations as VCF-anchored indels and each skip line names only that run's alleles; reproduced
upstream on 0.8.1, `draft --gene TPMT` warns once (the bare `*1=DEL`) and drafts `*42` and `*47`. **Our filing
was wrong on one point:** the `DELTCT`/`INSCGGG`/`TA(8)` found on their `main` at `f5d7170` sit in a code
comment and a docstring, never a warning; we grepped the string rather than reading the path that emits it.
Closes with the 0.8 adoption (map item 9). Filed 2026-11-07 by the liaison, on the tester's report; low,
wording only, no mitigation.

`draft_from_cpic(gene="TPMT")` on enricher 0.7.3 warns that three defining alleles were skipped as *"a
deletion/insertion or repeat notation (`DELTCT`, `INSCGGG`, `TA(8)`)"*, then lists the real ones (`*1=DEL`,
`*42=INST`, `*47=DELAAGT`). The parenthesis is the fixed example list in the `"notation"` reason of
`just_dna_enricher/cpic.py` (0.7.3), so a TPMT draft reads as though TPMT carried
UGT1A1's `*28` repeat. Asked for: drop the examples, or mark them as examples. Close when an enricher release
without them is in our lock.

## F115 — constructing an enricher client exports the working directory's whole `.env` (format `S124`)

**State: CLOSED 2026-11-12.** Re-run on the installed enricher 0.8.4 in a scratch directory whose `.env` defines one probe variable: constructing `EutilsSettings()` leaves it out of `os.environ`. The cache-resolver half (`default_*_cache_dir`, `_resolve_*`) still exports the file with its default `load_dotenv_file=True`; checked, it does. That is upstream's closed decision (their RM102, reopened by RM301 for credentials only), so it is settled, not open. Our `userconfig.origin` stays, as written below.

**Status (2026-09-27):** **fixed in tree, not released** — format-tree `S124`, answered as their
`RM301` (commit `abaaf28` on `just-dna-format` main): every enricher credential reader now uses
`locations.env_value(var)`, which reads one key and exports nothing. The cache resolvers still export
the file unless called with `load_dotenv_file=False`. Close when an enricher release carrying RM301 is
what `uv sync` installs, and re-check the cache-resolver half then.

**Filed first against the wrong package, and corrected by the registry's own triage.** We reported it
as registry-tree `S27`, blaming `just_dna_registry/config.py`'s bare `load_dotenv()`. That call is
real, but our import path never loads that module: measured by spying on `load_dotenv`, the first
export comes from `EutilsSettings.__post_init__` → `locations.load_env`, reached through
`net.build_services`. The registry archived `S27` pointing at `S124` and fixed its own CLI's lookup to
search from the working directory anyway (`30acc83`, unreleased). **Lesson: name the loader from a
stack trace, not from a grep for `load_dotenv(`** — the grep found a real call on a path we never take.

The symptom: `remember_setting` reported `source: environment` for a project `.env` value. Mitigated
here by `userconfig.origin` deciding the layer by value rather than by a snapshot, pinned by
`test_a_value_an_earlier_loader_brought_in_is_still_attributed_to_its_file`. That mitigation stays
correct after the fix, so nothing here needs to come out when it lands.

## F118 — `source="authored"` in `resolution.csv` covers two opposite situations (format `S127`)

**State: CLOSED 2026-11-12.** Re-run on the installed compiler 0.8.4 over a copy of `data/interim/statin_response`: `validate` reports "VRS allele identity covers 166/183 ..." and its no-ALT line now reads "17 allele(s): no ALT recorded ... verification.json's `rsid_coordinate_agreement` record names authored rsIDs the injected Ensembl snapshot carries no record for, and a newer snapshot may fill their ALT". Fix (b) was what we asked; the row-level split of `source="authored"` was not taken, and the record carries it.

**Status (2026-10-25):** filed as format-tree `S127`, unanswered. **Not mitigated here, by choice.**

Found while building `data/interim/statin_response` (a CPIC-drafted SLCO1B1 + CYP2C9 module,
enricher 0.7.3, format 0.7.1, compiler 0.7.2). RM251 works — 117 of 130 rows came back
`source="cache"` with `ref`, `alts` and a `ga4gh:VA` id, where the pre-fix shape S104 reported was
0% VRS coverage. The 13 that stayed `authored` are two populations with nothing in the row to tell
them apart: six have no rsID at all (CPIC publishes a position and no rs-number, so no lookup was
ever possible), and seven carry a live rsID the Ensembl lane does not know (recent high-numbered
ids; the snapshot predates the dbSNP build). Both read `source="authored", status="resolved"`,
empty `ref`/`alts`, and the compile folds them into one VRS-coverage warning.

The remedies are opposite — the first is permanent, the second is "pull a newer lane" — so an agent
deciding whether a module is finished cannot tell *done* from *refresh your cache* without reading
`rsid_status` against `ref` row by row, which is what we had to do.

**Corrected the same day, before upstream answered.** The published `verification.json` already
states the split by name, in `rsid_coordinate_agreement`'s `detail`: it lists the seven rsIDs the
snapshot has no record for, says *"absent from this snapshot is not absent from Ensembl"*, and names
the two indels separately. So the information is recorded. What stands is only that it lives in a
different file from the rows it describes, and the VRS-coverage warning does not point at it. The
correction is appended to `S127` upstream. **Lesson for us: read the attestation before reporting a
missing distinction** — `verification.json` is where a check says what it could not compare.

**No guard here.** A heuristic on our side would have to key on "the rsID looks recent", which is
not a fact the sidecar carries. The module states the split in its README instead; see
`data/interim/statin_response/README.md`.

## F113 — `lookup_citation(doi=…)` returns existence and no title (format `S113`)

**State: CLOSED 2026-11-12.** Fixed in 0.8 and in our lock (0.8.4, release 0.48.7). The lead's reading on 0.8.3 (below) is the reproduction; 0.8.4 changed nothing on that path (its entries are RM425 to RM428). Our Crossref read came out in `7ff1fdc`.

**Re-read on 0.8.3 (the lead, `adopt-0.8`, 2026-11-11):** fixed upstream. A DOI alone gets its work's title, including a DOI with no PubMed record (Crossref's), so our Crossref read comes out on the branch (`7ff1fdc`). Closes here when that branch lands on main.

**Status (2026-09-25):** filed as format-tree `S113`, unanswered. **Mitigated here in 0.41.0**:
given a DOI and no PMID, `lookup_citation` reads Crossref's `/works/{doi}` itself
(`discovery.crossref_work`, called from `_crossref_identity` in `tools/research.py`), fills `title`,
`journal`, `year` and `first_author`, and adds an info finding with `source: just-module-creator`
naming Crossref. `pmid` stays null. Checked live: `10.1038/ng826` returns Enattah 2002's title.
Remove the bandaid and `tests/test_f113_doi_title.py` when a release we install fills `title` on the
DOI path. Found in the 2026-08-31 round (4 of 4 runs) and given no id until today:

**`lookup_citation(doi=…)` returns `doi_exists: true` and null title, journal, year, author** — and
all four runs arrived holding a DOI, because that is what the prompt gives them. Each identified the
paper by putting the DOI through `literature_search` as free text instead. The tool's own thesis is
that *existence never settles identity, only a title does*; on the DOI path it hands back existence
and no title, which is the one shape it exists to refuse. This is the highest-count finding in the
round with no id of its own.

**Re-probed 2026-09-25, enricher 0.7.2.** `lookup_citation(doi="10.1038/ng826")` (Enattah 2002, PMID
11788828) returns `doi_exists: true` with `pmid`, `pmcid`, `title`, `journal`, `year` and
`first_author` all null, and `findings: []`. Upstream's DOI branch calls `CrossrefClient.exists()`,
which already fetches `/works/{doi}`, and discards the body that carries the title. That is candidate
fix 1 in the note. Close when a release we install fills `title` on the DOI path.

## F108 — the literature pass checks quotes against the abstract when PMC serves the paper whole (format `S110`)

**Re-read on 0.8.3 (the lead, `adopt-0.8`, 2026-11-11):** 0.8's `PmcBiocClient` reads PMC6463297 whole, but `extract_bioc_text` joins table cells into running text, where ours keeps them tab-separated. Our reader stays after the adoption.

**Status (2026-09-24):** format-tree `S110` accepted the same day — the BioC rung is their `RM257` and
the manuscript gate is taken, both **in tree and uncut**; the 404/500 split is open as their `RM258`. Mitigated here for *reading*:
`fetch_fulltext` now asks PMC BioC after Europe PMC (see `previous_issues.md`). **Not mitigated for
the check**: `enrich_literature_pass` runs upstream's fetch loop, which asks Europe PMC only and only
for `isOpenAccess` records, so an author manuscript's quotes are still matched against the abstract
and published as a miss (`S109` / `F111`). Close when a release we install carries a BioC rung and a
gate that lets an author manuscript through.

## F105 — a row with no `gene` cannot be put to the AlphaGenome pass, and no sidecar maps a position to one (format `S112`)

**State: CLOSED 2026-11-12, released in 0.48.8 (`102401d`).** Upstream's answer installed, and it was a capability for us to wrap. RM259's `just_dna_enricher.gene_spans.genes_covering(chrom, position)` is in our lock (enricher 0.8.4): MANE genes whose span plus the 512 kb horizon covers a position, as query hints for a row with no `gene`. Our AlphaGenome rows mode still reports such rows `no_gene` (`expression.py`), so wrapping it is parity work for the lead (CLAUDE.md §5). Closes when that ships. **Wrapped on main the same day (`7e8291d`, the lead):** `enrich_expression_effects(rows=true)` returns `no_gene_candidates` from `genes_covering` for each `no_gene` row.

**Status (2026-09-24):** filed as format-tree `S112`, unanswered. Our rows mode reports such rows as
`no_gene` and fills nothing. Checked first, on the owner's rule (*"can we get gene if derived sidecars
or not? If yes — ours, if none provides it — theirs"*): no derived table carries both a variant and a
gene except `expression_effects.csv` itself. The ask is a position-driven query using MANE spans as
query hints, with the Atlas attributing the gene, plus a declared sidecar dependency graph.

## F94 — no lane declares its size, so an offer had to `du` a provisioned box to price one (format `S97`)

**CLOSED 2026-11-18: the lead removed `_LANE_KB`/`_DECLARED_KB`; every lane is priced from the registry's `approx_mb` (`3934432`, released in 0.48.15, `55a42b6`).** **State on 2026-11-07 (the liaison): released and in our lock, reproduction passes; the code removal is the
lead's.** On the installed enricher 0.7.3 (`.venv/.../site-packages`, the floor `>=0.7.3`), every one of the 15
`CACHE_LANES` declares `approx_mb` and `caches.provisioning_closure` exists, so `_kb_for` already answers from
the lane for every lane object and `_LANE_KB` / `_DECLARED_KB` answer only the by-name path (a parent named by
another lane), which `CACHE_LANES[name]` could answer instead. Two readings for whoever removes them: a small
lane now prices at `1` MB ("at most a megabyte", upstream's rounding) where our table said 13 KB, which moots
the three-decimal comment beside it; and `alphagenome_avi` declares 30000 MB, the built snapshot, where our
`_DECLARED_KB` and `_OFFER_CEILING_MB` comment say 88.5 GB, the source artifact an operator fetches to build
it. Both sit above the 20 GB ceiling, so the offer does not move.

**State before: ANSWERED AND FIXED IN THE UPSTREAM TREE WITHIN THE HOUR — STATE 2, so our table stays.**
Filed 2026-09-11 while building `provision_caches`; `CacheLane` gained **`approx_mb: int | None`**
and the module gained **`provisioning_closure(lane)`** the same afternoon, both in the 0.7 source
tree. Neither is in a release, and `main` installs from PyPI where the whole `just_dna_enricher.caches`
module is absent, so the mitigation is gated on the **release** and not on the symbol (the standing
rule — the editable sibling install reads their working tree).

**What we needed and could not ask for.** A first-run offer has to state what it costs. `CacheLane`
carried fifteen fields about *whether* and *how* a lane arrives and none about *how much*, so
`provisioning._LANE_KB` is a dated `du` over this box — the same hand-kept shape their own RM176
retired for lane *names*, and a size drifts faster than a name does. The measurement is now the
**fallback**: `_kb_for` reads `lane.approx_mb` where the install declares one and reports which
answered in `estimate_basis`, so the two cannot be confused.

**The half that was a doc gap rather than a missing field.** `mitomap_miss` declares `parents` and
is about a megabyte built, and its parents are `mitomap` and ClinVar — 300 MB. Nothing in the
docstrings said a derived lane's provisioning cost is dominated by a parent it pins; `parents` read
as a correctness fact (which digests get recorded) rather than a cost one. Their `provisioning_closure`
answers it transitively and the docstring now says so. We report build cost and pull cost as two
numbers either way, because "about 15 MB" is true of the build and false of the session.

**Retire this entry** when the floor in `pyproject.toml` names a published enricher carrying
`approx_mb`, at which point `_LANE_KB`, `_DECLARED_KB` and the `provisioning_closure` fallback all
come out together — and delete them because the fact is then unconditional, never because the floor
"guarantees" it: `approx_mb` landed *after* the 0.7.0 stamp, so `>=0.7.0` is satisfied by installs on
both sides of it.


## F93 — `sidecar_write_path` follows the file you read only if you ask by the table key (format `S96`)

**CLOSED 2026-11-18: the lead removed `tools/proxy.py`'s `_TABLE_KEY_FOR`/`_dest_for`; `layout.sidecar_write_path` is asked directly (`43a36f5`, released in 0.48.15, `55a42b6`).** **Reproduced 2026-11-07 (the liaison), on the installed packages** (`.venv/.../site-packages`; format 0.7.1, compiler 0.7.2, enricher 0.7.3): `layout.sidecar_spellings` answers `('sources.csv', 'licensing.csv')` for either name, `layout.sidecar_key` exists, and in a directory holding `sources.csv`, `sidecar_write_path` returns `sources.csv` for both arguments. The fix is released and in our lock: `_TABLE_KEY_FOR`, `_dest_for` (`tools/proxy.py`) and the probe test in `tests/test_routing.py` can come out, which is the lead's.

**State: FIXED HERE; ANSWERED AND FIXED IN THE UPSTREAM TREE THE SAME HOUR — STATE 2, so the
mitigation stays.** Accepted as their **RM224** and shipped in the uncut 0.7.0:
`sidecar_spellings(name)` now normalises through a filename → key map published as
`layout.sidecar_key`, so `sidecar_write_path`, `resolve_sidecar`, `sidecar_candidates` and
`preferred_spelling` all answer the same for either spelling, and their reply says outright *"delete
the shim; your asymmetry test should now fail, which is the signal you built it to give."*

**`sidecar_key` is the wrong thing to probe for, and the reason is a third state this file's own
three-state rule does not cover.** It is present in the format **source tree** and absent from the
**wheels** the registry builds against — one release number, two answers, neither of them PyPI — so a
`hasattr` on it reads which toolchain we happen to have installed rather than the fact we depend on.
The probe is therefore the behaviour: `sidecar_spellings("licensing.csv")` carrying an alias. Found
2026-09-11 when the registry hit it in a note of their own that named the symbol as available.

**Two of our own scheduled deletions were wrong on that state, measured 2026-09-11.** Grepping for
the *shape* rather than the action — a note naming a **time** instead of a **condition** — found both
in an hour: `routing.py` and `tests/conftest.py` each said *"delete the guard when the floor moves to
0.7"*, and `just_dna_enricher.caches` was added two days **after** the enricher was stamped `0.7.0`,
so `>=0.7.0` is satisfied by an install without the module. Obeying that note deletes a guarded import
of a **whole absent module**, which takes the server down at start-up. The second said *"delete this
once the floor moves to 0.25"*, and seven of the nine proxy methods landed on the registry's client
**after** its `0.25.0` stamp — the stamp is 03:45 and the methods are 04:09 the same morning. Both now
state the condition: no install we support can be missing the symbol, which is a claim about installs
rather than about a release.

**And the state below the rungs: a version floor cannot express a mid-release split.** The registry
measured it on the neighbouring seam — `VariantHint.checked` was split into `checked` + `snapshots`
**after `0.7.0` already existed as a version**, so an install satisfying `just-dna-enricher>=0.7.0`
may hand a caller either shape and no floor tells them apart. That is the strongest available argument
for CLAUDE.md §11's *verify by symbol, never by version*, because it is not a stale line being
corrected — it is a floor that was never able to carry the fact. **Nothing here gates on a version on
that seam**, checked: `routing._labels_only` withholds a path-shaped entry whichever shape arrives, so
it is right on both sides of the split by construction rather than by pinning. Keep that property when
the floor moves to 0.7 and the six capability probes come out — a probe deleted on the grounds that
*the floor now guarantees it* is the mistake this state describes.

**It does not get deleted yet, and the reason is §8's three states.** Our floor is 0.6.6 and `main`
installs from PyPI, where the defect is present — a fix in a sibling checkout is not a fix our users
have. So the test that announced the turnover was **reshaped rather than removed**: it probes for
`layout.sidecar_key` and asserts the matching upstream answer either way, so a third behaviour fails
instead of being absorbed, and `_dest_for` is asserted correct on both toolchains. **Delete
`_TABLE_KEY_FOR`, `_dest_for` and that probe when the release carrying `sidecar_key` is what
`uv sync` gives us** — the same cut that drops the `<0.8` ceiling debate.

**What we measured**, format 0.7.0:

```
layout.sidecar_write_path(spec_dir, "licensing.csv").name  -> 'licensing.csv'   # spec_dir holds sources.csv
layout.sidecar_write_path(spec_dir, "sources.csv").name    -> 'sources.csv'     # same directory
layout.SIDECAR_SPELLINGS  ->  {'sources.csv': ('sources.csv', 'licensing.csv')}
```

The map is keyed on the **table key** `sources.csv` — the name `sources.parquet` and
`manifest.sources` keep — so `sidecar_spellings("licensing.csv")` carries no alias and
`resolve_sidecar` never sees the deprecated copy. The docstring's promise ("the copy that exists,
else the preferred spelling") holds for the *directory* and not for the *argument*, and nothing in it
says the argument is a different namespace from the filenames on disk.

**Why we met it and the next consumer will too.** A caller holding bytes has a filename, not a key:
`'licensing.csv' in DERIVED_FILES` is `True` and `'sources.csv' in DERIVED_FILES` is `False`, so the
registry's own roster hands you exactly the spelling that does not resolve. `remote_derive` reads the
member name out of a tar.

**What it cost us, and the write was the milder half.** The displacement diff looked for
`licensing.csv`, found nothing on a spec carrying `sources.csv`, and reported **no rows leaving the
table** while the replacement went ahead under the other name — a silent wrong write, and the one
thing the capture rule exists to make impossible. The write half would have left two spellings of one
table, which `revalidate` refuses rather than merges, so that one is loud.

**Mitigation:** `_TABLE_KEY_FOR` and `_dest_for` in `tools/proxy.py`, comprehended from
`SIDECAR_SPELLINGS` so a second aliased table needs no edit here. Three tests pin it and one of them
asserts **upstream's** asymmetry as well as our translation — the day the map is keyed both ways that
test fails and says the shim is redundant, which is the only trigger to delete it.

## F89 — an overlay `reason` is inside `content_signature`, so fixing a typo mints a new content identity (format `S87`)

**Reproduced 2026-11-07 (the liaison), on the installed packages** (`.venv/.../site-packages`; format 0.7.1, compiler 0.7.2, enricher 0.7.3): `base.content_identity_exclusions(OverrideRow)` is `{decided_at, decided_by, reason}`. Nothing of ours to remove.

**State: CLOSED the same day. Accepted, decided with the maintainer and shipped in the uncut 0.7.0 as
`RM180`, verified against our own install — `f4a9b14` when filed, `9b615cd` when re-measured.** Filed
and answered inside the hour, which is the ordinary upstream cadence and the reason this file's status
lines rot.

Re-measured here after the fix, on the same example: rewording `reason` and changing
`decided_by`/`decided_at` both leave `content_signature` identical, and changing the `value` still
moves it. `base.content_identity_exclusions(OverrideRow)` returns exactly
`{reason, decided_by, decided_at}`.

**Our candidate fix was refused, and the reason is worth carrying.** We proposed `exclude=True`, the
stamped-column idiom. Their suite caught what we did not: `exclude=True` empties those cells in every
writer that serializes through `model_dump()` — the drafter among them — so a drafted overlay row
would have failed its own compile on the blank the tool wrote, and `reason` is required. The mechanism
shipped instead is a field marker (`base.OUTSIDE_CONTENT_IDENTITY`, walked by
`content_identity_exclusions`) that only `integrity.content_signature` reads. **A candidate fix is
worth filing and is not worth trusting** — this is the second time a probe of ours proposed the
nearest-looking mechanism and the producer's own suite found the arm it broke.

**Nothing to do here.** No published module carries an overlay, so no signature moved. The one line to
remember: if you ever compute the signature yourself rather than calling
`integrity.content_signature`, drop the three columns via `content_identity_exclusions(OverrideRow)`.

**What we measured.** On `reference_examples/hboc_palb2`, with no compile and no network:

| spec | `content_signature` |
| --- | --- |
| no overlay | `sha256:43ad8ac1…` |
| `+ overrides.csv` (`faf95 → 0.0001`) | `sha256:aed031fd…` |
| same row, value `0.0002` | `sha256:b9399ab8…` |
| same row, same value, **reason text changed only** | `sha256:950a4edc…` |

The first three movements are correct — the overlay is authored input and its `value` changes what the
module asserts, which `spec_tables`' own comment says. The fourth is the finding: `reason`,
`decided_by` and `decided_at` carry no `exclude=True`, so prose and a timestamp reach the content hash.

**Why we think it is the wrong side of the line, using upstream's own argument.**
`base.stamped_identity_field` states the rule — a value that adds nothing to a *content* identity is
excluded, because moving the signature of an already-published module "is the one thing a content-dedup
key may not do" — and `compile_module` keeps `README.md` out of both identity halves on `S25`'s
reasoning that fixing a caveat is a patch. An overlay `reason` is prose about a correction, and it is
exactly the cell an author improves on a second pass.

**Why now.** No published module carries an `overrides.csv`, so excluding the three fields today moves
nothing. After the cut, excluding them moves every overlay-carrying module's signature — the movement
that comment says is unavailable.

**We filed the counter-argument with it**, because it may be decisive: unlike a README, this prose sits
in a data table that compiles to parquet, so excluding it makes two modules with one
`content_signature` whose `overrides.parquet` differs. If that asymmetry is worse, the consistent
answer is to say so in `spec_tables`' comment, which today justifies including the overlay without
distinguishing the value cell from the provenance cells.

**No mitigation and none needed** — we carry no module with an overlay, and `F88` is why.

## F90 — `needs_recompile` crashed on an unstamped compiler version (format `S88`, fixed same day)

**Reproduced 2026-11-07 (the liaison), on the installed packages** (`.venv/.../site-packages`; format 0.7.1, compiler 0.7.2, enricher 0.7.3): `release_records.needs_recompile(None, '0.7.2')` and `('', '0.7.2')` both return the unknown arm (every axis `None`, `complete=False`). Nothing of ours to remove; the adoption question below stays open.

**State: CLOSED. Filed 2026-09-03, shipped in the uncut 0.7.0 as `RM183`, verified against our
install.** `Compilation.compiler_version` is `str | None`, so a manifest that stamped nothing is
well-formed and round-trips through `read_manifest` — and `needs_recompile(None, current)` raised
`AttributeError: 'NoneType' object has no attribute 'strip'` from an internal `.strip()`, with `""`
raising `ValueError` for the same fact. The consumer the API names is a registry walking manifests it
did not produce, so `None` is not an edge case there; it is Tuesday.

Both now answer the unknown arm — every axis `None`, `complete=False` — which is the shape the API
already used for a version it has no record of. Re-measured here after the fix.

**Do not adopt it yet regardless.** We found this while deciding whether `module-revise` and
`compare_to_published` should call `needs_recompile`, and that question is still open: it is the right
derivation for *does this artifact need recompiling*, but nothing of ours asks that question today,
and adding a surface to answer it is a design decision rather than a sweep.

## F91 — `CACHE_LANES` published every attribute of a lane except the variable that steers it (format `S89`, fixed same day)

**Reproduced 2026-11-07 (the liaison), on the installed packages** (`.venv/.../site-packages`; format 0.7.1, compiler 0.7.2, enricher 0.7.3): every lane's `env_var` is a non-empty `str`. Adopted already; nothing to remove.

**State: CLOSED. Filed 2026-09-03, shipped in the uncut 0.7.0 as `RM184`, adopted here.** All three
notes filed into the format tree from `preview-0.7` were answered inside a day, and the format inbox
is empty again.

`CacheLane.env_var` carries each lane's variable, and the string literals moved out of the resolvers
into `locations.<LANE>_CACHE_VAR` constants that both the resolver and the registry read — so the
field cannot name a variable the resolver ignores. **One difference from our candidate, and it is the
better call**: it is `str`, not `str | None`. Every lane has a variable and a lane steered only by the
shared base is not a state that exists, so an optional would have invented one — the same reasoning
RM87 applied to `locus_count`.

**Adopted in `tests/conftest.py`**: the suite's clear-list now derives the cache half as
`{lane.env_var for lane in CACHE_LANES} | {locations.CACHE_BASE_VAR}`, which is upstream's own
recommended expression. `CACHE_BASE_VAR` is deliberately not a lane attribute, and a test asserts that
too — if it ever became one, the union's second term would be doing nothing.

**It fixed nothing that was broken here, and that is worth stating.** We never hand-kept the fourteen
names, and exporting all of them changed no assertion (measured, 658 passed). What it removes is the
*question* — the `F24` shape was a leak found weeks after it became possible, and the repair then was
to stop reasoning about which variables matter. One derived expression costs less than the reasoning.

## F87 — every write to a live registry dies the day format 0.7 is cut (registry `S20`; `S21` beside it)

**State: CLOSED 2026-09-12 — the day came and the ceiling held.** Filed 2026-09-03, found on
`preview-0.7`, which installed the uncut 0.7 branch (`f4a9b14`) editable beside the registry client
0.18.2 from PyPI.

> **What actually happened is better than the prediction, and the reason is worth keeping.** The
> feared sequence was *0.7 reaches PyPI while the instances serve 0.6.1*, which would have taken the
> write surface off every install that upgraded. It did not happen: **the instances were deployed
> first**. Measured 2026-09-12, `/api/v1/version` on prod and polygon both answer
> `{"registry":"0.25.2","format":"0.7.0","compiler":"0.7.0"}`, and registry 0.25.2 — which declares
> `just-dna-format>=0.7.0` itself — reached PyPI after that. The deployment led the release, which is
> the ordering that makes a contract-locked pair safe to move, and it is upstream's to take credit
> for rather than ours.
>
> **The `<0.8` ceiling was never the thing that saved it, and it stays anyway.** What the ceiling
> bought is the *other* direction, which is the one that then actually arrived: with the instances on
> 0.7.0, a 0.6.6 client is now the refused end, so the floor had to move to `>=0.7.0` in plugin
> 0.35.0. That is the same 409 seen from the far side, and it is exactly why the bound is ours rather
> than upstream's — a floor cannot express *one minor, both ends*. Re-verified with a real
> `registry_validate`, not the handshake: see `F77`, closed the same day on the call that produced it.
>
> **What to do at 0.8** is written into `pyproject.toml` beside the pin: read `/api/v1/version` off
> both instances, move the floor to what they serve, and only then raise the ceiling. Registry `S20`
> — whether their client should carry a bound too — is still theirs and still open.

**What we measured.** Both live instances answer `/api/v1/version` with `format: 0.6.1`. With format
0.7.0 installed, `registry_check` and `registry_validate` come back
`HTTP 409: just-dna-format contract mismatch: server 0.6.1, client 0.7.0`, while `registry_health`,
`registry_search`, `registry_whoami`, `registry_get_module` and `registry_namespace_available` all
answer normally — the guard runs on the guarded calls only.

**Why it is a finding rather than the guard working.** The guard is right and its message is the best
error in the ecosystem; we asked for no change to it. The finding is the *sequencing*: no consumer
declares an upper bound on `just-dna-format`, ours included (`>=0.6.6`, no ceiling), so on the day 0.7
reaches PyPI a clean `uv sync` of the **released** plugin resolves to 0.7 and loses publish, validate,
check, download and import against both instances — with the reads still working, which reads as a
partial outage rather than a version skew. Inside a minor this costs one column (`F77`); across one it
costs the write surface.

**What we shipped instead of a mitigation, because there is no honest one.** `registry_health` read
`/health` and never `/version`, so an author's first diagnostic said `status: ok`,
`mode_matches_target: true` and nothing about the contract. It now reports `server_format`,
`client_format`, a tri-state `contract_compatible` and upstream's own sentence, and
`skills/module-publish/SKILL.md` and `SYMPTOMS.md` say to read that field rather than `status`. **That
makes the wall visible, not passable.**

**The open question was put to the user and answered on 2026-09-04: the ceiling is ours.** All three
packages read `>=0.6.6,<0.8` on `main`. It turns a dead write surface into a resolver holding you at
0.6.x, which is the failure a user can act on, and the reasoning that made it ours rather than
upstream's is that a floor cannot express *one minor, both ends* — the same 409 fires when the
instances move ahead of us, so the bound is needed on the top side whoever ships it. The cost is
deliberate: 0.8 does not arrive on its own. Registry `S20` still asks whether their client should
carry one too, which is a different question and theirs.

**`S21` rides beside it and is smaller.** The registry's `S18` answer declined to name a refused
column's release because it had no column-to-release map and would not hand-keep one. Format 0.7 ships
exactly that, generated: `base.field_first_seen(model)`, per `(model, field)` — which matters, because
`curator` is `0.2.0` on `VariantRow` and `0.6.5` on `StudyRow`, the very field that produced `S18`.

## F92 — `expression_effects.csv` is `F88` one table over, and it arrived after the fix (registry `S22`)

**State: ANSWERED 2026-09-11, and the answer is that both readings are right: it is a fact table,
and the name waits for a wheel bump rather than being added now.** Found while sweeping the 0.7
authored surface into the tables skill, which is exactly the pass `F88` had deferred — so the deferral paid for itself by finding the
next instance of the defect it was about.

**What we measured**, on format/compiler/enricher 0.7.0 beside registry 0.25.0, both editable from
sibling checkouts:

```
expression_effects.parquet in ARTIFACT_PARQUETS: True     (23 parquets, not the 22 INTEGRATION_0_7 § 2.2 states)
expression_effects.csv in DERIVED_TABLE_MODELS: True
expression_effects.csv in FACT_CSVS:             False
expression_effects.csv in DERIVED_FILES:         False
expression_effects.csv in RECOGNIZED_SPEC_FILES: False
```

**Why it is the same defect and not a new one.** Three machine-written tables arrived in format 0.7 —
the two concordance tables and this one. All three are hashed into `artifact.digest` via their
parquet. Two of the three reached all three registry rosters in 0.25.0, which is `F88`'s fix; this one
reached none of them, because the AlphaGenome round (`RM194`/`RM200`) landed *after* that sweep was
taken. So a server-side rebuild reconstructs a spec directory without it: not refused, **dropped**,
and the only symptom is a module that quietly stops carrying a table it compiled with. That is the
`licensing.csv`-before-registry-0.16.2 failure, third time.

**It is the derived half of `F88` rather than the authored half, which makes it the milder one.** A
dropped `expression_effects.csv` is recoverable by re-running the pass; a dropped `overrides.csv` was
an author's recorded judgement vanishing while the build stayed green. Still worth the note: the
recompiled `artifact.digest` moves for a reason nothing reports.

**Our mitigation is a recorded refusal rather than a workaround**, and it is deliberately narrower
than a guard. The name sits in `KNOWN_REGISTRY_LAG` in `tests/conftest.py`, so the two-producer
comparison keeps working over everything else and fails again the day a **fourth** name appears. We
have **not** given the table a dossier, have **not** added it to `refresh.ROSTER`, and have **not**
routed an author at `just-dna-enricher expression` — a table a publish may drop is not one to teach.
`LAYOUT.md` carries it as a 🚧 ROADWORKS entry with the guard stated, which is the honest shape: the
author is told the limit rather than protected from it by silence.

**Both sub-questions were answered off their tree rather than guessed at.** It is a **fact table**:
`expression_effects.csv` is in the compiler's `_FACT_TABLES` beside the two concordance tables, so it
wants `FACT_CSVS`, which folds it into `RECOGNIZED_SPEC_FILES` and `DERIVED_FILES` both. It is **not**
in `_INPUT_FILES`, so it never reaches `content_signature` — which confirms the milder reading above:
a drop is recoverable by re-running `enrich`, and the cost is a re-publish silently shrinking the
module.

**And the name should not be added yet, for a reason better than either reading we offered.** Their
`test_fact_tables_match_the_compiler` asserts an **equality** with the compiler their wheels pin —
dated 09-09, before the AlphaGenome round — not a subset. Adding the name there would advertise a
file that cannot exist under that compiler, and would prevent nothing, because a table the compiler
does not read is a table nothing produces and therefore nothing can drop. That test goes red at their
wheel bump, which is exactly when the name becomes both necessary and testable, and its docstring now
names this `S22` so whoever meets it red reads it as the prompt rather than as a break.

**Then the trigger fired the same afternoon, and the reason to hold changed rather than going away.**
Their working tree carried the name into `FACT_CSVS`, `DERIVED_FILES` and `RECOGNIZED_SPEC_FILES`
within the hour (uncommitted there as of 15:25), and our own roster guard went red naming it — which
is the guard working: *a new fact table must fail this suite, not be silently unrefreshable*. So the
drop risk is closed and `registry_lag()` is empty on this branch's editable install, while
`KNOWN_REGISTRY_LAG` keeps the name because the assertion is a `<=` and an install on PyPI 0.18.2
still lags.

**What it earned is a refusal with a new reason, and it is a third kind rather than either existing
one.** `expression_effects.csv` now has an `UNREFRESHABLE` entry in `tools/refresh.py`: its producer
is the enricher's `expression` pass, which is gated on an AlphaGenome Atlas credential and a
`declared_use` licence check (`missing_credential_reason`, `check_declared_use`,
`ATLAS_CLIENT_AVAILABLE` are all public there), and this server wraps no tool that calls it. The
refresh shape is delete-then-re-derive, so on an install without that access the re-derivation writes
nothing and the classification afterwards would report every real row as one the source withdrew —
§2's *never classify against a partial re-derivation*, exactly. The capture would restore the bytes
and the author would still be handed an answer about the credential rather than about the source.
**The reversal is a tool, not a roster line**: when an `enrich_expression` exists here that can report
*"no credential"* as a refusal rather than as an empty table, delete the entry and add a `ROSTER`
member with `EXPRESSION_FACT_FIELDS` as its `fact_fields`. Still no dossier and no author routing —
the reason moved from *a publish may drop it* to *its producer needs a credential most installs lack*.

**What the report changed on their side was a roster nobody was comparing.** The existing equality
covers *derived* tables against a private compiler symbol; nothing compared their roster to
`draft.DRAFTABLE`, the fourteen **authored** kinds, where a drop loses the author's own work rather
than something a re-run recreates. That check now exists over the public surface, beside a second
asserting that coverage is never bought by widening `SIGNATURE_INPUTS`. Registry commit `989bde0`.

**The part worth keeping is the cross-tree guard**, offered as a shape rather than a request:
`hints.DERIVED_TABLE_MODELS` is public and is the producer's own answer to which CSVs are
machine-written, so an assertion that its keys are recognised by the registry would have failed the
hour `RM194` landed instead of on a consumer's install. That is their own `@registry-completeness`
rule — assert an equality over a walked set — applied across the tree boundary rather than inside one.

**Update 2026-09-13 — the refusal above survives and its REASON does not, so re-read it as a record
rather than as current state.** Two of its clauses expired: *"this server wraps no tool that calls
it"* (`enrich_expression_effects` shipped in 0.33.0, `F96`) and *"on an install without that access
the re-derivation writes nothing"* — measured false, by neutralizing the key with
`ALPHAGENOME_API_KEY=""` and calling `enrich_expression` on a scaffolded spec: it raises
`ExpressionError` and writes no file, so nothing is ever classified against a blank. The reason now
recorded in `tools/refresh.py` is the **query**: a row carries `dataset`, the query's date, and no
`chrom`/`start`/`end`, `min_score` or `max_rows`, so a delete-then-re-derive cannot re-ask the
question that filled the file and could only default to a gene-wide interval — a different question,
~47 minutes rather than seconds. The reversal condition moved with it: an interval the row records,
not a wrap. *"Still no dossier and no author routing"* is also spent —
`skills/module-tables/references/expression_effects.md` exists and `module-tables/GUIDE.md` links it.

## F88 — a 0.7 spec directory loses three files on a re-publish, and one of them is an author's correction (registry `S19`)

**State: CLOSED HERE, STILL STATE 2 UPSTREAM — the trigger fired 2026-09-11 and the work is done.**
The distinction matters and is the reason this entry stays rather than moving: `overrides.csv`,
`clin_sig_concordance.csv` and `clin_sig_authority_calls.csv` are all three in registry **0.25.0**,
which is what our `preview-0.7` branch installs from `../just-dna-marketplace`. PyPI is still
`just-dna-registry 0.18.2`, which has none of them, so `main`'s own `uv sync` still lacks the fix.
**What changed is that the guard is now capability-gated rather than deferred.** The un-defer test
turned over — it pinned the absence and now pins the two properties that make teaching the overlay
safe (recognised, so a rebuild carries it; in `SIGNATURE_INPUTS`, so its `value` moves
`content_signature`) — and it carries `needs_kept_overlay`, which skips on an install whose registry
predates 0.25.0. So an author on PyPI-installed 0.18.2 is told nothing new and an author on 0.25.0 is
taught the overlay, without an era branch in the code.

**Teaching it is what RM29 did.** `skills/module-tables/references/overrides.md` is the dossier; the
concordance pair got `clin_sig_concordance.md`; `module-curate` gained *the third option*, which is
the step this finding said was owed; the `GUIDE.md` rosters and `LAYOUT.md` carry it; and four
SYMPTOMS entries cover the file-level rules and the silence a no-op leaves. **What is still not
taught is `expression_effects.csv`**, which is the same defect one table over and is filed as registry
`S22` — see `F92`.

The note itself is still open in their inbox; they acted before replying, which is their usual order.

*(Original state, 2026-09-03: not present in registry 0.18.2 as installed, nor in their 0.23.0 tree.)*

**What we measured.** `specfiles.is_spec_file` answers `False` for `overrides.csv`,
`clin_sig_concordance.csv` and `clin_sig_authority_calls.csv` — all three read by the 0.7 compiler
from a spec directory. Two of our roster tests, which compare the compiler's list against the
registry's precisely because a hand-kept list on either side drifts, went red on the pair.

**Why the overlay is the serious half.** The two concordance tables are derived, so a drop is the
`licensing.csv` cost: a silently shrunken module, recoverable by re-running `enrich`. `overrides.csv`
is **authored** — an author's recorded judgement that a derived value is wrong, with a required
`reason`. The compiler applies it at compile time, so losing the file fails nothing: the module
recompiles green and the parquet quietly carries the value the author rejected. A correction that
disappears while the build stays green is the one failure an author cannot catch by looking.

**Our mitigation, and it is a refusal rather than a workaround.** The lag is named as
`_REGISTRY_LAGS_BEHIND` in `tests/test_authoring.py`, so the two-producer comparison keeps working over
everything else and fails again the day either side moves. We have **not** taught `overrides.csv` as an
authoring step in any skill, because teaching an author to write a file a re-publish drops is teaching
them to lose work. `describe_table` answers it — an agent that asks gets the truth — and nothing routes
to it.

## F85 — an unresolvable rsID reports `not_found` whoever asked, and the warning names the wrong reason (upstream `S85`; `RM154` in our lock, partly reversed in 0.8.0 by `RM382`)

**State: CLOSED 2026-11-13.** Re-run on the installed enricher 0.8.5 over a copy of `assets/fto_bmi` with its genotypes reverse-complemented (`G/G`, `A/G`, `A/A`) and no `resolution.csv`: `enrich` wrote the file with **no row** for rs1421085, listed it under `unresolved`, and said "16:53767042 T>C cannot host the authored genotype G/G ... reading G/G on the other strand fits it exactly. The source HAS this variant". That is RM382's reading over RM154's. Our side already reads the same: `skills/module-101/references/SYMPTOMS.md` says a mismatch writes no row and `not_found` means the source holds no record.

**State (the liaison, 2026-11-07).** `RM154` shipped in 0.7.0 and is in what we install: enricher 0.7.3's
`EnrichmentResult` carries `allele_mismatches` (checked against the installed package). Under 0.7 the row
still stays `not_found`, so the `SYMPTOMS.md` reading below is right for the release we lock.

**0.8.0 reverses S85's "the row stays" for an rsID-only subject** (format `INTEGRATION_0_8` § 1.36, its
§ 3 asks this correction of us). When every link answered and none could host the authored genotype, a
0.8 enricher writes **no** `resolution.csv` row: the evidence is `EnrichmentResult.allele_mismatches[*].links`
and the strict refusal's phrase, and a later link that can host the genotype writes its own row, named in
`superseded_answers[*].placed_by`. A missing row then means either *answered and rejected* or *could not
ask*; `allele_mismatches` against `unreachable_rsids` / `unconsulted_rsids` tells them apart. A
`not_found` row means only that the link has no record of the rsID. So at the 0.8 adoption the
`SYMPTOMS.md` entry and the compile guide's reading of `not_found` change with the pin (the lead's, listed
in `docs/UPSTREAM_COMPILER.md`'s adoption map); until then they stay.

**State on 2026-08-31, kept as the record:** accepted both halves, shipped in the upstream tree as `RM154`, and NOT in a cut release —
`0.7.0` is uncut, we install `0.6.6`. So the mitigation stays until `uv sync` carries it. Filed and
answered on 2026-08-31, inside the hour.

**What we reported.** `enrich` writes `status: not_found`, `source: ensembl` for an rsID the source
plainly has, when what failed is allele-aware matching — five rows of a 64-variant module whose paper
annotates on GRCh37, so its alleles are the reverse complement of GRCh38's. `not_found` sends the
author to *does this rsID exist*, whose answer is always yes.

**What upstream added, which we had not seen.** A snapshot that genuinely lacks the rsID writes a
**byte-identical row** — so the two states are indistinguishable in the artifact, not merely
mislabelled. And the warning our run actually read was wrong in a second way:
`hosting_verdict` returns `False` from two arms and asserted the second arm's reason for both, so five
1 bp substitutions were told *"The event sizes differ, which re-anchoring cannot change"*. That
sentence is what sent the run to dbSNP.

**The fix, and why it is not a new status.** `EnrichmentResult.allele_mismatches` carries
`AlleleMismatch(rsid, genotype, loci, offered, strand_flip)` — the shape `ref_mismatches` and
`stale_rsids` already have — rather than a new `VALID_RESOLUTION_STATUS` member, which every reader of
a published `resolution.csv` would share. Deleting the row was measured and rejected: `variant_key`
and `rsid` are `RESOLUTION_FACT_FIELDS` while `status` is not, so removing a row moves
`resolution_signature` and changing its status is free. The rows stay `not_found` and `unresolved`
stays right; only the reason moved.

**Our mitigation, in place now.** `skills/module-101/references/SYMPTOMS.md` carries the reading: a
`not_found` row on an rsID `lookup_variant` finds is an allele mismatch, usually a strand flip from a
GRCh37 source — put it through `lookup_variant`, reverse-complement if the allele set is the exact
complement, and log it with `record_override`. **Do not remove that entry when 0.7.0 lands** until the
version we install carries `allele_mismatches`; verify by symbol against the installed package, not
against the sibling checkout.

## F53 — a module without `variants.csv` cannot be found by gene (upstream `S57`)

**Reproduced 2026-11-07 (the liaison), on the installed packages** (format 0.7.1, compiler 0.7.2, enricher 0.7.3, registry client 0.27.0): `compiler.module_stats` exists. Nothing to remove: the prose guard stays for `pgs`-led modules and for modules published before 0.6.6, both stated above.

**Status: CLOSED 2026-08-21 — released in compiler 0.6.6 as their `RM121`, installed, and adopted
here.** They answered the question the note asked — `stats` describes the **module**, and `Stats`'s own
docstring already said "derived from the spec", so it was an unimplemented sentence rather than a
scoping choice. `module_stats` ships **beside** `variant_stats` (renaming it would be a major), with the
gene-bearing kinds derived from the table roster and the derived fact sidecars structurally excluded.
Re-measured on `cyp2c19_star_alleles`: `gene_count: 1, genes: ['CYP2C19']`.

**One thing does not close with it, and it is not a defect:** a `pgs`-led module still publishes
`genes: []`, because `PgsRow` carries no `gene` column to contribute. And a module **published** before
0.6.6 keeps the stats its own compile wrote — a manifest is immutable, so being findable by gene needs a
recompile and a new version. Both are stated where the guard used to be.

`compiler.variant_stats` derives `stats.genes` from `variants.csv` alone and the registry's gene index
reads that field, so a PGx, copy-number or activity-bin module publishes `gene_count: 0, genes: []`
however many rows carry a `gene` cell. Measured on their own `cyp2c19_star_alleles`: `genes: []` beside
**106 rows** carrying `gene=CYP2C19`. Six independent reproductions, three of our dossiers reaching it
separately.

**Our guard is prose, and it is deliberate.** `module-101` and `module-tables` both carry it, and both
say the same thing: **do not add an empty or invented `variants.csv` to fix it** — that trades a
discoverability gap for a dishonest module, and it makes `studies.csv` required. Name the genes in the
README and the display prose, where a text search finds them.

The `S57` note asks which of two things `stats` is meant to describe — the module or the table — because
that decides whether the fix is theirs or the registry's. If they answer "the table", this re-files in
the registry intake.

## F54 — the binning family annotates nothing end to end (upstream `S58`)

**Status: HALF ANSWERED, and the half that mattered — released in 0.6.6 as their `RM122`.**
`SCHEMAS.md` now carries the normative **measure lookup** beside the genotype join contract: scope to
the group, select the row whose inclusive range contains the value, greatest `measure_min` on a shared
endpoint, compare in float32, `unresolved` on a missing measurement, withhold on no match, and
`trait_efo_id` multiplies the answer rather than disambiguating it. That was the ask — a normative
statement a conforming consumer can be held to.

**Still true, and why this entry stays open:** no consumer implements it. `just-dna-lite` touches all
four binning kinds in exactly two places and both count rows. Upstream's `RM122` remains open for the
question we did not ask — whether the rule should also be a public function — and waits on a consumer to
fix a signature against. Their own framing is that the family is specified *ahead of* its consumers,
deliberately.

No consumer implements the bin lookup, so `repeat_alleles.csv`, `copynumbers.csv`, `heteroplasmy.csv`
and `activity_phenotype.csv` produce nothing a reader renders today. Three independent reproductions.
The format side is complete; what is missing is a normative statement that the lookup is a conforming
consumer's obligation — `SCHEMAS.md` specifies the genotype join in that detail and specifies nothing
equivalent for a measure.

**Our guard:** `module-consumer` carries it as a 🚧 and `module-curate` points at it. We tell authors the
tables are still worth writing — they are correct and publishable — and to say in the README what the
bins mean, because prose is the only path to a reader right now. **Do not promise an author that a
heteroplasmy module will produce a report today.**

## F55 — three attestations record a check that could not have failed (upstream `S59`)

**Read 2026-11-07 (the liaison):** released in 0.6.6, and nothing of ours mitigates it, so there is nothing to lift; not re-run.

**Status: TWO OF THREE released in 0.6.6 as their `RM123`; the third did not reproduce.**

- **`enrich_pgx` grading CPIC's own table** — `_function_check_record`'s *answered* branch built
  `detail` from the answered legs alone, so a CPIC-drafted module with PharmVar answering published a
  clean two-authority comparison with no sign that half of it was a copy against itself. Both branches
  now sort by source, since `verification.json` is a hashed input.
- **`hints._flag_advisory_columns` naming checkers that never open the table** — scoped by
  `REDUNDANCY_BEARING_TABLES`. The **explanation** only: the provider refusal stays column-keyed,
  because whether a drafter should start filling `clin_sig` on a binning row is a separate decision
  nobody has taken, and making it fillable as a side effect of fixing a message is not a repair. Six
  columns are deliberately unscoped and each absence is a checked claim.
- **`enrich_facts` collapsing "no constraint published" into "not asked"** — **did not reproduce**.
  Read as the gene-constraint pass, the two states have been separate since their RM98 in **0.6.1**: a
  looked-up gene gnomAD publishes nothing for gets a `not_found` row, while a gene reachable through
  neither route gets no row at all and lands in `unconsulted` with its own warning. We were running
  enricher 0.6.4 and the report named no symbol.

**The test the note gave survives all of it and is the durable half** — ask of any green attestation:
*could this check have failed?* Their reply put it better: a check that could not have failed should
record why rather than record a zero.

`enrich_pgx` grading CPIC's own table; `hints._flag_advisory_columns` naming checkers that never open the
table quoted; `enrich_facts` collapsing "no constraint published" into "not asked". The record cannot
carry the distinction between *checked and agreed* and *compared a source with itself*.

**Our guard:** `module-check` states all three and gives the test that catches the next one — **ask of
any green attestation: could this check have failed?** The note asks upstream to generalise the skip
reason their ClinVar `panel:` pin already produces, and explicitly does **not** ask for a severity
change.

## Upstream `RM104`–`RM111` — filed from our 2026-08-20 dossier audit; six shipped in 0.6.6

Eight code defects the three-way dossier audit found in `just-dna-format` / `-compiler` / `-enricher`.
They are **upstream roadmap items, not our `F<n>`** — recorded here so a guard in one of our skills is
traceable to the thing it guards against, and so nobody re-files them. **Six shipped in 0.6.6 and their
guards came out on 2026-08-21; `RM108` and `RM110` are open as minors and their guards stay live.**

| Upstream | What | State | Our text lives in |
|---|---|---|---|
| `RM104` | `enrich_gene_metrics` raised `UnboundLocalError` on an ordinary idempotent re-run, outside `GeneMetricsEnrichmentError` | **released 0.6.6** | `module-refresh`, `references/gene_metrics.md` |
| `RM105` | `logo.jpeg` won discovery and was attested, but the publisher allowlist did not carry it | **released 0.6.6** — re-publish a module that shipped one | `module-publish`, `references/logo.md` |
| `RM106` | the `faf95` warning was published twice into `manifest.compilation.warnings` | **released 0.6.6** — a recompile publishes one fewer warning | `module-check`, `module-compile`, `references/frequencies.md` |
| `RM107` | a duplicate `(source, layer)` row in `licensing.csv` compiled green under `--strict` | **released 0.6.6, and it TIGHTENS** — now an error in validate and compile both | `module-start`, `module-check`, `references/licensing.md` |
| `RM108` | a ClinGen re-curation appends beside the old row with nothing marking it superseded | **open** — needs a currency notion decided first | `module-refresh`, `references/gene_validity.md` |
| `RM109` | the gene-metrics fetch-suppression key was not derived from the merge key, so an override duplicated | **released 0.6.6** — a pair written earlier is still in the file | `module-refresh`, `references/gene_metrics.md` |
| `RM110` | `constraint_flags` has two producers with two encodings — 17,403 of 18,111 snapshot rows carry the truthy literal `"[]"` | **open** — normalizing moves `gene_metrics.signature` for every module holding snapshot rows | `references/gene_metrics.md` |
| `RM111` | three shipped strings asserted a registry override of `license` that nothing performs | **released 0.6.6** — two were `Field(description=…)`, so the text `describe_table` returns changed | `references/module_spec.md` |

**`RM107` is the one that can stop a build.** An inherited module carrying a duplicate pair compiles
today and will not under this toolchain. That is the pair being noticed rather than the module breaking,
and the repair is a decision: `licensing.merge_sources_csv` merges on the key but keeps the **last** row,
which discards a claim silently exactly where the two disagree.

**`RM110` has a consumer-visible edge worth acting on whatever upstream does:** anything writing
`if row.constraint_flags:` reads 96% of snapshot rows as *flagged*. Compare against the literals and
treat `"[]"`, `""` and `None` alike as **no flags**.


## Answered items that carry no `F<n>` here

`S11`, `S15`, `S16` and `S17` were filed without an `F<n>` because each shipped a
mitigation the same day and nothing was blocked — the three documentation gaps are
recorded in [CHANGELOG.md](CHANGELOG.md) under "Three documentation gaps filed
upstream". All four are answered and all four fixes are **released in 0.5.4**:

| `S<n>` | Verdict | Landed in (0.5.4, installed) | Our mitigation, and what became of it |
|---|---|---|---|
| `S11` — `provenance_quote` / `provenance_regex` are redundancy-bearing and the map does not say so | accepted and fixed, **including the fifth refusal reason we argued for**: a quote is an *attestation*, not a spent comparison | `hints.ATTESTATION_BEARING`; both columns also added to `REDUNDANCY_BEARING`; `ENRICHER.md` | **the refusal stays and is now upstream's too.** `describe_table` reports `attestation_bearing` as a subset of `redundancy_bearing`, so the sharper reason reaches an agent instead of only living in `CLAUDE.md` §2 |
| `S15` — `PacingGate`'s concurrency contract is unstated and it is not safe to share | accepted and fixed — the injection API asks callers to share a gate, so the gate had to be safe to share | `net.PacingGate` slot reservation under a lock; `ENRICHER.md` | `ServiceGate`'s lock in `net.py` |
| `S16` — whether a spec directory may hold files the compiler does not know is unspecified | accepted — tolerance is now a stated, tested contract, **and probing it found the case where "ignored" is wrong**: a mistyped table name | `COMPILER.md` + `_check_misspelled_tables` | `published.json` relies on the tolerance we tested |
| `S17` — `source` exists only on enricher-produced rows, so an authored table cannot declare provenance | accepted and fixed both ways; our proposed table was right, and there is a fifth column — on `sources.csv` itself | `SCHEMAS.md` + `vocab.MISPLACED_COLUMN_REASONS` | none needed |

`S15`'s answer is the one to note when tempted to drop the lock: upstream fixed the
gate *because* the injection API asks callers to share one, which is exactly what
`ServiceGate` does. Two locks is harmless; none is a race. Registry 0.13.0 adopted the
same fix and corrected three comments that had claimed `enrich_max_concurrency = 1` was
what made sharing a bundle *correct* — true through 0.5.3, wrong now. Ours never made
that claim, and the lock stays.

`S11` is the one whose consequence outlives the fix. Upstream added the constant **and**
kept both columns in `REDUNDANCY_BEARING`, because they qualify under that map's own
definition too. So the rule is unchanged in substance: once a fulltext has been read
through `fetch_fulltext`, `quotes_found` on that row is no longer independent evidence —
it has degraded to a citation-pairing check, which still catches a quote written against
the wrong PMID. A released constant does not make a machine-located quote honest.

---

## F5 — resolution never reaches the non-SNP table families

**Filed upstream:** **S9** (opened by just-dna-lite, 2026-08-11; corroborated by us
the same day), now in `CONSUMER_SUGGESTIONS_HISTORY.md` ·
**Status: CLOSED here on 2026-08-20 — RM43 shipped in format/compiler 0.6.0 and we
install it. One residue is open under a different number (RM69), recorded below.**

The original report: `compile_module` applied `resolution.csv` to the SNP core only,
so a module led by `pharm_variants.csv`, `diplotypes.csv` or `pgs.csv` kept exactly
the coordinates its author typed — for an rsid-authored module, none. Reproduced
here twice with a one-row `pharm_variants`-only module: `chrom` and `start` null in
the artifact both with and without a covering `resolution.csv`, which ruled out "no
table was available" and left "this family does not consult it".

### What shipped, verified by symbol on 2026-08-20

**The fill exists and runs in both paths.** `compiler._apply_positional_resolution`
joins the injected table onto every *positional* table kind, in `validate_spec` as
well as `compile_module` — the docstring says it must, because the joinability
warning is computed from those rows in both and filling on one side only would have
the pre-flight report a gap the compile had already closed.

**The set is derived, not listed.** `compiler._POSITIONAL_TABLE_KINDS` is every
`_TABLE_KINDS` model carrying both `chrom` and `start`, and evaluates today to
`heteroplasmy.csv`, `haplotypes.csv`, `pharm_variants.csv`. Five fields are written
per row — `rsid`, `chrom`, `start`, `ref`, `alts` — by
`just_dna_compiler.resolution.resolve_positional_rows`.

**`diplotypes.csv` and `pgs.csv` are still unfilled, and this entry was wrong to
group them with `pharm_variants.csv`.** `DiplotypeRow` and `PgsRow` carry no
`chrom`, `start`, `alts`, `variant_key` or `authored_ident` **at all** — measured. So
there is nothing to fill rather than a tier declining to fill it. Different fact,
different remedy: a consumer joins those two on `rsid` + `genotype`, and no
enrichment changes it. Not a defect to track.

**The Principle-7 objection this entry recorded was answered rather than waived.**
The blocker was that `reverse_module` rebuilds the CSV from the parquet, so a filled
coordinate would return as an *authored* one. Each 0.4-family model gained stamped
`variant_key` + `authored_ident` naming what the author actually wrote, both
`Field(exclude=True)`, so the fill stays out of `content_signature`. `alts` landed
on `PharmVariantRow` and `HaplotypeRow` as data and not identity. There is no
`resolution.parquet` (confirmed absent from `ARTIFACT_PARQUETS`) — reverse rebuilds
the lookup from the positional parquets, which is what P7 forces.

**The warning text this entry quoted no longer exists.** Only the fragment
`have no chrom+start` is pinned — `compiler.UNJOINABLE_PHRASE`, substring-matched by
the registry's facet builder — and the sentence around it was rewritten. It now
names *why* a row is unplaced, in three branches whose order is load-bearing: the
fill did not run (`--no-resolve`, or off GRCh38); nothing was enriched (*"run
`just-dna-enricher enrich` first"*); or the rsID resolves to more than one locus, or
to one whose alleles contradict the row, and the compiler declines to pick. A
`<partial note>` appends when a row carries half a coordinate. **Only the third is a
curation question.**

### Two live residues, neither of them this number

- **The fill is skipped off GRCh38**, with its own line citing RM15: the compiler is
  GRCh38-bound, so the injected table is not joined and those rows keep the
  coordinates their author typed. That is the open half, and it is **two upstream
  numbers rather than one** — the skip itself is **RM15** (multi-build support), and
  its consequence is **RM69**: `resolution_signature` is not a round-trip invariant
  on a non-GRCh38 module carrying a positional table. RM69 is blocked on RM15 and is
  explicitly **not** a Principle 7 breach, because `resolution.csv` is a derived
  sidecar. Neither is RM43, which shipped. (Upstream's own `RM_TOC.md` entry for RM43
  compresses the two into *"skipped off GRCh38 (RM15), which is what RM69 is about"*;
  read both.)
- **The stamped fields are `Field(exclude=True)` on the 0.4-family models and are
  *not* excluded on `VariantRow`** — measured: `VariantRow.authored_ident` and
  `.variant_key` have `exclude=None`. Grandfathered, and a 1.0-cleanup candidate
  upstream rather than a defect for us.

**Our text was the stale half, and it is fixed.** `skills/create-module/SKILL.md`
taught the pre-0.6 rule — that resolution reaches `weights.parquet` only, that a
`pharm_variants` row's coordinates arrive null, and that the remedy was a compiler
change rather than an authored edit. Three of those four claims were false and the
fourth pointed at a release that had already happened. Rewritten 2026-08-20 from the
code, along with the same file's binning-bounds section and
`references/SYMPTOMS.md`'s shared-endpoint entry, both of which keyed the rule on
`measure_kind` where 0.6 keys it on the authorable `measure_tiling`.

We still ship no code workaround, and now need none.

---

## F8 — no literature source has recordable `sources.csv` terms

**Filed upstream:** **S10**, now in `CONSUMER_SUGGESTIONS_HISTORY.md` ·
**Status: answered 2026-08-11 — accepted, and the granularity question is filed as
upstream RM46 (0.6, with RM27). Nothing to adopt; nothing more to say.**

Upstream agreed a per-source constant would be the wrong fix, for the reason this
entry argues below: a literature licence is per article. So the question is open as
*design work*, not as an unanswered report, and `RM_TOC.md` rather than the
suggestions inbox is where its progress lives.

`enrich_literature` writes `source="pubmed"` into every `literature.csv` row.
`_source_checks` builds `used_sources` from the `source` column of every fact
table. `TERMS_BY_SOURCE` has no `pubmed`. So **every literature-enriched module
warns** that a source's terms are unrecorded — a source the enricher introduced
itself, not one the author chose — and it is a warning, never an error, so it
ships unnoticed. Our literature tools widen the same gap to `europepmc`,
`crossref`, `unpaywall`, `semanticscholar` and `preprints`.

**The substantive point, and why a constant would be the wrong fix:** a literature
source's terms are **per article, not per source**. PubMed's metadata is a
US-government work; the article belongs to its publisher, and Europe PMC's OA
subset spans CC-BY, CC-BY-NC and bronze. One `pubmed` row would be right for a
module that only cites PMIDs and wrong for any module carrying a
`provenance_quote` from a CC-BY-NC article — where `taints_commercial_use`
actually bites. So it is a question about `SourceRow` granularity.

**Our mitigation is reporting, and deliberately nothing more.** Every literature
result carries a `SourceLicenseNote` with the source, the layer, a `terms_url` and
`stateable_upstream` read from `licensing.TERMS_BY_SOURCE` rather than hardcoded.
We do not write the row and never guess `declared_use`: `licensing.py` states the
enricher is the only tier permitted to hold a source convention, and a fabricated
licence string is worse than a missing warning. `lookup_open_access` returning the
*article's* licence is the closest thing to an answer we can give, because that
fact is retrievable per DOI.

**This was briefly a roadmap item (`RM7`)**, which was a mistake — there is no
work here for us. Removed 2026-08-11.

**Closes when** upstream decides the granularity question.

**Status (2026-09-25): decided and installed.** `RM46` settled it per article: `LiteratureRow` in
format 0.7.0 carries `license`, `commercial_use`, `share_alike` and `redistribution` (checked with
`__file__` under `.venv/site-packages`), and `TERMS_BY_SOURCE` still has no `pubmed`, as intended. Our
note now says so (`discovery._licensing_notes`, `F109`). The stub in `dogfooding.md` was removed and
this entry is the whole record.

---

## F9 — `lookup_citation` cannot detect a fabricated PMID, because nothing returns a title

**Filed upstream:** **S12**, now in `CONSUMER_SUGGESTIONS_HISTORY.md` ·
**Status: CLOSED 2026-08-11 — released in 0.5.4, installed, and adopted here.**

Upstream added `CitationHint.title` / `journal` / `year` / `first_author`, plus
`literature.bibliographic` and `hint citation --json`, agreeing that existence is
not identity and that `esummary` already carried the answer at no extra request.

**Adopted:** `CitationLookup` carries all four, `lookup_citation`'s docstring now tells
a caller to read the title and compare it, and the `find-evidence` skill's
"existence is not identity" section names both tools instead of routing around one of
them. `tests/test_discovery.py` asserts the upstream fields exist on the *installed*
package — so if they ever vanish, the docstring's promise fails with them — and that an
offline lookup withholds the title as `null` rather than denying the paper.

What did **not** change is the working rule: a title checks an id you already hold, and
only a search finds the id you should be citing. So "take every PMID from a search
result" stays, for a reason that was never about titles.

`CitationHint` carries `pmid_exists`, `doi`, `registry_doi`, `pmcid`,
`open_access`, `abstract_available` — and no **title**, journal or year. PMIDs are
densely allocated across roughly 1–40,000,000, so a recalled or hallucinated
8-digit number is almost always a real record *for a different paper*, and
`lookup_citation` answers `pmid_exists=true` for it. Fabrication is a failure of
*identity*; existence is the only question that surface can put.

`esummary` already returns `title`, `fulljournalname` and `pubdate` in the payload
`_check_pmid` parses — `literature._identifiers` reads that same record for the DOI
and PMCID and drops the rest — so this is surfacing fields upstream already has.

**Our mitigation, which is why this was never blocking:** `literature_search`
(essentials) returns titles, and `literature_search(pmids=[...])` reads them back
for ids the caller already holds. That half was ours and shipped first — it is why
`literature_search` is in the default tier at all. The dual listing has ended now
that both halves are done: the full history is in
[previous_issues.md](previous_issues.md) under `F9`.

**Closed.** `CitationHint` carries a title, in a release `uv sync` installs.

---

## F10 — `resolve_with_ensembl=False` is the master switch for all resolution, and its name says otherwise

**Filed upstream:** **S14**, now in `CONSUMER_SUGGESTIONS_HISTORY.md` ·
**Status: SETTLED 2026-08-11. The warning had already shipped in 0.5.2 from another
report; the rename is REFUSED with a reason. Our pin is permanent, not interim.**
**Independently corroborated by the upstream audit of 2026-08-20**, which reached the
same reading from the code without this entry: `heteroplasmy.md` now carries a
⚠️ CHECK correcting its own opposite claim — it had said `compile_module` *pins* the
parameter, where it is a **default**, and the CLI wires `--resolve/--no-resolve`
straight to it. Ours is the pin; theirs is not. Nothing here changes.

This one stays in this file precisely because a refusal is an upstream state worth
keeping, and it is the entry to read before anyone reopens the question:

- **(1) shipped, before we filed.** The compiler already warns when a present
  `resolution.csv` goes unread — someone hit the same flag a day earlier. The row
  count our note asked for is added in 0.5.4: `… ({N} row(s), covering {K} variant
  key(s)), which was not read …`, rows before keys because a one-to-many rsID makes
  those different numbers.
- **(2) refused, and the reason is stronger than "unnecessary".** A `--no-ensembl`
  flag would *assert something false*: the compiler has no branch that reaches the
  network at all, so the flag would imply it otherwise might. Passing no flag is how
  the request is already spelled. Our instinct that this should be `--offline` was
  right about the concept and wrong about the tier — egress lives in the enricher.
- **(3) not doing it.** Renaming a published parameter removes a name, which is
  major-only under their P3 whatever the charter says about additive columns. An
  additive alias would be legal and they decline it, because the only honest alias
  (`--no-resolution`) buys a better name for the price of two flags meaning one
  thing.

Upstream calls our pin "belt-and-braces rather than load-bearing" now that (1) warns.
**We keep it anyway**, and the rule in `CLAUDE.md` §2 stays absolute: a warning tells
an author what happened after the fact, while the pin means no agent driving our
surface can produce the empty-but-green module in the first place. There is nothing
left to wait for here — do not re-file it, and do not word the guard as interim.

`compile_module(resolve_with_ensembl=False)` / `--no-resolve` reads as "do not go
out to Ensembl", which is a reasonable thing to want and the obvious flag to
reach for when building offline from a committed `resolution.csv`. It actually
disables resolution **entirely**, injected table included: every row compiles
with `chrom`/`start` null, and the compile **succeeds**.

**How this was mishandled on our side, which is the part worth remembering.** We
found it while building the wrapper, guarded against it, and then described the
guard in `README.md` as a feature — *"the wrapper cannot reach the flag that…"* —
without ever filing it. That is the intake rule backwards. The guard protects our
callers and nobody else's; the flag is still there for the next consumer, who gets
a green build and an empty module. Filed as S14 on 2026-08-11 and removed from the
README, which should describe what this plugin does rather than enumerate what
upstream gets wrong.

**Our mitigation, which stays:** `compile_module` pins `resolve_with_ensembl=True`
with `ensembl_cache=None`, so no agent driving our surface can reach the branch.
`CLAUDE.md` §2 forbids exposing a path to it, and the authoring docs say never to
pass it — that guidance is legitimately ours to give, because an author reading
`references/CLI.md` may well use the CLI directly.

**Closed.** The first half of that condition was already met in 0.5.2; the second is
refused on a principle, not a schedule.

---

## F11 — `would_publish`'s variant ceiling withholds the check on the modules that need it

**Filed upstream:** **S1** in `../just-dna-marketplace/docs/CONSUMER_SUGGESTIONS.md`
(2026-08-11 — the *registry's* intake, not the format tree's: the ceiling is
server-side), now in that repo's `CONSUMER_SUGGESTIONS_HISTORY.md` ·
**Status: RELEASED 2026-08-11 in registry 0.13.0, installed, and both live instances
report `0.13.0`. The upstream half is done; the remaining work is ours and is `RM8`.**

Upstream took options 1 and 3 and deferred 2 with its reasoning:

- **The ceiling no longer applies to `offline=true`** — the bound exists for gnomAD's
  paced per-subject cost, and an offline run issues no request for it to bound. So
  `check(..., offline=True)` is the answer for a panel, with no ceiling.
- **`422 too_many_variants` now carries what it computed** — `subject_count`, `limit`,
  the full validation report and `would_publish_module_level`.
- **`/validate` gained `would_publish_module_level`**: validity under strict, the
  name↔path match and the dedup claim, composed server-side. Deliberately *not*
  called `would_publish`, because a skip must never produce a positive verdict — the
  same argument as `None`-is-not-`False` here, one level up.

Their reply also found something our report did not: the ceiling was checked *after*
validation, so an **invalid** spec over the ceiling always returned 200 with a full
report while a valid one was refused. The check was answering the specs that cannot
publish and refusing the ones that can.

`marketplace check` is the only surface that adds the network tier on top of
`validate_spec` and reduces it to one branchable field. On a large module it
answers `422 too_many_variants` — the check declining to run rather than a verdict
— so the automated pre-publish signal is missing exactly where a failed publish is
most expensive.

**How this was mishandled here, which is the reason it is written down.** The
ceiling sat in our authoring skill as advice for two weeks and in our roadmap as
the justification for building a `check_publishable` tool of our own — "the useful
half of the upstream `would_publish` field, without the variant ceiling". Nobody
had filed it. Building a parallel publishability check in a consumer to route
around a bound in the producer is how two answers to one question start drifting;
the idea-book entry is withdrawn and the ask is upstream.

**What stays ours, correctly:** the skill tells an author that a 422 here is the
check declining rather than a verdict, and that `validate_module` is what decides
publishability. That is true, and an author driving the CLI needs it.

**What is ours now, and it is the only thing left.** We wrap neither `validate` nor
`check`, so none of this reaches an author yet — the unwrapped client surface is `RM8`.
When we do wrap it: `check(..., offline=True)` is the call for a panel, since the ceiling
no longer applies to a run that egresses nothing; and `would_publish_module_level` must be
reported as **"nothing module-level blocks this"** rather than "this will publish", exactly
as upstream named it, for the same reason `None` is not `False` one level down.

**The upstream half is closed** — verified by symbol on the installed 0.13.0 and by
`/health` on both live instances. `RM8` is where the rest lives; this entry is no longer
blocked on anybody else.

## F14 — a ragged CSV row is misdiagnosed by `lint_rows`, on the wrong column and the wrong line

**Found:** 2026-08-11, first binning probe (HTT CAG repeat bins) ·
**Filed upstream as `S18`**, now in `CONSUMER_SUGGESTIONS_HISTORY.md` ·
**Status: CLOSED 2026-08-11 — both defects released in 0.5.4, installed, and carried
across our boundary.**

`hints._report_ragged` names a ragged row *before* the error it causes, and
`Finding` gained a `line` field carrying the file line an editor shows — so both
halves of this note landed, including the one about `row` and `line N` disagreeing
over the same CSV. Filing it the moment it was found is what made that possible;
this is the counter-example to `S14`'s lateness.

**Adopted:** `LintFinding.line` exists and `to_findings` passes it through. It is
**never derived** — `row` is a 0-based data index and `line` is 1-based and
header-inclusive, so computing one from the other would bake in an offset that goes
silently wrong the day upstream changes either convention, which is the same argument
that kept us from renumbering rows in the first place. Two tests in
`tests/test_passes.py` pin both directions, including that an absent `line` stays
`null` rather than becoming `row + 1`.

`references/SYMPTOMS.md` gained the two entries this note argued for: the boolean
misparse on a correctly-written column, and what to do when `row` and `line` disagree.
Quoting free-text cells is still the advice — an author should quote them anyway — but
it is no longer a workaround for a silent mis-parse.

`hints.inspect_rows` positionally zips header names against parsed values
(`hints.py:268`) without comparing the two lengths. An unquoted comma in a
free-text column — `conclusion` and `phenotype` invite one — shifts every later
column left by one and drops the surplus. The reported error then names a column
the author wrote correctly:

```
row 1, unresolved, error: Input should be a valid boolean, unable to interpret input
```

with `unresolved` reading `false` on that row. Separately, `Finding.row` is a
0-based index into the data rows, so the row reported as `1` is line 3 of the file,
and the compiler's own errors use 1-based header-inclusive `line N` for the same
CSV. Both confirmed by moving the malformed row between positions.

**Why unmitigated.** `lint_rows` is a deliberate pass-through — `to_findings`
carries upstream's level, row and column across the boundary field-for-field, and
that fidelity is the point. Re-parsing the CSV on our side to second-guess the row
count would put a second parser in front of upstream's, which is the "two answers to
one question" mistake `F11` was withdrawn for. Renumbering rows in the wrapper would
be worse: our `+1` would silently become `+2` the day upstream switches to line
numbers, and nothing would fail.

**What is ours, correctly:** nothing yet in the surface, but the trap is worth a line
in the authoring skill — quote every free-text cell, because the linter will not tell
you that a comma split it. Recorded in [dogfooding.md](dogfooding.md) as the probe
that found it.

**Closes when** `_parse` reports a field-count mismatch, and `Finding.row` either
documents its convention or is renamed to a 1-based `line` matching the compiler.

---

## F15 — the registry has no enumerated client-surface contract, so we cannot tell an upgrade that affects us from one that does not

**Filed upstream:** **S2** in `../just-dna-marketplace/docs/CONSUMER_SUGGESTIONS.md`
(2026-08-11 — the *registry's* intake; the fix is a producer-side document or a
declared boundary in `RegistryClient`), now in that repo's
`CONSUMER_SUGGESTIONS_HISTORY.md` · **Status: answered 2026-08-11 and PARTLY shipped in
0.13.0 — the two halves that cost us real code are in; the enumerated contract itself is
open on their roadmap, with the reason it is not a changelog-pass job.**

We call eight `RegistryClient` methods — `register`, `whoami`, `claim_namespace`,
`publish`, `list_modules`, `get_module`, `namespace_available`, `download` — out of
a 35-endpoint API. Nothing enumerates that subset as a contract, and neither
`API-REFERENCE.md` nor `CLIENT.md` is stamped with the versions it describes. So
each release is read in full to establish that our surface did not move, which for
0.12.0 (deployment modes, polygon instance, operator purge) it did not.

**What shipped, and what it means for our code.** Both reference docs now carry the
version range they are normative for, and every release entry opens with a
`Client surface:` line — 0.13.0's says *unchanged*, and upstream checked it with `git log -S`
over our eight methods rather than taking our word for it (last signature change:
`c48deae`, the 0.9.0 rename). So the conclusion we paid a full release read to reach is now
a line we can read. **What is still open is the enumeration itself**, and the reason is worth
recording: it already exists and is machine-checked as `_WRAPPED_ROUTES` in their
`tests/test_client_sdk.py`; what is missing is publishing it with a *contract version of its
own*, which is a promise to hold it stable across package releases and therefore not
something to do in the same pass as a changelog line.

**Upstream says the defensive projection is now safe to delete** — against a 0.13 server the
answer is `latest_version` with no `identity` key — and confirms our reading of why it was
written: an unstamped schema could not tell us whether it described the server answering us.

**We are keeping it anyway, as a decision rather than an omission.** `get_module` is not one
of the six methods `assert_compatible` guards, so a self-hosted instance older than 0.13 will
answer `registry_get_module` with no compatibility check in front of it, and the tolerance is
what keeps that answer readable instead of a `KeyError`. Our *client* floor is 0.13.0; the
*server* on the other end is somebody else's deployment and our floor says nothing about it.
`pick(...)` costs one dict lookup. What changes is the comment: it is no longer "we cannot
confirm the schema", it is "this tolerates an older server on an unguarded read", which is a
narrower and checkable claim.

**The host half of this was measured on 2026-08-11 and is now known**, which is worth
recording because the answer was three different things at once:

- `module-registry.just-dna.life` — production, `{"status":"ok","version":"0.12.0"}`.
  Our `DEFAULT_REGISTRY_URL`, unchanged.
- `module-marketplace.just-dna.life` — answers identically. An alias of the same
  deployment, not a third instance.
- `module-polygon.just-dna.life` — resolves to the *same* A record (57.128.215.86)
  and terminates TLS, but `/health` answers a bare Caddy `404`: DNS'd and fronted,
  app not yet behind it. We ship it as `DEFAULT_POLYGON_URL` anyway so it starts
  working the day it comes up, and a `target="test"` call fails saying the polygon
  did not answer.

The `test-modules` claim that succeeded on production predates the 0.12.0 deployment.
The namespace still exists and is now a dead end: production refuses to publish into
a `test-`prefixed namespace, so it cannot be used for what it was claimed for.

**Closes when** the client surface is enumerated as its own contract, with a contract
version of its own. The other two halves — per-release `Client surface:` lines and
version-stamped reference docs — landed in 0.13.0.

## F16 — nothing over the wire reports a registry instance's mode, so "am I on the polygon?" is unanswerable

**Found:** 2026-08-11, adopting the registry's test/prod split ·
**Filed upstream:** **S3**, now in that repo's `CONSUMER_SUGGESTIONS_HISTORY.md` ·
**Status: CLOSED 2026-08-11 — filed, answered and released in registry 0.13.0 the same
day, and adopted here.**

Registry 0.12 runs two deployments of one image, and `REGISTRY_MODE` decides which
refuses test data and which mounts the DELETE verbs. No endpoint reports it:
`/health` gives `{status, version, storage}` and `/api/v1/version` gives the contract
versions. The only inference available is fetching `openapi.json` and testing whether
the DELETE paths are mounted — deducing a deployment's identity from its route table,
which is right until the next refactor.

`RegistryClient.delete_version` says it outright: *"a client cannot know a host's mode
before asking"*, and lets the 405 answer. For a delete that is a safe failure. The two
that matter are not: a publish aimed at the polygon that lands on production
**succeeds** and cannot be undone, and the reverse — believing you published for real
while on the polygon — looks identical in every response.

**What 0.13.0 shipped.** `mode` is on `GET /health` and `GET /api/v1/version` — both,
because they serve different callers — and `RegistryClient(expect_mode="test")` raises
`ModeMismatchError` before the first call that could spend anything, on the six methods the
contract guard already covers (publish, import, download, validate, check, is_published).
Two decisions upstream stated because they could have gone the other way: the check is
independent of `check_version`, since silencing a contract check is not consent to publish
on an unidentified instance; and **a server that reports no mode fails it**, because asking
for verification and getting silence is not a pass. A server test asserts the advertised
mode agrees with which routes are actually mounted — which makes the field strictly better
than the `openapi.json` probe we declined to build.

**Adopted:** `targets.client_for` is now the single construction point for every
`RegistryClient` in this server, and it always passes `expect_mode=target`. Uniformly, not
only where a guarded method is reached: the alternative is a per-site judgement about which
upstream method is guarded *today*, which is the kind of fact that goes stale in silence.
`tests/test_registry_targets.py` pins the pin, pins that the mode and the URL name the same
instance, and scans the source so a stray `RegistryClient(...)` anywhere else fails the
suite — verified by adding one and watching it fail.

Our own half was right and stays: the target still resolves to a URL from our configuration
and is still recorded in the `published.json` receipt. Upstream's reply says why both
belong — **ours records what we *intended*, the guard checks what *answered*.** We still
never infer a mode ourselves.

**Closed.** Both live instances report their mode (`prod` and `test`), and the polygon is
serving — it was DNS'd but answering a bare Caddy 404 when this was filed.

---

## F17 — a failed Ensembl request is reported as "no such locus", and it flips a fabrication verdict

**Found:** 2026-08-11, dogfooding · **Upstream:** `S20`, filed same day ·
**Status: CLOSED 2026-08-11 — released in 0.5.4 and installed.** Filed, fixed and shipped
inside a day, which is the whole argument for filing on discovery · **Severity:** high

`lookup_variant` on a cache-cold rsID can answer `loci: []` with the finding *"live
Ensembl has no GRCh38 locus for it either"* when what actually happened is that the
request failed. The two states are fused before our code sees them:
`EnsemblResolver.resolve_rsid` swallows transport errors into an empty list, so
`enricher.lookup._lookup_live_loci` tests `if not loci:` on an empty that has two
possible meanings and writes a finding asserting one of them.

Reproduced by re-running an unchanged call: `rs6567160` and `rs13010010` both reported
no locus on the first attempt and resolved to `chr18:60161902` and `chr2:100236272` on
the second, minutes later, same batch of seven where the other five succeeded.

**Why it is `high` and not a cosmetic wording bug.** `loci: []` plus "Ensembl has no
locus" is the exact fingerprint of a *fabricated* rsID, which is what the check is most
often used to detect. The probe that found this was triage of an LLM-written document
where four of seven rsIDs really were fabricated — a real dbSNP id paired with a gene on
a different chromosome — so the false negative put two genuine variants into the
fabricated pile. The failure mode is an author deleting true rows and reporting a source
as less trustworthy than it is, with a green run and no warning. It contradicts the
tri-state rule the rest of the ecosystem keeps: `literature_search` reports an
unreachable source as `results=null`, never `0`, for exactly this reason.

**The one signal that exists is an absence.** `hint.checked` gains `ensembl-rest` only on
the success path, so a failed run omits it:

```
failed    checked: ["…/ensembl_variations"]
succeeded checked: ["…/ensembl_variations", "ensembl-rest"]
```

Correct, and unreadable — a missing set element beside a prose finding that states the
opposite conclusion, at level `info`.

**Never mitigated here, and that was the right call.** Both candidate wrappers were
wrong for reasons the fix confirms: retrying inside `lookup_variant` would have narrowed
the window without closing it, and inferring the failure from `"ensembl-rest" not in
checked` would have hardcoded a provenance string upstream owns in order to synthesise a
state upstream did not expose — a guess wearing a check's clothing. **The string it would
have keyed on is exactly what upstream changed:** `checked` now records the source on the
answered-empty path too, so that inference would have inverted the moment the fix landed,
silently, with our tests green. Waiting cost nothing and building would have cost a wrong
answer.

**What 0.5.4 does.** `resolve_rsid` returns three outcomes — loci, `[]` for an answered
absence, `None` for could-not-ask — and `_lookup_live_loci` reports the failure at
`warning` (*"could not be reached, so its answer is unchecked rather than empty"*) against
`info` for a genuine absence. A 4xx stays an *answer*, because Ensembl 400s on rsIDs it
cannot resolve. The artifact half was worse and invisible from `lookup_variant`: `enrich()`
had written `status="not_found", source="ensembl"` for a request that failed, asserting in
the injected table that Ensembl was asked. That row is gone, the key stays unresolved so
strict still refuses, and `unreachable_rsids` names them.

**Adopted:** nothing in code — `lookup_variant` is a pass-through and `to_findings` already
carries level and message, so the warning reaches a caller unchanged. What changed is the
*guidance*: `skills/create-module/SKILL.md`'s triage step 1 now says to read the finding and
re-run on the warning, instead of telling an author to infer unchecked-ness from a missing
`checked` element.

**Closed.** Verified on the installed 0.5.4.

## F27 — a module card cannot carry a readme; the registry reads the column but never writes it

**Found:** 2026-08-12, rehearsing a longevity module on the polygon ·
**Upstream:** registry `S5`, filed 2026-08-12 · **Status:** **answered and fixed in registry
0.14.0** — released upstream, not installable here, because `pyproject.toml` floors us at 0.13.0.
The "no mitigation is possible" below was true when written and is now false: see `F33`.

> **Answered same day, and re-reported independently.** A second session of ours filed the identical
> defect as registry `S7` before reading this entry, and upstream closed it as a duplicate of `S5`.
> Two independent reproductions inside one day is itself the signal; the cost is that the second
> report was work already done. **Read this file before filing** — the check the rule asks for is
> cheap and neither session ran it.
>
> Their reply settles the three-way ambiguity the second report raised. (1) In 0.13.0 the server
> genuinely ignored the file — the field was declared, stored and returned with **no writer at all**.
> (2) It also wanted a different name: `MODULE.md` was what their own docs advertised and *nothing
> read that either*; 0.14.0 picks `README.md` and **renames `MODULE.md` on upload** rather than
> dropping it. (3) It is module-level, fed by publish, **last-publish-wins**, and a publish carrying
> no readme leaves the existing one alone instead of blanking it — now stated in their
> `API-REFERENCE.md` §37 instead of left to be inferred.
>
> `amend_readme` shipped too: outside `artifact.digest`, no version bump, so an already-published
> module's readme is repairable without spending a version. A misspelt readme — `readme.md`,
> `README.txt`, bare `README` — now warns on `/validate`, `/check` and publish, naming `README.md`
> and pointing at `amend_readme`; deliberately **not** auto-renamed, since guessing that `README.txt`
> meant the card would be inventing intent, whereas repairing `MODULE.md` repairs their own advice.
>
> **The half that is still open is the one this file is for.** A readme reaches the *card* and no
> further: `/files/{path}` and the tarball are built from what the **manifest** attests, and the
> manifest has a `logo` field and no `readme` field. So a reader who clones the spec gets the prose
> and a reader who downloads the module does not. That is format-tree `S25` — *"the manifest attests
> a logo but not a readme"* — **answered, fixed in tree, and landing in format 0.6.0**, against our
> installed 0.5.4. Upstream named `assets/longevity_2026` in it: an AI-authored module whose readme
> is where the authoring decisions are auditable was the argument they used for the field.

`ModuleDetail.readme` is declared, stored with a `''` default, and returned by
`services/catalog.py` — and `grep -rn 'readme=' --include=*.py` over `just_dna_registry/` finds
exactly one hit, which is that read. There is no writer. Every card is blank, including
production's `eric-mods/lactose_tolerance@1.0.0`.

**Why we cannot mitigate it.** `client.gather_spec_files` already uploads `.md` (it skips only
`*.parquet` and `manifest.json`), so `README.md` reaches the server and lands nowhere. There is no
`amend_readme` to call — the logo has `amend_logo`, out-of-digest and version-bump-free, and the
readme has no equivalent. Nothing on our side can put prose on a card, so this is a note and a
`README.md` that travels with the spec, not a guard.

**Two publish cycles were spent on it**, and that is the part worth remembering: a field that is
always `""` reads as *this module has no readme*, not as *this registry cannot store one*. We
guessed `MODULE.md` from the lone comment at `services/upgrade.py:198`, republished, and got `""`
again. **Do not repeat the experiment** — the answer is in the absence of a writer, not in the
filename.

**What it costs this project specifically.** A module whose honest content is "these are candidates,
most from a preprint, one association was not significant" has nowhere on the catalog to say so.
`description` is one sentence. The card otherwise shows a title, a gene list and a green
`compile_success: true`, which reads as more confidence than the rows support — the precise
inversion §2's three-valued rule exists to prevent, arriving through presentation rather than data.


## F35 — a library call loads the caller's `.env`, and it un-did our test isolation

**Severity:** high (in the suite) · **Status:** filed upstream 2026-08-18 as format-tree
**`S39`**, open · **Mitigated here:** yes, in `tests/conftest.py`

`just_dna_enricher.locations` calls `load_dotenv(env_path, override=override)` while
resolving a cache path — a *library* path, not a CLI entry point — so `build_server`
repopulates `os.environ` from whatever `.env` sits above the working directory.

That is a mild surprise for a consumer generally and a sharp one for us specifically,
because `load_dotenv(override=False)` **skips a key that is present**. `F24`'s fixture
cleared the ecosystem's variables with `delenv`, which is exactly what made the file
win. Measured on this tree: `JMC_TEST_API_KEY` was `None` after the fixture and held a
live `mk_live_…` polygon token immediately after `build_server`, so a session that had
authenticated nothing resolved a real credential. It surfaced as
`test_a_token_does_not_leak_between_sessions` failing with *"the server is configured
offline"* rather than with its own assertion — the token was real enough to get past the
auth check.

**The mitigation is to neutralize the loader, not the file.** The autouse fixture walks
`sys.modules` and replaces every `load_dotenv` binding with a no-op returning `False`.
Walking rather than patching `dotenv.load_dotenv` is the load-bearing part: every module
that did `from dotenv import load_dotenv` holds its own binding, so patching the source
module reaches none of them, and a dependency that starts calling it in a later release
is covered without anybody remembering this exists.

`setenv(VAR, "")` — §6's usual answer to this shape — is **not** available as a blanket
fix here, and that is why the fixture used `delenv` in the first place: these variables
reach typed fields, so `JMC_PORT=""` and `JMC_OFFLINE=""` are parse errors rather than
"unset". The rule still holds inside an individual test, where the field is a string.

**Closes when** the enricher stops loading `.env` from a library path, or documents that
it does. The sweep is cheap and correct either way, so it is not urgent to remove.

**Guarded by** `tests/test_modes_and_auth.py::test_building_a_server_cannot_repopulate_the_environment_from_dotenv`
and `::test_the_dotenv_sweep_actually_finds_the_loader_that_broke_this`, both run against
the unfixed fixture and watched to fail.

---

## F37 — the registry client's own docstring says a downloaded module gets no derived files, and the function beside it fetches them

**Status —** filed 2026-08-20 as registry `S13`, against `just-dna-registry` 0.18.2 (installed, and
the same in their checkout). Open. **A documentation defect only; the code is correct.**

`client.py::split_derived`'s closing paragraph reads *"the derived CSVs are stored server-side but
the manifest attests none of them, so a downloader only receives what
`artifact.files`/`inputs`/`logs` list"*, and cites a `just-dna-format` `CONSUMER_SUGGESTIONS.md`
entry that has since been answered. Forty lines further down in the same file,
`RegistryClient.download` does `names += [e.name for e in manifest.derived or []]` and passes
`check_derived=True` to `verify_manifest`. `specfiles.py` states the change twice in its own
comments, both times attributing it to 0.17, and `ModuleManifest` carries `derived` among its 34
top-level fields at format 0.6.1.

**Why it reached us.** It is the only sentence in the client that says what a downloader actually
receives, and we were writing the author-facing account of the `derived/` layout from that file.
Taken at face value it would have had `skills/module-tables` tell an author that `--with-inputs`
returns no sidecars — the opposite of what 0.17 ships, and a claim they would then design around.

**Mitigation.** The skill's text is written from the code and from `specfiles.py`'s 0.17 comments,
not from that paragraph: `manifest.derived` attests **bare filenames at the flat root**, the split
runs *after* `verify_manifest`, and a re-upload is flattened back with `content_signature` unmoved
because `SIGNATURE_INPUTS` is root-only. No code of ours changed — we call `download` and read
`manifest.derived`, both of which behave as the code says.

**Closes when** the paragraph is replaced (we argued in `S13` for replacing rather than deleting it,
since the question it answers is one a reader has at that point).

**Not guarded by a test.** There is nothing of ours to assert: the defect is in prose we do not
ship, and the behaviour we depend on is already what we test against.

## F38 — `--no-study-facts` is a permanent choice on `gwas_effects.csv`, and nothing upstream says so

**Status: CLOSED 2026-08-21 — the clause landed in enricher 0.6.5's `ENRICHER.md` and CLI help,
which is what this asked for.** No `RMn`: the merge rule was correct throughout and the prose read as
a per-run trade. **Our warning stays**, and deliberately — it is in front of an author at the moment
they pass the argument, which upstream prose is not.

`ENRICHER.md:2797` and the CLI's own `--no-study-facts` help both describe the flag as "keeping the
effects and losing the linked metadata", which reads as a per-run trade. It is not one: `_merge_key`
is `("id", association_id)` alone and `enrich_gwas` skips any association already in the file before
`_build_row` runs, so a row written without study facts keeps `pmid`, `study_accession`, `ancestry`,
`trait` and `trait_efo_id` null permanently. A later run with study facts on is a no-op for exactly
those rows; only deleting `gwas_effects.csv` recovers them.

**Why it reached us.** RM12 wrapped the pass as `enrich_gwas_effects`, and `study_facts` is an
argument an author sets without being able to read `_merge_key`. The cost asymmetry makes the cheap
run the likely first choice — the 382-request measurement is loud and is what points an author at
the flag.

**Mitigation.** `enrich_gwas_effects` warns whenever `study_facts` is off, naming the five columns
and saying a later run will skip rather than backfill, and the `study_facts` field on `GwasReport`
carries the same sentence. `tests/test_passes.py::test_study_facts_off_says_the_nulls_it_leaves_are_permanent`
asserts the three-step sequence — thin run, re-run with study facts (still null), delete and re-derive
(populated) — against the real pass with an injected transport.

**Closes when** the clause lands in `ENRICHER.md` and the CLI help. The warning stays regardless: it
is in front of an author at the moment they pass the argument, which upstream prose is not.

---

## F56 — the machine-produced fact tables have no public `(csv → row model)` enumeration

> **Renumbered from `F38` on 2026-08-20.** Two different findings were minted as `F38` hours apart,
> which is not an id that is load-bearing — it is an id that resolves to two things. The **other**
> `F38` (`--no-study-facts` / format-tree `S50`) keeps the number, because `CHANGELOG.md` names it
> beside `S50` and that reference is unambiguous. This one takes the next free id.


**Status: CLOSED 2026-08-21 — released in compiler 0.6.5 as their `RM112`, installed, and adopted
here.** `hints.DERIVED_TABLE_MODELS` + `hints.derived_model_for(csv_name)` are public: keyed on the
filename, derived from `_FACT_TABLES` rather than restated, and answering both licence spellings.
`_PRODUCED_MODELS` and `_PRODUCED_CSVS` now both read that map, minus the draftable kinds, so the
licensing carve-out stays derived and the cross-package hop below is gone. They declined to widen
`describe_table` — deliberately, since a caller relies on its refusal — which leaves our separate
read-only route as the shape they endorsed.

`compiler._FACT_TABLES` is the authoritative tuple — `(csv, parquet, model)` for the seven fact
tables — and it is **private**. `hints.model_for` / `draft.DRAFTABLE` cover authored kinds only.
`specfiles.FACT_CSVS` + `RESOLUTION_CSV` (registry) are public and carry **names only**.
`ARTIFACT_PARQUETS − LEAD_PARQUETS` was tried and does not isolate them: `annotations.parquet` and
`studies.parquet` are in neither set. `reference.authoring_reference()["models"]` describes every
derived model but is keyed by **model name**, and what a tool caller holds is a filename.

**Why it reached us.** RM11 makes a sidecar's columns answerable, which needs the model behind the
name.

**What the mitigation was.** The roster came from the registry's public pair
(`specfiles.FACT_CSVS` + `RESOLUTION_CSV`) and the `csv → model` half was a seven-entry hand-kept map,
with a test pinning the two to each other. Its real cost was that the roster came from a *different
package* than the loader it described, so a registry release lagging a compiler release made our
answer lag too — that is gone with it, and the arm in `describe_machine_table` for a name that is real
and undescribable by this build is gone as well, because the two halves can no longer disagree.

**The test that replaced the pin is the one worth keeping**: the roster is now compared against the
registry's independent enumeration, which is a different package on a different cadence. A fact table
that reaches one and not the other is a file an author can be handed and cannot be told about.

---

## F39 — a table kind's natural-key *columns* are unobtainable, only its key *values*

**Status: CLOSED 2026-08-21 — released in compiler 0.6.5 as their `RM113`, installed, and adopted
here.** `hints.key_fields(csv_name) -> TableKey | None` carries `columns`, `rule` and `stamped`, plus a
`fallback` for the one kind with two levels, resolving through `model_for` then `derived_model_for` so
one route answers authored and machine-produced kinds alike. It returns the **authored** spelling of a
column rather than the grouper's property — `modifier_copy_number`, the same correction we had made by
hand. `rule` gained a third member on the way, `subject`, for a table where one subject legitimately
carries several rows; eight models now declare `_KEY_FIELDS` and both dupe-key dicts derive from it,
so `key_fields` and `natural_key` cannot drift.

`list_tables` reports `keyed_on` and a new `key_rule` from it, `describe_table` and
`describe_machine_table` both carry the whole `key` block, and the `keyed_on` half of `_SUBJECTS` is
gone. **The subject half stays**, and stays the one deliberate exception: it answers *which table?*,
which is about intent and not structure.

`draft.natural_key(row)` is public and row-level: an instance in, a tuple of *values* out, so it
cannot say which columns they came from, and it returns `None` for the four binning kinds on purpose
(their rule is overlap, not equality). `compiler._TABLE_DUPE_KEYS` holds the names as **lambdas** and
is private; `MeasureBinRow._KEY_FIELDS` holds them as strings and is private, and names the
`effective_modifier_copy_number` *property* rather than the authorable column.

**Why it reached us, and it is our defect first.** `list_tables().keyed_on` is a hand-kept string —
the only structural claim on this surface that is not generated — and it said
`(gene, modifier_gene, modifier_cn)` for all of 0.6, after upstream deprecated that column. An author
was being told to key on a column that is removed at format 1.0.

**The guard stays and its subject moves.**
`test_every_documented_key_column_is_a_live_undeprecated_field` was written to pin a hand-kept map;
run against the pre-fix map it flagged six tokens, `modifier_cn` among them, which was watched rather
than assumed. The drift it caught can no longer arrive from our side — but it can still arrive from
theirs, and an author reading a deprecated key column is misled either way, so it now asks whether the
**generated** answer resolves on the live model and is not retired. One test, whole class, unchanged
cost.

---

## F40 — `COMPANION_KINDS` pulls `variants.csv` in behind `studies.csv`, which RM47 made wrong

**Status: CLOSED 2026-08-21 — released in compiler 0.6.5 as their `RM114`, installed, and adopted
here.** `scaffold.companions_for(kinds)` applies the conditional half and is what `scaffold_module`
itself uses, so the answer and the act cannot disagree. `variants.csv` still pulls `studies.csv`
unconditionally — that direction has no condition, since a variant claim needs grounding evidence
however the module is composed — while `studies.csv` pulls `variants.csv` only when nothing else
recognised was asked for. Both our sites route through it, and
`test_scaffolding_a_binning_module_beside_studies_invites_no_empty_variants_csv` asserts it on disk
rather than in the warning text.

`scaffold.COMPANION_KINDS["studies.csv"] == ("variants.csv",)`, justified in its own comment by
"`studies.csv` alone fails with *module has no recognized table*" — true when it is literally alone,
not when it sits beside a binning table. Probed: `module_spec.yaml` + `copynumbers.csv` (two SMN1
bins, each citing PMID 9382095) + `studies.csv` (one row, no variant identity) validates
**strict-green**, which is the shape RM47 exists to allow. So `scaffold_module(kinds=["copynumbers.csv",
"studies.csv"])` reports that `variants.csv` is owed, and upstream's scaffold would create a stub for
it — inviting an empty table into a module whose author was doing the right thing, against our own
composition rule.

**Mitigation.** None in the data: we report `COMPANION_KINDS` verbatim, because restating it is the
drift we are trying to remove. What changed is the composition note our tools return, which now says
a binning module may carry `studies.csv` without `variants.csv` —
`tests/test_authoring.py::test_a_binning_module_may_carry_studies_without_variants` validates such a
spec rather than asserting the sentence.

**Closes when** the pull becomes conditional on no other recognised table being requested.

---

## F41 — a derived sidecar's *merge key* lives inside its pass, so nothing can reproduce it

**Status: CLOSED 2026-08-21 — released in compiler 0.6.5 as their `RM115`, installed, and adopted
here.** This was `F39` asked of the machine-written tables, where the answer was one step further
away: an authored kind's key at least *existed* as a lambda in `compiler._TABLE_DUPE_KEYS`; a fact
sidecar's existed only as a dict-key expression in the body of the pass that wrote it. Now the seven
fact models declare a key like any other, **every pass keys its `existing` map through
`base.merge_key`**, which reads the same declaration — that is what stops the two drifting — and
`KEY_RULES` gained `subject` for `resolution.csv`, where one rsID resolving to several loci would
otherwise report a legal file as duplicated.

**Our approximation was coarse on two tables and simply different on two others**, which is what the
note predicted and understated. `refresh_sidecar` keyed `clinical_assertions.csv` on
`(variant_key, dataset)` against a real key of `(variant_key, variation_id)`, so two ClinVar assertions
on one variant collapsed into one subject and were reported as a conflict; and `gene_validity.csv` on
`(gene, dataset)` against `assertion_id`, whose two-level fallback we had no way to express. Both now
come from `hints.key_fields`, fallback included.

`enrich_frequencies` builds `existing: dict[tuple[str, str], FrequencyRow]` keyed
`(row.variant_key, row.population)`. `enrich` builds `existing[variant_key] -> list[ResolutionRow]`,
so a subject there holds several rows — one per locus of a one-to-many rsID. `gwas_effects.csv` keys
on `association_id`, which we know only because `S50` states it in prose while explaining something
else. `draft.natural_key` returns `None` for all of them (they are not authored kinds).

**Why it reached us.** `refresh_sidecar` classifies every row of a sidecar it re-derived against the
copy it captured, and the whole classification turns on which columns decide that two rows are the
same row. The *fact* half needed nothing: `integrity.fact_signature` and the eight public
`<table>_signature` functions and `*_FACT_FIELDS` tuples are exactly right and are used as-is. The
subject half had no public route at all.

**Mitigation.** The subject is derived as `[f for f in FACT_FIELDS if
model.model_fields[f].is_required()]` — public pydantic over a public tuple, so it cannot silently
drift with a schema change — and the tuple it produced is reported on **every call** as
`subject_fields`, so a caller reads what "same subject" meant rather than assuming it. Measured
against the four keys above it is exact on five of the eight tables, harmlessly wide on two
(`dataset` is a constant), and **coarse on `gene_validity.csv` and `clinical_assertions.csv`**, where
it drops `disease_id` / `variation_id`. Coarse is the safe direction here — a coarse subject reports
more rows as conflicting and therefore repairs fewer — but it means a gene's second real disease
assertion is demoted into an ambiguity the author adjudicates by hand, on exactly the table where a
gene legitimately carries several rows. `tests/test_refresh.py::test_the_subject_key_is_derived_from_the_live_models`
recomputes the derivation from the models rather than asserting a typed tuple.

**Closes when** a public `key_fields(csv_name)` (whatever shape `F39`/`S48` settles on) answers for
`resolution.csv` and the seven fact CSVs as well as for the authored kinds, and is installed.

> **Answered upstream 2026-08-20 as their `RM115`, cut as 0.6.5 — and NOT installable, so this stays
> open.** PyPI's newest is 0.6.1 for all three packages, verified against `.venv` rather than their
> checkout. When it lands, `hints.key_fields` replaces the derivation and **four of our seven tables
> move**: `frequencies.csv` drops `dataset`, `gene_validity.csv` becomes `(assertion_id)` with a
> five-column fallback, `clinical_assertions.csv` becomes `(variant_key, variation_id)`, and
> `gwas_effects.csv` becomes `(association_id)` alone. Read `rule` and `fallback`, not just
> `columns`: `resolution.csv`'s key is a **subject** rather than a uniqueness constraint, so one
> `variant_key` legitimately spans several rows. **Until then the derivation is knowingly coarse on
> more tables than this entry originally measured**, which is safe in the direction it already
> states — coarse reports more rows as conflicting and therefore repairs fewer. The tier
that ought to own it is the format, beside each table's `*_FACT_FIELDS`, so each pass keys its
`existing` dict off the published tuple instead of restating it — which is the half that makes the two
unable to disagree.

## F42 — `quotes_found` is satisfied by the article's own title, so full quote coverage can witness nothing

**Status: CLOSED 2026-08-21 — released in enricher 0.6.5 as their `RM118`, installed, and surfaced
here.** `enrich_literature_pass` carries `titles_as_quotes` on `LiteratureReport` and warns naming the
PMIDs, so the check reaches an author through the tool and not only through the CLI. Their fix is
`LiteratureResult.titles_as_quotes`,
listing the PMIDs whose every `provenance_quote` is the article's title, printed as a warning and
never an exit code — the reason being ours: whether a title is an acceptable locator is the author's
decision, and what the tool can honestly say is that `quotes_found` is not evidence there.

**Our half is `RM17` and is unaffected by any of that, so both stay.** Their check lives in the
literature pass, which needs the network; ours reads `studies.csv` directly and runs inside `lint_rows`
and `validate_module`, before any pass has run. Theirs answers for a **pinned** sidecar row, which is
the case ours cannot see from the authored file alone — and those four modules have every row pinned,
so a check living in the fetch loop would have fired on none of the 3668 quotes it was written for.
Two checks, two reaches; keeping both is deliberate.

**The discriminator is the metadata, not the string's shape**, which is the thing a re-implementation
gets wrong: length cannot separate a 17-word title from a 17-word sentence.

Measured across every `studies.csv` in `../just-dna-format` (33 files, 44342 rows) while auditing our
own `S11`. The ten `reference_examples/` do not carry `provenance_quote` at all. The four
`data/output/corrected_modules/` — the published `antonkulaga/*` modules — carry one on **every** row,
3668 of 3668, and in all four there is **exactly one distinct quote per PMID** (81 PMIDs, 7–17 words).
It is the article title, verbatim: `pmid 24489884` carries *"Genome-wide association study of proneness
to anger."*, which is byte-for-byte what `lookup_citation` returns as `title`, trailing period included.

A title always occurs in its own fulltext, so `_study_quote_found` matches every time. The check
cannot fail on a title, and the value is obtainable from `esummary` metadata — the one thing the
column exists to witness is exactly the thing it does not.

> **Corrected 2026-08-20 by measurement — see `F49`.** This paragraph used to continue *"`quotes_found`
> equals `quotes_authored`, and the module reports complete quote coverage"*. It does not. All four
> modules ship `literature.csv` with `quotes_authored: 0` and an empty `quotes_found`, because the
> literature pass ran before the quotes were authored: **the check never ran on any of these 3668
> rows.** The title measurement above is unaffected. The consequence is that `S54`'s candidate fix —
> compare the quote against `CitationHint.title` inside `_study_quote_found` — would not fire on the
> modules that motivated it, which is why `F49` / `S56` exists.

**Why this is ours too.** These four modules were authored through the workflow this plugin teaches,
under a rule of ours that forbade an agent to locate a passage. The rule did not produce human-located
quotes; it produced this. Our half is `RM15`'s reversal — an agent may now locate and write a real
passage — plus telling an author what a title in that column means.

**Closes when** upstream can distinguish a quote from article metadata it already holds (`S54`'s
candidate: compare against `CitationHint.title`, and report one identical quote repeated across every
row citing a PMID), **and** that is in the version `uv sync` installs.

## F43 — a `provenance_quote` cannot name who located it, so an honest agent-located quote has nowhere to say so

**Status: CLOSED 2026-08-21 — released in format 0.6.5 as their `RM120` (`StudyRow.curator`,
"your whole ask, verbatim as you wrote it"), installed, and adopted here.** Verified from **this**
repository, which is the check that tells the truth — both trees answered to `uv run python` and
reported the same version while only one had the field (`F51`):
`uv run --project /data/sources/just-module-creator python -c "import just_dna_format; from just_dna_format.spec import StudyRow; print(just_dna_format.__file__); print('curator' in StudyRow.model_fields)"`
now prints a `site-packages` path and `True`.

**Adopted where an author meets it**: `find-evidence` tells them to fill it on every row whose quote
they located, the `studies.csv` dossier says what it is and what it is not — free text resolvable
against `authorship`, never a `machine_located` boolean — and both say the part that keeps it honest:
**nothing checks it**. It is legible to a reviewer routing scrutiny, not to a gate, and responsibility
stays with the human author however the cell is filled.

Everything below describes what an author faced before that release.

`VariantRow.curator` is `str | None`, "Curator override" (`spec.py:513`), and `Defaults.curator`
defaults to the literal `"ai-module-creator"` (`spec.py:296`). `StudyRow` has **no** `curator` column.
So a variant row can name who decided it and a study row cannot name who located its passage — the
wrong way round, given that only one of the two is an attestation.

`Contribution` already models mixed authorship properly: `who` is *"a name, handle, or model id"*,
`kind` ladders `{human, human_expert, human_certified}` against `{ai}` + `{agent, team, swarm}`, and
its own docstring says to "route scrutiny by it". That is module-level. Real work is mixed at row
granularity — a scientist reads a review while an agent traverses its citations, in one pass — and no
module-level list can say which of the two found row 1400.

**What it costs us right now.** Under the reversal an agent may locate and write a quote provided it
records who located it. With no column for that, the record can only go beside the rows rather than on
them, and a consumer downloading the module sees a quote without being able to tell whether an agent
or a geneticist put it there.

> **Measured correction, 2026-08-20 — "does not travel with the module" was wrong, and the truth is
> more useful.** This entry said the record could only go to `logs/`, which does not travel. Both
> halves are false. Verified by publishing a remediated module to the polygon and reading the
> manifest back (`test-sheep/test_aggression_anger_snps@1.0.0`): **three** records survive a publish.
>
> | Where | Grain | On the published manifest |
> |---|---|---|
> | `module_spec.yaml: authorship` | per version | `manifest.authorship` — `{who, role, kind, at}` verbatim |
> | `provenance.json` (`ProvenanceItem.rationale`, keyed by `variant_key`) | per **variant** | `manifest.provenance` — `{generator, model, agent_version, item_count, sha256}` |
> | `logs/*.log` | per run, free text | `manifest.logs` — name, sha256, size |
>
> `provenance.json` is the closest existing thing to what `S55` asks for: a per-row free-text field
> that travels. It is not sufficient — it is keyed on `variant_key`, so a variant cited by two papers
> collapses into one item, and a `studies.csv` row is `(variant, pmid)`. But "there is nowhere to put
> it" was an overstatement, and the ask is narrower than this entry claimed: **the missing thing is
> the `(row, quote)` grain, not the concept.**
>
> **How often that grain actually matters, measured on `big_five_personality`** (859 rows, 735
> variants, 26 PMIDs): 95 variants are cited by more than one paper — 75 by two, 14 by three, 3 by
> four, 3 by five — and **37 of them are cited by different papers for different `trait_efo_id`s**.
> Those 37 are genuinely different findings about one variant, each owed its own located passage from
> its own article, all mapping onto a single `ProvenanceItem`. One row in eight, on an ordinary
> module. `aggression_anger` happens to be 1:1 and hides the problem entirely, which is why it was
> worth measuring a second module before deciding the ask was small.
>
> Two carrying limits are real. `provenance.json` and `logs/` are both **deliberately not carried
> forward** by a registry contract `upgrade` (`services/upgrade.py`: `carry = set(present) -
> {PROVENANCE_FILE}`, logs never added, commented as *"they describe how the predecessor was built"*).
> That is a documented decision and correct for build metadata — but a quote's attribution is row
> provenance, not build metadata, so an upgraded version keeps the quotes and loses who found them.
> Worth saying in `S55` rather than filing separately.

**Closes when** `StudyRow` carries a per-row attributor resolvable against `authorship`, and it is
installed. A boolean `machine_located` would not close it: it collapses the agent-found/human-confirmed
case and names neither party.

## F49 — `literature.csv` publishes `quotes_authored: 0` beside a `studies.csv` full of quotes, and the manifest turns it into a confident zero

**Status: CLOSED 2026-08-21 for both halves — released in 0.6.5 as their `RM119`, installed, and
adopted here.** `_check_quote_counter_is_current` warns naming both numbers, and
`manifest.literature.quotes_unchecked` exists, so a block summed over all-null rows no longer publishes
a confident zero. Our half was `F44`, resolved 2026-12-15 (`docs/previous_issues.md`).

**What did NOT ship is the half an author feels:** the pass still does not recompute the counter when
it merges, and upstream says they still want that. So a module whose quotes were authored after its
last literature run keeps reporting zero until somebody re-runs the pass, and a **published** version
keeps it, since a manifest is written at compile time. Said plainly in `references/literature.md` and
in `find-evidence` rather than smoothed over.

Their fix is the first candidate we offered: `_check_quote_counter_is_current` counts the non-empty
`provenance_quote` / `provenance_regex` cells per PMID at compile and warns when the sidecar
disagrees, naming both numbers, aggregated to one line. The second candidate — recompute the counter
when the pass merges — is **not** shipped and they say they still want it, so an
already-published module keeps reporting zero until somebody re-runs the pass.

> **Upstream state, checked by symbol rather than by reading their changelog.** `quotes_unchecked:
> int` is on `Literature` in the **installed** format 0.6.6 — ten fields, with `_literature_block`
> computing `sum(1 for r in rows if r.quotes_found is None)`. It was state 2 of three (fixed in tree,
> not released) for exactly one day, while both trees reported `just-dna-format 0.6.1` and only one
> had the field (`F51`).

**The sharpest reproduction, on a module we published ourselves.** After remediating
`big_five_personality`'s quotes we published to the polygon and read the manifest back
(`test-sheep/test_big_five_personality_snps@1.0.0`, compiled by the registry's own server). It says
both of these, in one document:

```
"literature": { "row_count": 26, "quotes_authored": 0, "quotes_found": 0, ... }
"sources":    { "notices": [ "7 passage(s) from this article are quoted verbatim in studies.csv
                              as provenance_quote. ...", … five more, counting 1, 1, 2, 3, 4 ] }
```

Eighteen quoted passages counted in the `sources` block of the same manifest that reports zero
authored quotes in its `literature` block — and 21 rows actually carry one. Neither number is wrong
on its own terms; the notices are authored `licensing.csv` prose and the counters are a stale
sidecar's, and nothing looked at both. **Not filed upstream**, deliberately: `S56` was already
answered and fixed in tree by the time this was measured, and the process rule is that answered prose
stays byte-for-byte. It is recorded here as the reproduction to point at if the fix ever regresses.

Measured on the four published `antonkulaga/*` modules while remediating one of them:

```
module                    studies rows   rows with a quote   lit rows   quotes_authored   quotes_found   quote_source
aggression_anger                    69                  69          3           0             ""             ""
big_five_personality               859                 859         26           0             ""             ""
cognitive_intelligence            2045                2045         33           0             ""             ""
risk_impulsivity                   695                 695         19           0             ""             ""
```

**First mechanism: the sidecar predates the quotes and nothing revisits it.** The literature pass ran
while `provenance_quote` was still empty, wrote what was true then, and `literature.csv` is
merge-not-clobber — an existing row is authoritative, so a later run never moves the counter. The
compiler reads both files, joined on `pmid`, and does not compare them. So the sidecar can be stale
in exactly the way that matters and look identical to a current one.

**Second mechanism: the aggregate collapses null into zero.** `_literature_block`'s docstring is
right and its per-row guard works — *"folding that into zero would report an unchecked quote as a
missing one — the single most misleading thing this block could say"*. What it cannot express is a
total over rows that are **all** null: `sum(...)` over an empty selection is `0`,
`manifest.Literature.quotes_found` is `int` with `default=0`, and there is no `quotes_unchecked`
beside it. The published manifest therefore says `quotes_authored: 0, quotes_found: 0` for a module
carrying 859 authored quotes.

**This corrects `F42`.** That entry states that `quotes_found` equals `quotes_authored` and the
modules report full quote coverage. They do not — the quote check **never ran** on any of those 3668
rows. The title measurement in `F42` stands; its consequence paragraph does not, and `S54` carries
the same correction upstream. It matters because `S54`'s candidate fix lands inside
`_study_quote_found`, a code path these modules never reach.

**Closes when** the compiler reports the disagreement between the two files (or recomputes
`quotes_authored`, which upstream's own `LITERATURE_FACT_FIELDS` comment already calls derivable from
`studies.csv`), **and** the manifest can say "unchecked" rather than `0` — and that is in the version
`uv sync` installs.

## F57 — an author's correction to a derived sidecar has nowhere to live except inside it

**Status — ACCEPTED the same night as their `RM124`, scheduled for 0.7, and it unblocks their
`RM83`.** Filed 2026-08-20 as format-tree `S60`. Our tier argument was accepted and is not among
their open questions. Nothing here changes until 0.7 ships.

> **Their reply names three open questions and one discharged prerequisite**, and the prerequisite
> matters to us right now:
>
> - **`S51` shipped as their `RM115` and was cut as 0.6.5.** `hints.key_fields` now answers for
>   `resolution.csv` and all seven fact CSVs. Against our measured derivation it moves **four of the
>   seven**: `frequencies.csv` is `(variant_key, population)` not `(…, dataset)`; `gene_validity.csv`
>   is `(assertion_id)` with a five-column fallback; `clinical_assertions.csv` is
>   `(variant_key, variation_id)`; `gwas_effects.csv` is `(association_id)` alone. **Not adopted:
>   0.6.5 is not on PyPI** — 0.6.1 is the newest published, verified against the installed package
>   rather than their tree — so this is §8's *fixed in tree, not released* state and `F41`'s
>   derivation stays until `uv sync` gives us the symbol.
> - **`resolution.csv`'s key is a `rule="subject"`**, not a uniqueness constraint: one `variant_key`
>   resolves onto several loci and a pass replaces the group whole. So a `(table, subject, field)`
>   overlay cannot say *which locus* it corrects — on precisely the table whose `source="manual"`
>   rows we called the unrecoverable case.
> - **Their `S52` shipped `ProvenanceItem.outranks: dict[str, str]`**, so the split we proposed
>   (overlay for derived, `provenance.json` for authored) is one they think may erode: an author
>   explaining why their `clin_sig` beats ClinVar *and* why their `chrom` beats Ensembl would have to
>   learn which of two files each belongs in.
> - **Whether merge-not-clobber survives** is the real prize and the real cost, and is why this is
>   0.7 rather than a minor.

Asked as a 0.7-sized item, and asked of the **compiler** rather than built here — see the last
paragraph.

Every derived sidecar is merge-not-clobber, so a hand-corrected cell survives a re-run and a re-run
therefore refreshes nothing. Asking a source whether it still says what the file says means deleting
the file and re-deriving it, which discards the author's rows with the stale ones —
`resolution.csv`'s `source="manual"` rows above all, because nothing fetches them back.

`refresh_sidecar` already makes that sequence reversible and reported (verified capture, delete,
re-derive, classify, reapply what is provably the author's). It stops at the one thing no wrapper can
do: a subject present in both copies with a differing fact is **either** a cell the author edited
**or** a revision the source published, and two data points do not separate them. So it reports and
refuses to resolve.

**That refusal is a symptom, and the cause is architectural.** An author's judgement is stored inside
a machine-derived file with nothing marking it as authored. Authored and derived are mixed in one
table.

**The ask** is a recognized authored overlay — one row per `(table, subject, field)` carrying the
value, the reason in prose, who decided and when — that lies on top of a derived table and is never
merged into it. Derived files become `f(source, overlay)`: nothing is hand-edited, so re-derivation
is non-destructive *by construction* rather than by a wrapper being careful, and a difference between
two derivations means the source revised, full stop. The three-explanations ambiguity stops existing
rather than being reported. `RM16`'s terminal-state detection then falls out free — an overlay row
that no longer changes anything is a source that caught up, which is evidence an authored judgement
was vindicated and is available nowhere else in this format.

**It depends on `F41` / `S51`.** The overlay's subject must name a derived row exactly, and the
per-table merge key is not public; we derive it and report the derivation on every call, which is
fine for classifying and not fine for a persisted key. S51 is a prerequisite, not a nice-to-have.

**It also narrows `F43`/`S52`.** S52 asked upstream to pick a per-field shape for `provenance.json`.
With an overlay, the overlay carries corrections to **derived** tables and `provenance.json` goes
back to being the reason-record for an **authored** cell that outranks a source. S60 says we would
rather have the overlay if only one is possible; the per-field records `record_override` writes today
re-emit into whatever shape either answer settles on.

**Mitigation.** None beyond `refresh_sidecar`'s capture-and-report, which is the honest floor. We
deliberately did **not** invent an `overrides.csv` in the spec directory: it is absent from
`specfiles.RECOGNIZED_SPEC_FILES` (24 entries, no overlay of any kind) and a server-side rebuild
would drop it silently, the way `licensing.csv` was lost before registry 0.16.2.

**Why we asked rather than built it.** We can apply an overlay at build time ourselves. An overlay is
**authored input, not a repair** — a compiler reading it is doing what it already does with every
other authored table, so none of report-never-repair is at stake. If each downstream tool applies its
own overlay instead, two consumers compiling the same spec directory can disagree about what the
module says and the artifact stops being a function of the spec. The business decision — whether this
authored value outranks that source — stays ours and we did not ask them to take it.

**Closes when** an overlay table is recognized by the format, applied by the compiler, and installed
by `uv sync`.

## F58 — the three required `ModuleInfo` fields carry no `Field(description=…)` (upstream `S63`)

**Reproduced 2026-11-07 (the liaison), on the installed packages** (format 0.7.1, compiler 0.7.2, enricher 0.7.3, registry client 0.27.0): `ModuleInfo.title`, `description` and `report_title` each carry a field description. Nothing to remove.

**Status: filed 2026-08-21 against format 0.6.6, open. Our side is mitigated and does not wait on it.**

**Status (2026-09-25): released and installed.** In format 0.7.0 (`__file__` under
`.venv/site-packages`), `ModuleInfo.title`, `description` and `report_title` all have field
descriptions, and `description`'s names the 5–15 word band. The closing condition below is met. The
dogfooding half moved to `previous_issues.md`.

`module.title`, `module.description` and `module.report_title` are the three fields an author must
replace before a spec validates, and the only three in `ModuleInfo` whose `Field` carries no
description — while `icon`, `icon_set`, `color`, `name` and `version` beside them all do. So the model
tells an author what `icon_set` accepts and says nothing about the field that becomes their catalog
card's subtitle.

Measured on the live production catalog: six of seven published `description`s run 25–79 words, two to
five sentences, rendered whole. Only `eric-mods/lactose_tolerance` at 8 words is inside the readable
band. Four of the five reference specs end with the byte-identical *"Curated from the GWAS Catalog
(GRCh38), allele/strand-validated against dbSNP with a gnomAD r4 second witness."* — the field's one
differentiating job spent on a sentence four cards share.

**What we asked for:** a `Field(description=…)` on the three, naming the band and saying that
methodology belongs in `weighting:` / `authorship:` / `README.md`.

**What we argued against, in the note itself:** a `max_length` or a validator. It refuses a merely
verbose spec, refuses it at validate time after the prose is written, and makes six published modules
retroactively invalid — a false claim about work that met every requirement that existed. We also did
**not** file a card-clamp suggestion in the registry's intake: rendering is theirs, and clamping hides
content the author chose to write. The repair belongs where the prose is authored, which is here.

**Mitigation, and it is complete on our side.** The norm has one home
(`skills/module-tables/references/module_spec.md`) and is repeated at the single point an author meets
the field — `scaffold_module`'s `next_step`, the string an agent reads immediately before replacing the
`<<REPLACE>>`. The two pre-existing *"description is one sentence"* assertions
(`registry_amend_readme`'s docstring, the readme dossier) now agree with it and name what overrunning
costs: `description` sits inside the attestation binding, so on a published module it is a line for the
decision list rather than a repair.

**Closes when** the three fields carry field descriptions in a release `uv sync` installs. Nothing of
ours comes out then — the point-of-write repetition is still worth having, because the model's field
description does not reach an agent replacing a `<<REPLACE>>` in a YAML file.

## F59 — display metadata is inside the attestation binding (format `S64`, registry `S16`)

**State: CLOSED on our side 2026-11-14, released in 0.48.11 (2026-11-15).** `registry_set_subtitle` wraps `set_short_description` (the lead's `0395250`), tried live on the polygon (set, then cleared): a published module's subtitle is reworded with no version and no closure spent. The binding itself stays upstream's settled answer (RM133).

**Reproduced 2026-11-07 (the liaison), on the installed packages** (format 0.7.1, compiler 0.7.2, enricher 0.7.3, registry client 0.27.0): the binding question was answered and closed upstream (RM133: the binding stays, do not re-propose), and the fix arrived on the registry side as a module-level subtitle stored beside the module: `RegistryClient.set_short_description(namespace, name, short_description)`, at most 120 characters, `None` clears, no version and no closure spent. **The plugin wraps `amend_readme` and not this**, so rewording a published subtitle still reads here as costing a version. Handed to the lead, 2026-11-07, as a registry write-surface gap.

**Status: filed 2026-08-21 against format/compiler 0.6.6 and registry 0.18.2, both open. Nothing of ours
can mitigate it — the field, the binding and the card all sit upstream.**

**This supersedes half of what `F58` assumed.** `F58` recorded that shortening a published description
"costs a version". It costs a version **and the closure record**, in exchange for changing nothing a
consumer can measure. That is a materially different claim and it is the one to quote.

### The measurement, which is the whole note

`assets/fto_bmi` copied twice; in one copy only `module.description` was edited, 44 words to 11, `diff`
over the rest of the file empty. Both compiled strict under compiler 0.6.6:

| | 44 words | 11 words |
|---|---|---|
| `content_signature` | `sha256:d519efda…fbfe` | **identical** |
| `artifact.digest` | `sha256:c3d633f0…aa09` | **identical** |
| `resolution_signature` | `sha256:63ab1af5…fd59` | **identical** |
| `inputs["module_spec.yaml"].sha256` | `sha256:4a010e53…aba0` | `sha256:8ee80caf…7799` |
| `verification` | closure block — `closed_at`, `closed_by`, `module_hash`, `signature` | **`null`** |
| `compilation.warnings` | `[]` | *"verification.json is stale…"*, *"This module records no closure…"* |

`manifest.inputs` was `["module_spec.yaml", "variants.csv", "studies.csv"]` — **`README.md` is not in
it**, it has its own `manifest.readme` entry outside the binding, which is exactly why `amend_readme`
exists and is safe. The shortest fixable prose in the system is the only prose that cannot be fixed.

### Why we think it is a defect

Format already partitions these fields as display and says so twice: `integrity.py:215-218` excludes the
*"identity and display half of `module_spec.yaml`"* from `content_signature` because *"a metadata edit
or a registry strip does not change it"*, and the manifest block holding them is named `Display`. Only
the attestation binding still treats display as provenance. Meanwhile the registry's `amend_readme`
docstring defines its amendable family as *"out-of-digest metadata … no version bump is needed"*, which
the table above shows `description` satisfies byte-for-byte — so the refusal is format's binding
overriding the registry's own rule from a layer below.

### The two shelves, and the ordering between them

**Format `S64` — justify or split.** Either name what the binding buys by covering the six `Display`
fields, which we will then teach as a cost worth paying, or draw the binding along the line
`content_signature` already uses. We named the real cost of the split ourselves: the binding stops being
"any byte of an authored file" and starts having to hash a parse, inheriting every canonicalization
question, and two hashes that disagree about what counts as display would give an author two answers to
"did my edit count". **A justification closes this; we are not pushing for the split.**

**Format `S64`, second half — a `short_description` with a character `max_length`** (~120, the band our
owner named; `lactose_tolerance` is 71 chars and fits). We asked upstream **not** to bound `description`
in `S63` one day earlier and the distinction is load-bearing: a bound on a *new optional* field
invalidates nothing published and is the field's definition rather than a taste judgement applied after
the prose was written. It must land on the amendable side of whatever `S64` decides, or it reproduces
the problem in a new place.

**Registry `S16` — read the bounded field for the card, and an amend endpoint once `S64` lands.** We
suggested `amend_display` over a description-only endpoint since all six fields share the status, and
said explicitly that it **cannot ship first**: rewriting a stored `module_spec.yaml` puts it out of
agreement with `manifest.inputs` and a downloaded spec would fail `verify_manifest`, while an amend that
also rewrites the inputs entry yields a manifest that is no longer what the compiler wrote. Only the
card-preference half — `ModuleCard.description` preferring `short_description` when present — is theirs
to do independently.

### What we argued against in both notes

Render-time truncation or folding: it hides prose the author chose to write, leaves the spec as wrong as
it was, and gives the author no signal. A bound at the schema is what protects the grid; a clamp at the
renderer only protects the pixels. And no retroactive fix to the seven published modules — they met the
requirements that existed, and shortening one costs its author a version and their closure, which is a
decision for each of them.

**Closes when** either a justification we can quote lands in an upstream reply, or the binding is split
and a release `uv sync` installs carries it. The `short_description` half closes separately, when the
field exists with its bound *and* the registry's card reads it.

## F63 — an interrupted enrichment persists nothing, and its terminal write is unlocked (format `S66`)

**CLOSED 2026-11-18, mitigation kept by decision (the lead):** our in-process claim stays beside `enrich()`'s `spec_lock` flock as the first and clearer refusal, and its comment now says so (`18c3319`, `f974123`). Upstream's fix is in our lock; nothing is owed either way. **Reproduced 2026-11-07 (the liaison), on the installed packages** (`.venv/.../site-packages`; format 0.7.1, compiler 0.7.2, enricher 0.7.3): `enrich()` takes `transaction.spec_lock` over the spec directory, stages answers in `ResolutionJournal` and writes through `layout.atomic_writer` (read in the installed `enrich.py`; no kill-and-resume run made). Our in-process claim (`tools/passes.py`, `_ENRICHMENTS_IN_FLIGHT`) now duplicates the flock for one process and keeps its clearer refusal; whether it stays is the lead's call.

**Status: filed 2026-08-22 against enricher 0.6.6, open. Mitigated here, and the mitigation is
narrower than the fix.**

**Status (2026-09-25): released and installed.** `S66` → `RM128` shipped in 0.7.0, and enricher
0.7.2 is installed (`__file__` under `.venv/site-packages`). `just_dna_enricher/transaction.py`
provides `spec_lock` (an advisory `flock`), `ResolutionJournal` (staged answers that survive a kill)
and `atomic_writer` (write, then rename into place). Those are the three things listed below as
upstream's. The dogfooding half moved to `previous_issues.md`.

`enrich()` writes `resolution.csv` once, at the very end, after every network link — so a run killed
at minute 29 has written nothing, and thirty minutes of successful per-variant resolution is
discarded. The write itself is `open(path, "w")` + `csv.DictWriter`: in place, truncating, no
tmp+rename and no fsync, so a kill mid-write leaves a valid-looking short file. `record_verification`
and `record_source_terms` sit in the same tail. And there is **no advisory lock anywhere** in either
tree, while the pass reads the existing sidecar at its start and rewrites it at its end — so the
read-modify-write window is the whole run.

**What made it a data-integrity finding rather than a scaling one.** A worker thread cannot be
interrupted, so a client that gives up leaves the work running. Measured: an aborted 330-variant run
was still alive when the author restored the published sidecar and re-enriched; the second call read
the restored file, reported `resolved: 330, sources: ["cache"]` correctly and instantly, and the first
then wrote its partial result over it, leaving **162** distinct rsIDs plus a rewritten
`verification.json`. The module validated, closed and compiled green, because every count in it agreed
with every other. An unresolved subject contributes no row at all in some branches, which is why the
file shrank rather than degrading visibly.

**Our mitigation, and what it does not cover.** A directory being enriched is claimed in process, and
a second `enrich_module` on it raises with what is running and when it began instead of succeeding
into a file about to be overwritten; the claim releases in `finally`, which covers exactly the window
the abandoned write can land in because `run_sync` defaults to `abandon_on_cancel=False`. That stops
the sequence that actually happened, where both calls came from one session. It **cannot** see an
enrichment started by another process, it does not make an interrupted run keep what it resolved, and
it does not make the write atomic. Those three are upstream's and are what `S66` asks for.

## F67 — `ModuleSpecConfig` is public and nothing public produces one (format `S74`)

**CLOSED 2026-11-18, mitigation kept by decision (the lead):** `compiler.load_spec` raises on an incomplete spec, and `audit_module` and `compare_modules` must read one, so our own `yaml.safe_load` stays; a test asserts both sides (`e0ea8d4`). Not a gap upstream: a loader that refuses an incomplete spec is right for a compile. **Reproduced 2026-11-07 (the liaison), on the installed packages** (format 0.7.1, compiler 0.7.2, enricher 0.7.3, registry client 0.27.0): **the compiler now has a public loader**, `just_dna_compiler.compiler.load_spec(path, *, authority_keys=None) -> ModuleSpecConfig`, so the mitigation (`compare.py` and `audit.py` calling `yaml.safe_load`, and the `pyyaml` dependency declared for them) can be replaced. Whether `audit.read_spec` should take a loader that may refuse a half-written spec, where it now reads three keys from anything parseable, is the lead's call; handed to the lead, 2026-11-07.

**Status: filed 2026-08-24 against format / compiler 0.6.6, open. Mitigated here by parsing the file
ourselves, which is not a workaround so much as the only route.**

`ModuleSpecConfig` is exported from `just_dna_format.spec`; the only thing that turns a
`module_spec.yaml` into one is `just_dna_compiler.compiler._load_yaml`, underscored. Verified against
the installed packages rather than the sibling checkout — a sweep over every public callable in
`just_dna_format` and `just_dna_compiler` for one returning that type came back empty, and
`just_dna_registry.specfiles` has no loader either.

**What it costs us.** `compare.py` and `audit.py` both `yaml.safe_load` the file and read the top-level
keys they need out of a raw mapping, so neither gets the defaults folding, the authority-key dropping
or the error list upstream's loader produces. It also puts **PyYAML** in our dependency list purely
because theirs is unreachable — now declared rather than leaned on transitively, for the same reason
`httpx` is.

**No guard is possible and none is needed.** A private symbol is not something a test can pin: reaching
into it is what §2 forbids outright, so the mitigation is to not need it. The honest limit is stated in
`audit.read_spec`'s docstring — three keys, no defaults folding — and anything needing the validated
shape goes through `validate_module`, which has it.

## F112 — the warning surface cannot be read on the module that needs it most (format `S67`, `S68`)

**Reproduced 2026-11-07 (the liaison), on the installed packages** (format 0.7.1, compiler 0.7.2, enricher 0.7.3, registry client 0.27.0): RM131 shipped in 0.7: the result models carry `carried` and `warnings_summary` beside `warnings` (`just_dna_compiler.models`, with a validator that their counts agree), and `tools/authoring.py` already reads `warnings_summary`. Nothing of ours to remove; 0.8 retires one code and adds others (the adoption map, item 5).

*Numbered `F64` until 2026-09-25, when the clash with `dogfooding.md`'s earlier `F64` (the
HuggingFace channel) was found; this one was renumbered because it was filed second.*

**Status: filed 2026-08-22 against compiler 0.6.6, open. No mitigation here and none is right.**

Two findings, filed separately because the asks differ. `_verify_vrs_ids` emits one warning per
allele while `_vrs_coverage` aggregates the same class a few lines away in the same file, and which
path a module lands in is decided by whether `resolution.csv` carries a `vrs_id` at all — so **the
module whose enricher minted more identities is the one that becomes unreadable.** Measured: 101
resolution rows all carrying `vrs_id`, 47 of them indels, produced **85 warnings, 80 per-allele**;
57,595 rows with 26,810 indels and no `vrs_id` on any produced **7, one aggregated**. On the first
module the three warnings an author can act on are items 83, 84 and 85.

Beside it, `warnings` is a flat `list[str]` with no code, no count and no cap across `validate_module`,
`compile_module` and `registry_check`, and nothing separates a finding an author can clear from one
they cannot — the VRS warnings say of themselves that they are *"minted upstream by the enricher, not
recomputable here"*. The compiler already holds that discriminator and spends it on severity rather
than presentation: *"a finding no authored edit could clear is not a `strict` matter."*

**Why we are not mitigating.** Aggregating on our side would mean re-deriving upstream's grouping from
warning text, which is the hardcoded-schema-fact this repo forbids, and it would hide the raw list an
author may need. Every skill here insists warnings on a green run are the real output; that
instruction is only followable if the list is readable, and readability is the producer's to give.

## The 2026-08-22 filing set, and what did not survive verification

Eight entries went to the format tree as **`S66`–`S73`** out of the two 2026-08-21 dogfooding runs.
`F63` and `F112` above track the two we mitigated or deliberately did not; the rest are upstream-only
and have no our-side half to record:

| upstream | what |
|---|---|
| `S66` | `enrich()`'s single, unlocked, non-atomic terminal write — `F63` |
| `S67` | `_verify_vrs_ids` per-allele where `_vrs_coverage` aggregates — `F112` |
| `S68` | `warnings` is a flat `list[str]` with no code, count, or clearable/carried split — `F112` |
| `S69` | the `panel:` deprecation's *"nothing else is lost"* |
| `S70` | `verification.json` counts a check's findings and keeps none |
| `S71` | `verification.json`'s `producer` is document-scoped, so a merge restamps records it did not produce |
| `S72` | `stats`' scalar counters still describe `variants.csv` alone (follow-up to their `S57`) |
| `S73` | a question: `pharm_variants.csv` has no citation column |

**Six claims were dropped or rewritten before filing, and that is the part to remember.** Verifying
against the installed packages rather than against the observation killed: *"`pharm_variants.csv` has
eight columns"* (the model has 16 fields, 13 authored — the no-citation-column point survives, the
count did not); *"`validate_module` says nothing about `verification.json`"* (it warns on staleness
and on no-closure; the true and narrower claim is that nothing reads `VerificationRecord.findings`);
two mutually contradictory guesses about what `pharm_variants.csv` is keyed on, replaced by
`key_fields()`'s generated answer; a near-miss of our own about `rsid_currency` findings, which are
in fact stamped per row; and `S69`'s proposed ask, since `panel:` already reaches `manifest.panel` —
the defect is the warning's closing clause, not the absence of a home.

The measurements the runs reported and nobody could re-measure — warning counts, panel gene counts,
finding counts — are **labelled in each entry as reported rather than re-measured**, and every entry
leads with a code-anchored mechanism instead. A parallel filing into the registry's intake went the
same way: five candidates, one filed, four refuted (see `F65` in [dogfooding.md](dogfooding.md)).
Between the two intakes, **ten of nineteen candidate claims did not survive contact with the source.**


---

## F95 — `alphagenome expression` commits the data table before recording its licence

**Filed upstream as format-tree `S98`, 2026-09-12. Open.** Found while building a real APOE-locus
module against 0.7.0 (installed from `../just-dna-format/dist/`) to exercise the AlphaGenome surface
before the release is cut.

`enricher/src/just_dna_enricher/expression.py`, tail of the pass:

```python
if write and result.written:
    _write_csv(out, output_path)        # data committed here
    merge_sources_file(...)             # raises ExpressionError here
```

An invalid `licensing.csv` splits the two: `expression_effects.csv` lands with 12,003 rows while the
`alphagenome_atlas` licence row is never written, and the command exits `EXPRESSION FAILED`. The Atlas
output is **non-commercial only**, so what remains on disk is a module carrying non-commercial data
with nothing in `licensing.csv` for the compile gate to read.

It contradicts 0.7's own § 2.7 (*"an enrichment run is now a transaction"*, *"a refused strict run
commits nothing"*), and it is on the default path rather than an edge: a scaffolded module carries a
`<<REPLACE>>` placeholder licence row by construction, so **scaffold → expression reproduces it every
time**.

**Our side:** nothing to mitigate in code — we do not wrap this pass (see `F96`). What we owe is the
symptom, so an author who sees `EXPRESSION FAILED` knows to check whether the data table landed
anyway. Added to `skills/module-101/references/SYMPTOMS.md`.

**Do not read the failure as "nothing happened"** — check the mtime and row count of
`expression_effects.csv` before re-running, because a re-run merges rather than clobbers and will
fold the first run's rows in silently.

## F96 — the plugin does not wrap AlphaGenome at all

**Ours, not upstream's. CLOSED in 0.33.0** — the header said *Open* until 2026-09-13 while the
entry's own last line already recorded the fix; the description below is the record of what was
found, not current state. 0.7's headline consumer-facing feature is
`just-dna-enricher alphagenome expression|check`, and the MCP surface has no tool for either —
`grep -ril alphagenome src/just_module_creator/` hits only `provisioning.py`, `tools/refresh.py` and
`models.py`, none of which is a wrapper. `expression_effects.csv` does appear in `list_tables`'
`sidecars`, so the surface names a sidecar an author has no tool to fill.

An author driving the plugin therefore cannot reach the feature, and the dogfooding rule says the gap
is the result rather than an obstacle to route around: this run drove the enricher CLI directly, which
is exactly the ad-hoc route the product is supposed to remove. Two further costs measured while doing
it — the `--use non-commercial` requirement and the per-gene cost report are both invisible to a
plugin-driven author, and so is the `alphagenome_avi` / `alphagenome_atlas` licence-class split that
decides whether the finished module is sellable.

**CLOSED in 0.33.0** by `enrich_expression_effects` and `top_expression_effects`.

**The objection that held this up was wrong and is worth recording as such.** It was that wrapping the
pass gives the plugin a non-commercial-by-default data path. It does not: acquiring a tool licenses
nothing, and *using* it is what writes `alphagenome_atlas` into `licensing.csv` with
`commercial_use=false`. A module that never calls the tool carries no such row, the declaration is
per-module and already machine-readable, and the `--use` argument is mandatory upstream so the
declaration cannot be made by accident. Treating a dependency as if it were a data path is what
delayed this.

What the wrapping owes instead is **legibility at the point of call**, and that is where it went: the
tool's own description says running it binds the whole artifact to `commercial_use=false`, the report
repeats it in `licence_note`, and `skills/module-enrich/GUIDE.md` carries the two-source licence split
(`alphagenome_atlas` non-commercial, `alphagenome_avi` permissive) that is the actual trap.

`top_expression_effects` exists because the second thing the dogfooding run reached for was an ad-hoc
polars script to rank 24,006 rows — a pass sized by the interval queried rather than by the module
leaves an author with no way to find the handful worth reading. The tool reproduces that ranking
exactly, which is the check that it replaced the script rather than approximating it.

**Superseded 2026-09-12 on the owner's instruction, and the superseded half is the interesting one.**
The paragraph that stood here argued `alphagenome check` should stay unwrapped because *"this run
never used it"*. That is not a reason: *"Plugin is currently one and only thing that exposes it
userside so if upstream provides stuff, we expose it."* Not having exercised a tool argues for
testing it, not for hiding it — parity is the default now and it is written into CLAUDE.md §5, with
`test_every_upstream_drafting_source_has_a_tool` as the mechanism.

**What that rule then found: four of upstream's seven drafters were unwrapped** — CIViC, MITOMAP,
PubMind and STRchive — for several releases, with nothing saying so. All four ship in 0.34.0, and
the guard fails on the next one rather than waiting for somebody to build a module and notice.
`alphagenome check` remains unwrapped for a *different* and stateable reason: no AVI lane exists on
any machine here, so nothing could exercise or test it, and it is `UNEXPOSED_DRAFTERS`' sibling case
rather than an appeal to habit. It goes in the moment a lane is pulled.

**Moot since 2026-12-22: the lane exists.** october holds a built `alphagenome_avi` lane (dataset 2026-08-27)
and `drug_labels` (`clinpgx_drug_labels_2026-08-05`), so the reason above no longer holds; the lead is wrapping all
three `cli_map._NOT_YET` commands under RM175 (653736612). The first run found **F305** (`S242`): the check reads only
authored coordinates.

## F97 — `atlas generate` cannot run in an editable install

**FIXED UPSTREAM at the root, 2026-09-12 — this entry stays as the record of what the symptom looked like.** `atlas_protos.py` now catches the missing `grpcio-tools` and names it in the message, so the bare `CalledProcessError` below is gone. `grpcio-tools` remains a dev dependency here, and that is not a workaround: an editable checkout has to generate the bindings a released wheel already ships. Original report follows.

**Ours to work around; upstream's to fix if they care. Was: open, not filed.**
`just-dna-enricher atlas generate` shells `python -m grpc_tools.protoc` and `grpcio-tools` is declared
build-time only (`enricher/pyproject.toml`, the comment above the `atlas` extra says so deliberately).
In an editable install the build hook never runs, so the bindings are absent and the command dies with
a bare `CalledProcessError` naming a protoc argv — no sentence saying `grpcio-tools` is what is
missing.

Worked around here with `uv add --dev grpcio-tools`, after which `atlas generate` succeeds and
`just_dna_enricher.generated._alphagenome_atlas_protos.atlas_service_pb2_grpc` imports. Not filed
upstream: it only bites a source checkout, a released wheel carries the bindings already, and the
remedy is one line. Worth a remedy sentence in the error if the cost is ever re-measured.

## F98 — three enricher check commands had no tool here, and one of them checks a table we write (format `S100` beside it)

**Reproduced 2026-11-07 (the liaison), on the installed packages** (format 0.7.1, compiler 0.7.2, enricher 0.7.3, registry client 0.27.0): adopted here in 0.37.0 and `check_acmg` (`tools/checks.py`) is registered. Nothing to remove.

**State: fixed here in 0.35.0.** `check_acmg`, `check_repeat_bands` and
`check_literature_coverage` now exist as tools, in a new `catalogue_checks` toolbox group.

**`S100` released in enricher 0.7.1 (their RM234), adopted 2026-09-21 in 0.37.0.** `AcmgReport.clean`
is a `Verdict`: falsy when it carries a code, and `offline` is a code, so a run that read no list is a
*no* upstream — a gate has to pick an exit status. `check_acmg` is not a gate, so it keeps the house
tri-state: `not_consulted == "offline"` is `null`, never `false`, and the guard that re-derived
`clean` from `version` is gone. The cast to `bool` at the model boundary is load-bearing: pydantic does
not call `__bool__` on a foreign object and refuses a `Verdict` where it wants a `bool`, which is the
`500` the registry's 0.26.1 notes record on their own adapter.

**What was missing.** Measured 2026-09-12 against the installed enricher 0.7.0, wrapping the
`just-dna-enricher` CLI against our tool surface:

| upstream command | reachable here before 0.35.0 |
|---|---|
| `check-acmg` | only as `registry_check(acmg=True)` — a registry round-trip, a `target` and a token, to answer a question about a directory on this disk |
| `check-repeat-bands` | not at all |
| `litvar` | not at all (new in enricher 0.7) |

**`check-repeat-bands` is the one that makes this a bug rather than a gap.** We ship
`draft_from_strchive`, which WRITES `repeat_alleles.csv` from the STRchive catalogue, and shipped
nothing that checks one against it. That is the same signature as `expression_effects.csv` in `F96`
and `list_tables` in the 0.21.0 note: **the surface names a thing it cannot do**, an author is told
to go and run the CLI, and every test passes the whole time.

**What the wrap found, which is the argument for doing it rather than filing it.**
`AcmgReport.clean` is `not self.mismatches`, and an unchecked verdict is not a mismatch — so a run
that obtained no SF list returns `clean=True`. Filed the same day as format-tree `S100`, with the
repro. Our tool re-derives `clean` against `version` and reports `null` where no list was read;
`test_the_offline_ceiling_reaches_the_two_catalogue_checks_that_leave` pins it, and the guard comes
out when upstream makes the field three-valued. **A wrapper is a reading of upstream's report, and
reading it is what finds this class of defect** — the hint translation in `routing.py` found two the
same way.

**The guard, so the fourth one fails the suite instead of a dogfooding run.**
`test_every_enricher_check_command_has_a_tool_or_a_written_reason` enumerates the enricher's
`check-*` commands plus `litvar` from the installed Typer app and requires each to map to a tool
that is in a toolbox group. Scope is the check commands only: a snapshot builder is
`provision_caches`' concern and an operator's sweep is the one abstention §"Parity" allows. Both
sides of the comparison are floored, so an upstream restructure that empties either enumeration
fails rather than reading as full parity.

---

## F99 — `TABLES.md` tells a score-panel author the `pgs.csv` row reaches the licence gate (format `S101`)

**State: open upstream, filed 2026-09-13. Nothing to mitigate in code — the note is a doc one and
the repair here is prose that ships.**

**What upstream says.** `docs/TABLES.md`'s `pgs.csv` section: *"A module citing an
academic-research-only score cannot compile without a declared use … That is the one place this
table reaches the compile gate."*

**What we measured**, format/compiler 0.7.0 as installed, one scaffolded module, `pgs.csv` carrying
`PGS000001` with `research_tier=research_only`, `validate_spec(strict=True)`:

| `licensing.csv` | verdict |
|---|---|
| absent | **valid**, `module_not_closed` warning only |
| `commercial_use=false`, `declared_use` empty | **error** — *"contribute annotation-layer content under terms that forbid sale, and this module records no non-commercial declaration"* |
| `commercial_use=false`, `declared_use=non-commercial` | **valid** |

So `research_tier` does nothing to the compile and the gate is entirely `licensing.csv`'s — which
upstream's own `licensing.csv` section states correctly. The two paragraphs disagree and the
`pgs.csv` one is the one a score-panel author reads.

**Why it is worth a note rather than a shrug.** It rebuilds the failure upstream's licensing section
already names — a module that carried no `licensing.csv` and compiled as though unrestricted. An
author who believes the accession carries the restriction reads an empty ledger as *nothing
restrictive here* rather than as *nobody declared anything*.

**Second thing, same probe:** there is no `pgs` member of the `layer` vocabulary
(`annotation, clinical_assertion, expression_effect, frequency, gene_metrics, gene_validity,
gwas_effect, literature, resolution`), so a PGS Catalog licence row is filed under `annotation` —
which is why the error above talks about *annotation-layer content* for a row about a score.

**Our side:** both facts, with the measurement, are in
`skills/module-tables/references/pgs.md`. Nothing in the tool surface changes; a `pgs.csv` module
with no licence ledger is a real and legal module, and telling an author otherwise would be the
mirror of the defect.

## F116 — `logs/` ships only `*.log`; a `.jsonl` ledger beside it is dropped silently (format `S125`)

**State: CLOSED 2026-11-12, upstream half.** Fixed in 0.8 and in our lock (0.8.4, release 0.48.7): `LOG_TEXT_EXTENSIONS` includes `jsonl`, per the lead's reading on 0.8.3 (below), unchanged in 0.8.4. The ledger's own format is desk #204 (RM31), the lead's.

**Re-read on 0.8.3 (the lead, `adopt-0.8`, 2026-11-11):** fixed upstream: `LOG_TEXT_EXTENSIONS` includes `jsonl`, so a compile under 0.8 ships a valid `.jsonl` from `logs/`. That changes the ground under desk #204 (RM31, the provenance ledger's format). Closes here when the branch lands on main.

**State: filed upstream 2026-10-05, unanswered. Nothing shipped here yet; the mitigation is a
naming convention for the provenance ledger we are designing.**

**Measured**, format 0.7.1 / compiler 0.7.2 as installed: `assets/fto_bmi` compiled with
`authoring.log`, `trace/session-a.jsonl`, `run.json`, `notes.md`, `notes.txt` and `fig.png` under
`logs/`. `success=True`, zero warnings, `manifest.logs` = `[logs/authoring.log]`. The other five never
reach the artifact. `_collect_logs` globs `*.log` only, and the registry's server-side compile defers
to it, so an uploaded `logs/notes.md` is accepted and then missing from the published version.

**Why it matters to us.** The per-row provenance ledger (search receipts, fetch hashes, decisions
anchored to fetched text, a reviewer pass that flags rows with no chain) is JSON Lines and needs to
travel with the module. We diverge from upstream's S82 / RM147 advice against a `logs/` writer: their
uncited `literature.csv` row records *read, no row* and drops the reasoning in between, and recording
that reasoning is authoring workflow, which is our layer.

**Mitigation until answered:** ledger files are named `*.log` with JSON Lines inside. They travel, but
the name hides the type.
