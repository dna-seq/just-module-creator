# `remote_draft(civic)` beside `draft_from_civic` on VHL

A reference example from the tester seat, 2026-12-15 02:38-02:49Z, plugin 0.48.36 installed copy, host MCP,
polygon (`target="test"`, account `sheep`), unattended. Picked from a recount of tool mentions in the tester's notes,
`dogfooding.md`, `previous_issues.md` and the asset READMEs: `remote_draft` had four, none of them a run of the tool.
It found **F238** (the docstring says four local drafters do not exist), **F239** (the remote draft's counters and
dropped warnings) and **F240** (`registry_caches`' `remote_reason`) in `docs/dogfooding.md`.

## The three trees

`scaffold_module(kinds=[variants.csv, studies.csv], rows=0)` three times, into `data/interim/r61_vhl_local`,
`r61_vhl_offline` and `r61_vhl_remote`, `module.name` `test_vhl_civic`, the spec's `<<REPLACE>>` cells left as scaffolded. Hashes of the
results: `data/interim/r61_vhl.sha256`.

| call | answer | on disk |
|---|---|---|
| `draft_from_civic(r61_vhl_local, [VHL], use=commercial)` | `variants.csv` added 204 (already_present 272), `studies.csv` added 392; `candidates: 476`; `withheld.gene_not_requested: 31`, every other withheld 0 | 204 / 392 rows, `licensing.csv` civic + clingen_allele_registry |
| `draft_from_civic(r61_vhl_offline, [VHL], use=commercial, offline=true)` (02:48Z, the control the first reading lacked) | added 120 / 309; `withheld.caid_unresolved: 138`; warning "138 CIViC row(s) could only be placed through the ClinGen Allele Registry and it was not consulted … re-run online and they may draft." | 120 / 309 rows, **byte-identical to the remote tree** |
| `remote_draft(r61_vhl_remote, civic, [VHL], use=commercial, target=test)` (dry run, the default) | `added: 0, already_present: 0, differs: 0, needs_curation: []`, "Nothing was written. Read `differs` …" | nothing |
| the same with `dry_run=false` | **`added: 0, already_present: 0, differs: 0`**, `installed`: licensing, module_spec, studies, variants; `needs_curation: [variants.csv]` | **120** / 309 rows, the same `licensing.csv` |
| `remote_draft(r61_param, clinvar, [VHL], min_evidence_level=1A)` | refused, HTTP 422 `param_not_for_source`, naming what clinvar reads | nothing (dry run) |

All three drafts cite `civic_01-Nov-2026`. Same columns, same order.

## The comparison

Key `(chrom, start, ref, alts)`; rows without coordinates (rsID-only) keyed by `rsid`:

- local 80 coordinate loci, remote 34, all 34 in the local set;
- the 46 local-only coordinate rows all have no rsID (37 indel loci, 9 SNV loci), e.g. 3:10142011 A>AG (CIViC
  evidence 1835, variant 771);
- rsID-only rows: local 125, remote 87; 38 rsIDs local-only, e.g. rs1399097617 (evidence 5154), rs1553619424;
- 118 remote rows are byte-identical to a local row; the other two (rs869025636, rs1559430011) carry a different
  CIViC variant record for the same rsID than the local row does.

84 of the online draft's 204 rows are missing from the remote tree, and nothing in the remote answer says so. The
offline twin explains them: the server drafts as the offline path does, without the ClinGen Allele Registry, and the
offline answer says so in a warning and a `withheld` count. The two rs869025636 / rs1559430011 rows match the offline
tree too (the online draft's CAID placements change which CIViC record keys first).

## Why the counters read zero, and the warning is missing

`tools/proxy.py` builds the result with `int(report.get("added") or 0)` (and the same for `already_present`,
`differs`) off `draft-report.json`. The registry writes those counts per table, under `tables[]`, beside `warnings`,
`lanes_read`, `skipped` and per-table `invalid` (read in the registry's `services/drafting.py` on its trunk,
408ff6c, and the same in the installed 0.38.0, which the polygon runs). `DraftArchiveReport` has no field for any of
those. The report has no `withheld` key in either version.

## What held

- The stray-parameter refusal: `min_evidence_level` with `source="clinvar"` is refused, not dropped, as the
  docstring says.
- `installed` and `needs_curation` match the files.
- The dry run writes nothing.

## PubMind on the same path, 02:46Z

`remote_draft(r61_param, pubmind, [HFE], use=commercial, dry_run=false)` into a fresh scaffold: 15 `variants.csv`
rows and a `CC-BY-NC-ND-4.0` `licensing.csv` row, `added: 0`, and nothing about the licence. The local
`draft_from_pubmind` warns in `source_findings` under the same `use` (F204's fix, `assets/pubmind_hfe_draft`).

## `registry_caches(target="test")`, 02:38Z (F240)

20 lanes. `remote: "present"` with a non-null `remote_reason`: `pharmvar` ("refused: … personal and
non-transferable"), `pubmind` ("refused: … NoDerivatives forbids sharing"), `mane` and `acmg` ("unestablished: …"),
`mitomap_miss` ("derived, not downloaded …"). `remote: "absent"`: `ensembl_rsid_index` (reason: derived, local only)
and `ipd_imgt_hla` (reason null). The polygon drafts from `pubmind` (above), so "present" with a "refused:" reason
means held and not pullable.

## Rerun

Fresh scaffolds as above, then the three drafts. Compare with a short `csv.DictReader` over each `variants.csv` keyed as
above. The polygon must hold the `civic` lane (`registry_caches(target="test")`).

## Recheck on 0.48.37 (2026-12-15 17:03-17:05Z, host MCP, installed copy, polygon)

`r66_vhl`, a fresh scaffold (header-only `variants.csv` and `studies.csv`, `r61_vhl_remote`'s `module_spec.yaml`):
`remote_draft(civic, genes=[VHL], use=commercial, target=test)`, dry run then `dry_run=false`, answer `added: 429`,
`tables`: variants 120 added, studies 309 added; the "138 CIViC row(s) … not consulted" warning; `lanes_read:
[civic]`; `next_step` says a "re-run online" remedy means the local drafter. The written tables are byte-identical
to `r61_vhl_remote`'s. F239 (ours) holds.

**F252.** The same answers say `already_present: 229` (variants **218**, studies 11) into tables that held no row.
`draft_from_civic(offline=true, dry_run=true)` into another fresh copy (`r66_vhl_local`) gives the same 218 and 11
beside `candidates: 476`. Upstream's `append_partial_rows` counts a candidate whose key an *earlier candidate of the
same draft* already took (`covered.append(signature)`; a match goes to `already_present` without comparing cells).
Our descriptions: `DraftArchiveReport.already_present` *"Rows the spec already carried, left exactly as they were"*,
the drafter's *"Rows the source proposed that you already had"*, and `module-draft`/`module-refresh` *"inert …
Ignore it"*; `remote_draft`'s *"`already_present` and `differs` are how that shows up"* (drafting twice into one
tree). Whether the 218 repeats carry cells that differ from the row kept was not checked.

## Recheck on 0.48.38 (2026-12-15 17:45-18:16Z, installed copy)

F252 holds as fixed, by description: both `already_present` fields name a key the spec held or an earlier row of
the same draft, dropped without comparing cells; `module-draft`'s table says a repeat is not inert. Upstream's S207
answer (RM562): every CIViC repeat differs.
