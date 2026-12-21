# `write_provenance_quote` on a real paper: what it refuses, what it logs, and the note that contradicts it

RM149's probe (F45's fix, released in 0.48.45), 2026-12-21 00:04-00:06Z by the tester, host MCP, installed copy.

The module is a copy of this repository's own `assets/fto_bmi` at `data/interim/r82_quote` (not copied here: the
module is already in the tree). Its one `studies.csv` row cites PMID 26287746 for rs1421085 — Claussnitzer et al.
2015, *FTO Obesity Variant Circuitry and Adipocyte Browning in Humans*, NEJM — and the file carries **no**
`provenance_quote` and no `curator` column at all, which is the F45 starting state: the only way to fill that cell
used to be a hand edit with a typed log line.

## The four calls

| Call | Answer |
|---|---|
| a paraphrase one word off the paper's own sentence | refused, `verbatim: false`, nothing written: *"a paraphrase is not a provenance quote"* |
| the article's title, which **is** verbatim in the fulltext | refused, `verbatim: true`, `title` read from PubMed: *"A title is in its own fulltext, so `quotes_found` would pass it while it witnesses nothing about the row"* |
| the located sentence under a key the module does not carry (rs9930506) | refused with `text_source: null` — the row match is tested before the fetch, so a wrong key costs no request |
| the located sentence, verbatim | written: `rows_written: 1`, both columns created, `capture` outside the spec directory, one line in `logs/authoring.log` |

`quote=null` then cleared the cell offline, returned the cleared text in `previous_quotes`, and kept `curator`, as
the description says.

## The log line, which publishes with every compile

```
2026-12-21T00:04:28Z quote rs1421085 pmid=26287746 provenance_quote sha256=6fb2417be913 (244 chars, verbatim in pmc_bioc) rows=1 (RM149 probe: the paper's own sentence for this row's causal-variant claim) by=Claude Opus 5 (tester seat)
```

No path, no paste, no transcript fragment: the hash and the length stand for the passage. The pre-write copy went
to the cache (`~/.cache/just-module-creator/sidecar-captures/...`), never into the spec directory.

## F290: the carried note says the check was abstract-only when it was not

Every answer for this PMID carries, from upstream's citation lookup, *"not open access: a quote can only be checked
against the abstract, where a miss is not a verdict"* — beside our own `text_source: "pmc_bioc"` and
`verbatim: true`. Europe PMC has no fulltext for this paper and marks it not open access; our fetch then falls to
PMC's BioC copy and checks the passage against the whole article. The note is upstream's sentence
(`just_dna_enricher/lookup.py`, emitted when `open_access is False` and an abstract exists) and true where it is
written; carried into this answer it describes a weaker check than the one that ran.
