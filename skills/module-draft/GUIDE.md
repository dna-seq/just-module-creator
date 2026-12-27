---
name: module-draft
description: >-
  Draft rows from a source that publishes them — ClinVar gene panels, CPIC star alleles, ClinPGx drug
  response — and read the report honestly. Covers appends-never-rewrites, what `differs` means and why
  the source may be the stale side, partial rows and the placeholder, review-star floors, the licence
  position a draft asserts, the alleles a provider silently drops, and what a re-draft cannot repair
  on a module drafted before a drafter fix.
  Triggers: "draft from ClinVar", "draft a panel", "draft from CPIC", "ClinPGx", "already_present",
  "differs", "REPLACE placeholder", "min_review_stars", "re-draft", "star alleles", "diplotypes",
  "added 0 rows", "function_status blank", "panel block".
---

# Stage 2 — draft from a source that publishes the table

**Lifecycle stage:** 2. Optional — plenty of good modules are authored from papers with no drafter
involved at all.

Letting a provider write what it can, and leaving **loudly incomplete** what only a pilot decides.
Drafting appends and never mutates a cell, which is what makes this the one stage designed for
repetition.

## The nine drafters

```
draft_from_clinvar(spec_dir="spec", genes=["HFE"], use="non_commercial", dry_run=True)
draft_from_cpic(...)        # a corpus sizes it: a whole-source draft
draft_from_clinpgx(...)     # a corpus sizes it, and inject-only: build the snapshot first
draft_from_civic(...)       # CC0 curated clinical evidence — and it records REFUTATIONS
draft_from_mitomap(...)     # mtDNA: only what ClinVar lacks, so draft_from_clinvar first
draft_from_pubmind(...)     # machine-extracted literature calls — see the warning below
draft_from_strchive(...)    # repeat loci → repeat_alleles.csv, NOT variants.csv; bands are yours
draft_from_supplement(...)  # a paper's supplementary table → model_terms.csv for one local score
draft_from_gwas(...)        # the GWAS Catalog lane: identity-only stubs for a gene or one trait
```

**One per published source upstream ships, and that is deliberate**: this plugin is the only
user-side exposure of the toolchain, so a source with no tool reaches nobody. If you find one
missing, it is a bug rather than a boundary — `tests/test_surface_and_auth.py` fails on an
unwrapped provider.

Six of them carry a caveat you should read before the row counts:

- **`draft_from_gwas` drafts identity, never meaning.** It reads the local `gwas_catalog` lane
  (`provision_caches(lanes=["gwas_catalog"])`), draws the variants inside one `gene` (Ensembl's
  mapping; `include_flank` adds the intergenic ones whose closest gene it is, with an empty `gene` cell
  since 0.15 (RM704; `without_association_flank` names them). Rows a 0.14 flank draft filled keep the
  nearest gene: review those cells) or naming one `trait`
  exactly (no child terms), and writes `rsid` and `gene` with genotype, state and conclusion as
  placeholders: an association says an allele goes with a trait, never what a genotype means for a
  person. Haplotype and interaction associations draft nothing. Then it records every association of
  each drawn rsID in `gwas_effects.csv`, as `enrich_gwas_effects` does, so read `module-weights` before
  a number there tempts you toward `weight`. Over `max_variants` it refuses before writing; narrow
  with `max_p`. A trait draft can be hundreds of loci of small effect: whether they belong in this
  module is the triage `create-module` step 0 asks, not a count to accept.

