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

## Recheck at the release, plugin 0.48.30, 2026-12-10, and F200

F197 holds: on the installed 0.48.30 copy (stdio), a first fill of a fresh copy of `assets/htt_cag_repeats` with
`JUST_DNA_PIPELINES_CACHE_DIR` set ran both passes and wrote ClinGen's HTT row and STRchive's `HD_HTT` (2 rows), and
`cli_map.py`, the gene-validity dossier and `CLI.md` name `refresh_sidecar` for the first fill. ClinGen's export
disconnected once more on the first try (a refusal, nothing written); the next copy filled.

**F200.** The same first fill run with the cache variable unset in the server's environment (this machine guards the
default `~/.cache/just-dna-pipelines` with a file, so STRchive's lane cannot be opened) answered `success: true`,
`passes_run: [enrich_gene_validity]`, `rows_after: 1`, and `passes_not_asked: ["enrich_strchive_validity: [Errno 20]
Not a directory: ..."]`. Its `next_step` is the fresh-start sentence: *"There was no sidecar to capture, so this was a
plain derivation and nothing was at risk. Commit the file"*. The warnings say only that 1 row was added. The written
table lacks `HD_HTT`. `refresh_half_fill_0.48.30.json` is that answer.

**F200 rechecked on main 4828816 (unreleased), 2026-12-10 ~22:30Z, stdio, `JUST_DNA_PIPELINES_CACHE_DIR` pointing
at a regular file** (this also confirms that recipe): `passes_not_asked` names STRchive's ENOTDIR, `rows_after: 1`,
and `next_step` now says the pass did not run, that the file is *"part of the table, not all of it"*, and to run the
refresh again once that source answers. The field's description says a local copy that could not be opened counts
too. Holds; recheck at the release that carries it.

**Release 0.48.31, installed copy, F200 holds (2026-12-12 ~04:24Z).** ClinGen's export refused every try from
2026-12-11 ~00:20Z to ~03:45Z (disconnects; `curl` on the export cut off too) and answered again by 2026-12-12. With
the cache variable at a regular file: `passes_not_asked` names STRchive's ENOTDIR, `rows_after: 1`, and `next_step`
says the file is *"part of the table, not all of it"* and to run the refresh again.
