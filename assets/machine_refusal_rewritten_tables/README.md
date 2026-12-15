# describe_machine_table's refusal, on the tables it does not fit (F253)

Probe, 2026-12-15 17:10Z-17:15Z (times from `date -u`), plugin 0.48.37 installed copy (format and compiler 0.11.0),
host MCP, unattended, tester seat. No module is committed here: the subject is copies of the HFE reference spec
(`data/interim/r64_rev`, the inputs of the polygon rehearsal `test-sheep/test_hfe_hemochromatosis`), each with a
`sha256sum` record beside it.

## The claim

`describe_machine_table` returns one `refusal` (`tools/authoring.py`, `_MACHINE_REFUSAL`) under every sidecar's
name, and it speaks of "this file" and "here":

> the passes MERGE into what is already there rather than overwriting, so a value you type survives every later
> run [...] So if you do write here, MARK IT: `source` is that marker, and it is upstream's own vocabulary [...]
> and a row marked that way is one refresh_sidecar can recognise and protect.

## What holds

- `list_tables().sidecars` (14 names) equals the installed `hints.DERIVED_TABLE_MODELS` minus `licensing.csv`
  and `sources.csv`, the stated exception.
- `licensing.csv`, `sources.csv` and `variants.csv` are redirected to `describe_table`; `resolution` with no
  extension is answered as `resolution.csv`; every answer carries `hand_authored: false`.
- On `resolution.csv` the text is right: a `source=manual` row survives an online `enrich_module` (control below).

## Where each sentence fails (read from the installed models and `refresh.UNREFRESHABLE`; all seven refusals then called)

| sentence | fails on |
|---|---|
| "the passes MERGE" | `clin_sig_concordance.csv`, `clin_sig_authority_calls.csv`: upstream's `write_concordance_tables` says "rewritten whole rather than merged" |
| "`source` is that marker" | the same two have no `source` column (elsewhere `source` is open, and refresh counts any value outside the fresh fetch as the marker, so a sidecar whose vocabulary lists no `manual` is not a failure; withdrawn from the first report) |
| "refresh_sidecar can recognise and protect" | refused outright for 7 of 14: the concordance pair, `expression_effects.csv`, `locus_to_gene.csv`, `colocalisations.csv`, `consequences.csv`, `ld_pairs.csv` |

## Recipe and results

1. `refresh_sidecar(r67_refresh, "clin_sig_concordance.csv")`: refused, *"this table is rewritten whole rather
   than merged [...] It also holds no curation to lose — the judgement about a contested subject goes in
   `overrides.csv`, never here."* The same server, the same table, against the refusal above.
   `locus_to_gene.csv` and `expression_effects.csv`: refused too (no local producer; the interval is not recorded).
2. Following the advice: `r67_rewrite` adds a `source` column to `clin_sig_concordance.csv`, `manual` on the A/G
   row. `validate_module` (strict): `valid: false`, *"clin_sig_concordance.csv line 2 [source]: Extra inputs are not
   permitted"* (lines 2 and 3).
3. Survival, `r67_enrich` (no column added, since none can be): in `clin_sig_authority_calls.csv` a row
   `rs1800562,A/A,manual,recorded,likely_pathogenic` (`authority` documents `clinvar|pubmind|manual`); in
   `clin_sig_concordance.csv` the A/G row's `opposed` false → true; control, `resolution.csv` `rs1199530060`
   `source` reversed → manual. Online `enrich_module`: `success: true`, `clin_sig_compared: 13`.
   After: the `manual` authority row is gone, `opposed` is false again, every `checked_at` reads
   2026-12-15T17:14:19Z and ClinVar's `dataset` moved clinvar_2026-06-27 → clinvar_2026-11-29 (so the leg did consult
   the authorities). The control kept `source=manual` (its file re-sorted, nothing else moved in that column).
   The same result's `note`: *"An existing sidecar is authoritative and merged, never clobbered."*

## Upstream half (to the liaison)

`ClinSigAuthorityCallRow.authority` offers `manual` on a table its producer replaces whole and never writes `manual`
into: every call site (`clinical.py`, three) takes its authority from `AUTHORITY_ORDER = (clinvar, pubmind)`. A
value an author can only type, erased on the next run.

## Origin

The text came in with d0e73ce (RM15, "the machine-sidecar refusal was over-broad and contradicted our own refresh"):
a fix written against `resolution.csv`, which has since been applied to every sidecar, including the seven refresh refuses.

## Recheck on 0.48.38 (2026-12-15 17:45-18:16Z, host MCP, installed copy)

F253 holds as fixed: `describe_machine_table` on both pair tables answers *"rewritten whole rather than merged … the
table has no `source` column to mark one with … Your judgement about a contested subject goes in `overrides.csv`"*;
`resolution.csv` keeps the merge text. Only the pair lacks a `source` column among the installed compiler's
`DERIVED_TABLE_MODELS`, so the merge text is not served where it is false. Residual F255: `create-module`'s re-run row
still says *"every sidecar merges rather than clobbers"*.

## Recheck on 0.48.39 (2026-12-15 19:31-19:34Z, host MCP, installed copy)

F255 holds: `create-module`'s re-run row names the pair as rewritten whole. **F263**: `module-refresh/GUIDE.md`, which
that row links to, still opens with *"Every derived sidecar is merge-not-clobber"* and names neither table. Read, not
re-run: the rewrite itself is the measurement above, on 0.48.37.