- **`draft_from_supplement` drafts a scored model, not findings.** It transcribes one local score's
  terms from a supplement on this machine (a CSV or TSV table; a workbook's sheet is saved as one by
  `read_supplementary(save_from_row=)`, which also splits a packed `effect (lower, upper)` column and
  keeps one trait of a long table, [`find-evidence`'s supplementary ladder](../find-evidence/references/SUPPLEMENTARY.md))
  into `model_terms.csv` and writes its outcome to `meta.csv`.
  A term whose strand Ensembl's placement cannot settle is a stub to decide, never a guess: that is
  curation (`model_terms` dossier in `module-tables`). The supplement carries no licence terms, so the
  paper's own terms are yours to check against the licence row it writes.

- **`draft_from_strchive` writes a BINNING table, and only its loci.** A repeat locus is a count with
  thresholds, not a variant with a genotype. Drafting HTT or FMR1 into `variants.csv` is the mistake it
  exists to prevent. Each drafted row is one locus with its bands blank, by upstream's design: you split
  it into one row per band, and `check_repeat_bands` compares those bands with STRchive's. Published
  thresholds for one repeat disagree more often here than almost anywhere in the format, so a boundary
  is a pilot's decision, not a number to copy. Its `source_findings` names the **contested** loci: a
  gene and motif several catalogue loci claim, left undrafted.
- **`draft_from_civic` records refutations beside the claims they refute.** A variant whose accepted
  claim sits next to a refuting one is what `direction=contested` is for. Nothing is auto-resolved.
- **`draft_from_pubmind` drafts under any `use`, and its terms forbid sale.** PubMind is
  CC-BY-NC-ND-4.0: upstream reports the terms and writes the rows, so a module carrying them compiles
  only with a non-commercial declaration. Under `use="commercial"` the draft is rows you cannot ship.
  Its calls are also a model's reading of papers, and the check that verifies a clinical call reads
  PubMind too, so a row drafted from it is not independently checked by anything. Use it to find
  candidates.
- **`draft_from_mitomap` is an increment over ClinVar.** Upstream writes only MITOMAP's rated
  variants ClinVar does not carry and withholds the rest as ClinVar's, so on most mtDNA genes it
  drafts nothing. Run `draft_from_clinvar` on the genes first.
  From 0.15 MITOMAP's starred `[VUS*]` (the ClinGen panel's VUS beside `Cfrm`) drafts as
  `uncertain_significance` where 0.14 withheld it; `[VUS+]` and `[VUS-]` still withhold. A lane built
  before 0.15 still withholds them: rebuild `mitomap` then `mitomap_miss` (`provision_caches`), or pull
  the refreshed snapshot once it is published with 0.15.

The two PGx drafters are the expensive ones — a whole-source draft is sized by how much has been
published rather than by what you named — which is worth knowing before you fire one at a large
star-allele gene, not a reason to reach for the CLI instead.

**Offline, `draft_from_cpic` and `draft_from_civic` need a host FASTA for indels.** A CPIC DEL, INS or
repeat-count allele is spelled with reference bases, and a one-sided CIViC indel is anchored with one;
offline, only `sequence_uri` (an indexed GRCh38 FASTA on this host, as `enrich_module` takes it) supplies
them, and without it those rows are withheld with the reason. Online, the remote reference does it, unless
you pass a FASTA: online it replaces the remote reference on every contig, so a contig it does not bind
costs its indels (`warnings` names those contigs). CIViC's snapshot is germline-only; a gene CIViC curates
somatically drafts nothing, and `warnings` says so.

**`use` is required on all seven and has no default.** Where a drafter asks upstream's gate, `unstated`
skips a source whose terms forbid sale, and a source whose terms are unknown is skipped under every
value (PubMind's drafter asks no gate: it drafts and reports its terms). Anything other than
`unstated` asserts a licence position you may not hold. If a draft returns
`skipped=true`, **nothing was fetched — but read `next_step` for WHY before touching `use`.** Two
different things set that flag and only one is about your licence declaration: the other is an
unprovisioned cache lane, which is a snapshot to build and has nothing to do with terms. The tool
decides which by asking the same licence predicate the drafter asked, so it says which one you hit.
Where it really is the licence gate, **re-running with a different `use` to get past it is
fabricating a licence position.**

The CLI equivalents, for driving it directly:

```bash
just-dna-enricher draft-panel spec/ --gene HFE --use non-commercial              # ClinVar → variants.csv + studies.csv
just-dna-enricher draft spec/ --gene CYP2C19 --drug clopidogrel --use non-commercial   # CPIC → the 3 PGx tables
just-dna-enricher draft-clinpgx spec/ --snapshot cp/ --drug simvastatin --use non-commercial
```

`draft-panel` downloads the published ClinVar snapshot when you have no local one; add
`--snapshot cv/ --offline` to use one you built. `--min-review-stars` defaults to **2** (multiple
submitters, no conflicts) and `--max-citations 3` drafts study rows from ClinVar's literature links —
which is what makes a panel compilable at all, since a variant row needs grounding evidence.

**Name your floor.** A panel mixing a 0-star submission with an expert panel *without saying so* is
worse than one that declares where it drew the line; put the floor in the README.

`draft-clinpgx` downloads nothing — build the snapshot first with
`just-dna-enricher clinpgx build --out cp/ --use non-commercial`.

## Reading the report

**Drafting appends and never rewrites a cell.** A row whose key already exists comes back as one of:

| | Means | What to do |
|---|---|---|
| `already_present` | the key was taken: by a row you already had, **or by an earlier row of this same draft** | a key you had: inert. A repeat was **dropped without comparing it**, and it can carry other evidence (CIViC: another evidence item on the same variant); into an empty table every one counted is a repeat. If the dropped items matter to the conclusion, read them at the source |
| `differs` | **the source disagrees with something you already authored** | a decision — see below |
| a **partial** row | matched on *identity* columns rather than the natural key | nothing; a re-draft after a human filled a stubbed `genotype` adds no duplicate |

**`differs` is the interesting one, and it is not a defect report.** The row is left unchanged
deliberately, because only a pilot knows which side is right — and **the source is not automatically
the newer or better one.** An archive lags the edge: a retraction, a refuting meta-analysis, a
reclassification ClinVar has not absorbed. Conforming your row to the source silently can *degrade* the
module, and the cross-check will then agree with itself and report green. If you do edit against it,
**the reason that outranks the source gets written down**, and the row keeps warning.

**The warnings are the interesting output** — skipped rows, aggregated counts, and the allele pairs you
need for stage 3. Two you will meet on a real ClinVar panel and should not chase:

- *"N row(s) on non-diploid contigs were written with a single-allele genotype"* — the provider filling
  a cell where nothing was open to decide. MT is haploid and chrY outside the PAR is hemizygous.
- *"N ClinVar citation(s) skipped: the id ClinVar filed under PubMed is not a PMID"* — a defect in the
  source. A few hundred of ClinVar's citation ids are nine digits where a PMID is eight. Counted, not
  listed, and nothing to fix by hand.
- *"N method-only citation link(s) left out of this studies.csv draft"* — since enricher 0.12 (RM495) a
  citation ClinVar's VCV record files only as a submitter's assertion method (the classification framework
  they applied) drafts no `studies.csv` row: it is not evidence about
  the variant. A citation that is a method in some places and evidence in others is drafted as before. A
  re-draft never removes a row an earlier draft wrote on such a citation; that row is yours to judge.
- *"N citation link(s) kept unjudged"* — the snapshot's citations table gives those links no role, so they
  were drafted the 0.11 way. **A ClinVar lane pulled before 2026-12-11 carries no roles at all**, and then
  every link is unjudged. `provision_caches`'s plan reports such a lane `present`;
  `verify_caches(lanes=["clinvar"])` shows the Hub publishing another release than the one on disk, and
  `provision_caches(dry_run=false, lanes=["clinvar"])` re-pulls it (a lane pulled from the Hub follows its
  release when named; one built here is left alone, and the answer says so). The release with roles is
  `clinvar_2026-12-08` or later. Re-draft after it.

**A drafted panel does not need a zygosity decision on every row.** `draft-panel` writes the sole
expressible genotype where the contig leaves nothing open, decided **per locus**. If you expand
placeholders into both zygosities, expand *only* what is still a placeholder — do not key that off the
contig yourself.

## Curate before you enrich — the placeholder is deliberate

A drafted row leaves `<<REPLACE>>` in the cells only a pilot can decide, and that placeholder makes
**every** loader refuse the file, `enrich_module` included. That is deliberate: forward resolution is
allele-aware, and a placeholder genotype would silently skip the allele filter on exactly the
one-to-many rsIDs that need it. **So you cannot "enrich first to see the alleles" — and you do not need
to: the draft report prints the allele pair for the stubbed rows** (past fifty, one example per
reason with a count; each row's own `ref` and `alts` name its pair), and `lookup_variant` gives you
the same for a row you are writing by hand.

## What a gene or window holds, when no drafter covers it

A drafter writes the rows its source publishes. When the author names a gene or a region and wants to
pick rows by hand, `variants_in_region(gene="CFTR")` (MANE's span) or `chrom`, `start`, `end` lists
what this machine's Ensembl snapshot records there, one ALT per row with its rsID, spelled as
`lookup_variant` spells it. Each is a **candidate**, not a row: being catalogued says nothing about the
module's claim, so check each one you keep with `lookup_variant` and leave its genotype, weight and
conclusion to [`module-curate`](../module-curate/GUIDE.md). A cut list says `truncated` and ends on a
whole position; its `next_step` is the exact call for the rest (a window, even when you asked by gene).
Without the `ensembl` lane the registry lists the window instead (`route.answered_by` says `registry`); offline, or where the registry cannot, it refuses and names `provision_caches`. A gene still needs the `mane` lane here.

## The release you drafted from is recorded for you

`draft_from_clinvar` writes it twice, and you write neither. The licence row's `dataset` names the
snapshot, and `enrich_module` reads it: comparing your `clin_sig` values against **the file they came
out of** would report a zero it could not have avoided, so `best_effort` skips that cross-check and
says so, and `strict=true` pays for the look-up and splits the rows into copied, edited by hand, and
conflicting. A guaranteed zero looks like evidence without being any.

Since 0.10 the draft also writes the `panel_provenance:` block into `module_spec.yaml`: the genes
asked for, the significance this run drafted, the snapshot's sha256, and `genes_unmatched`, the asked
genes with no row in `variants.csv` once the draft ran. That last list is what tells a reader a gene came
up empty from a gene nobody asked for, and it is only as narrow as that: a row of **any** origin takes a
gene off it, a hand-authored one included, so a gene missing from the list may have no ClinVar row under
this significance at all (upstream's own definition; F196). Where that matters to a reader, say it in
the README. Read `panel_provenance_status` in the result. `written` and `unchanged` need nothing.
`withheld` with a significance reason means the block already states another predicate than this
run's: the module now holds rows drafted under both, and which one the block claims is the author's
call, so put it to them. An older module's `panel:` block stays until the compiler's
`panel_block_deprecated` warning says it can go.

## What the PGx drafters drop

**What `draft_from_cpic` still skips, and says so.** Re-measured 2026-12-25 on enricher 0.14.1 against
the local `cpic_snapshot_b0ffd4c6f010`: all eleven genes the 0.6-era drafter emptied (`ABCG2`,
`CACNA1S`, `CFTR`, `DPYD`, `G6PD`, `HLA-A`, `HLA-B`, `IFNL3`, `MT-RNR1`, `RYR1`, `VKORC1`) now draft,
G6PD and CFTR by their plain names (RM625), and HLA-A/HLA-B as `allele_function.csv` rows with only
`gene` and `allele` filled. What is left out is counted per reason, each warning naming it after a
dash: a comma-separated alias list (`'F508C,S1251N'`), copy-number notation, a single call that
is not a pair for `diplotypes.csv`, and, offline, a notation that needs reference bases to spell (10
G6PD alleles here: run online, or pass `sequence_uri`). Hand-author a skipped allele from CPIC's table if the module
needs it; a draft that adds nothing writes no `licensing.csv` row either, so write CPIC's yourself then.

**One drug's guidance can span genes, and a draft holds only the gene you named.** CPIC keys phenytoin
on CYP2C9 *and* HLA-B, so a CYP2C9 draft carries CYP2C9's part alone and reads as complete. Say so in
the module's README, and draft the other gene too where the module claims the drug. Until just-dna
0.15.1, phenytoin and fosphenytoin are refused outright: upstream's drafter drops the HLA-B condition
itself (the RM754 entry in [SYMPTOMS.md](../module-101/references/SYMPTOMS.md)).

🚧 **ROADWORKS — 408 of CPIC's 1,275 graded alleles (32%) map to a blank `function_status`, with no
warning.** `ivacaftor responsive` (103), `III/Deficient` (37), the MT-RNR1 aminoglycoside-risk phrases
(25 rows across four strings, including a `Normal risk…` / `normal risk…` case-variant pair), `IV/Normal`
(5) and others. **A blank is unknown**, so the later comparison skips the row — and a blank is
indistinguishable from *"CPIC has not graded this"*. **Guard:** count blank `function_status` cells after
every `draft --gene` and check each against CPIC's table. Still so on 0.14.1, and larger now that more
genes draft: G6PD came back 164 blank of 170 rows, CFTR 103 of 103 (same run as above).

**Every CPIC-drafted `haplotypes.csv` row carries `rsid`, `chrom` and `start`.** Such a row takes the
forward branch when the reference knows its rsID: the loci are recorded, an id mints, and a pair that
disagrees with Ensembl warns in `best_effort` and refuses in `strict`. When the reference cannot
resolve it, `resolution.csv` restates the drafted coordinate under `source=authored` with no `ref`,
`alts` or `ga4gh:VA`, and the compile warns *"VRS allele identity covers 0/N allele(s)"* (upstream
`S104`). A sidecar carrying such `authored` rows keeps them, because a sidecar is merge-not-clobber —
`enrich_module` names them and the repair is `refresh_sidecar(sidecar="resolution.csv")`, never
deleting the drafter's coordinates. The
coordinate-agreement check runs either way (`verification.json`, `rsid_coordinate_agreement` — it
found five CPIC positions off Ensembl's on CYP2D6).

## Star alleles

- **A large star-allele gene needs `draft --allele`.** *n* alleles is *n(n+1)/2* diplotypes; unfiltered
  CYP2D6 is **16,290 rows, 73% `Indeterminate`**. Your real bound is the allele set your caller emits —
  **six alleles turn those 16,290 into 21.** The filter covers all three PGx tables, the gene's CPIC reference
  allele (the one stating every site: `*1` for CYP2C9, `*38` for CYP2C19) is always kept, another `*1`
  only on request, and it takes a single `--gene` because a star name is gene-scoped.
- **Since 0.14 a CPIC draft also writes `haplotype_open_positions.csv`**: the positions CPIC writes as
  an IUPAC code (CYP2C19 `*2` is open at rs12769205, rs58973490 and rs3758581), as plain bases a star
  allele accepts there. Where `haplotypes.csv` already defines the haplotype at that position the open row
  is withheld, with a warning. **Never delete defining rows to take an open row before the module's
  consumers read the new table**: one that does not reads the reference base there and stops calling real
  carriers. The [`haplotype_open_positions` dossier](../module-tables/references/haplotype_open_positions.md)
  has the whole trap.
- **A star allele can be *used* without being *defined*.** If `haplotypes.csv` never defines an allele
  that `diplotypes.csv` or `allele_function.csv` names, a caller can never emit it and every row about it
  is dead. Warned, not blocked — leaning on an external caller's definitions is legitimate.
- **CPIC recommendations are keyed by (phenotype, drug, *population*)**, and the populations disagree:
  the same Poor Metabolizer diplotype is `strong` in one clinical context and `moderate` in another.
  **Recommendations are drafted only for the `drugs` you name**; without any, `diplotypes.csv` holds
  each pair's phenotype and nothing about a drug, and the result says so. For a named drug every
  clinical context is drafted, kept apart by `clinical_context`, and the **consumer** picks at query
  time, since which indication a patient is being treated for is knowable then and not at authoring
  time. `population` narrows that to one context, and is refused without `drugs`. A drug or a
  population CPIC does not publish is a warning, and its rows are missing: read `warnings`.
- **`recommendation_strength` is CPIC's; `evidence_level` is PharmGKB/ClinPGx's.** Different axes — fill
  only the one your source states.
- **CPIC activity scores are inequality strings (`"≥3.0"`), not numbers**, so they do not drop into
  numeric bin bounds; and CPIC's `n/a` means *not scored* — an absence, so leave the cell blank.
- **A PGx module carries no `variants.csv`, and that is correct.** No `variants.csv` means no
  `studies.csv` requirement either.

🚧 **ROADWORKS — `enrich-pgx` never opens `diplotypes.csv`.** Both PGx cross-checks are driven from
`haplotypes.csv`; without that file they early-return. **A diplotype-only module therefore passes every
gate with no cell of it compared to anything, and looks identical to a checked one.** **Guard:** ship
`haplotypes.csv` and `allele_function.csv` beside the diplotypes, or say in the README that the rows are
unverified.

🚧 **ROADWORKS — `enrich_pgx(mode="strict")` does not raise.** `mode` is stored and never read, while
the `PgxEnrichmentError` docstring and the CLI's `--strict/--best-effort` help both advertise a failure.
The *reporting* behaviour is deliberate — the format will not arbitrate a PharmVar/CPIC disagreement —
but the ladder does not exist. **Guard:** never gate a pipeline on it; read `PgxResult`'s conflicts and
decide in your own code.

## Re-drafting a module that was drafted before a fix

**A drafter fix does not reach a module already drafted**, and the two shapes need opposite
remediations:

| The old bug | A plain re-run | What you must do |
|---|---|---|
| **skipped** rows | converges exactly | re-run, and you are done |
| **wrote** rows under an identity that has since **moved** | restores the lost records and **leaves the collapsed ones beside them** | re-run, then delete the stale rows by hand |

*Skipped converges; moved does not:* a re-run over skipped rows converges, while a re-run over a moved
identity restores the lost records and leaves the collapsed ones beside them.

The ClinVar drafter **names** the superseded rows — *"N row(s) already in
variants.csv identify by rsID alone…"* — with counts and examples, and **deletes nothing**, because by
re-draft time that row is authored material you may have curated. **The deletion is yours**, once the
coordinate rows cover the same records. Drafting into an empty directory and reconciling against that is
still the cleaner route.

🚧 **ROADWORKS — that supersession sweep does not reach `studies.csv`.** `_superseded_rsid_rows` has one
call site and is handed the **`variants.csv`** append report, so a ClinVar re-draft leaves both the stale
rsid-only study row and its coordinate-keyed replacement — surfacing only as a *"Studies reference
variants not in variants.csv"* orphan warning, which **blames the citation**. **Guard:** after any
re-draft, diff `studies.csv`'s rsIDs against `variants.csv`'s and delete the stale rows before compiling.

[`module-refresh`](../module-refresh/GUIDE.md) owns re-running in general — including the fact that a re-draft appending nothing is
completely inert and does not even move the digest.

## What needs a pilot, and what you may simply fix

**Apply it and say nothing:** re-running a drafter per gene as the module grows; expanding a
still-placeholder row into both zygosities where the contig leaves it open; writing the CPIC
`licensing.csv` row a zero-row draft failed to write; deleting a superseded rsid-only row **once the
coordinate rows demonstrably cover its records**.

**Surface it, and let a pilot settle it:**

- **Every `differs`.** Which side is right, and if it is the source, the reason that outranks your row.
- **The `use` position.** It asserts a licence claim; it is not a knob to turn until the draft runs.
- **The review-star floor**, and whether a mixed-provenance panel is honest without saying so.
- **Every `<<REPLACE>>`** — that is the drafter naming what it refused to decide.
- **Whether an undefined star allele should be defined or its rows dropped.**

## What this stage cannot do

**It cannot rewrite a cell**, ever. Appending is the whole mechanism, which is why a re-draft is safe
and why it cannot repair.

**It cannot decide a genotype, a `state` or a conclusion.** It prints the allele pair and stops.

**It cannot tell you a source is stale.** Nothing watches ClinVar, CPIC or ClinPGx for a release.

**It cannot draft a spelling CPIC's grammar withholds** (an alias list, copy-number notation, a single
call): it counts each by reason, above, and the allele is the author's to write.

## Symptoms

`../module-101/references/SYMPTOMS.md` maps upstream message text to cause and action:

- *"unreplaced template placeholder `<<REPLACE>>`"* — the drafter naming what only a pilot decides. It
  blocks every loader on purpose.
- *"must be a non-empty haplotype name without whitespace"* — an identity, not a grammar: `*4`, `e4`,
  `ε4` are all fine. CPIC's `x≥3` copy-number notation is not (RM5).
- *"`draft --gene CYP2D6` produced thousands of diplotype rows"* — expected without `--allele`.
- *"Star allele(s) used but not defined in haplotypes.csv"* — define it or drop the rows; `*1` is exempt.
- *"N row(s) already in variants.csv identify by rsID alone"* — the supersession report. Act on it; do
  not filter it.
- *"cannot read the module's genome_build: … unreplaced template placeholder"* — the spec's three
  title fields are still stubs. Fill them; no tool here takes `genome_build`.
- *"existing haplotypes.csv does not validate, so a draft cannot be keyed against it"* naming
  `<<REPLACE>>` — the scaffold's stub row. Delete it (keep the header) or scaffold with `rows=0`;
  [`module-start`](../module-start/GUIDE.md) has the order.

## Where to go next

| You need | Load |
|---|---|
| to decide the cells it left | [`module-curate`](../module-curate/GUIDE.md) |
| to re-run anything that already ran | [`module-refresh`](../module-refresh/GUIDE.md) |
| which PGx table a finding belongs in | [`module-tables`](../module-tables/GUIDE.md) |
| the PGx tables in full | [`module-tables`](../module-tables/GUIDE.md) → `references/{haplotypes,allele_function,diplotypes,pharm_variants}.md` |
| the licence row a draft should have written | [`module-tables`](../module-tables/GUIDE.md) → `references/licensing.md` |
| the drafter flags in full | `../module-101/references/CLI.md` |
