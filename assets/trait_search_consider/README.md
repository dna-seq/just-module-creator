# search_trait_terms: "the record names none" for an obsolete term whose record names a term to consider (F249)

Probe of 2026-12-15 03:36-03:37Z, tester, plugin 0.48.36 (enricher 0.11.0), host MCP, OLS4 live, unattended.
Written 2026-12-15T03:37Z.

## Call

`search_trait_terms(query="diabetes", ontologies=["mondo","hp"], limit=30)`: 21 obsolete hits, 10 of them with
`replaced_by: null, replacement_checked: "obsolete"`.

`TraitTerm.replaced_by`'s description: *"For an obsolete term, the successor its record names. Null with
`replacement_checked: obsolete` means the record names none"*.

## What the records name

Each null row's OLS4 record, read once with `curl` on `/api/ontologies/mondo/terms?obo_id=…` at 03:37Z
(`term_replaced_by` and `annotation.consider`):

| Obsolete hit | `term_replaced_by` | `consider` | That term, by `lookup_identifier(trait)` |
|---|---|---|---|
| MONDO_0001445 "obsolete neurogenic bladder" | — | HP_0000011 | current, "Neurogenic bladder" |
| MONDO_0023045 "obsolete ectodermal dysplasia arthrogryposis diabetes mellitus" | — | MONDO_0019287 | current, "ectodermal dysplasia syndrome" |
| MONDO_0006748 "obsolete epilepsia partialis continua" | — | HP_0002133 | (not asked) |
| MONDO_0034028 "obsolete symptomatic form of hemochromatosis type 1" | — | MONDO_0021001 | current, "hemochromatosis type 1" (F243's asset) |
| MONDO_0010582, MONDO_0015885, MONDO_0015887, MONDO_0015888, MONDO_0022650, MONDO_0022971 | — | — | the record really names none |

Four of the ten nulls carry a `consider`; the tool reports all ten the same way. `lookup_identifier(kind="trait",
identifier="MONDO_0034028")` answers `state: obsolete, current: null`, so the confirming call has the same gap.

## Why it matters

The author holding `MONDO_0001445` (an old module's `trait_efo_id`, say) is told the record names no successor and is
left to search again by name, while the record points at `HP_0000011`, a current term in a default ontology with the
same label. A `consider` is weaker than `term_replaced_by` (OBO: "a term to consider", possibly several), so reading it
as `replaced_by` would be wrong too: it is a candidate, for the author to pick, exactly what this tool is for.

Where it comes from: `traitsearch.search_terms` takes `replaced_by` from upstream's `TraitStatus`, and
`just_dna_enricher.identifiers` fills that from `term_replaced_by` only.
