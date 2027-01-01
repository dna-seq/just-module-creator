# Symptom → cause → action

| Section | Covers | The skill that owns the fix |
|---|---|---|
| [Authoring and loading](#authoring-and-loading) | placeholders, defaulted columns, ragged rows, vocabularies, the sign warning, an unfiltered star-allele draft | [`module-curate`](../../module-curate/GUIDE.md), [`module-draft`](../../module-draft/GUIDE.md) |
| [Resolution and enrichment](#resolution-and-enrichment) | ref mismatch and the off-by-one, hosting verdicts, expansion, the PAR, a sidecar that did not change, a leftover staging directory | [`module-enrich`](../../module-enrich/GUIDE.md), [`module-refresh`](../../module-refresh/GUIDE.md) |
| [Validation and compile](#validation-and-compile) | validate-then-compile disagreements, VRS ids, bins, ploidy, the licence gate, the closure warning, the overlay's file-level rules, the one strict refusal | [`module-compile`](../../module-compile/GUIDE.md), [`module-close`](../../module-close/GUIDE.md) |
| [Checks](#checks) | ACMG SF, the `clin_sig` cross-check and its two skip reasons, ClinVar citation ids, a re-draft's superseded rows | [`module-check`](../../module-check/GUIDE.md), [`module-refresh`](../../module-refresh/GUIDE.md) |
| [This server](#this-server-not-the-toolchain) | the workspace boundary, the offline ceiling, a missing token, a contract or target mismatch, a tool that is switched off | none — the repair is configuration, not data |

Real message text, matched on the distinctive phrase. Most of these cost someone a day.

**Work out which layer spoke before you search.** The first four sections are the toolchain —
compiler, enricher, registry — reporting on your module, and the fix is in the data or in a decision.
The last is **this plugin** reporting on its own configuration, where no edit to the module will
change anything. A message naming a row, a column or an `RMn` is the toolchain; one naming an
environment variable, a token or a `target` is this server.

Messages are quoted as the CLIs print them. The MCP tools surface the same text: compiler findings
arrive in `validate_module`/`compile_module`'s `errors` and `warnings`, row-level findings in
`lint_rows`'s `findings` (with the `level` that decides whether it blocks), and enrichment findings
in `enrich_module`'s `ref_mismatches`, `clin_sig_conflicts` and `stale_rsids`. `validate_module` and
`compile_module` also return `warnings_summary`, the warnings counted by upstream's code; an entry
whose title starts with a code in backticks is the one for that code, so look a key up by name.

An `RMn` in a message is a tracked upstream roadmap item: known and deliberate. Leave the data honest
rather than working around it.

## Authoring and loading

**`unreplaced template placeholder '<<REPLACE>>' in VariantRow row: genotype`**
`lint_rows` says it per cell: *"`genotype` is still a template stub — replace it"*.
A scaffolded stub or a drafted partial row still needs a human. This blocks **every** loader, including
`enrich` — deliberately, since forward resolution is allele-aware and a placeholder genotype would skip
that filter. Do not try to enrich first: the draft report already printed the allele pair for the
stubbed rows (`genotype for rs…: ClinVar publishes C>T — an allele pair from {C, T}`; past fifty, one
example per reason with a count), and each row's own `ref` and `alts` name its pair. Curate from that.

**…`in VariantRow row: genotype, state`** — the same message naming **two** columns
The row is an `uncertain_significance` (or otherwise undecided) ClinVar record, so `state` is stubbed as
well. That is not an omission: no vocabulary member means "undecided", and every candidate asserts
something the submitters did not — `neutral` says the variant is benign, `risk` says a direction. The
draft report explains it once per clinical call and names the affected rows. Decide it per row alongside
the genotype; `risk` for a variant you have reason to treat as actionable, `neutral` for one you have
reason to discount, and if you can justify neither, the honest move is to drop the row rather than pick
a `state` to make the compile pass.

**`Input should be a valid boolean, unable to interpret input` on a column you wrote correctly**
An unquoted comma inside a free-text cell — `conclusion` and `phenotype` invite one — split the row and
shifted every later column left by one, so the error names the wrong column. The ragged row is reported
**first**, ahead of the error it causes, so read the findings in order
rather than jumping to the last one: from `lint_rows` it reads *"8 field(s) where the header declares
7"*. Quote every free-text cell.

**`existing <table>.csv does not validate, so a draft cannot be keyed against it: … more values than header columns`**
A drafter refused to add rows because a row already in that file has more cells than the header, most often
an unquoted comma in `conclusion` or `phenotype`. Nothing was written, on a dry run or a real one. The message
names the line and the cells left over (`surplus`): quote the free-text cell on that line, `lint_rows` the
table, then run the draft again. Before 0.15.3 (RM734) a draft that filled in partial rows dropped the extra
cell without a word, so in a table drafted into earlier, look for a `conclusion` cut off at a comma.

**A load error, and no `derived_row_orphan` / `study_variant_orphan` beside it**
Expected since 0.12 (RM564): while any row of a table those two findings read failed to load, `validate`
withholds them, because every sidecar row would read as an orphan of the rows that did not load. Fix
the load error first; the orphan findings come back on the next validate if any are real.

**`derived_row_orphan`: `<table>.csv describes N coordinate(s) no variant in this module sits at`**
Also worded *"records N subject(s) no variant in this module carries"* or *"carries statistics for N
identity(ies)"*. A warning, under strict too: a derived table (frequencies, clinical assertions and their
concordance, GWAS, Open Targets) holds facts about variants the module does not have, usually because rows
were removed after the pass ran. Since 0.15.2 (RM758) a module that names no variant at all, a `pgs.csv` alone
for one, draws it too, where it was silent. **What to do:** if the variants were removed on purpose, re-derive
the table with `refresh_sidecar`, which captures the old one first; if not, the missing rows are the defect.

**A finding whose `row` and `line` disagree about the same CSV**
Both are correct and they count differently: `row` is a 0-based index into the *data* rows, `line` is the
1-based file line an editor shows, header included. So data row 1 is line 3. Jump to `line`; quote `row`
when talking about the row itself. `line` is null when upstream could not locate one — it is never
derived from `row`.

**`Input should be a valid string [input_value=None]` on a column you were not told to fill**
A *defaulted* column left empty. An empty cell arrives as `None` and overrides the default. Run
`just-dna-compiler requirements <kind>` — its "never leave empty (defaults)" line names them. A list of
required fields alone is not enough; requiredness has three shapes.

**`ref/alts require chrom and start to also be provided`**
Identity is filled whole or not at all. Either give the complete coordinate or use the rsID alone. A
lone `alts` on a position-only row would make the key a VRS allele id instead of `chrom:start:ref`,
silently changing which variant the row is.

**`direction must be one of ['neutral', 'protective', 'risk', 'unknown'], got: 'increase'`**
`direction` is not a magnitude — it is the same axis as `state`. Every closed vocabulary is printed by
`just-dna-compiler describe <kind>`; do not write one from intuition.

**`state='risk' but weight=1.0 > 0`** — a **warning**, so it still compiles
The sign convention is inverted from the one you probably assumed. `weight` contributes to a
wellness-style score rather than to a hazard, so `risk` wants a **negative** weight and `protective` a
positive one. The same warning exists for `direction`. Nothing refuses on it, so a green compile is not
evidence you got it right.

**`trait_efo_id tokens must be ontology CURIEs`** on a value that is not a trait
Almost always a column shift in a hand-edited CSV. Re-write it with a CSV writer rather than by
splitting on commas — several `conclusion` values contain commas.

**`must be a non-empty haplotype name without whitespace`**
A haplotype name is an identity, not a grammar — `*4`, `e4`, `ε4` are all fine. This fires on an empty
cell or one with a space. Note CPIC's `x≥3` copy-number notation is *not* accepted by the star-allele
pattern the CPIC provider checks, so those rows are skipped and counted (RM5's notation gap).

**`draft --gene CYP2D6` produced thousands of diplotype rows**
Expected without a filter, and the fix is `--allele`: name the star alleles your consumer's caller can
emit and every table is drafted to that set (the gene's CPIC reference allele, the one stating every
site, is kept automatically: `*38` for CYP2C19, not `*1`). Six alleles turn CYP2D6's
16,290 diplotypes into 21. One `--gene` at a time, because `*2` means a different allele in each gene.

**`CYP2C19: N open position(s) withheld — haplotypes.csv already defines the haplotype at that position`**
Since 0.14 the CPIC drafter writes the positions CPIC gives as a set of bases (`R` is A or G) into
`haplotype_open_positions.csv`; the old "defining allele(s) skipped — CPIC records an IUPAC ambiguity
code" warning is gone. This one names the open rows it kept out because your `haplotypes.csv` already
states one base there, and a position cannot be both. Keeping the defining row is a complete answer.
To take CPIC's statement instead, delete every defining row at that position (one per base, where the
module stated either) and re-draft, then publish only once the module's consumers read the new table:
gotcha 5 of [the haplotypes dossier](../../module-tables/references/haplotypes.md) says why (RM694).
A defining position neither table received (a notation the run could not spell) is still listed in
`draft_from_cpic`'s `dropped_positions`, with CPIC's value.

**`CYP2C9, phenytoin: 12 row(s) give advice that names an allele of HLA-B, a gene the row does not carry`**
From `lint_rows` and `validate_module`, about `diplotypes.csv`; a warning of this plugin's, so a strict
compile passes over it. Guidance for two genes together sits on a row keyed on one, and a reader gets it
whatever their other gene says. The known cause is a CPIC draft from before enricher 0.15.1 (upstream RM754):
phenytoin and fosphenytoin came out as "No adjustments needed" (strong) for CYP2C9 alone, without CPIC's
"do not use" for HLA-B\*15:02 carriers. **Delete the rows; a re-draft alone leaves every one in place**,
because a draft only appends. `prune_rows(table="diplotypes.csv", key_column="drug", keep=[…])` with every
other drug the table holds **and `""`**, which keeps the phenotype rows that name no drug; read `dropped` in
a dry run first. A re-draft of the drug then adds no row, which is right: no table holds advice for the
pair, so say in the module's README that it does not cover the drug. If the text only mentions the other
gene in passing, keep the row. The warning reads the conclusion's wording, so a row that never names the
other gene passes it unseen.

**`CYP2C9: nothing drafted for 'phenytoin' — CPIC keys every recommendation for it that names CYP2C9 on more than one gene`**, or **`14 cell(s) withheld for conflicting CPIC advice: …`**
From `draft_from_cpic` with `drugs`; no recommendation was written for those cells, and that is the correct
outcome. The first names the partner gene. The second is the same drug read from a CPIC snapshot built
before enricher 0.15.1, which holds two contradicting recommendations for one phenotype and does not say
which gene separates them: `provision_caches` brings the rebuilt snapshot, and a live draft names the gene.
Rows an earlier draft wrote are still in the table (the entry above).

**`no matching activity score`**
From `draft_from_cpic`: CPIC publishes this drug's advice per activity score, and none of its rows has this
diplotype's, so its recommendation is left out rather than borrowed from a neighbouring score. Read CPIC's
table for that score before authoring one by hand.

**`cannot read the module's genome_build: module_spec.yaml []: … unreplaced template placeholder '<<REPLACE>>' in module_spec.yaml: module.description, module.report_title, module.title … or pass genome_build= explicitly`**
Raised by a drafter (`draft_from_cpic`, `draft_from_clinvar`, `draft_from_clinpgx`) before it touches
a source: the build is read through the full spec loader, so a placeholder in a field the draft never
uses still stops it. The remedy it names is a CLI flag no tool here takes, and the tool appends that.
Replace the three title fields in `module_spec.yaml` and re-run. Upstream `S103`, ours `F100`.

**`existing haplotypes.csv does not validate, so a draft cannot be keyed against it: haplotypes.csv line 2 []: … unreplaced template placeholder '<<REPLACE>>' in HaplotypeRow row`**
The scaffold's stub row. A drafter keys new rows against the existing file and refuses one that does
not validate; a stub is `<<REPLACE>>` in every required cell. Delete the row and keep the header, or
scaffold that kind with `rows=0` (header only), or leave the kind out — the drafter creates the file.
The same message **without** `<<REPLACE>>` is an authored row that fails on type, and is yours.

## Resolution and enrichment

**`symbolic_deletion_spellable`: `N symbolic deletion(s) the reference spells at the stated anchor. Check POS and use the spelled alleles`** (0.13)
From the enricher during `enrich_module`, about a `<DEL:n>` allele of known length: the reference has the
bases there, so the deletion can be written out as ordinary alleles, and a spelled allele gets a VRS id
where a symbolic one never does. The examples give each anchor with its spelled form. In compiler 0.13.0
the warning is only logged (the server's stderr), not carried in the answer: filed upstream. **What to
do:** check that the record's `start` is the base before the deletion (VCF's anchor) before taking the
spelling; a wrong anchor spells the wrong bases. Writing the spelled alleles is a logged edit of the row.

**`<rsid>: not in the injected Ensembl snapshot`** / **`<rsid>: not in the injected ClinVar snapshot`**
The local snapshot does not contain it — **not** a claim that the source does not. Online, the live
link runs next. Offline, that is the end of the road and the row stays unresolved. Knowing a cache is
incomplete is what tells you whether to warm it, which is why the line stays on the record even when
the lookup then succeeds.

**The `, position remains unset` clause is its own finding, not a trailing note on these strings**
(upstream RM125, our `S61`). It said something the cache link could not know: a leg that
had not run yet may still answer, so at that moment whether the position stays unset is *unknown*
rather than false. `lookup_variant` — the one caller that sees both halves — states
**`<rsid>: position remains unset`** once at the end, and only when nothing placed the variant. If you
grep for the old composite phrase, grep for these three instead.

**An rsID `lookup_variant` finds instantly is in `unresolved`, with no `resolution.csv` row**
`enrich_module`'s `allele_mismatches` names it: the source HAS the variant, and every locus it offered
was one the authored genotype cannot sit on. Chasing whether the rsID exists is a dead end. The usual
cause is a **strand difference**: a paper annotated on GRCh37/hg19 often prints the reverse complement
of what GRCh38 records, so `G/A` in the supplementary is `C/T` in the resolver's allele set, and the
line ends `(fits the other strand)`. Resolution is allele-aware, which is why this is caught at all,
and it is one of the highest-value catches in the pass: a module that silently kept the wrong-strand
alleles compiles green and then matches no VCF.

**What to do:** if the line says it fits the other strand, reverse-complement the authored genotypes
and re-enrich, and log it with `record_override`, because the alleles are an authored cell. If not,
the row was written from a different variant and the rsID is the thing to re-check. A `not_found` row
means something else: a source was asked and holds no record of the rsID. (A `resolution.csv` written
by an older enricher may still carry `not_found` rows for the mismatch case; `refresh_sidecar` on
`resolution.csv` re-derives them.)

**`cannot host the authored genotype … The event sizes differ`**
A real contradiction, and a decidable one: re-anchoring an indel never changes how many bases it adds or
removes, so this is a different variant sharing the rsID rather than another spelling of yours. One rsID
legitimately covers several records at a locus (`rs281864532` is `G>GT`, `GT>G` *and* `GTT>G`), so check
which record your genotype was written from. Two spellings of *one* indel reconcile automatically —
ClinVar's `X:634689 CAG>C` and Ensembl's `X:634690 AGAG>AG` are the same 2 bp deletion and both resolve.

**`could not be decided here … the same size but different content`**
Not a contradiction and not your mistake: the two spellings describe an event of the same size in
different bases, which is either one indel re-anchored inside a repeat or two different variants, and
telling those apart needs the reference sequence. **The locus is kept** — nothing is dropped and
`--strict` still compiles. Run the enricher (it has sequence access) if you want the ambiguity
resolved; do not edit an allele to silence it.

**`maps to N loci in the resolution table; expanded to N rows`** (`rsid_expanded_to_multiple_loci`)
Normal for a **paralogous** rsID — one id, several genuinely distinct places. Expected, not an error; do
not delete rows to suppress it. To count *findings* rather than rows, count distinct `rsid` in
`weights.parquet` — the expanded rows keep it.

**`rsN is pseudoautosomal: it maps to 2 loci (X:… and Y:…) that are 1 place(s)`**
A different message for a different situation, and the wording is the point: PAR1/PAR2 are shared
between X and Y, so this is **one place spelled twice**, not two places. You only see it if the table
carries both contigs — `enrich` records the X spelling alone by default, since ClinVar holds no PAR
variant on Y and gnomAD excludes the Y PAR from its callset, so the Y row could match nothing in a
standard (analysis-set-masked) GRCh38 pipeline. Both spellings are there only because someone asked
(`enrich_module(keep_par_twin=true)`, the CLI's `--keep-par-twin`); keep them deliberately if your
reference is unmasked. Not an error either way.

**`par_twins_dropped: ["rsN Y:…"]`** (from `enrich_module`; the CLI prints *"pseudoautosomal: kept the X
spelling of N locus/loci; left out …"*)
Informational, and reported rather than silent precisely so a table half the size you expected is never a
surprise. The named Y loci are the same places as the X ones kept. `keep_par_twin=true` records both.

**`Y:… is the pseudoautosomal twin of X:…, one place spelled on two contigs … author X:…`** (the strict
compile's reference disagreement, and a line of `enrich_module`'s `different_events`, 0.10)
`lint_rows` meets the same pair earlier, as two rows with one key: *"the two rows differ only as Y:…
and X:…, one pseudoautosomal place spelled on two contigs (GRCh38): keep the X:… row"*.
The row authors the Y spelling of a pseudoautosomal place whose X spelling is what `resolution.csv`
records. Not a different variant and not a wrong coordinate: `resolution.csv` says `authored_event:
different_event` for it by design, because a GRCh38 analysis set calls the region on X only. **What to
do:** author the X coordinate the line names; keep the Y spelling only for an unmasked Y PAR, with
`keep_par_twin=true`.

**`rsN: its row's genotype reads as an insertion and as a deletion at …`** (`rsid_genotype_reads_as_two_events`, 0.10)
The rsID sits at a mirrored site, where one spelling of the genotype is an insertion and the other a
deletion, so the row's one claim is filled on two opposite events. Counted in `warnings_summary` and,
unlike the carried codes, shown to the author on every compile. Under 0.9 the variant whose rsID row
keeps no position was counted as `rsid_no_hosting_locus`; the sentence is the same. **What to do:**
decide from the source which event the row is about, replace the rsID row with a row authoring that
event's coordinate (a logged edit), and run `enrich_module` again.

**`N coordinate-authored row(s) have no rsid in the resolution table, so they stay coordinate-keyed`**
Not an error and usually not worth acting on: a coordinate is a complete identity and an rsID is a label
on top of it, so these rows are fully resolved. Re-run the enricher if you want the labels back-filled.

**`Enrichment is GRCh38-bound; the module declares genome_build='GRCh37'`** (from `enrich`)
Expected, and the only honest answer: resolution and VRS minting have one refget table (**RM15**). No
link runs and **no row is recorded** for anything needing a lookup — not even `not_found`, which would
claim the source was asked. Your authored coordinates are still transcribed, under your own build, and
the module compiles: it keeps build-relative coordinate keys instead of `ga4gh:VA.…` ids. Author
coordinates rather than rsIDs on a non-GRCh38 module, since an rsID is only resolvable against GRCh38.

**`GA4GH VRS allele identity is GRCh38-only (RM15), so N variant(s) are keyed by coordinate instead`**
The companion message at compile time, and it is a statement about the key, not a defect. A coordinate
key is **build-relative** — it will not join against a GRCh38-keyed module — which is true of
coordinates and is said out loud rather than hidden behind an id that looks portable.

**``ref mismatch: N row(s) — coordinate shifted 1 base to the right: `start` is the 1-based VCF position and must not be converted``**
The one to read carefully, because the column it names is not the column you would have guessed. Your
`ref` cells are **right**; your `start` cells are each one too low, which is what subtracting one from a
VCF position produces. `start` is the 1-based VCF POS — the same number Ensembl, dbSNP, ClinVar and
gnomAD show you — and nothing in this pipeline wants an interbase offset. Add one back to every `start`,
delete `resolution.csv`, and re-enrich.

Two things about how this reaches you. It is **not** caught offline: a uniformly shifted module passes
`validate`, passes `compile --strict`, reports `fully_resolved: True`, and mints `ga4gh:VA.…` ids the
compiler then reports as *verified* — a content-addressed id is a correct digest of whatever it is
given, so it certifies the wrong locus perfectly happily. And it is caught here only for the rows where
the neighbouring base differs from your `ref`; roughly one row in four escapes by coincidence, so treat
the count as a floor, not a total. Every id minted for a shifted row names the wrong place and must be
regenerated, not patched.

Then find the source, because the shift arrived with it and will arrive again: UCSC's Table Browser
columns and `pysam`'s `record.start` are 0-based while the same tools' browser display and
`record.pos` are 1-based. [`module-curate`](../../module-curate/GUIDE.md)'s *The mistake nothing offline can catch* has the full list and
the one-call check that catches it on row 1 instead of row 3,000.

**`ref mismatch: N row(s) — single-base ref disagrees at a position nothing else contradicts`**
The residue after the shift check: the base at your coordinate is not the one you wrote, and neither
neighbour explains it — either the `ref` cell really is wrong, or it is a shifted row whose neighbours
happen to carry the same base so the direction could not be established. If the run also reported a
shift group, assume these belong to it and fix them the same way. The minted id is the true allele *at
the position recorded*, which is only reassuring if the position is right.

**`ref mismatch: N row(s) — multi-base ref disagrees, so the allele spans the wrong bases`**
The corrupting case, and the reason `ref` is checked at all. A multi-base `ref` *sets the interval*, so
a wrong one mints a well-formed id for an allele you did not mean, and nothing downstream can notice.
Fix the row.

All three are **reported, never repaired** — the authored value survives so the evidence of the upstream
mistake is not destroyed — and all three need sequence access, so `--offline` reports nothing here. A
check that could not run is not a check that passed. They are grouped by cause rather than listed per
row, so `N` is a count and only the first few keys are named.

**A sidecar did not change after you edited the spec**
An existing `resolution.csv` / `frequencies.csv` / `gene_metrics.csv` is authoritative and merged.
**Delete the file** and re-run, or stale rows persist silently. This is also the only way to ask whether
an injected `resolution.csv` still agrees with the sources: move it aside, enrich, and compare. The
compiler cannot ask for you — it never fetches, so it takes the table you give it.

**`no gnomAD frequency: [ga4gh:VA.…, …]`** (from `frequencies`)
gnomAD has no record for those alleles, which is ordinary — a GWAS-tag SNP absent from the exome/genome
callset, or a locus gnomAD does not cover. They are recorded as `not_found`, and the rest of the pass is
unaffected. The keys are variant keys, so a resolved substitution appears as its VA digest rather than
its rsID; look it up in `resolution.csv`. Distinct from **`not_covered`**, which means the source cannot
cover that locus at all (the Y PAR) — an absence nobody established is not a finding, and neither status
fails `--strict`.

**`sources.csv has no row for … ['gnomad']`**
A real finding: a source contributed facts and the module records no terms for it. Fixed by
**re-running the pass that consulted it** — `enrich`, `frequencies` and `gene-metrics` each write their
own `sources.csv` row, and merging never clobbers a row you wrote by hand. A `resolution.csv` written
before the `authority` column existed simply says nothing here; re-enrich to fill it.

**`EXPRESSION FAILED: existing licensing.csv is invalid`** (enricher 0.7.0, `alphagenome expression`)
**The data table was still written.** The pass commits `expression_effects.csv` and only then records
its licence row, so an invalid `licensing.csv` splits the two: you are left with a full sidecar of
AlphaGenome Atlas rows and **no `alphagenome_atlas` row in `licensing.csv`**. The Atlas output is
non-commercial only, so the module is now carrying non-commercial data with nothing for the compile
gate to read. The word FAILED is about the licence step, not about the query.

**What to do:** check `expression_effects.csv`'s mtime and row count *before* re-running — a re-run
merges rather than clobbers, so the first run's rows fold in silently and you cannot tell afterwards
which run wrote them. Fix `licensing.csv` (on a freshly scaffolded module this is the `<<REPLACE>>`
stub row, which reproduces the failure every time), delete the sidecar if you want a clean derivation,
then re-run. Our `F95`, filed upstream as format-tree `S98`.

**`rsid_placements_disagree`: `two placement sets for this one rsID`**
`resolution.csv` holds rows from an earlier enrich beside a later one's, and they place the rsID
differently: a re-run fills subjects it has no row for and never re-asks the rest. A consumer joining
by position finds the variant at one place and misses it at the other. A warning by default, refused
under `strict`. **What to do:** `refresh_sidecar` on `resolution.csv` (it captures the old table,
re-derives, and restores the capture if the re-derivation comes back partial); with `subjects`
naming the variant keys it re-asks only those, in place. The message's `enrich --rederive` is the
CLI's spelling of the same act.

**`Verification scoped to fresh resolution rows.`** (opening a `verification.json` record's detail)
The enrich that wrote the record ran with `verify_written_only`, so its row checks read only the rows
that run wrote; rows already in `resolution.csv` were not checked again. A record that looked at
fewer rows is not a pass over the rest. `enrich_module` reports it as `checks_scoped_to_written`.
**What to do:** run `enrich_module` without `verify_written_only` before a strict compile you mean to
rely on.

**`vrs_version_differs`: `carry a vrs_id minted under VRS …`**
Some rows' `vrs_id` was minted under another VRS version than the one this module's ids are pinned
to. Actionable, never carried. **What to do:** clear `vrs_id` and `vrs_spec` on those rows and run
`enrich_module`, which mints VRS ids as it resolves.

**`fact_rows_contradict`: `under which two rows state different values`**
A fact sidecar holds two rows for one key that say different things, and a consumer gets whichever
comes first. The enricher writes one row per key, so the second came from a hand edit or a merge.
A warning now; upstream says it is refused from 1.0. **What to do:** delete the wrong row (through a
logged edit), or `refresh_sidecar` on that table.

**`<GENE>: N defining allele(s) in CPIC's notation not spelled — a notation that needs reference bases to spell … withheld rather than guessed`**
From `draft_from_cpic`: an allele whose spelling needs reference bases (an indel's anchor, a repeat's run) and
no read answered (offline, an unreachable sequence service, a contig with no refget accession). With a local
FASTA the line ends naming what the file could not serve (0.11, RM500): a contig it lacks, or one whose digest
is not GRCh38's. **What to do:** re-run online, or pass a `sequence_uri` FASTA that binds that contig.

**A PGx or CIViC draft that says a gene lookup could not be asked** (0.11, RM459): gene lookups on the
`clinpgx`, `cpic`, `drug_labels` and `civic` lanes go through the registry's proxy when every reply says how it
compared the gene, and otherwise to the lane's Hugging Face copy; with Hugging Face off too, the run says it
could not ask, with the reason. Unasked is not absent: provision the lane (`provision_caches`) or allow one of
the two routes, and draft again.

**`Could not reach the sequence service at <uri> (…); this read returns no bases`**
From the enricher's sequence reads (0.9): the seqrepo service named by `sequence_uri`, or the default one,
did not answer. Nothing fails: an indel's VRS id is left unminted and its reference allele is not checked,
so `ref_not_checked` counts it. The build is retried at the next read. **What to do:** re-run when the
service answers, or pass a local GRCh38 FASTA as `sequence_uri`; offline, only a local FASTA is read
(offline outranks any sequence service you name).

**The server exits at start with `Illegal instruction` (SIGILL), or Codex says "connection closed"**
A CPU without AVX2 cannot run polars' default build, which the toolchain loads on every start. Upstream ships
a `compat` extra (`just-dna-compiler[compat]`, polars' `rtcompat` build) for such hosts; this plugin installs the
default build and offers no switch, since the compat build is slower on every other machine. Such a host runs
the toolchain from its own environment with the extra (`uv add 'just-dna-compiler[compat]'` in a project of its
own), not this plugin.

**`The ensembl snapshot could not be read: … Remove <file>, then run \`just-dna-enricher cache pull --only ensembl\``**
(or `clinvar`; `EnsemblReferenceUnavailable` / `ClinVarReferenceUnavailable`, enricher 0.11, RM505.) A file of
the local lane is damaged: DuckDB could not read its pages. `enrich_module` goes on and treats what that read
would have placed as could-not-ask: online the next source is asked, offline those rows stay unwritten and
`strict` refuses them. A plain pull keeps a damaged file of the listed size, so removing it first is the repair,
and it is a host step: this server deletes no lane file. `verify_caches(lanes=["ensembl"])` names every file that
differs from the lane's manifest before you remove anything.

**`N rsID(s) are absent from the snapshot read: … dbSNP may have merged or retired them. Re-derive with the dbSNP history snapshot.`**
Part of `strict`'s unplaced refusal (the compiler's `resolution_step`, 0.11): the Ensembl snapshot an offline
enrich read had no record for these rsIDs, and no `dbsnp_history` lane was read. An id dbSNP merged or
retired is exactly what that lane answers. **What to do:** `provision_caches(lanes=["dbsnp_history"])`, then
`refresh_sidecar(sidecar="resolution.csv")` (a plain `enrich_module` keeps the recorded miss), then compile again.
An online run asks dbSNP live instead.

**`For N rsID(s), dbSNP history was read and supplied no placement: …`**
The same refusal after the lane was read: dbSNP's history does not place these ids either (never assigned, or
retired with no GRCh38 record). Nothing will place them from the rsID. **What to do:** check the rsID against the
paper; author the coordinates from a source you read, or drop the row, through a logged edit (`module-curate`).

**`dbSNP serves the rsID without a placement`** (`rsid_served_without_placement`, 0.12)
From the enricher's rsID currency check (`enrich_module`, `check_identifiers`, `lookup_variant`), never
from the compiler, so it is not in `warnings_summary`. A warning that blocks nothing: the rsID stays
`live`, so it is not counted in `stale_rsids`. eutils returned the id with no GRCh38 position, and the
`dbsnp_history` snapshot does not list it as unsupported, or no snapshot was readable (the sentence then
says *"There is no readable dbsnp_history lane"*). The id may be current but sit on no GRCh38 contig, or
have become unsupported after the snapshot's release. **What to do:** with no lane, install it
(`provision_caches(lanes=["dbsnp_history"])`; the message's `cache pull --only dbsnp_history` is the CLI
spelling) and re-run, since an id the lane lists unsupported then reads as withdrawn. Otherwise the row
has no position from dbSNP: if nothing else places it, the compile reports it unresolved and `strict`
refuses. Authoring a coordinate from the paper, or dropping the row, is the author's decision.

**`eutils reports a live rsID with a placement. dbsnp_history reports: dbSNP classifies as unsupported (<release>)`**
(`rsid_currency_disagrees`, 0.12)
From the enricher's currency check, not the compiler, and not in `warnings_summary`. A warning that
blocks nothing, and a carried code (`CARRIED_WARNING_CODES`): no edit to the module clears it. Live dbSNP
places an id that the installed history snapshot lists as unsupported, so dbSNP changed its answer after
that release. The live answer wins and the rsID is treated as current. **What to do:** nothing to edit.
Run the enrichment online so the live answer is recorded: as the message says, an offline run with no
recorded live answer has only the historical one, and would read the id as withdrawn.

**`unplaced_mirrored_genotype`: `pharm_variants.csv: N unplaced row(s) at mirrored sites`**
A warning, and `strict` still passes (RM673). A ClinPGx carrier row drafted at a site where a deletion
and its mirrored insertion share a spelling (`A/ATCT` at CFTR F508del) stays placed only while
`resolution.csv` records the deletion's `same_event` verdict; an enrich without the witness lanes, or a
witness release that dropped the record, leaves it unplaced. Matched by rsID and genotype, such a row
can report a non-carrier as homozygous for the deletion. Provision the witness lanes
(`provision_caches(lanes=["clinvar", "clinvar_gkm"])`) and re-derive with
`refresh_sidecar(sidecar="resolution")`; a row still unplaced is a curation
decision: identify the event or remove the row (the `pharm_variants` dossier).

**`resolution_off_primary`: `resolution.csv: ignored N locus row(s) off the GRCh38 primary assembly`** (0.15)
A warning (RM707). The sidecar holds placements on alt, patch or decoy contigs (often answers from live REST
before 0.8.1), and the compiler now ignores them, so `weights.parquet` loses those extra rows; a single
surviving placement keeps the authored rsID key. The bytes change `artifact.digest` and leave
`content_signature`, so publish the recompiled module as a new version. Re-derive the sidecar with
`refresh_sidecar(sidecar="resolution")`. An rsID with no primary placement left stays unplaced, and
`strict` refuses it, as it refuses a genotype or study effect allele only an off-primary row carried.

**A strict compile refuses a symbolic deletion's spelling on a module enriched with 0.14.4** (0.15, RM747)
0.14.4's `same_event` verdict on a symbolic ALT (`<DEL:926>`) did not name the allele it judged, so 0.15
cannot read it as agreement and strict refuses the unsettled spelling. Re-derive once with
`refresh_sidecar(sidecar="resolution")`, then compile; a length edit later needs a fresh verdict too.
Spelled-out insertions keep their keys.

**A strict compile refuses a coordinate disagreement after an `alts` edit** (0.16, RM747, RM783)
Since 0.16 a `same_event` verdict records the ALTs that each agreed on their own, spelled ones too, and
every row at that coordinate shares it. A row stating no ALT, or at least one recorded ALT, is covered;
removing the last recorded one leaves the row unjudged, and `strict` refuses it. Re-derive with
`refresh_sidecar(sidecar="resolution")`, reference available, then compile. A fresh verdict may still
disagree: then the edit, or the coordinate, is what to read again.

**A strict compile refuses the second of two `variants.csv` rows at one rsID and coordinate** (0.16, RM747,
RM783, RM808)
The two rows share an rsID whose coordinate the reference spells differently, and the second states an ALT
that is another event. 0.15 could pass it on the first row's verdict, so a module that compiled before is
refused now, and the row was wrong then too. Check that row's ALT against the reference and the paper,
correct the ALT or the coordinate, **then** `refresh_sidecar(sidecar="resolution")` and compile.
Re-deriving alone never clears it. Where the first row's ALT is blank both rows are refused on that one
cause and only the second's message names an ALT: correct that one. A scoring term of the same rsID at
another spelling brings the same refusal.

## Validation and compile

**`haplotype_site_without_ref`: `haplotypes.csv: <gene>: N site(s) with null ref (<reason>) — haplotypes that omit each site lack a reference base in the artifact`** (0.13)
From `validate_module` and `compile_module`, once per gene and reason; it never refuses, `strict` included.
A star-allele table lists only the sites where a haplotype differs from the reference, so every haplotype
that omits a site is read as carrying the reference base there. Here the artifact has no reference base at
that site (the reason says why: several hosting loci, an indel spelled two ways, no placement), so those
haplotypes cannot be matched at it. The line names each site and how many haplotypes omit it. **What to
do:** `audit_module`'s `haplotype_sites_without_ref` lists the choices and what each costs; usually the
site's `resolution.csv` row needs one placement with a `ref`, written through a logged edit.
Since 0.13.1 (RM636) rows the compile refused are left out, and when no fill ran at all the line comes once
per module, without the gene, its reason `no fill ran`, or `resolution.csv was read and holds no rows` for a
header-only table: run `enrich_module` so a fill can run, rather than editing sites one by one.

**`study_effect_units_disagree`: `N site(s) have conflicting study effect units after whitespace normalization`** (0.13)
From `validate_module` and `compile_module`; it never refuses. The studies a site's weights join cite give
its effect in different units (the line quotes each spelling), so `weights.parquet` carries a null
`effect_unit` there. Two spellings of one unit (`per allele` against `per-allele`) are a typo; two units
(`OR` against `beta`) are two kinds of number. **What to do:** read the cited studies; fix a spelling in
`studies.csv`, or leave the unit null at that site, knowing a reader then cannot tell what the number
measures. Which unit a study reports is read off the paper, never chosen to make the warning go.

**`strict compile: N variant(s) have unresolved genomic positions after resolution`**
Rows the compile could not place, refused together under `strict` (a plain compile warns and ships them,
and the registry compiles strict). The message's `ensembl_cache=` is not taken by `compile_module`, which
pins it off ([`module-compile`](../../module-compile/GUIDE.md), "the two traps"). **What to do:** place
the rows with the network on: `enrich_module` if there is no `resolution.csv`,
`refresh_sidecar(sidecar="resolution")` if there is one. An offline pass can leave a row unplaced that a
live source places. A row still unplaced online is a curation decision (its rsID, or the row).
On `registry_check`, a row with an `unresolved:` line already has its cause from the registry's own
sources: fix that row as the line says; a `blocking` line under `errors` names those rows.
`compile_module` returns the same repair in `next_step`.

**`needs catalog_score_terms.csv rows`** (`catalog_terms_missing`)
A `pgs.csv` row binds a `model` to a PGS Catalog score and the module holds no terms for it yet: the
taught order validates before it enriches, so a bound score meets this first. **What to do:**
`enrich_module` online (with `use`, the score's licence position) fetches the terms, then validate
again; the checks on a score's own terms and its pin run only once the rows are there. When every
error carries this phrase, nothing else checked is wrong. The `catalog_score_terms` dossier in
[`module-tables`](../../module-tables/GUIDE.md) says what to do with the fetched table.
**At the registry** (`registry_publish`, `registry_check`, `remote_derive`) the same gap is `invalid_spec`:
the server fetches no Catalog terms (registry 0.39, its D3), so enrich here and upload the table. Measured
locally on `metaprs_cad` with the table removed (`validate`: *"Bound model 'metaprs_cad_catalog'
(PGS002262) needs catalog_score_terms.csv rows. Run the enricher's PGS terms pass."*). The polygon
(registry 0.39.0) answered `registry_check` on the same copy with that sentence in `errors` and
`verdict_unavailable: invalid_spec` (2026-12-22).

**`validate` says `valid` and `compile` then refuses**
**Check the modes first — that is the likely cause.** Several checks are a ladder: a warning under
`--best-effort` (the default for both commands) and an error under `--strict`. A bare `validate` followed
by `compile --strict` is a pre-flight for the *other* compile, so pass the same flag to both:
`validate spec/ --strict`.
With the modes matched it should not happen: `validate` is the compile's own pre-flight, resolution
step included, so the expansion and hosting findings refuse on both paths. If it does happen, that is
a bug worth reporting upstream rather than working around.

**A `pmid` cell holding a PMC id is refused by name**
A PMC id can be one digit from a real — but unrelated — PMID, so the refusal is protecting you from
citing the wrong paper. Look the record up again and write the PMID it actually has.

**`names DOI(s) … and no PubMed ID`**
Refused in both modes: a DOI's digits are not a PubMed id. **What to do:** move the DOI to `doi`.
`lookup_citation(doi=…)` names the work, and any PMID Europe PMC maps the DOI to comes back in
`withheld` with its refusal (`redundancy_bearing`): typed in, the DOI cross-check would compare that
mapping with itself. Take the PMID from a `literature_search` result and confirm its title with
`lookup_citation(pmid=…)`, as for any PMID. If the work has no PubMed record, write `NONE` in `pmid`,
which then requires `doi`.

**`is an HLA gene, so its allele must follow IPD-IMGT/HLA nomenclature`**
Refused in both modes on an `HLA-` gene: the allele needs at least two colon-separated fields
(`*15:01`, `*57:01:01`), because the field count is the resolution the name claims. `*15` and
`*1501` are refused. **What to do:** write the name the source gives at the resolution it gives; if
the source only states one field, the row cannot be authored at that resolution.

**`is set and … is empty`** (a half-stated pair) and **`paired_field_half_stated`**
Some fields only mean something with their partner (`confidence` with `confidence_unit`, `quality_from`
with `min_quality`, …). Most pairs are refused when half-stated. One, `effect_size` without
`effect_measure`, is only a warning (`paired_field_half_stated`), because published modules hold it.
**What to do:** state the partner from the source, or clear the half that has none; never guess a unit.

**`studies.csv: effect_direction disagrees with effect_size in N row(s)`** (`study_effect_direction_disagrees_with_size`, 0.10)
A study row states `effect_direction` (`increase` or `decrease`) and an `effect_size` whose side of
the null says the other. A warning, under `strict` too. **What to do:** read the paper: usually the
direction was written for the other allele, or the measure is on an inverted scale. Correct the half
that is wrong through a logged edit; never flip one to match the other unread.

**`N deleted HLA allele name(s) in <release>`** (`hla_allele_deleted`) and **`N HLA allele name(s)
not assigned in release <release>`** (`hla_allele_not_assigned`), from `enrich_module` (0.10)
The enricher checks `allele_function.csv`'s HLA names, at their stated resolution, against a pinned
IPD-IMGT/HLA release, and records the check `hla_allele_assignment` in `verification.json`. A deleted
name comes with the curators' reason; an unassigned one names the release searched. Warnings, under
`strict` too. Since 0.11 (RM475) it also reads `haplotypes.csv` and both members of a `diplotypes.csv`
row, a name counted once, and the record lists the tables read; with no list on the host it records
itself skipped. The lists come from the per-host `ipd_imgt_hla` lane (`provision_caches`); the curators ask
that it never be mirrored. **What to do:** for a deleted name, write the name the curators' reason
points to, from the source; an unassigned one is a typo or a name newer than the pinned release.

**`N drafted studies.csv row(s) cite a PMID ClinVar links to 10,000 or more variations`**
From `draft_from_clinvar` (0.10, RM494), aggregated by PMID. Such a paper is usually the classification framework a
submitter used (ACMG/AMP 2015 the common case), so the row reads as cited while it witnesses nothing about the
variant. Kept, never dropped: it is your call. Since 0.12 a citation ClinVar marks as an assertion method only is
not drafted at all (RM495; `module-draft`), so this line now meets the ones ClinVar left without that role.
**What to do:** replace the citation with a paper about the variant, or drop the row.

**`<table>: N of M row(s) have no chrom+start and no rsid either, so they name no variant`**
(`positional_rows_unjoinable`, the clause added in 0.10, RM491.) A positional row (heteroplasmy, a repeat, a
measure bin) with neither a coordinate nor an rsID: no VCF record selects it and no pass can place it. **What to
do:** give each row the variant it is about, its `rsid` or `chrom`+`start`.

**`conclusion_names_other_genotype`: `a conclusion that names another genotype at the locus`**
A row's conclusion names a different genotype at its locus and never its own. When two rows point at
each other the conclusions look swapped; otherwise one looks copied. Since 0.11 it reads each register,
`conclusion`, `conclusion_lay` and `conclusion_concise`, and ends `Register: <field>.`, so one slip
copied into two registers is two warnings, and a count of warnings is not a count of rows. `lint_rows`
runs the same check before the compile and says it another way, uncoded: *"`<register>` names genotype
`A/G` (on line 3) at this locus and never this row's `A/A` — check that the text belongs to this
genotype"*, one warning per row per register, so a swapped pair in two registers is four. **What to
do:** read both rows against the source, then exchange or rewrite the text in every register the
warnings name, through a logged edit (`module-voice` owns how it reads). Nothing is changed for you.

**`phenotype_class_unrecognized`: `phenotype_class outside the recommended set`**
The set is open, so the rows stand. **What to do:** check each value is not a second spelling of a
recommended class; keep it if it is a genuinely different class.

**`qual_floor_on_reference_evidence`**
A `requires_callable` row states its `min_quality` floor against `QUAL`, which a reference record
leaves missing. **What to do:** take the floor off; see
[`variants.md`](../../module-tables/references/variants.md), point 8. An older manifest may still list
`quality_floor_inverted`: that code is retired, and its advice (QUAL inverts, prefer `FORMAT/GQ`) was
withdrawn as wrong.

**`log_file_not_shipped`: `does not ship with the module`**
A file under `logs/` will not be published, and the line says why: a hidden path, a symlink, over the
size ceiling, not UTF-8, an extension that does not ship (text ships as `.log`, `.txt`, `.md`, `.json`
or `.jsonl`), a `.json` that is not one JSON document, or a `.jsonl` with a line that is not JSON.
**What to do:** if it is meant to travel, fix what the reason names; otherwise move it out of `logs/`.
Remember everything that does ship there is public.

**`meta_selector_matches_nothing`, `meta_member_drug_disagrees`, `meta_member_allele_ambiguous`**
Findings on `meta.csv` members. *Matches nothing*: almost always a typo; compare the member with what the
table stores (a diplotype pair sorted `haplotype_a <= haplotype_b`, a genotype with its alleles
sorted). *Drug disagrees*: a drug-scoped row reaches findings about another drug; name the drug in the
member or correct the row's `drug`. *Allele ambiguous*: a bare locus on a row stating a direction,
where the locus's rows do not share one `effect_allele`; the compile **withholds the direction** in
`meta.parquet`. Name the genotype in the member, or state one `effect_allele` on every row.

**`haplotype_position_defining_and_open`: `haplotype_open_positions.csv: N position(s) both defining and open for one haplotype`**
An error since 0.14: a `haplotypes.csv` row requires one base where the open-positions table lets several
fit. Keep the row that states what the source says. Before deleting a defining row to keep the open one,
read the `haplotype_open_positions` dossier (`module-tables/references/haplotype_open_positions.md`): a
consumer that does not read the new table then reads the reference base there.

**`meta_count_unreachable`: `meta.csv line N: min_count=K exceeds the M distinct matched variant(s)`**
A counted rule asks for more listed variants than its members match, so it can never hold; a warning,
an error under strict. Lower `min_count` to what the source states, or add the variants the members
miss. The `meta` dossier (`module-tables/references/meta.md`) has the rule columns.

**`meta_rule_set_disagrees`: `meta.csv rule_set '…' disagrees on <column>`**
An error: the rows of one ordered rule set must share their scope (and `otherwise`), because the set is
read as one decision. Make the named column agree across the set's rows, or split them into two sets.

**`meta_phase_needs_one_gene`**, **`meta_phase_impossible_contig`: `meta.csv line N: phase …`**
Errors on a rule stating `phase`: its matches must all sit in one gene, and on a contig where two copies
can be phased (not MT, nor Y outside the pseudoautosomal regions). Narrow the members to one gene, or drop `phase` from
a rule that cannot hold it. The `meta` dossier has the rule columns.

**`missing_species`: `module_spec.yaml: missing species`**, **`missing_genome_build`**
From 0.14 a module states its NCBI taxon (`species`) and its `genome_build`. A warning; the message
names the value to add (9606 and GRCh38 for a human module). A module published before 0.14 already
reads as human and needs no edit. **On an animal build** (`ROS_Cfam_1.0` with no `species:`) it is not
cosmetic: the enricher's gene-symbol passes looked the module up in human sources and wrote human rows.
Add the taxon the message names, re-derive what those passes wrote and re-enrich
([`module-enrich`](../../module-enrich/GUIDE.md)); 0.15 refuses such a module. If the module was
closed, close it again after the edit (`module-close`).

**A refusal naming `species_unstated`: *"states no species, and its genome_build ROS_Cfam_1.0 is an assembly of NCBI taxon 9615 … Add `species: 9615`"***
From 0.15 the refusal behind the warning above. Every human-only pass, `enrich_module` and the
registry's publish, `registry_check`, `remote_derive` and `remote_draft` (a `422`, before anything is
charged) stop on an animal assembly with no `species:` line and ask nothing; `registry_validate`
answers valid but not clear module-level, the reason in `warnings`. The message names the line. Add
it, logged through `record_override`, and run the step again: it is a missing declaration, never a
step to skip. A refusal may add which sidecars a human run left behind; delete those through
`refresh_sidecar` before compiling ([`module-enrich`](../../module-enrich/GUIDE.md)).

**`breed_on_human_module`: `N of M studies.csv rows state a breed on a human module`** (0.15)
A warning in both modes (RM687). `breed` is for a non-human study; the module reads as human by its
`species`, or by its `genome_build` when it states none. If the module is about another animal, state its
`species` and `genome_build`; if it is human, clear `breed` and keep any cohort text in `population`.

**`unknown_genome_build`: `module_spec.yaml: unknown genome_build '…'`**
The build is not in the format's list of assemblies, so the species cannot be checked against it. The
message lists the known spellings and suggests one differing only in case. Correct the spelling; a
real assembly missing from the list is the format's to add, filed by the liaison.

**`species_disagrees_with_build`: `module_spec.yaml: species N disagrees with genome_build '…' (NCBI taxon M)`**
An error: the taxon and the build name two organisms. One of them is a typo; fix the one the
coordinates were not taken from.

**`species_without_genome_build`: `module_spec.yaml: the module states species N and no genome_build`**
An error since 0.14 (RM679): a non-human taxon with no build would be read on the human default, so
validation stops before loading a row. The message lists the species' known assemblies; state the one
the coordinates are on (`module-start` step 0 picks it).

**`contig_not_in_build`: `chrom must be a contig of '<build>', got: '<cell>'`** (or *"… name contig X, which is a top-level sequence of <build> and of no other build"*)
An error in both modes since 0.14 (RM666): each `variants.csv` `chrom` is held to the contigs of the
module's `genome_build` (the check reads the build, not `species`), and this row names one that build
lacks while another build has it. Either the build is wrong (a cat's `B1` on a spec left at GRCh38:
state the right `genome_build` and `species`), or the row is (human `1`-`22` on a cat assembly, `Y` on
several dog, cattle and horse builds). When the message adds *"The contig was filled by
resolution.csv"*, the authored row is fine and the sidecar was derived for another build: re-derive it
with `refresh_sidecar(sidecar="resolution")`.

**`enrich_module` on an animal module places nothing, though Ensembl serves its build**
A `resolution.csv` written before the module stated `species` holds human rows. Since 0.15 (RM699) the
species pass asks Ensembl again for a recorded row whose build is not the module's, no re-derive needed, so
this now means it could not ask: offline, or a decline for this species, leaves the old row and the rsID
unresolved (`strict` refuses the gap). Run `enrich_module` online; if the rsID stays unresolved, Ensembl
placed nothing on this build either ([`module-enrich`](../../module-enrich/GUIDE.md)).

**A tool answers that it did nothing for this species and the step is skipped**
The module states a species the tool's sources do not cover (almost every drafter and pass covers
humans only; this server turns the enricher's `SpeciesMismatch` into that sentence). Nothing was
written. Skip the step, do not retry it; `module-enrich` says what still runs.

**A coordinate past its contig's end, or on a contig only the other assembly names**
An error in **both** modes (RM48). `--strict` is deliberately not the switch, because this is
arithmetic rather than judgement — the position cannot exist on the build the module declares. Two
usual causes: the module is GRCh37 data declared as GRCh38, or the coordinate is an off-by-one that
happened to land past the end. `lookup_old_assembly` (the CLI's `just-dna-enricher hint recover`)
tells you which rs-number GRCh37 dbSNP records at that coordinate, which usually settles it in one call.

**`study_effect_allele_not_at_locus`: `effect_allele … is not among the resolved alleles at this locus`**
A `studies.csv` row states an effect relative to an allele the locus cannot host (RM91); on a row filed
under a proxy the message says `at the proxy`. A warning under `--best-effort`, an **error** under
`--strict`. Usually the effect allele was copied from a paper reporting the other strand, but the
resolving source's allele list can also be incomplete, so check which before editing: a wrong effect
allele inverts the study's finding.

**`--no-resolve switches off resolution entirely, including the injected resolution.csv`**
You passed `--no-resolve` (or `resolve_with_ensembl=False`) with a `resolution.csv` beside the spec. The
flag reads as "do not use Ensembl" and is actually the master switch for resolution of *every* kind, so
the compile succeeds and writes a module whose every row has no `chrom`/`start` — rows no VCF can match.
Drop the flag: consuming an injected table involves no reference and no network either way.

**`allele(s) C are not among the authored alleles at this locus (T/Y) — the genotype is not the problem:
'Y' is an IUPAC ambiguity code`** — a warning under `--best-effort`, an error under `--strict`
The genotype is fine; one cell of `ref`/`alts` is not a nucleotide. Two cases, and the message says which:

* **an IUPAC ambiguity code** (`Y` is C-or-T, `R` is A-or-G, `N` is any base). It records an
  *uncertainty*, so it is never expanded into the alleles it could stand for — expanding would assert
  alleles your source declined to. Write the alleles the locus actually has: if the site really carries
  both, `alts` is `C,T`, and each gets its own `ga4gh:VA.` id.
* **a symbolic or structural allele** (`<DEL>`, a repeat notation). Not a grammar this release holds; the
  variant cannot be expressed as a nucleotide string yet, so leave the row out rather than approximating
  it.

Without this the message blamed the genotype, which sent authors to re-check a correct cell.

**`stored vrs_id ga4gh:VA.… does not match the id recomputed from 11:5225715 G>T`** — an **error in both
modes**, so `--best-effort` will not get you past it
A `ga4gh:VA.…` is content-addressed: for a substitution it is computed from the coordinate and the
alleles alone, with no reference and no network, so the recomputation is deterministic and a
disagreement can only mean the stored id is wrong. Nothing to decide — delete the `vrs_id` cell and let
`vrs mint` write it, or fix whichever of `chrom`/`start`/`ref`/`alts` is wrong. Usual causes are a
hand-built `resolution.csv`, a row copied between variants, or an id kept after the coordinate was
edited.

**`vrs_id ga4gh:VA.… could not be verified — …`** — a warning in both modes
Not the same claim as the one above: nothing was compared, so no verdict was reached. The compiler
cannot recompute an id for an indel, an MNV, an off-assembly contig, or a non-GRCh38 build — justifying
those needs the reference sequence, which this tier never fetches. **Nothing is wrong with your
module**, and `--strict` does not refuse it: the id was minted upstream by the enricher, which does have
sequence access, and it is carried and marked unverified. A multi-allelic row is *not* in that list:
`vrs_id` holds one id per ALT, comma-joined in the same order as `alts`, and each is checked on its own.

**`vrs_id … could not be verified — the row carries no coordinate` / `… against no ALT`** — an error in
both modes
The other half of the same message, and this one *is* about your data. An id is a digest of a place and
an allele, so a row asserting one while recording neither cannot be checked by anything, ever. Re-run
the enricher so the row resolves, or drop the `vrs_id` if the row is meant to stay unresolved.

**`VRS allele identity covers 289/474 allele(s) … Anything keying on the VA sees only the covered
fraction`** — a warning in both modes
Not a defect in the module: it reports how much of your resolution table a `ga4gh:VA.` id actually
names, with the remainder grouped by what each is blocked on. If a line says the ids are *computable
offline*, the mint pass has not run — `just-dna-enricher vrs mint <spec_dir>` fills them. If it says
indel/MNV, re-run that command **without** `--offline`, which is what lets it read the reference
sequence. If it names a build with no refget table, nothing can be done today and the module is fine.
It never refuses, in either mode, because the last two causes are fixable by no edit you could make.
**`0/N` on a CPIC-drafted haplotype table is a fourth cause**: every drafted row carries an rsID
*and* a coordinate, but where the sidecar restates the coordinate under `source=authored` with no
`ref`/`alts`/VRS id, `vrs mint` has nothing to mint from (upstream `S104`). The table keeps those rows
under merge-not-clobber: `enrich_module` names them, and `refresh_sidecar(sidecar="resolution.csv")`
re-derives it. Leave the drafted coordinates in place.

**`p_value '1.2e-14' reads as 1.2e-14, but p_value_num says 1.2e-41`** — a warning under
`--best-effort`, an error under `--strict`
Two encodings of one number disagree, so one is a transcription slip. `p_value` is the free-form record
and `p_value_num` is what a consumer filters on, so the number is usually the one to fix. Compared
relatively at 1%, so a rounding (`5.23e-8` beside `5.2e-8`) is silent — a wrong digit or a wrong power of
ten is not. A string that does not denote one definite value (`<0.001`, `NS`, `5e-8 (adjusted)`) is
skipped in silence and disagrees with nothing.

**`module_spec.yaml is not valid YAML: … line 4, column 10`**
A syntax error in your hand-written spec, with pyyaml's own line and column. The usual causes are an
unclosed `[`/`{`, a tab used for indentation, or an unquoted value containing `:`.
**`module_spec.yaml must be a mapping of top-level keys`** is the neighbour case: the file parses but is
a list or a bare scalar.

**`overlapping bins for key (…)`** — an **error**, so the module cannot compile
Two resolved bins in one group select two phenotypes for one measurement. Check the group key first:
bins are grouped by the kind's key columns **plus** `trait_efo_id`. If two different variants are
colliding in a heteroplasmy table, give each its variant identity (`chrom`/`start`/`ref`/`alts`) — that
is what the key is for.

**`coverage gap … no bin covers (0.099, 0.1)`** on a fraction or percentile
The fix is to **make the bounds touch**: write `0.0–0.1` and `0.1–0.3` rather than `0.0–0.099`. Under
`continuous` tiling two bins may share an endpoint and the higher bin owns it, so a measurement of
exactly `0.1` selects the second row. Author the top bin **closed** (`0.3–1.0`) — the top of that domain
is a real measurement, and `allele_fraction` genuinely ends at `1.0`.

The rule is keyed on **`measure_tiling`**, not on the kind: under `quantised` a shared endpoint is still
an overlap and still an error, because there the bins genuinely both claim that value. The kind only
supplies the *default* — `continuous` for `allele_fraction`/`prs_percentile`, `quantised` for
`repeat_count`/`copy_number`, neither for `activity_score`. Two consequences worth knowing before you
"fix" a gap warning by declaring a tiling: a quantised-default group carrying a **fractional** bound is
read as `continuous` anyway (and the compiler says it did that), and declaring `quantised` on a bounded
fractional domain **switches interior gap reporting off entirely** — the warning stops, and nothing was
repaired.

**`bins with the same lower bound for key (…)`** — an **error**
Two bins in one group start at the same number, so the shared-endpoint rule has nothing to order and a
measurement at that number has two answers. Usually a sharp bin (`0.1–0.1`) written beside the range
that begins there; drop the sharp row or move the range's start.

**`chrom=MT is not diploid here`** / **`chrom=Y is not diploid here`**
A two-allele genotype on a non-diploid contig. Use a single allele (`G`) for a homoplasmic or hemizygous
call. If the locus is in **PAR1 or PAR2** it really is diploid and this does not fire — if it does,
check the coordinate.

**`chrom=Y with two alleles on build 'GRCh37', which has no pseudoautosomal table`**
Ploidy could not be decided on that build. The message names both readings and asserts neither.

**A `.<name>.staging/` directory left in the spec directory**
Not damage and not litter — `enrich` stages its raw answers there (format `RM128`) and removes it on a
successful commit unless `--keep-staging`. **A killed run leaves it either way and the next run resumes
from it**, which is the point: deleting it throws away work the next enrichment would not have to redo.
It is not a recognised spec file, so never publish one or treat it as spec content.

**`genome_build is 'GRCh37': … keyed by coordinate instead … build-relative`**
Your identities will not join against GRCh38-keyed data (gnomAD, ClinVar, ClinGen), and the same key
means a different locus on another build. VRS identity is GRCh38-only (RM15). Publish GRCh38
coordinates unless the module is deliberately build-local.

**`overrides.csv: <table> subject=… member=… carries more than one operation`**
Two overlay rows under one `(table, subject, member, field)` key. An `insert` is written as several rows
sharing that key, one per field, so a key names **one decision** — mixing an `update` with a `suppress`,
or writing two `update`s of one field, has no defined order and is refused rather than resolved by
last-writer-wins. Also fires on **two spellings of one key** (`member=AFR` beside `member=afr`): matching
canonicalizes, grouping did not, so both applied and the later silently won. Spell the member as the
derived table spells it. [`overrides.md`](../../module-tables/references/overrides.md).

**`… already identifies exactly one row, so there is no group`** / **`only \`update\` may go group-scoped`**
An empty `member` on an ungrouped table, or a group-scoped `suppress`/`insert`. A group-wide suppress
drops every row under the subject and is not recoverable by reading the result; a group-scoped insert
would create a row with no member value to match on. Name the member.

**An overlay row that changed nothing, and no message at all**
Expected, and it is not a bug to chase. **No overlay operation reports its own no-op** — a `suppress` with
a typo'd subject does nothing and cannot warn — because after `reverse_module` the derived table is
post-overlay, so update-already-equal, insert-already-present and suppress-already-absent are all true of
a healthy module on lap two. The one finding that does fire is an `update` reaching no row.

**`strict compile: verification.json records N row(s) of M whose coordinates the enricher diagnosed as
another assembly's (genome_build_agreement)`**
The one recorded finding `strict` refuses on (format `RM143`), and it does **not** move the strict line:
`strict` still means *reproducible*, never *right*. This is an exception on **internal-consistency**
grounds — one authored file contradicting another, since the module declares a `genome_build` its own
rows are not on, so the artifact would be internally consistent and about the wrong locus. Every other
recorded finding is a disagreement with an outside **archive**, where the archive is the stale side often
enough that failing the build would have the format arbitrate somebody else's dispute. Read the record's
`detail` for the rows and the rs-numbers to author instead. Compiling without `strict` builds it and says
so. **Silent when no attestation exists** — an unenriched module is the ordinary case, not a hole.

**`<key>: dbSNP has WITHDRAWN <rsid> — the variant itself was retracted`**
It is the one refusal here that **fires in `best_effort` too** — unlike a
merged or an absent rsID, which warn — **unless something still places the rsID**: since 0.12 a
withdrawn rsID that a resolution row places warns in both modes instead (`rsid_retracted_but_placed`;
`registry_check` lists it in `non_blocking` as a currency warning). That row's coordinate is still
usable; whether the claim resting on the rsID still stands is the pilot's to judge. dbSNP withdrew the variant, so the annotation resting on it may
be describing nothing. Remove the row or re-key it onto a coordinate. Since 0.11 an offline
enrichment records it for every rsID dbSNP lists as unsupported (the `dbsnp_history` lane), so a
module that compiled under 0.10 can meet it after a re-derive. The pre-flight catches this; `compile` already refused it in both modes, so it is the failure moving
earlier rather than a new one. The sharper case is an *expanded* variant carrying such a row, which is
refused as never legal. GRCh38 only; on another build the check does not run, which is not the same as
passing.

**`<key>: the resolution table marks this rsid ambiguous … a deterministic pick among equals, not a fact`**
`strict` refuses an rsID that resolved to several loci with nothing to choose between them;
`best_effort` compiles on the pick and warns (`rsid_ambiguous`). The sentence names the overlay that
settles it, per subject. **What to do:** choose the candidate from the source the row came from, then
write the `overrides.csv` rows the sentence names; never edit `resolution.csv`, which a re-derive
rewrites. Choosing is a decision: when the source does not settle it, put it to the pilot.
[`resolution.md`](../../module-tables/references/resolution.md), point 6.

**`rsid_ambiguous_one_variant`: `multiple rsIDs for one variant`**
A warning, published once for every position-authored row whose candidate rsIDs are dbSNP's unmerged
duplicates of one variant (they share one VRS allele). The row compiles under `strict` too, since the
position names the variant and the label carries no identity. **What to do:** nothing for the build. A
tool that reads only `rsid_ambiguous` misses these rows.

**`inconsistent reference allele`**
Two rows share a key while disagreeing about `ref`. Exactly one can be right — a VRS allele id names the
place and the alt, not the reference base, so this is the only place the contradiction surfaces
offline. An authored `ref` contradicting the *genome* is a different check, and needs the enricher.

**`Star allele(s) used but not defined in haplotypes.csv`**
`allele_function.csv` or `diplotypes.csv` names an allele nothing defines, so a caller can never emit it
and those rows are dead. Either define it or drop the rows. `*1` is exempt — the reference allele is
defined by carrying no variants.

**`diplotype rows … name haplotypes this module defines identically`**
Different names, identical defining-variant sets, disagreeing conclusions — so at most one can be right,
and **phase does not help**. Either the definitions are incomplete or the rows describe one allele under
several names. Distinct from the next entry.

**`diplotype rows … are indistinguishable without phase`**
Same unphased genotype, different conclusions, but the haplotype definitions *do* differ — so phase
resolves it. Correct and expected for a cis/trans pair; a consumer with unphased calls must withhold.

**Since 0.16 both texts above count a merely silent pair apart** (RM750, `SILENT_PAIR_PHRASE`): the
phrases *"different conclusions"* and *"the rows disagree"* are now used only of groups whose rows
actually conflict, and a group where one pair is simply silent on a trait, drug or context is reported
under "nothing conflicts". Where every group conflicts the text reads as before. The codes, the counts
and `diplotype_ambiguities` did not move, so a reader keying on them sees no change — but a message
that used to say your rows disagreed may now say they do not.

**`sources.csv declares N source(s) no table in this module uses`**
Over-declaration; usually a stale row after you removed a table. Harmless — the message means what it
says, so remove the stale row.

**`sources.csv is the deprecated spelling of this table and will be removed at 1.0`**
`licensing.csv` is the current name. Nothing is broken: `sources.csv` reads exactly as before, and
`sources.parquet` and `manifest.sources` deliberately keep their names. Rename the CSV. Do not
"finish" the rename into the parquet or the manifest key — a test upstream pins those, because
renaming either breaks every reader.

**`panel_provenance: N genes_unmatched entries already appear in variants.csv under significance [...]`**
(`panel_unmatched_has_rows`.) The block says a gene has no row, and a row under the block's
significance names it now: you authored one by hand, or a later draft added it. The block is stale,
not the rows. Since 0.12 (RM517) only a row whose effective `clin_sig` (the cell, else the legacy
booleans) is under the block's `significance` counts, and the bracket names the significance read; a
row with no effective significance, or one outside it (a `benign` row in a pathogenic panel), leaves
the gene on the list and raises nothing. An empty `significance` counts every row. Re-run
`draft_from_clinvar` for those genes and it rewrites the block from the file as it stands; a
recompile moves nothing. That takes the gene off the list whatever the row's origin:
`genes_unmatched` counts rows in `variants.csv`, not ClinVar matches, so a hand-authored row does not
mean ClinVar holds one (F196).

**`panel_provenance: N genes_unmatched entries are absent from the requested genes`**
(`panel_unmatched_not_requested`.) `genes_unmatched` names a gene `genes` does not, which no draft
writes: the block was edited by hand. Correct whichever list is wrong, through `record_override` so
the edit is logged.

**`… are the same table in two places, and both are present`**
A module carrying **both** `licensing.csv` and `sources.csv` (or one of them twice, once under
`derived/`). This is an error rather than a warning and there is no correct silent behaviour
available: these tables are fact-hashed and hand-editable, so two copies are two claims, and
preferring either would discard somebody's curation without saying so. Keep one, delete the other,
and keep the spelling the message names.

**`This module records no closure`**
Nothing has stated that authoring is finished, so a consumer cannot tell a spec still being edited
from one its author considers done. Run `close_module` when the module actually *is* done — not to
clear the warning. Editing any authored file afterwards drops the closure again, which is the point.
A warning today; required at format 1.0 (RM73).

**The compile refuses over licensing**
An annotation-layer source forbids sale and the module records no declaration. Draft with
`--use non-commercial` so the terms are recorded, or drop the source. There is no compiler flag for this
by design — a flag cannot survive `reverse`, so the third compile would refuse.

**`are one key spelled two ways`** (`duplicate_row_by_spelling`, 0.12)
From validate and compile, on `variants.csv` and on every table older than 0.8. Two rows whose key
values differ only in spelling (case, unphased allele order such as `A/G` beside `G/A`, number form, a
vocabulary's separator) are one key. A warning in both modes today; the message says `strict` refuses it
from 1.0. On tables new in 0.8 or later (`meta.csv`, `model_organisms.csv`) the same pair is already
refused as a duplicate row. **What to do:** if the two rows agree in every other cell, deleting one is
mechanical: do it through a logged edit. If they differ anywhere else (`conclusion`, `weight`, a register),
which row is right is the author's call; read both against the source first. The other way out the
message names, making the rows differ in a key column, is only right when they really are two claims.

**`row(s) state match_rate_floor. Use weight_coverage_floor; match_rate_floor is removed at 1.0`**
(`match_rate_floor_deprecated`, 0.12)
From validate and compile when any `pgs.csv` row states `match_rate_floor`. A warning in both modes. On a
row stating both columns, the message adds that `weight_coverage_floor` applies. **What to do:** this is
not a rename. `match_rate_floor` counted matched variants; `weight_coverage_floor` is the matched share
of the model's total absolute weight, and empty means 1.0 (`describe_table("pgs.csv")`). Copying the
old number across changes what the gate means, so the new value is the author's decision; clear
`match_rate_floor` once it is set, through a logged edit.

**`strand-ambiguous term(s) lack effect_allele_frequency`** (`model_term_strand_ambiguous`, 0.12)
From validate and compile on `model_terms.csv`. A warning in both modes. A palindromic term (A/T or C/G)
with no `effect_allele_frequency` cannot be oriented, so a consumer may count the wrong allele and the
score still looks like a score. **What to do:** fill `effect_allele_frequency` from the paper's own
table when it reports one; otherwise the term stays ambiguous and is a decision for the author.
[`model_terms.md`](../../module-tables/references/model_terms.md) says how a strand is settled.

**`computed <digest>; pin this value in pgs.csv.scoring_digest`** (`scoring_digest_unpinned`, 0.12)
From validate and compile for a bound score whose `pgs.csv` row has no `scoring_digest`. A warning in
both modes. **What to do:** the pin is the author's, after reviewing the Catalog terms; it then says
only that the terms have not changed since, never that they are right. Do not pin unread.
[`catalog_score_terms.md`](../../module-tables/references/catalog_score_terms.md).

**`stated scoring_digest <pin> differs from computed <digest>`** (`scoring_digest_mismatch`, 0.12)
From validate and compile. A warning under `best_effort`, an **error** under `strict`. The Catalog terms
the module holds are not the ones pinned: the table changed (a fetch, a hand edit) or the pin was for
another score. **What to do:** find which before re-pinning; re-pinning to make the error go away is the
check agreeing with itself.
[`catalog_score_terms.md`](../../module-tables/references/catalog_score_terms.md).

**`authored override(s), <n> redundant and <m> alteration(s)`** (`catalog_term_overrides`, 0.12)
From validate and compile, for a bound score with rows in `model_terms.csv`. A warning in both modes that
reports the module's own edits to the Catalog base: a redundant one restates a Catalog term, an
alteration changes it. **What to do:** nothing to clear. Check the count matches the edits the author
meant; any alteration also withholds the paper's published references (next entry).

**`published reference(s) withheld because authored terms alter the Catalog score`**
(`altered_score_reference_withheld`, 0.12)
From validate and compile. A warning in both modes. The compile keeps `score_references.csv`'s rows for
reverse and does not hand them to consumers, because they describe the score the paper evaluated.
**What to do:** nothing in the data, unless the alteration was not intended. Say in the README that the
altered model has no published calibration.
[`score_references.md`](../../module-tables/references/score_references.md).

**`site(s) with multiple counted alleles. Analytic reference withheld because their dosages are dependent`**
(`multiple_counted_alleles_at_site`, 0.12)
From validate and compile, for a bound score. A warning in both modes. Two counted alleles at one site
make the dosages dependent, so the compiler writes no analytic reference for that model. **What to do:**
whether the paper meant both alleles is the author's decision, read from the paper.
[`model_terms.md`](../../module-tables/references/model_terms.md).

**`variants have no studies.csv row naming them by rsID or chrom:start:ref`** (`variant_without_study`, 0.12)
From validate and compile, a warning in both modes (deliberately not refused under `strict`). It counts
authored variants that no `studies.csv` row names by rsID or by `chrom:start:ref`; rows that cite the
module without a variant are counted apart, and *"could not be compared with every study"* counts
variants whose handles some study row could not be matched against. `draft_from_clinvar` warns ahead of
it for the panel it drafted. **What to do:** finding a paper is ordinary curation
([`find-evidence`](../../find-evidence/SKILL.md)): add the study row once the paper is read. Dropping a
variant is the author's decision, executed with `prune_rows` and a keep-list.

**`studies.csv rows state population without ancestry`** (`population_without_ancestry`, 0.12)
From validate and compile, a warning in both modes. A study row has `population` text and an empty
`ancestry`; the compiler never infers a code from the prose. **What to do:** fill `ancestry` with the
1000 Genomes superpopulation codes the paper states for the cohort (several are allowed), through a
logged edit; keep `population` for what a code cannot say. Take it from the paper, not from the wording
of the `population` cell. A cohort no superpopulation covers stays uncoded and needs no edit. `ancestry`
also picks the panel `ld_pairs` asks in, so re-run that pass on rows you filled.

**`not_utf8`: `<file> is not UTF-8 (the first byte that does not decode is at offset N)`**, **`csv_malformed`: `<file> cannot be read as CSV: …`** (0.15)
Errors (RM693) for a table or `module_spec.yaml` nobody can decode or parse; the registry answered a bare
`500` for the first before 0.45. Re-save the file as UTF-8 (a spreadsheet's export is the usual culprit;
the offset points at the byte) or fix the quoting the CSV parser names. Nothing in the file was read.

**`haplotype_multiple_bases`: `haplotypes.csv: multiple bases at one position for the same haplotype`** (0.15)
A warning (RM716). One haplotype gives several bases at one position, which the ambiguity check accepts as
all allowed. Recompile: 0.14 kept the last base only and could miss pairs, and the manifest now lists them
under `open` where their claims disagree. Move the bases to `haplotype_open_positions.csv` only once every
consumer reads that table; until then keep the rows (the `haplotype_open_positions` dossier).

**`sv_extent_describes_nothing`: `sv_extents.csv: N row(s) name an allele no variants.csv row carries`** (0.15)
A warning (RM688): the extent describes nothing the module matches. Check the allele's spelling and length
against the variant row's `alts`, and its `rsid` or `chrom` + `start`. **Since 0.16 the message names
`haplotypes.csv` too** (RM751): an extent may describe a symbolic allele of either table, so a row that
looks orphaned may simply be keyed against the wrong one of the two.

**`sv_extent_start_outside_range`, `sv_extent_start_contradicts_variant`, `sv_extent_chrom_contradicts_variant`: `sv_extents.csv <row>: its start … is no start of the variant its rsid names`** (0.15)
Errors (RM688) on a row matched by rsID whose start range holds no start of its variant row, or whose lone
`start` or lone `chrom` is not that variant's. Correct the cell or leave it empty; two extent rows for one
variant row's allele, one by rsID and one by position, are `duplicate_row_key` — since 0.16 for a
`haplotypes.csv` allele as well (RM784). The `sv_extents` dossier.

**`logo_unreadable`: `<name> could not be read: …`** (0.16)
An **error** (RM768), raised before anything is written, in both `validate` and `compile`: the selected
logo exists and its extension is accepted, but opening it failed. This is permissions or a broken file,
never the image's content. Fix the permissions or replace the file. A logo whose bytes are fine but whose
leading bytes do not match its extension is the next entry and is only a warning.

**`logo_magic_mismatch`: `<name> is not a <PNG|JPEG|…> according to its leading bytes`** (0.16)
A **warning** (RM764), and the module still ships: the compiler hashes and copies the original bytes, and
neither `artifact.digest` nor `content_signature` moves. Usually a renamed file — a JPEG saved as
`logo.png`. **Matching leading bytes would not prove the file decodes either**, so this is a prefix check
and nothing more. Replace the logo through `place_logo`, which reads the bytes properly. Version 1.0 turns
the mismatch into a refusal.

**`trait_category_unused`: `<table>: N unused category name(s) (…)`** (0.16)
A warning (RM648, RM763) on `heritability.csv` or `condition_facts.csv`: a row's `category` matches no
`category` on any of the module's annotation rows, so the fact describes a report section that does not
exist and will print nowhere. It is a **spelling check** — fix the cell to the section's own spelling.
The check is skipped entirely when a category-bearing table could not be read, so a green run here is not
evidence when another table is broken. It is skipped too when the module has no row in any table that
can carry a `category` (RM778), so silence on an ancestry panel is not a match. Where such
rows exist with every `category` empty, the warning is right: name the section on the rows first.
The `heritability` and `condition_facts` dossiers.

**`condition_source_missing`: `condition_facts.csv: N source(s) lack an annotation row in licensing.csv`** (0.16)
An **error** (RM763): a figure names a `source` that the licence table does not declare at layer
`annotation`. A declaration of the same source at another layer does not count and is not a near miss —
only annotation terms govern the sale of authored content, so a row about a different use cannot cover
the figure. Add the `annotation` row with the source's real terms.

**`condition_source_terms_unknown`: `condition_facts.csv: commercial terms are unknown for N source(s)`** (0.16)
A warning (RM763): the `annotation` row exists but its `commercial_use` is unstated, so nothing knows
whether the figure may be distributed. It is a warning because only a human can settle it — read the
source's terms and fill the cell before distribution rather than filtering the message.

**A file of your own named `heritability.csv`, `condition_facts.csv` or `ancestry_*.csv` is refused** (0.16, RM776)
0.16 reads `heritability.csv`, `condition_facts.csv`, `ancestry_markers.csv`, `ancestry_groups.csv`,
`ancestry_parameters.csv`, `ancestry_loadings.csv`, `ancestry_axes.csv` and `ancestry_people.csv` as
tables. A private working file under one of these names passed 0.15 with a notice that it was not
carried; 0.16 reads it and refuses columns it does not know. The rows are not at fault: rename the file,
or convert it to the table's columns if it holds what the table is for. **The other way round**, a 0.15
compiler (an older registry's too) compiles a module *without* these tables and says so only in an info
line, so check `registry_health(target=…)` before publishing one that carries them.

**The `ancestry_*` codes: a reference panel the compiler will not accept** (0.16)
All errors (RM761, RM762), on the six files the [ancestry panel dossier](../../module-tables/references/ancestry_markers.md) covers. Read them in three groups.

*The panel is incomplete.* **`ancestry_markers_missing`**, **`ancestry_groups_missing`**,
**`ancestry_axes_missing`**, **`ancestry_loadings_missing`** each say which file needs which partner
("ancestry_markers.csv and ancestry_people.csv need ancestry_groups.csv."). A panel is the counts half,
the PCA half, or both; `ancestry_parameters.csv` needs one of the two site tables to belong to.

*An index or a list is wrong.* **`ancestry_index_gap`** — number `population_index` or `axis_index` from
1 upward with no gaps; the rows themselves may sit in any order. **`ancestry_list_length`** — a
pipe-separated list has a member for every index, no more and no fewer. **`ancestry_population_repeated`**
— two groups share a `population` token. **`ancestry_population_missing`** — a person names a population
no group declares. **`ancestry_singular_value_missing`** — `ancestry_people.csv` needs a `singular_value`
on every axis. **`ancestry_source_group_partial`** — `source_group` is stated for some groups and not
others; state it for all or for none, since a vote over a half-filled column means nothing.

*The numbers contradict each other.* **`ancestry_marker_shape`** and **`ancestry_mixed_shapes`** — give
`allele_counts` with `allele_numbers`, or `allele_frequencies` alone, and use one shape throughout the
panel. **`ancestry_half_known_count`** — leave the same members empty in both count lists.
**`ancestry_count_above_number`** — a count exceeds its called alleles. **`ancestry_number_above_people`**
— called alleles above twice a group's `n_people`, usually a column pasted from another group or release.
**`ancestry_repeated_position`** — two rows at one `chrom` and `start`; keep one `alt` per position, or
two rows would count an absent site as reference twice. **`ancestry_site_allele`** — `ref` or `alt` is
symbolic, or the two are the same once case is ignored; spell an indel out, or leave the site out of the
panel. **`ancestry_alleles_disagree`** — the loadings and
the markers name different `ref` or `alt` at one site, so one half was read against the other strand.
**`ancestry_axis_not_unit`** — with `ancestry_people.csv` the loadings and the people are two factors of
one decomposition, so each axis's squares sum to 1: rows are missing or an axis was scaled otherwise, and
people would be placed wrongly. That last check runs only on a whole-read panel **with people** and only
when nothing else is wrong, so clear every other code first and ask it again.

**None of these catches a list in the wrong order.** A shifted list of the right length compiles, hashes
and publishes, and the detector then reports the wrong ancestry with full confidence. Check one marker
row's numbers against the source by hand.

**`score_auc_phenotype_unmatched`, `score_identity_auc_phenotype`** (0.16)
Errors (RM653), from `score_references.csv` now that `statistic` accepts `auc`. The first: an `auc` row on
a `multinomial_logit` model states a `phenotype` that model declares no outcome for in `meta.csv` — an
AUC is per class, and the class must exist (the reference class may be named too). The second: an identity
score's `auc` states a `phenotype` at all, which it cannot, because there are no classes to compare.
Neither code ever reaches a manifest. An AUC is **not** a distribution statistic: it does not place a
person on a scale, its value lies in [0, 1] rather than in the model's score units, and a consumer
placing people on a distribution skips it. The `score_references` dossier.

**`derived_rows_of_another_species`: `<table> contains derived rows of another species`** (0.16)
A warning (RM741), once per derived table, in both compiler modes: a source behind those rows does not
cover the module's taxon — human rows left in an animal module, most often. **The rows are left intact**
and `verification.json` is excluded from the check. Check the species and remove the stale rows before
publishing; `module_spec.yaml`'s `species` and `genome_build` are what the taxon is read from.

## Checks

**`skipped: "no_credential"`, `"no_client"` or `"unreachable"` on a `check_variant_impact` record** (0.15)
Not a finding about the module (RM689, RM711): `no_credential` is no usable `ALPHAGENOME_API_KEY` (missing, or since 0.15.2 one the Atlas rejects or
that is restricted to other services; the warning says which), `no_client`
an Atlas client this machine cannot build (the `[atlas]` extra or its bindings), `unreachable` a connect
that failed. `offline` now means only a run with no egress. Nothing was compared: set the key, or run where
the client builds. Two exceptions: a *disabled* key may still come back as a `refused` finding naming the
key, with nothing checked; and a record written before 0.15.2 with a rejected key says the check ran, so
re-run it with a valid one.

**`citation_not_open_access`: `Europe PMC does not list this paper as open access but serves the abstract.`** (0.13)
An `info` finding from `lookup_citation` (and the check behind `write_provenance_quote`), not a compile
warning. The full text is not served, so a quote can be taken from the abstract only. `write_provenance_quote`
matches it by this code, since the sentence changed in 0.13. **What to do:** quote from the abstract if
the claim is there; otherwise `find-evidence` lists the legal routes to the full text (PMC, the publisher's
open copy). A quote never comes from a source the tool did not retrieve.

**`acmg_sf=false but <GENE> is on ACMG SF v3.3`**
The column is gene-level list membership. If the row is about a variant in a listed gene that is not
itself a reportable finding, leave the cell **blank** — blank means "not stated". ACMG scopes some
entries more narrowly than the gene (HFE is *"c.845G>A; p.C282Y homozygotes only"*).

**`unverifiable: …` and `the list read is ACMG SF v3.2 but v3.3 is published`**
**Not a finding about your module.** You ran `check-acmg` without `--sf-list`, so it fell back to NCBI's
page, which is a release behind — it does not carry `ABCD1`, `CYP27A1` or `PLN`, all of which v3.3
lists. Every disagreement is withheld rather than reported, and `--strict` will not fail on one. To get
an answer, build the snapshot from ACMG's published workbook
(`just-dna-enricher acmg build <workbook.xlsx> --out acmg/`) and re-run with `--sf-list acmg/`, which
also works `--offline`.

**A note saying a gene is listed and `acmg_sf` is blank**
Informational, never a defect, and `--strict` does not escalate it. Blank is a legitimate answer.

**`clin_sig cross-check not run: this module declares it was drafted from the very snapshot the check
reads`**
Working as intended, and more honest than the alternative. The licence row's `dataset` names the
release the rows were drafted from, and it is the release the check would compare them against — so
every value would be matched with its own source and the answer would be zero conflicts whatever the
data said. A guaranteed zero looks like evidence without being any. Once a human has edited those
calls, enrich with `strict=true`, which pays for the look-up and reports copied, edited and
conflicting rows apart. `--no-verify-clinsig` is the manual switch and reports `not_requested`.

**`clin_sig cross-check not run: no ClinVar snapshot this run`**
Different sentence, different meaning: nothing was compared because there was nothing to compare
against. Provision a snapshot (`just-dna-enricher cache pull --only clinvar`) or pass
`--clinvar-cache`. An unasked question is never a passed check.

**`N ClinVar citation(s) skipped: the id ClinVar filed under PubMed is not a PMID`**
A defect in the source, not in your module, and nothing to fix by hand: a few hundred of ClinVar's
citation ids are nine digits where a PMID is eight. They are counted rather than listed, and the
remaining citations for the same variant are drafted normally. Rebuilding the snapshot from a current
`clinvar citations` drops them at the source. Reported apart from the `--max-citations` line, which is
about a cap you chose.

**`N row(s) on non-diploid contigs were written with a single-allele genotype`**
Not a warning about a mistake — it is the provider telling you which cells it filled. MT is haploid and
chrY outside the pseudoautosomal regions is hemizygous, so exactly one genotype is expressible and
nothing was pre-empted. Those rows read as homoplasmic/hemizygous; if you mean a heteroplasmic
*fraction*, that is `heteroplasmy.csv`, not a second allele here. A chrY row *inside* PAR1/PAR2 keeps
its placeholder, because there the locus really is diploid.

**`chrom=MT is not diploid here — use a single-allele genotype`**
You (or a tool of your own) wrote `A/G` where only one copy exists. Write the single allele. The same
message covers chrY outside PAR1/PAR2; inside them a pair is correct and no warning is emitted.

**`clin_sig` differs from ClinVar's** and `--strict` did not fail
Deliberate. Two opinions differing is not a factual error, and ClinVar is not truth — a curator who has
read the primary literature may correctly disagree with a one-star submission. The finding carries
ClinVar's review-star count so you can weigh it. The allele-function check behaves the same way.

**`N row(s) already in variants.csv identify by rsID alone … this run writes those rsIDs with their full coordinate`**
Your module carries rsID-only rows from an earlier drafter that keyed a site on `ref`, where an ordinary
dup/del mirror pair (`A>AT` beside `ATT>A` at one position) collapsed onto a single rsid-only row —
the second ClinVar record was dropped, in silence, and which one survived was decided by allele
spelling rather than by review stars. Re-drafting recovered every dropped record; it did **not**
retract the collapsed row, because drafting appends and never mutates. So the module now carries both
the coordinate-keyed replacements and the row they replace, and the stale one is the row that
resolution expands onto every locus its rsID reaches, wearing the survivor's `clin_sig`, gene and
condition.

**Action: delete each named row once the coordinate rows cover its records.** The drafter will not do
it for you and should not — by re-draft time that row is authored material and you may have curated
its `genotype`, `state` or `conclusion`. Nothing in the file can find these rows on its own (a
coordinate row carries no `rsid`), so this warning is the only signal; do not filter it. Drafting into
a fresh directory and reconciling is the cleaner remediation if you have not already re-run in place.

**A wall of near-identical warnings**
Should not happen; findings aggregate per gene with a count and examples. If you see one, that is a bug
worth reporting upstream rather than filtering.

## This server, not the toolchain

Everything above is a message the compiler, the enricher or the registry produced and this plugin
passed through. **These are the plugin's own**, and telling them apart matters because nothing about
the module will change any of them: they are configuration, credentials or a target, and the repair
is in the environment rather than in the data. The tell is that no `RMn`, no row and no column is
named.

**`<N> of <M> rows give a position other than where Ensembl places their rsID on GRCh38 ...`**
`draft_from_supplement` reading a table whose rows mostly stub as `prs_supplement_locus_mismatch`: one
fact about the table (coordinates on another build), not one decision per row. The data is right on its
own build; the repair is which columns the drafter reads. Settle the build with `lookup_old_assembly`
on one row, then draft with `ignore_columns` ([`model_terms`](../../module-tables/references/model_terms.md)
says what to do if the stubs were already written).

**`<path> is outside the configured workspace <root>. Set JMC_WORKSPACE to widen it, or pass a path
inside it.`**
`JMC_WORKSPACE` is a **containment boundary**, not a convenience — an MCP server reachable over HTTP
would otherwise compile into any path the process can write. It is **unset by default**, which is
right for stdio, so seeing this at all means somebody set it deliberately. Pass a path inside the
root, or ask whoever deployed the server to widen it. **Do not route around it** by writing somewhere
else and moving the files afterwards; the boundary is the one rule here that no argument about
authoring reaches.

**`<path> is not an existing directory.`**
A spec directory is expected to exist already — only `scaffold_module` and a compile out-dir create
one. Usually a typo or a relative path resolved against a different working directory than you
assumed.

**`The server is configured offline (JMC_OFFLINE)…`** — with a tail naming what needed the network:
*"so the registry cannot be reached"*, *"this check needs HGNC and OLS4"*, *"Literature search needs
the network"*.
`JMC_OFFLINE` is a **ceiling, combined by OR** with any per-call `offline`: a per-call `offline=false`
cannot lift it, and the message says so — *"`offline=true` here clamps the…"*. Nothing is wrong with
the module. Two of the eleven lifecycle steps fetch (enrich and cross-check) plus literature and the
registry; everything else runs offline once `resolution.csv` and `literature.csv` exist. **A check
that could not run is not a check that passed** — record it as skipped, never as clear.

**`This tool needs a registry token for <instance>, and none was found.`**
The message names all three ways to supply one — `authenticate(token, target=…)` for the session, an
HTTP header, or the environment variable it names. **A token is issued by one instance and is not
valid on the other**, so a token that works against the polygon says nothing about production. If you
have no account at all, `registry_register` is ungated in every mode precisely because it is what
mints the token.

**`Registry error: … This is the instance, not your module.`**
A registry serves **one `just-dna-format` contract** and refuses a client on a different `0.x` minor
in either direction, because compiled artifacts and their digests do not interoperate across one.
Below 1.0 the check is scoped to major **and** minor, so every `0.6.x` client and server interoperate
and a `0.7` client against a `0.6` server refuses. **Nothing about the spec will change the answer, recompiling will not
either, and a retry gets the same refusal.** The message names both contracts and which side is behind. The plugin
behind: update it (reinstall, then reload plugins). The instance behind: its operator upgrades it, or the
registry is driven from a checkout pinned to the contract it serves; an author has nothing to change.

**Ask `registry_health` before concluding anything, and read `contract_compatible` rather than
`status`.** The guard runs on the guarded calls only — publish, validate, check, download, import — so
an instance in this state answers `search`, `whoami`, `get_module` and health itself perfectly well.
Measured 2026-09-03 with format 0.7.0 installed: both live instances reported `status: "ok"`,
`mode_matches_target: true` and `contract_compatible: false`, and every write refused. **A green
status is not the answer to "can I work with this instance"** — the format contract is, and it is the
one number `/health` never carried.

**`<table>.csv line N [<column>]: Extra inputs are not permitted` from the registry, while every local
gate passed.** Not a typo, and usually not your spec. The instance validates against the format
version **it** runs, and it can be several patch releases behind the one you compiled with. Every row
model is `extra="forbid"`, so a column newer than the instance's format is a valid, current column the
server has never heard of, and the message says what pydantic says about a misspelling. Check the
column against `describe_table` first; if it is real, this is the gap. **The version handshake does
not catch it** — `assert_compatible()` is scoped to major.minor, so a client and a server on different
patch releases certify each other and then disagree row by row.

**The call that separates the two readings** — a real current column against a misspelling — is
`base.field_first_seen`, which reads each column's release of origin off the field itself
(format `RM146`). It is **per `(model, field)`**, which matters: `curator` is on `VariantRow` from
0.2.0 and on `StudyRow` only from 0.6.5, so the same name is old on one table and new on the next.

```
uv run python -c "
from just_dna_format.base import field_first_seen
from just_dna_format.spec import StudyRow
print(field_first_seen(StudyRow).get('curator'))"
```

A release number back means the column is real and the server is behind by that much. `None` means
the model has no such field, and then it **is** a typo — check the spelling against
`describe_table`.

**It is a decision, not a defect, and the obvious repair is the wrong one.** Dropping the column makes
the publish go green and deletes whatever it recorded. The worked case is `curator` on `studies.csv`,
which is the per-row record of *who located a quote* — remove it and the module publishes, having
silently lost the attribution the field exists for. The honest options are: wait for the instance to
catch up; publish without the column and say in the README that it was dropped for the registry's
format version, not because it was unknown; or ask the operator to upgrade. Filed as registry-tree
`S18`, asking that the refusal name the version gap instead of reading like a typo — answered and
shipped in registry 0.22.0, which adds `format_version` to every validation report and a
`format_advisory` naming both versions.

**Above a whole minor this stops being a column at a time and becomes the whole write surface.** A
`0.7` client against the `0.6.1` both instances serve does not get this message at all: the handshake
refuses first, with the contract-mismatch 409 above. So the two symptoms are the same gap read at two
distances — inside one minor you lose a column, across one you lose publishing.

**`verification.json` has the same shape and one member is the sharp case.** `VerificationRecord.check`
is validated against `vocab.VALID_VERIFICATION_CHECKS` by a field validator rather than merely
annotated with it, so a reader older than the writer refuses the **whole record**, not one cell. The
vocabulary went 17 → 26 across 0.6.1 to 0.7, and `variant_impact_agreement` (RM193) is the one to
know about: it is written by `alphagenome check`, and upstream measured a real 0.6.6 refusing it
where `rsid_currency` is accepted. **No reference module runs that check**, so the corpus never shows
it — which is exactly why it reaches an author before it reaches a test. If you ran the check and the
instance is behind, the record is the thing being refused; deleting it is deleting an attestation,
and the honest options are the same three as for a refused column above.

**`Registry error: … That is a refusal to act on an instance other than the one you named.`**
The guard working. Every registry tool declares a `target` and the server verifies it against the
instance's reported mode before acting. Check which one you named: **the polygon and production share
no database**, so a call aimed at one and answered by the other is never harmless. Catalog reads take
no default at all for this reason — they refuse to guess rather than answer confidently about the
wrong world.

**A tool you are certain exists, and it is not on the surface.**
An MCP surface has no "switched off" state — only absence, which looks exactly like never built.
**Call `toolbox` first**: a *layered* deployment (`JMC_TOOLBOX=layered`) lists the core authoring
loop and holds nine named groups — evidence, identifiers, pgx, passes, review, integrity, catalog,
publish, closing — until a session asks, and `toolbox(groups=[...])` reveals one to yours. If the
roster does not name your tool either, the server is **older than the tool**: read the version out
of its instructions header. If a reveal reports success and the tool still does not appear, your
client is not refreshing on `notifications/tools/list_changed` — reconnect once.
**Do not substitute a raw HTTP call or a shell recipe for a tool you cannot see** — you lose what the
tool does beyond fetching, which for `enrich_gwas_effects` is the sidecar it writes and the licence
rows it records on the way.

**`No such option: --mode` when starting the server, or a launch config that sets `JMC_MODE`.**
There is no `--mode` option, so a launch line carrying it
fails before the server starts. Drop the flag. A `JMC_MODE` left in a `.env`, an `.mcp.json` or a
plugin manifest is harmless — it is read as an unknown setting and ignored — but it is worth deleting
so nobody reads it as still doing something.

**`refresh_sidecar` refused the sidecar you named, and told you to set `JMC_MODE=extended`.**
That refusal is from a server older than 0.21.0, where two sidecars needed the extended tier. On a
current one the same call runs: `gwas_effects.csv` re-derives through a pass sized by how much the
world has published (it warns first), and `literature.csv` through one sized by the PMIDs your module
cites. The budget is real, and it is now yours to weigh rather than the server's to refuse.

**`No module named '<package>…'` (a `ModuleNotFoundError`) from a tool that has nothing to do with
that package.** The running server's environment changed under it — usually a `uv sync` or a plugin
update that swapped a dependency while the process was alive. The server imports lazily, so the next
tool to touch the moved package fails with a message about the package rather than about your call
(`F107`; measured when fastmcp 3 became 4 mid-session). Nothing is wrong with the module. Run
`/reload-plugins` (or reconnect the server with `/mcp`) and re-run the call; do not reinstall or
downgrade to make the message go away.
