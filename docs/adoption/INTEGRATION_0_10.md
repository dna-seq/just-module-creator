# Integration ledger: just-dna 0.10

Read at: `v0.10.0`

# Ledger: upstream INTEGRATION_0_10.md (read at tag v0.10.0) against just-module-creator @ 99b50e1

Tree searched: `/data/sources/just-module-creator/.worktrees/integration-ledger` (paths below are relative to it).
Searched: `src/`, `skills/`, `tests/`, `docs/CHANGELOG.md`, `docs/ROADMAP_HISTORY.md`. Later docs read for supersession:
`v0.11.0:docs/INTEGRATION_0_11.md`, `v0.12.1:docs/INTEGRATION_0_12.md` (grep only). Adoption itself: `docs/CHANGELOG.md:254` (0.48.27, "just-dna 0.10 adopted").

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| H0 "Integrating 0.10 — what changed against the 0.9 surfaces" | yes | docs/CHANGELOG.md:254 | adoption entry, floors `>=0.10.0,<0.11`; now at 0.12 |
| "Pin the release" (three floors >=0.10.0) | superseded by: 0.11/0.12 floors | docs/CHANGELOG.md:254, :205 | floors moved on to 0.11 then 0.12 |
| "Raise the format floor first" | yes | docs/CHANGELOG.md:254 | registry instances read first (2026-12-07) |
| "The consumers' preview ran" (S163, S165, S166 built; S167 batch to jmc) | yes (our preview) | NONE FOUND for S-ids in searched paths | S-ids are upstream's series; our filings live in docs/just-dna-format-pending-fixes.md (not searched). Behaviour: S165 `contig_identity` → src/just_module_creator/tools/passes.py:554; S166 one proxy across drafts → docs/CHANGELOG.md:261; S167 `fasta index` → skills/module-101/references/CLI.md:132 |
| H "1. The surface delta" / "1.0 What a 0.9 reader refuses" | yes | skills/module-tables/references/verification.md:57 (reads vocab rather than counting) | |
| 1.0 `VALID_GENE_VALIDITY` + `provisional` | yes | skills/module-tables/references/gene_validity.md:49, :216 | no test pins it |
| 1.0 `VALID_VERIFICATION_CHECKS` + `hla_allele_assignment` | yes | skills/module-101/references/SYMPTOMS.md:362 | verification.md defers to vocab (:57) |
| 1.0 warning `hla_allele_deleted` | yes | skills/module-101/references/SYMPTOMS.md:359 | |
| 1.0 warning `hla_allele_not_assigned` | yes | skills/module-101/references/SYMPTOMS.md:360 | |
| 1.0 warning `panel_unmatched_has_rows` | yes | skills/module-101/references/SYMPTOMS.md:623-624 | 0.12 RM517 narrowed it (INTEGRATION_0_12 :124, :432); our entry not re-read for that |
| 1.0 warning `panel_unmatched_not_requested` | yes | skills/module-101/references/SYMPTOMS.md:630-631 | |
| 1.0 warning `rsid_genotype_reads_as_two_events` | yes | skills/module-101/references/SYMPTOMS.md:181 | 0.11 RM481 counts once per site, 0.12 RM513 lengthens text; entry says nothing of either (wording-level) |
| 1.0 warning `study_effect_direction_disagrees_with_size` | yes | skills/module-101/references/SYMPTOMS.md:353; skills/module-tables/references/studies.md:179 | |
| H "1.0.1 New authored fields" | yes | see rows below | |
| 1.0.1 `panel_provenance:` in module_spec.yaml (RM265) | yes | src/just_module_creator/panelspec.py:1; skills/module-tables/references/module_spec.md:77-85; skills/module-draft/GUIDE.md:170; tests/test_panelspec.py:1 | strong |
| 1.0.1 `effect_direction` on studies.csv (RM435) | yes | skills/module-tables/references/studies.md:176; skills/module-curate/GUIDE.md:89 | no test pins the studies.csv field (all `effect_direction` test hits are expression_effects' homonym) |
| 1.0.1 `conclusion_lay` / `conclusion_concise` (RM302) | yes | skills/module-voice/GUIDE.md:87-97; skills/module-curate/GUIDE.md:91; skills/module-101/references/SYMPTOMS.md:373 | not in variants/diplotypes/pharm_variants dossiers (by design? voice owns); no test; module-voice:96 is stale (see gaps) |
| 1.0.1 manifest gains `panel_provenance` | yes | skills/module-tables/references/module_spec.md:81 | |
| H "1.1 Which tables an enricher upgrade asks you to re-derive (RM399, RM441, S156, S161)" | yes | src/just_module_creator/audit.py:47-50, :995-1037; tests/test_audit.py:623-719; docs/CHANGELOG.md:259 | strong |
| 1.1 `needs_rederive` | yes | src/just_module_creator/audit.py:1033 | |
| 1.1 `rederive_reasons` | yes | src/just_module_creator/audit.py:1034; src/just_module_creator/tools/authoring.py:1474 | |
| 1.1 `newest_rederive_release` (S156) | yes | src/just_module_creator/audit.py:1016; tests/test_audit.py:671 | |
| 1.1 RM372 / RM438 (records cover Ensembl switch, rsID correction) | no: upstream record content | NONE FOUND (ids) | consumed through needs_rederive; nothing to carry |
| 1.1 `release_records.needs_recompile` still separate; ask both | yes | skills/module-revise/SKILL.md:156-168 | teaches needs_recompile; module-revise does not mention needs_rederive/audit_module(enriched_with) side by side (unchecked whether elsewhere) |
| H "1.2 Offline left-alignment against a local GRCh38 FASTA (RM385, S157, S165, S166, S167)" | yes | src/just_module_creator/tools/passes.py:455-518, :961; tests/test_passes.py:2481, :2694; docs/CHANGELOG.md:260 | strong |
| 1.2 `--sequence-uri fasta+file://` on enrich / vrs mint | yes | src/just_module_creator/cli_map.py:218-221; skills/module-101/references/CLI.md:102 | |
| 1.2 `enrich(..., sequences=proxy)` / `SequenceProxy` | yes | src/just_module_creator/tools/passes.py:518 | |
| 1.2 REF attestation names `fasta` or `seqrepo` | yes (weak) | docs/CHANGELOG.md (0.48.28 F186: `ref_checked`/`ref_not_checked`) | source word not grepped found as such |
| 1.2 "FASTA is host-provisioned"; NCBI binds 25, UCSC hg38 binds 10/25; digest cache `.refget.json` | yes | skills/module-enrich/GUIDE.md:45-46, :96-101 | our :99 says "the Ensembl primary assembly bound 10 of 25"; upstream says UCSC hg38.fa. May be our own F186 measurement (CHANGELOG 0.48.28) — unchecked |
| 1.2 `just-dna-enricher fasta index` (S167) | yes | skills/module-101/references/CLI.md:63, :132; src/just_module_creator/cli_map.py:129 | deliberately unwrapped ("host's provisioning step") |
| 1.2 `fasta.write_fasta_index(path)` | no: host provisioning | NONE FOUND | abstention reason at cli_map.py:129 |
| 1.2 `SequenceProxy.contig_identity()` (S165) | yes | src/just_module_creator/tools/passes.py:539, :554; tests/test_passes.py:2588, :2613 | status strings "bound"/"digest_mismatch"/"absent" hand-listed at passes.py:555-561 (falls back to raw status) |
| 1.2 one proxy across runs (S166): CPIC `draft`, `draft-panel --source civic` | yes | docs/CHANGELOG.md:261; tests/test_passes.py:2746-2779 | `civic reproduce` abstained as operator: src/just_module_creator/cli_map.py:112 |
| 1.2 read past contig end withholds (R3) | no: upstream behaviour | NONE FOUND | nothing to carry |
| H "1.3 Live answers persist between runs (RM468, S162, S163)" | yes | src/just_module_creator/tools/_shared.py:27, :278-287; src/just_module_creator/tools/passes.py:1305; tests/test_passes.py:2434; docs/CHANGELOG.md:256-258 | strong |
| 1.3 `JUST_DNA_ANSWER_STORE` | yes | skills/module-enrich/GUIDE.md:52; tests/test_passes.py:2958 | |
| 1.3 `--no-answer-store` | yes | src/just_module_creator/cli_map.py:180; tests/test_passes.py:2944; docs/CHANGELOG.md:199 | |
| 1.3 `LookupClients(answer_store=...)` / `answer_run(...)` | yes | src/just_module_creator/tools/passes.py:59, :438; src/just_module_creator/tools/_shared.py:287 | |
| 1.3 default file `live-answers.sqlite3` under cache base | yes (weak) | NONE FOUND | where the store lives is not said in skills |
| H "1.4 HLA allele names against IPD-IMGT/HLA (RM350)" | yes | skills/module-101/references/SYMPTOMS.md:359-368; tests/test_audit.py:653 (RM350 rederive record) | no stage skill (module-enrich) or allele_function dossier mentions the HLA check |
| 1.4 lane `ipd_imgt_hla` (`cache rebuild --only ipd_imgt_hla --pin ...`) | yes | src/just_module_creator/provisioning.py:15, :220; src/just_module_creator/models.py:4127; skills/module-101/references/CLI.md:142; docs/CHANGELOG.md:262 | no test of the per-host lane (`per_host`, `ipd_imgt_hla` absent from tests/) |
| 1.4 run writes curators' citations into `sources.csv` | yes (weak) | tests/test_audit.py:653-663 (sources/licensing rederive RM350) | licensing dossier not checked for this |
| H "1.5 Optional authored fields and derived gene validity" | yes | rows below | |
| 1.5 `effect_direction`: `paired_field_half_stated` | yes | skills/module-101/references/SYMPTOMS.md:347-350; skills/module-tables/references/studies.md:178 | |
| 1.5 `panel_provenance` `genes_unmatched` | yes | src/just_module_creator/panelspec.py; tests/test_panelspec.py:157 | |
| 1.5 `panel_block_deprecated` text says when old block can go | yes | skills/module-check/GUIDE.md:294; skills/module-draft/GUIDE.md:180 | |
| 1.5 ClinVar `draft-panel` prints merged block (dry run) | yes | src/just_module_creator/tools/passes.py:901-908 (`panel_provenance_status="preview"`); tests/test_panelspec.py:149 | |
| 1.5 `ClinVarDraftResult.panel_provenance` | yes | src/just_module_creator/tools/passes.py:901; tests/test_panelspec.py:135 | |
| 1.5 `ConclusionRegisters` model | yes (weak) | NONE FOUND (name) | fields taught; model name unused — fine if describe_table generates |
| 1.5 registers: neither enters a key; `language` reserved | yes (weak) | NONE FOUND for `language` reserved | |
| 1.5 STRchive grades → `gene_validity.csv` (RM294, RM498), submitter `STRchive`, `assertion_id` = locus | yes | skills/module-tables/references/gene_validity.md:46-50, :261; src/just_module_creator/tools/refresh.py:120, :303-306, :431-436; tests/test_refresh.py:359, :862-947; docs/CHANGELOG.md:264 | RM294 id NONE FOUND; RM498 carried |
| 1.5 `provisional` outside the strength ladder | yes | skills/module-tables/references/gene_validity.md:216 | |
| H "1.6 RM460's warning code for a mirrored site" | yes | skills/module-101/references/SYMPTOMS.md:181-188 | RM460 id NONE FOUND; content carried |
| 1.6 not in `CARRIED_WARNING_CODES` | yes | src/just_module_creator/tools/authoring.py:1583; skills/module-101/references/SYMPTOMS.md:183 | we subtract upstream's `compilation.carried`, so it reaches the author |
| 1.6 desk #469 (was `rsid_no_hosting_locus`) | yes | skills/module-101/references/SYMPTOMS.md:184-185 | |
| H "1.7 Smaller changes" | — | rows below | |
| 1.7 `reverse` orders unphased alleles case-insensitively | no: upstream behaviour (reverse_module passes through) | NONE FOUND | |
| 1.7 RM471 `regex_matches` timeout at child ready | no: upstream | skills/module-tables/references/studies.md:189 (names regex_matches); tests/test_audit.py:644 (literature.csv rederive RM471) | |
| 1.7 CI full history with tags (R4, RM478) | no: upstream CI | — | |
| 1.7 RM490/S169 `lookup_variant` by coordinate asks ClinVar at allele; `info` finding | yes | docs/CHANGELOG.md:263, :280 | mitigation F179 removed on adoption |
| 1.7 RM491/S170 `positional_rows_unjoinable` heteroplasmy clause | yes (weak: grep-able text) | NONE FOUND | SYMPTOMS has no `positional_rows_unjoinable` entry |
| 1.7 RM492/S171 PAR-twin reading on `rsid_coordinate_disagrees` / `positional_identity_contradicted` | yes | src/just_module_creator/tools/passes.py:1466; skills/module-101/references/SYMPTOMS.md:157-174; docs/CHANGELOG.md (0.48.28 F183) | code names not in SYMPTOMS |
| 1.7 RM494/S173 `--max-citations` narrowest first; warn on citation linked to ≥10,000 variations | yes | src/just_module_creator/tools/passes.py:843-889 (max_citations); skills/module-draft/GUIDE.md:101 | the new widely-linked-citation warning: NONE FOUND in SYMPTOMS |
| 1.7 RM499 ClinVar-GKM lane reads `v1/1.3` | no: operator lane | src/just_module_creator/cli_map.py:124-158 (clinvar-gkm commands) | |
| 1.7 RM493/S172 `placement_verdict` words only | no: words only | src/just_module_creator/tools/passes.py:1462 | |
| 1.7 RM487 `ipd-imgt-hla` root help line | no: upstream CLI help | skills/module-101/references/CLI.md:142 | |
| H "1.8 Names added, documented" (`FASTA_SCHEME`, `VALID_FASTA_CONTIG_STATUS`, `StoreSetting`; RM482) | yes | src/just_module_creator/tools/passes.py:81 (FASTA_SCHEME); src/just_module_creator/tools/_shared.py:27 (StoreSetting) | VALID_FASTA_CONTIG_STATUS not imported (statuses hand-listed, passes.py:559-561) |
| H "1.9 What a recompile moves" (`RELEASE_RECORDS["0.10.0"]`, `manifest_fields`) | yes | skills/module-revise/SKILL.md:156-182 | revise skill cites RELEASE_RECORDS generically (covers 0.6.x example); no 0.10 mention needed |
| 1.9 polars 2.2.0 moves every digest; `compilation.toolchain` | yes (weak) | NONE FOUND for `toolchain` in searched paths (unchecked deeper) | |
| 1.9 `needs_rederive("0.9.0","0.10.0")`: sources.csv, literature.csv True | yes | tests/test_audit.py:644-663 | |
| 1.9 `strchive-validity` separate command, not via `--rederive` of ClinGen/GenCC | yes | src/just_module_creator/tools/refresh.py:431-436; skills/module-101/references/CLI.md:112 | |
| H "2. What to change" / "Upgrade order" 1-3 (floors, uv lock) | yes | docs/CHANGELOG.md:254 | |
| Upgrade order 4: ask both release questions | yes | skills/module-revise/SKILL.md:156; src/just_module_creator/audit.py:995 | |
| Upgrade order 5: optional per box (FASTA, store placement, ipd_imgt_hla) | yes | skills/module-enrich/GUIDE.md:45-52, :96-101; src/just_module_creator/provisioning.py:220 | |
| "Changes, by surface" 1: closed sets read from format | yes | skills/module-tables/references/verification.md:57 | no hand-kept list found |
| "Changes, by surface" 2: subtract `compilation.carried` | yes | src/just_module_creator/tools/authoring.py:1574-1583; src/just_module_creator/models.py:961 | |
| "Changes, by surface" 3: carry `ClinVarDraftResult.panel_provenance` | yes | src/just_module_creator/panelspec.py; tests/test_panelspec.py | |
| "Changes, by surface" 4: store on; `JUST_DNA_ANSWER_STORE=` | yes | skills/module-enrich/GUIDE.md:52 | |
| "Changes, by surface" 5: `--sequence-uri` offline indels | yes | src/just_module_creator/tools/passes.py:961 | |
| H "3. Per-consumer" — just-dna-registry list (items 1-6) | no: registry | — | registry-side; we read their output via registry tools only |
| H just-dna-lite list (1-3) | no: just-dna-lite | — | renderer item 3 indirectly served by module-voice registers |
| H just-dna-pipelines list (1-2) | no: pipelines | — | |
| jmc Change 1: carry `panel_provenance` into ClinVar draft spec | yes | src/just_module_creator/panelspec.py:1-77; src/just_module_creator/tools/passes.py:864-908; tests/test_panelspec.py | done |
| jmc Change 2a: teach `panel_provenance:` in place of `panel:`'s fields | yes | skills/module-tables/references/module_spec.md:77-85; skills/module-draft/GUIDE.md:170-180 | done |
| jmc Change 2b: teach `effect_direction` | yes | skills/module-tables/references/studies.md:176-179; skills/module-curate/GUIDE.md:89 | done |
| jmc Change 2c: teach the two registers | yes | skills/module-voice/GUIDE.md:87-97 | taught; one stale sentence (RM474) |
| jmc Change 2d: run `strchive-validity` for derived locus grades | yes | src/just_module_creator/tools/refresh.py:303-436; skills/module-tables/references/gene_validity.md:46-50 | reached only via refresh_sidecar; module-enrich GUIDE never names gene_validity/STRchive (routes to module-refresh, :276) |
| jmc Check 3: describe/requirements pick up new fields from models | yes | (by design: describe_table generated) | no test asserts conclusion_lay / effect_direction / panel_provenance appear in describe_table / describe_spec_file output |
| H "4. Known issues" | — | rows below | |
| RM472 answer store anchored indel replay | superseded by: fixed 0.11 (INTEGRATION_0_11:177) | — | |
| RM473 corrupt IPD-IMGT/HLA snapshot reads present | superseded by: fixed 0.11 (INTEGRATION_0_11:152) | — | |
| RM474 genotype-mismatch check reads `conclusion` only | superseded by: fixed 0.11 (INTEGRATION_0_11:181) | skills/module-voice/GUIDE.md:96 STILL CITES IT AS CURRENT | stale; contradicts SYMPTOMS.md:372 |
| RM475 HLA check reads allele_function.csv only | superseded by: fixed 0.11 (INTEGRATION_0_11:179) | skills/module-101/references/SYMPTOMS.md:364-365 STILL SAYS diplotypes/haplotypes go unchecked | stale |
| RM476 locks across I/O / SQLITE_BUSY | superseded by: fixed 0.11 (:190) | — | |
| RM477 sidecars written 0600 | superseded by: fixed 0.11 (:192-193) | NONE FOUND | 0.10-written sidecars stay 0600 (chmod once) — not taught; marginal |
| RM478 tag tests skip | no: upstream CI; fixed 0.11 | — | |
| RM479 FASTA removed mid-run | superseded by: fixed 0.11 (:188) | — | |
| RM480 FASTA identity cache keyed size+mtime | superseded by: fixed 0.11 (:188) | — | |
| RM481 mirrored site counted twice | superseded by: fixed 0.11 (:184) | — | |
| RM482 public-name walk misses constants | no: upstream docs; fixed 0.11 (:197) | — | |
| Carried: RM459 proxy gene lookups could-not-ask | superseded by: 0.11 (INTEGRATION_0_11:9) | NONE FOUND | |
| Carried: RM388, RM390 (parked) | no: upstream parked | NONE FOUND | |

## Possible gaps

1. **RM474 stale claim** — `skills/module-voice/GUIDE.md:96` says the genotype-mismatch check reads `conclusion` alone; fixed in 0.11 (it reads every register), and SYMPTOMS.md:372 already says so. Contradiction inside our skills.
2. **RM475 stale claim** — `skills/module-101/references/SYMPTOMS.md:364-365` says HLA names in diplotypes/haplotypes go unchecked; 0.11 checks them.
3. **HLA check not routed** — the IPD-IMGT/HLA check (RM350) appears only in SYMPTOMS.md; `module-enrich` GUIDE and the `allele_function` dossier never say enrich checks HLA names or that the per-host `ipd_imgt_hla` lane must be provisioned; no test exercises the per-host lane in provisioning.
4. **STRchive grades not routed from the enrich stage** — `strchive-validity` is reachable only through `refresh_sidecar(sidecar="gene_validity.csv")`; module-enrich names neither gene_validity nor STRchive (it defers all sidecars to module-refresh). First fill vs. re-derive path is thin.
5. **No test pins the 0.10 authored fields on our describe surface** — `effect_direction` (studies), `conclusion_lay`/`conclusion_concise`, `panel_provenance` in `describe_table`/`describe_spec_file`; jmc's own "Check 3".
6. **RM494 widely-linked-citation warning** (citation linked to ≥10,000 variations, aggregated by PMID) has no SYMPTOMS entry.
7. **RM491 `positional_rows_unjoinable`** heteroplasmy "name no variant" clause has no SYMPTOMS entry.
8. **Registers not in table dossiers** — variants/diplotypes/pharm_variants/measure-bin dossiers don't mention the two optional register columns (may be intended: module-voice owns them).
9. **`VALID_FASTA_CONTIG_STATUS` not read** — contig statuses hand-listed at `src/just_module_creator/tools/passes.py:559-561` (falls back to the raw status, so low risk; still a hand-kept vocabulary).
10. **Answer-store location** (`live-answers.sqlite3` under the cache base) and `compilation.toolchain` (polars digest move) not taught anywhere searched — weak.
11. **`module-enrich/GUIDE.md:99`** says "the Ensembl primary assembly bound 10 of 25"; upstream's figure is for UCSC `hg38.fa`. Possibly our own F186 measurement — verify.

## Heading and id index

(a) Headings, verbatim

- Integrating 0.10 — what changed against the 0.9 surfaces — rows "H0 …", "Pin the release", "Raise the format floor first", "The consumers' preview ran"
- 1. The surface delta — a container heading; its items are the rows under it (1.0 to 1.9)
- 1.0 What a 0.9 reader refuses — row "H 1. The surface delta / 1.0 What a 0.9 reader refuses", plus the eight "1.0 …" rows
- Old-reader breaks — the eight "1.0 `VALID_…`" / "1.0 warning …" rows (`provisional`, `hla_allele_assignment`, `hla_allele_deleted`, `hla_allele_not_assigned`, `panel_unmatched_has_rows`, `panel_unmatched_not_requested`, `rsid_genotype_reads_as_two_events`, `study_effect_direction_disagrees_with_size`)
- 1.0.1 New authored fields — rows "H 1.0.1 …" and the four "1.0.1 …" rows
- 1.1 Which tables an enricher upgrade asks you to re-derive (RM399, RM441, S156, S161) — row "H 1.1 …" and the "1.1 …" rows
- 1.2 Offline left-alignment against a local GRCh38 FASTA (RM385, S157, S165, S166, S167) — row "H 1.2 …" and the "1.2 …" rows
- 1.3 Live answers persist between runs (RM468, S162, S163) — row "H 1.3 …" and the "1.3 …" rows
- 1.4 HLA allele names against IPD-IMGT/HLA (RM350) — row "H 1.4 …" and the "1.4 …" rows
- 1.5 Optional authored fields and derived gene validity — row "H 1.5 …" and the "1.5 …" rows
- 1.6 RM460's warning code for a mirrored site — row "H 1.6 …" and the "1.6 …" rows
- 1.7 Smaller changes — row "H 1.7 Smaller changes" and the "1.7 …" rows
- 1.8 Names added, documented — row "H 1.8 …"
- 1.9 What a recompile moves — row "H 1.9 …" and the "1.9 …" rows
- 2. What to change — a container heading; its items are the rows under it
- Upgrade order — rows "Upgrade order 1-3", "Upgrade order 4", "Upgrade order 5"
- Changes, by surface — rows "Changes, by surface" 1 to 5
- 3. Per-consumer check / change lists — a container heading; its items are the rows under it (the four consumer headings below)
- just-dna-registry (spec storage, catalog, serving) — row "H 3. Per-consumer — just-dna-registry list (items 1-6)": no: registry
- just-dna-lite (reference consumer, the annotating engine) — row "H just-dna-lite list (1-3)": no: just-dna-lite
- just-dna-pipelines (inside just-dna-lite) — row "H just-dna-pipelines list (1-2)": no: pipelines
- just-module-creator (the MCP authoring plugin) — rows "jmc Change 1", "jmc Change 2a" to "2d", "jmc Check 3"
- 4. Known issues — row "H 4. Known issues", the RM472 to RM482 rows, and the "Carried" rows

(b) Ids missing from the table

RM449 | yes (as the warning-code item; the code itself is RM460's) | src/just_module_creator/prune.py:5; src/just_module_creator/tools/provenance.py:303 (both cite RM449 for rsID rows and positional rows); the code is taught at skills/module-101/references/SYMPTOMS.md:181 | the doc names RM449 only as the 0.9 item whose warning code RM460 named (`rsid_genotype_reads_as_two_events`); covered by the 1.6 rows
RM488 | no: upstream re-cut bookkeeping | NONE FOUND | named only as a patch folded into the 0.10.0 re-cut of 2026-12-04; the doc states no consumer-facing change for it

## Calls (the lead, 2026-12-21)

The finder's table above locates evidence; these are the lead's calls on its possible gaps. Each owed row is built under RM160 in `docs/ROADMAP.md`, which names this ledger as its list; a row turns `carried`  with the commit that carries it.

- gap 1 (RM474 stale claim) — carried: `skills/module-voice/GUIDE.md` corrected on build/integration-ledger (it now says each register is read since 0.11)
- gap 2 (RM475 stale claim) — carried: f2208d0 (`SYMPTOMS.md`: the HLA check reads haplotypes and both diplotype members since 0.11)
- gap 3 (HLA check not routed) — carried: f2208d0 (`module-enrich`: the HLA check, the per-host `ipd_imgt_hla` lane and how to build it)
- gap 4 (STRchive grades not routed from the enrich stage) — carried: f2208d0 (`module-enrich`: `gene_validity.csv` with STRchive's grades, first fill and re-derive through `refresh_sidecar`)
- gap 5 (No test pins the 0.10 authored fields on our describe surface) — carried: f2208d0 (`tests/test_authoring.py::test_the_0_10_authored_fields_reach_the_describe_surface`)
- gap 6 (RM494 widely-linked-citation warning) — carried: f2208d0 (`SYMPTOMS.md`: RM494's widely-linked-citation line, and how RM495 narrows it)
- gap 7 (RM491 `positional_rows_unjoinable`) — carried: f2208d0 (`SYMPTOMS.md`: `positional_rows_unjoinable`'s name-no-variant clause)
- gap 8 (Registers not in table dossiers) — not ours to repeat: the two registers are `module-voice`'s (one fact, one home); the table dossiers ask `describe_table` for columns
- gap 9 (`VALID_FASTA_CONTIG_STATUS` not read) — carried: f2208d0 (`passes.CONTIG_WORDS` held to the enricher's `VALID_FASTA_CONTIG_STATUS` by a test)
- gap 10 (Answer-store location) — carried: `.env.template`'s `JUST_DNA_ANSWER_STORE` says where the store lives and how to turn it off, `module-enrich` reads `answer_usage`; `CompileReport.toolchain` names polars and python
- gap 11 (`module-enrich/GUIDE.md:99`) — carried: f2208d0 (`module-enrich`: the unmeasured 10-of-25 figure removed, the rule kept)
