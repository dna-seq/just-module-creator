# search_trait_terms: `replacement_checked: "obsolete"` beside a successor the same answer lists as current (F243)

Probe of 2026-12-15 02:58-03:00Z, tester, plugin 0.48.36, host MCP, OLS4 live, unattended. Written 2026-12-15T02:59Z.

## Call

`search_trait_terms(query="hereditary hemochromatosis", limit=5)`, default ontologies (EFO, MONDO, OBA, HP).

| Obsolete hit | `replaced_by` | `replacement_checked` | The successor elsewhere in the same answer | `lookup_identifier(trait)` on the successor |
|---|---|---|---|---|
| EFO_0006513 "obsolete_hereditary hemochromatosis type 1" | MONDO_0021001 | `obsolete` | in `current`, "hemochromatosis type 1" | `state: current` |
| MONDO_0016363 "obsolete rare hereditary hemochromatosis" | MONDO_0006507 | `obsolete` | in `current`, "hereditary hemochromatosis" | (not asked) |
| MONDO_0034028 "obsolete symptomatic form of hemochromatosis type 1" | null | `obsolete` | — | — |

`lookup_identifier(EFO_0006513, trait)`: `state: obsolete, current: MONDO_0021001`.

## The claim and the reading

`TermHit.replacement_checked`'s description: *"Upstream's answer when asked for an obsolete term's successor
(`obsolete`, or `unchecked` when it could not be asked)"*. So the value is the obsolete term's own state, the same on
every row; it says the question was put, and nothing about the successor. Named `replacement_checked` and set beside
`replaced_by`, `"obsolete"` reads as "the replacement was checked and is obsolete": the tester read it that way first,
against `next_step`'s *"An obsolete term's `replaced_by` names its current successor, often the term you want"*.
Nothing in the answer checks that the successor is current; `next_step`'s "current" is the ontology record's word.
A successor that is itself obsolete was not found in this probe, so that half is not claimed.

Edge cases that hold: `limit` 0 and 101 refused ("between 1 and 100"); `ontologies=["ordo","nosuchontologyxyz"]`
refused before searching ("OLS4 holds no ontology named nosuchontologyxyz").
