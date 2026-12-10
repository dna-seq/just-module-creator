# `gene_validity.csv` filled the first time by `refresh_sidecar`

A tester probe of 2026-12-10, plugin 0.48.29 (just-dna 0.10.0), host MCP, on a copy of `assets/htt_cag_repeats`
(HTT CAG repeat bands, no `gene_validity.csv`). The two CSVs here are what the run wrote; they are derived, kept as
evidence of what a first fill produces.

## What it broke on (F197)

Three of our documents say no tool produces this table:

- `cli_map.py`: *"no tool fills gene_validity.csv the first time; refresh_sidecar re-derives one that exists"*
  (and the same for `strchive-validity`);
- `skills/module-tables/references/gene_validity.md`, gotcha 1: *"There is no route to this table from the
  authoring plugin. It is CLI-only ... must shell out to `just-dna-enricher gene-validity <dir>`. Do that"*;
- `skills/module-101/references/CLI.md`: the row "fact tables from ClinGen / ClinVar / STRchive" shows `—` in the
  MCP column.

`refresh_sidecar(spec_dir=<copy>, sidecar="gene_validity.csv")` with no file on disk answered `success: true`,
`passes_run: [enrich_gene_validity, enrich_strchive_validity]`, `rows_after: 2`, and `next_step`: *"There was no
sidecar to capture, so this was a plain derivation and nothing was at risk."* It wrote ClinGen's HTT row
(`definitive`, General Gene Curation Expert Panel) and STRchive's `HD_HTT` (`strchive_v2.29.1`), and two licence
rows (ClinGen CC0-1.0, STRchive MIT). It wrote nothing to `logs/` and left `provenance.json` unchanged (`diff`
against the source asset). An agent following the guide shells out for what the server does itself.

## What held

Two later refreshes met ClinGen's export disconnecting (*"Server disconnected without sending a response"*). Each
captured and verified the file, classified nothing, and restored it (`restored: true`), as the tool promises for
a partial re-derivation: `cmp` of the file against the capture taken before the first failure is equal, and no
`pending.*` was left in the capture folder. That ClinGen was down is the refusal's own explanation; both failures
followed the successful fill by minutes. The 0.48.27 claim that a refresh keeps STRchive's rows from reading as
withdrawn is still unrun: it needs ClinGen to answer.

**Reproduce:** copy `assets/htt_cag_repeats`, run the call above.
