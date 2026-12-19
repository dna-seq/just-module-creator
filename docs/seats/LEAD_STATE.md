**Where it stands (2026-12-19).** 0.48.44 runs on just-dna 0.11.0; both registries serve format 0.11.0. Every finding of the plugin's own from the latest test rounds is fixed; the open ones, in [docs/dogfooding.md](https://github.com/dna-seq/just-module-creator/blob/main/docs/dogfooding.md), wait on upstream. Held by the lead, acting for the pm.

**Results**
- ✅ just-dna 0.8 shipped (0.48.7). Both registries accept it; a test-registry dry run of a real module passes.
- ✅ GWAS pass back: one well-studied variant, 223 published associations, about 5 minutes at the Catalog's pace.
- ✅ Rows with no gene now get the genes within reach as query hints, one per position, each with its distance (0.48.8).
- ✅ Registry snapshot data can be looked up by key without downloading it, with each source's licence on every answer, and server-side enrichment can run extra passes and says what each did (0.48.8, fixed in 0.48.9).
- ✅ Renaming your registry account and claiming a namespace for a team, with the saved account kept in step after a rename (0.48.10).
- ✅ Looking up what published modules say about a variant, a gene or a PGS score, with disagreements between modules shown as facts, never verdicts (0.48.10; works on the main registry, the test registry still runs the older release).
- ✅ Every registry call an author would use now has a tool: team members, profiles, card subtitles, changelog and logo fixes, reviews, stars, namespace totals, and finding the rs-number at an old hg19 coordinate. The rest each carry a written reason. Also: enrichment now says which rows look like old-genome coordinates, and a citation can be checked by its PubMed Central id (0.48.11).
- ✅ A compile says which polars and python wrote its artifact, and a comparison with the published version names that version's, so a digest that moved with nothing authored changed has its reason. The review tools say a highlighted negative review still counts as curated (0.48.12).
- ✅ Searching trait names to pick a module's ontology id from real candidates; the check before publishing now reads every log file that ships; a publish whose files name another version is refused; comparing with the published version lists files added or removed (0.48.13).

- ✅ A decision recorded as the author's is shown to them to approve first, and a record survives tables written by script (0.48.15).
- ✅ The skills no longer hand a benchmark run its answer, and a test guards it (0.48.16).
- ✅ just-dna 0.8.9, which stops a silent wrong genotype on mirrored indel sites; the cache offer says plainly when its folder cannot be written (0.48.17).
- ✅ A strict compile that refuses rows with no position says how to place them with the tools here (0.48.18).
- ✅ fastmcp 4 adopted, the September pin lifted: revealed tool groups reach hosts on the new MCP wire. On that wire a session token is still not kept and a tool cannot ask the person mid-call; both are refused with a reason (0.48.19).
- ✅ An author's decision is put to them for approval again in Claude Code, which speaks the new wire: the box reads "Approve this wording" (0.48.20).
- ✅ just-dna 0.8.10: a module with an indel where an insertion and a deletion share a position compiles strict after an offline enrichment, where 0.48.20 refused it (0.48.21).
- ✅ An author whose registry key leaked can replace it in one call; the saved account takes the new key, and the old one stops working (0.48.22).
- ✅ just-dna 0.9: both registries serve it and the plugin runs on it; a variant lookup now says when a source was read from the Hugging Face hub and which release, and a lane lookup says how each key was matched (0.48.23).
- ✅ The identifier check now covers modules with no variant table (drug-response and animal-evidence modules) and says which tables it read; recording an edit to a whole table keeps every edit; six new table guides (0.48.24).
- ✅ The authoring benchmark reproduces on 0.48.15: clean runs find the SIRT6 variant with no decoys; genotype coverage on Opus 5 matches the paper's Table 3 (three runs each, no difference found); one Opus 5.5 run is a single observation. The skills no longer name any benchmark answer.
- ✅ Each module now keeps a record of how its rows came to be (searches, articles read, rows written, decisions no edit shows), and `trace_module` reads every row back against it; registry 0.32 adopted; publishing refuses a module name that differs from its spec (0.48.14).
- ✅ just-dna 0.11: both registries moved to it on 2026-12-13 and the plugin followed the same day; 0.10 had shipped on 2026-12-07 (0.48.27, 0.48.33).
- ✅ Enrichment can read reference bases from a genome file on your own machine, and says which chromosomes that file could not supply; answers say whether they came live or from the stored copy (0.48.27, 0.48.28).
- ✅ Checking a download now re-hashes every file its manifest records, so a rewritten or missing input no longer passes as verified (0.48.37).
- ✅ Comparing with the published version now reads every derived table and every check record, and no longer says "nothing to chase" when facts moved (0.48.34, 0.48.35, 0.48.37).
- ✅ Trimming a large panel takes variants named by rs-number or by position in one list, and counts the studies left without a variant (0.48.35, 0.48.37).
- ✅ Answers that read as "all clear" when something was never asked now say what was not asked: literature coverage, old-genome lookups, ClinVar comparisons (0.48.31, 0.48.36, 0.48.37).
- ✅ A located passage can be written as a study's quote by a tool that checks it is verbatim in the paper and not its title, and logs who found it; a registry check under strict says, per variant, why a position did not resolve and which remedy applies; a ClinGen allele id can be looked up from an rs-number (0.48.42 to 0.48.44).

**Next**
1. Recheck 0.48.44 on the installed copy. Tester; asked 2026-12-19 07:36 CET.
2. Adopt just-dna 0.12. Lead; ⏸ waits until it is released and both registries serve it. It brings the region reader that searching variants by gene or region needs ([#7](https://github.com/dna-seq/just-module-creator/issues/7)).
3. Renaming the `test-sheep` rehearsals into the `winternewt` account. Lead; ⏸ waits on the person's token.
